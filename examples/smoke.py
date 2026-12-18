"""Prueba de aceptación desde el contenedor api: usa PostgreSQL y el worker de Compose.
Crea un proyecto sintético nuevo por ejecución; no modifica proyectos previos.
"""
import argparse
import os
import time
import httpx
parser=argparse.ArgumentParser()
parser.add_argument("--ai",action="store_true",help="Requiere modelo Ollama descargado; comprueba inferencia real.")
args=parser.parse_args()
root=os.environ.get("SMOKE_API_URL","http://127.0.0.1:8000")
user={"Authorization":"Bearer "+os.environ["LAB_TOKEN"]}
agent={"Authorization":"Bearer "+os.environ["MCP_TOKEN"]}
with httpx.Client(base_url=root,timeout=240,trust_env=False) as c:
    def call(method,path,body=None,headers=user,status=200):
        r=c.request(method,"/api/v1"+path,headers=headers,json=body)
        assert r.status_code==status,(r.status_code,r.text)
        return r.json()
    for _ in range(60):
        try:
            if c.get("/health/ready",timeout=3).status_code==200:break
        except httpx.HTTPError:pass
        time.sleep(2)
    else:raise RuntimeError("API no lista")
    p=call("POST","/projects",{"name":"Smoke "+time.strftime("%Y%m%d-%H%M%S")},status=201)
    base="/projects/"+p["id"]
    assets=call("POST",base+"/demo",status=201)
    plan={"segments":[{"media_id":a["id"],"start_s":0,"end_s":8} for a in assets if a["kind"]=="video"],
          "audio":{"media_id":next(a["id"] for a in assets if a["kind"]=="audio"),"gain":.25},
          "output":{"preset":"vertical_720p","fps":30}}
    print("Criterios:",call("POST",base+"/plans/validate",plan))
    a=call("POST",base+"/plans",plan,headers=agent,status=201)
    url=base+"/plans/"+a["id"];h={"plan_hash":a["plan_hash"]}
    call("POST",url+"/export",h,headers=agent,status=409)
    call("POST",url+"/approve",h,headers=agent,status=403)
    call("POST",url+"/approve",h)
    j=call("POST",url+"/export",h,headers=agent,status=202)
    for _ in range(480):
        state=call("GET",base+"/jobs/"+j["id"])
        if state["status"] in ("failed","succeeded"):break
        time.sleep(2)
    else:raise RuntimeError("Tiempo de exportación superado")
    assert state["status"]=="succeeded",state
    facts=state["result"]
    assert abs(facts["duration_s"]-32)<=.1 and (facts["width"],facts["height"])==(720,1280) and facts["has_audio"],facts
    r=c.get("/api/v1"+base+"/jobs/"+j["id"]+"/download",headers=user)
    assert r.status_code==200 and len(r.content)>1000
    assert len(call("GET",base+"/audit"))>0
    if args.ai:
        st=call("GET","/ai/status");assert st["ready"],st
        ai=call("POST",base+"/ai/plan",{"prompt":"Usa clip-01.mp4 durante 8 segundos, sin audio, formato vertical 720p."},status=201)
        assert ai["source"]=="ollama" and ai["status"]=="draft"
        call("POST",base+"/plans/validate",ai["plan"])
        print("Ollama: borrador recibido y validado")
    print("OK:",facts,"proyecto",p["id"])
