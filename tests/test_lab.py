"""Pruebas de integración local sin Docker: SQLite, TestClient y FFmpeg real.
El modo SQLite es exclusivo del ejecutor de pruebas; no está definido en Compose.
"""
import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from app.config import init_storage
from app.migrate import migrate
from app.main import app
from app.schemas import PlanCreate
from app import ai
from app.media import probe,synthesize,safe_path
from app.db import tx
from worker.main import run_once,recover

class TestLab(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory()
        cls.old=dict(os.environ)
        root=Path(cls.temp.name)
        os.environ.update(DATA_DIR=str(root/"data"),
                          LAB_TOKEN="test-user-secret-"+"1"*32,MCP_TOKEN="test-mcp-secret-"+"2"*32)
        if os.environ.get("LAB_TEST_POSTGRES")=="1":
            assert os.environ.get("DB_NAME","").startswith("lab_test"), "Usa solo una base de pruebas lab_test* desechable."
            os.environ.pop("LAB_TEST_SQLITE",None)
        else:
            os.environ["LAB_TEST_SQLITE"]=str(root/"test.sqlite")
        init_storage();migrate()
        cls.user={"Authorization":"Bearer "+os.environ["LAB_TOKEN"]}
        cls.mcp={"Authorization":"Bearer "+os.environ["MCP_TOKEN"]}
        cls.client=TestClient(app).__enter__()
        cls.fixtures=synthesize(root/"fixtures")
    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None,None,None)
        os.environ.clear();os.environ.update(cls.old);cls.temp.cleanup()
    def post(self,path,body=None,headers=None):
        return self.client.post("/api/v1"+path,json=body,headers=headers or self.user)
    def get(self,path,headers=None):
        return self.client.get("/api/v1"+path,headers=headers or self.user)
    def make_project(self,label):
        r=self.post("/projects",{"name":label});self.assertEqual(r.status_code,201,r.text)
        return r.json()["id"]
    def upload(self,pid,path):
        with path.open("rb") as f:r=self.client.post(f"/api/v1/projects/{pid}/media",headers=self.user,files={"file":(path.name,f)})
        self.assertEqual(r.status_code,201,r.text)
        return r.json()
    def test_auth_and_persistence(self):
        self.assertEqual(self.client.get("/api/v1/projects").status_code,401)
        self.assertEqual(self.get("/projects",{"Authorization":"Bearer no"}).status_code,401)
        self.assertEqual(self.post("/projects",{"name":"blocked"},self.mcp).status_code,403)
        pid=self.make_project("Persistencia")
        self.assertEqual(self.get("/projects/"+pid).json()["name"],"Persistencia")
        self.assertEqual(self.client.get("/health/ready").status_code,200)
    def test_render_pipeline_and_access(self):
        pid=self.make_project("Cuatro clips")
        foreign=self.make_project("Ajeno")
        assets=[self.upload(pid,p) for p in self.fixtures]
        clips=assets[:4];track=assets[4]
        self.assertEqual(self.get(f"/projects/{foreign}/media/{clips[0]['id']}").status_code,404)
        self.assertEqual(self.get(f"/projects/{pid}/media/{clips[0]['id']}",self.mcp).status_code,200)
        invalid=self.client.post(f"/api/v1/projects/{pid}/media",headers=self.user,files={"file":("a.mp4",b"not-video")})
        self.assertEqual(invalid.status_code,422)
        plan={"segments":[{"media_id":i["id"],"start_s":0,"end_s":8} for i in clips],
              "audio":{"media_id":track["id"],"gain":.25},"output":{"preset":"vertical_720p","fps":30}}
        bad={**plan,"segments":[{"media_id":clips[0]["id"],"start_s":0,"end_s":9}]}
        self.assertEqual(self.post(f"/projects/{pid}/plans/validate",bad).status_code,422)
        self.assertEqual(self.post(f"/projects/{foreign}/plans",plan).status_code,404)
        self.assertEqual(self.post(f"/projects/{pid}/plans/validate",{**plan,"command":"bad"}).status_code,422)
        result=self.post(f"/projects/{pid}/plans",plan,self.mcp)
        self.assertEqual(result.status_code,201,result.text);p=result.json();purl=f"/projects/{pid}/plans/{p['id']}"
        h={"plan_hash":p["plan_hash"]}
        self.assertEqual(self.post(purl+"/export",h,self.mcp).status_code,409)
        self.assertEqual(self.post(purl+"/approve",h,self.mcp).status_code,403)
        self.assertEqual(self.post(purl+"/approve",{"plan_hash":"0"*64}).status_code,409)
        self.assertEqual(self.post(purl+"/approve",h).status_code,200)
        r=self.post(purl+"/export",h,self.mcp);self.assertEqual(r.status_code,202,r.text)
        job=r.json()
        self.assertEqual(self.post(purl+"/export",h).json()["id"],job["id"])
        self.assertEqual(self.get(f"/projects/{pid}/jobs/{job['id']}/download").status_code,409)
        self.assertTrue(run_once())
        completed=self.get(f"/projects/{pid}/jobs/{job['id']}").json()
        self.assertEqual(completed["status"],"succeeded",completed)
        facts=completed["result"]; self.assertEqual((facts["width"],facts["height"]),(720,1280))
        self.assertAlmostEqual(facts["duration_s"],32,delta=.1);self.assertTrue(facts["has_audio"])
        self.assertEqual(self.get(f"/projects/{pid}/jobs/{job['id']}/download",self.mcp).status_code,403)
        self.assertGreater(len(self.get(f"/projects/{pid}/jobs/{job['id']}/download").content),1000)
        events=self.get(f"/projects/{pid}/audit").json(); self.assertIn("render.succeeded",[e["event"] for e in events])
        print("EVIDENCE render:",facts)
    def test_ai_validation_mocked(self):
        pid=self.make_project("IA")
        clip=self.upload(pid,self.fixtures[0])
        body={"segments":[{"media_id":clip["id"],"start_s":0,"end_s":8}],"output":{"preset":"vertical_720p","fps":30}}
        with patch("app.ai.generate",return_value=PlanCreate.model_validate(body)):
            r=self.post(f"/projects/{pid}/ai/plan",{"prompt":"Une este clip"})
        self.assertEqual(r.status_code,201,r.text)
        self.assertEqual(r.json()["source"],"ollama")
        self.assertEqual(r.json()["status"],"draft")
        body["segments"][0]["media_id"]="id-inventado"
        with patch("app.ai.generate",return_value=PlanCreate.model_validate(body)):
            r=self.post(f"/projects/{pid}/ai/plan",{"prompt":"Une este clip"})
        self.assertEqual(r.status_code,404)
    def test_document_extraction_and_source_guard(self):
        from pypdf import PdfWriter
        from pypdf.generic import DictionaryObject, NameObject, DecodedStreamObject
        from app.schemas import StudyResult
        pid=self.make_project("Documentos")
        path=Path(self.temp.name)/"example.pdf"
        writer=PdfWriter()
        page=writer.add_blank_page(400,200)
        page[NameObject("/Resources")]=DictionaryObject({NameObject("/Font"):DictionaryObject({NameObject("/F1"):DictionaryObject({
            NameObject("/Type"):NameObject("/Font"),NameObject("/Subtype"):NameObject("/Type1"),NameObject("/BaseFont"):NameObject("/Helvetica")
        })})})
        stream=DecodedStreamObject();stream.set_data(b"BT /F1 14 Tf 40 100 Td (El documento contiene una prueba.) Tj ET")
        page[NameObject("/Contents")]=writer._add_object(stream)
        with path.open("wb") as f:writer.write(f)
        doc=self.upload(pid,path)
        payload={"title":"Estudio","objective":"Analiza la prueba","media_ids":[doc["id"]]}
        data={"summary":"Resumen","findings":[{"text":"Contiene una prueba","sources":[doc["id"]+":1"]}],"contradictions":[],"recommendations":[],"missing_information":[]}
        with patch("app.ai.generate",return_value=StudyResult.model_validate(data)) as fake:
            response=self.post(f"/projects/{pid}/ai/study",payload)
            self.assertEqual(response.status_code,201,response.text)
            self.assertIn("El documento contiene una prueba",fake.call_args.args[2]["sources"][0]["text"])
        data["findings"][0]["sources"]=["fuente-inventada:99"]
        with patch("app.ai.generate",return_value=StudyResult.model_validate(data)):
            self.assertEqual(self.post(f"/projects/{pid}/ai/study",payload).status_code,422)
        self.assertEqual(len(self.get(f"/projects/{pid}/studies").json()),1)
    def test_mcp_catalog(self):
        import importlib.util, asyncio
        # The real SDK is imported and its catalog can be enumerated without a model.
        p=Path(__file__).resolve().parents[1]/"mcp-servers/server.py"
        spec=importlib.util.spec_from_file_location("lab_mcp",p);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
        tools=asyncio.run(mod.mcp.list_tools())
        names={x.name for x in tools}
        self.assertIn("get_media_info",names);self.assertIn("request_export",names)
        self.assertNotIn("approve",names)
        self.assertEqual(len(names),9)
    def test_mcp_stdio_roundtrip(self):
        import asyncio, httpx, socket, subprocess, sys, time
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0));port=sock.getsockname()[1]
        api=f"http://127.0.0.1:{port}"
        pid=self.make_project("MCP real")
        clip=self.upload(pid,self.fixtures[0])
        proc=subprocess.Popen([sys.executable,"-m","uvicorn","app.main:app","--host","127.0.0.1","--port",str(port),"--log-level","warning"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        try:
            for _ in range(50):
                try:
                    if httpx.get(api+"/health/ready",timeout=.5,trust_env=False).status_code==200:break
                except httpx.HTTPError:pass
                time.sleep(.1)
            else:self.fail("API de prueba no arrancó")
            params=StdioServerParameters(command=sys.executable,args=[str(Path(__file__).resolve().parents[1]/"mcp-servers/server.py")],env={**os.environ,"API_URL":api})
            async def check():
                async with stdio_client(params) as (read,write):
                    async with ClientSession(read,write) as session:
                        await session.initialize()
                        tools=await session.list_tools()
                        self.assertEqual(len(tools.tools),9)
                        data=await session.call_tool("get_media_info",{"project_id":pid,"media_id":clip["id"]})
                        self.assertFalse(data.isError,str(data))
                        payload=str(data.structuredContent or data.content)
                        self.assertIn(clip["id"],payload)
                        self.assertIn("duration_s",payload)
            asyncio.run(check())
        finally:
            proc.terminate()
            try:proc.wait(timeout=5)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
    def test_storage_traversal(self):
        from app.errors import LabError
        with self.assertRaises(LabError):safe_path("../escape")

if __name__=="__main__":unittest.main(verbosity=2)
