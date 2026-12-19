from contextlib import asynccontextmanager
import hmac
import logging
from fastapi import FastAPI, Depends, UploadFile, File, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import JSONResponse, FileResponse, Response
from .config import settings, require_tokens, init_storage
from .db import tx, parse
from .errors import LabError
from .schemas import ProjectCreate, PlanCreate, Approval, AIRequest, EditingAIRequest, StudyRequest
from . import services as svc, ai
from .media import safe_path, thumbnail

log=logging.getLogger("lab")

@asynccontextmanager
async def lifespan(app):
    require_tokens();init_storage()
    yield

app=FastAPI(title="Pensar y Crear Lab",version="1.0.4",description="Laboratorio local: proyectos, vídeo, IA y MCP.",lifespan=lifespan)

@app.exception_handler(LabError)
def handle(request:Request,exc:LabError):
    return JSONResponse(status_code=exc.status,content={"detail":exc.message})

@app.exception_handler(Exception)
def unhandled(request:Request,exc:Exception):
    log.error("Error interno %s %s: %s",request.method,request.url.path,type(exc).__name__)
    return JSONResponse(status_code=500,content={"detail":"Error interno. Consulta los registros del servicio."})

bearer=HTTPBearer(auto_error=False)
def auth(credentials:HTTPAuthorizationCredentials|None=Depends(bearer)):
    s=settings()
    if not credentials or credentials.scheme.lower()!="bearer":raise LabError(401,"Se requiere token Bearer.")
    v=credentials.credentials.encode("utf-8")
    if s.lab_token and hmac.compare_digest(v,s.lab_token.encode("utf-8")):return "user"
    if s.mcp_token and hmac.compare_digest(v,s.mcp_token.encode("utf-8")):return "mcp"
    raise LabError(401,"Token no válido.")
def human(actor=Depends(auth)):
    if actor!="user":raise LabError(403,"Operación reservada al usuario.")
    return actor

@app.get("/health/live")
def live():return {"status":"ok"}

@app.get("/health/ready")
def ready():
    try:
        with tx() as db:
            if not db.one("SELECT version FROM schema_migrations WHERE version=?",("002_media_origin.sql",)):
                raise RuntimeError("migrations missing")
        return {"status":"ready"}
    except Exception:return JSONResponse(status_code=503,content={"status":"not_ready"})

@app.get("/api/v1/session")
def session(actor=Depends(auth)):return {"actor":actor,"version":"1.0.4"}

@app.get("/api/v1/ai/status")
def ai_status(actor=Depends(auth)):return ai.status()

@app.get("/api/v1/projects")
def projects(actor=Depends(auth)):return svc.get_projects()

@app.post("/api/v1/projects",status_code=201)
def create_project(body:ProjectCreate,actor=Depends(human)):return svc.create_project(body,actor)

@app.get("/api/v1/projects/{pid}")
def get_project(pid:str,actor=Depends(auth)):
    with tx() as db:return svc.project(db,pid)

@app.get("/api/v1/projects/{pid}/media")
def list_media(pid:str,actor=Depends(auth)):return svc.list_media(pid)

@app.get("/api/v1/projects/{pid}/media/{mid}")
def get_media(pid:str,mid:str,actor=Depends(auth)):
    with tx() as db:return svc.asset_view(svc.media(db,pid,mid))

@app.post("/api/v1/projects/{pid}/media",status_code=201)
def add_media(pid:str,file:UploadFile=File(...),actor=Depends(human)):
    return svc.add_media(pid,file.file,file.filename or "unknown",actor)

@app.delete("/api/v1/projects/{pid}/media/{mid}")
def delete_media(pid:str,mid:str,actor=Depends(human)):return svc.delete_media(pid,mid,actor)

@app.get("/api/v1/projects/{pid}/media/{mid}/thumbnail")
def get_thumbnail(pid:str,mid:str,actor=Depends(human)):
    with tx() as db:row=svc.media(db,pid,mid)
    if row["kind"]!="video":raise LabError(422,"Solo hay miniaturas de vídeo.")
    return Response(thumbnail(safe_path(row["storage_key"]),parse(row["meta_json"])["duration_s"]),media_type="image/jpeg",headers={"Cache-Control":"no-store","X-Content-Type-Options":"nosniff"})

@app.post("/api/v1/projects/{pid}/demo",status_code=201)
def demo(pid:str,actor=Depends(human)):return svc.demo(pid,actor)

@app.get("/api/v1/projects/{pid}/media/{mid}/file")
def get_media_file(pid:str,mid:str,actor=Depends(human)):
    with tx() as db:row=svc.media(db,pid,mid)
    path=safe_path(row["storage_key"])
    if not path.is_file():raise LabError(404,"Archivo no disponible.")
    return FileResponse(path,filename=row["name"],content_disposition_type="inline",headers={"X-Content-Type-Options":"nosniff"})

@app.get("/api/v1/projects/{pid}/plans")
def list_plans(pid:str,actor=Depends(auth)):return svc.list_plans(pid)

@app.post("/api/v1/projects/{pid}/plans/validate")
def validate_plan(pid:str,body:PlanCreate,actor=Depends(auth)):return svc.preview_plan(pid,body)

@app.post("/api/v1/projects/{pid}/plans",status_code=201)
def add_plan(pid:str,body:PlanCreate,actor=Depends(auth)):
    return svc.create_plan(pid,body,actor,"mcp" if actor=="mcp" else "manual")

@app.get("/api/v1/projects/{pid}/plans/{plan_id}")
def get_plan(pid:str,plan_id:str,actor=Depends(auth)):
    with tx() as db:return svc.plan_view(svc.get_plan(db,pid,plan_id))

@app.post("/api/v1/projects/{pid}/plans/{plan_id}/approve")
def approve(pid:str,plan_id:str,body:Approval,actor=Depends(human)):return svc.approve(pid,plan_id,body.plan_hash,actor)

@app.post("/api/v1/projects/{pid}/plans/{plan_id}/export",status_code=202)
def export(pid:str,plan_id:str,body:Approval,actor=Depends(auth)):return svc.queue(pid,plan_id,body.plan_hash,actor)

@app.post("/api/v1/projects/{pid}/ai/plan",status_code=201)
def plan(pid:str,body:EditingAIRequest,actor=Depends(human)):return ai.plan(pid,body.prompt,actor,body.media_ids)

@app.post("/api/v1/projects/{pid}/ai/manifest",status_code=201)
def manifest(pid:str,body:AIRequest,actor=Depends(human)):return ai.manifest(pid,body.prompt,actor)

@app.get("/api/v1/projects/{pid}/manifests")
def list_manifests(pid:str,actor=Depends(auth)):
    with tx() as db:
        svc.project(db,pid)
        return [{"id":x["id"],"created_at":x["created_at"],"manifest":parse(x["manifest_json"])} for x in db.all("SELECT * FROM creative_manifests WHERE project_id=? ORDER BY created_at DESC LIMIT 50",(pid,))]

@app.post("/api/v1/projects/{pid}/ai/study",status_code=201)
def study(pid:str,body:StudyRequest,actor=Depends(human)):return ai.study(pid,body,actor)

@app.get("/api/v1/projects/{pid}/studies")
def studies(pid:str,actor=Depends(auth)):
    with tx() as db:
        svc.project(db,pid)
        return [{"id":x["id"],"title":x["title"],"created_at":x["created_at"],**parse(x["result_json"])} for x in db.all("SELECT * FROM document_studies WHERE project_id=? ORDER BY created_at DESC LIMIT 50",(pid,))]

@app.get("/api/v1/projects/{pid}/jobs")
def jobs(pid:str,actor=Depends(auth)):return svc.list_jobs(pid)

@app.get("/api/v1/projects/{pid}/jobs/{jid}")
def job(pid:str,jid:str,actor=Depends(auth)):
    with tx() as db:return svc.job_view(svc.get_job(db,pid,jid))

@app.get("/api/v1/projects/{pid}/jobs/{jid}/download")
def download(pid:str,jid:str,actor=Depends(human)):
    with tx() as db:row=svc.get_job(db,pid,jid)
    if row["status"]!="succeeded" or not row["output_key"]:raise LabError(409,"La exportación no está disponible.")
    path=safe_path(row["output_key"])
    if not path.is_file():raise LabError(404,"Archivo no disponible.")
    return FileResponse(path,media_type="video/mp4",filename=f"montaje-{jid[:8]}.mp4")

@app.get("/api/v1/projects/{pid}/audit")
def audit(pid:str,actor=Depends(human)):
    with tx() as db:
        svc.project(db,pid)
        return [{k:v for k,v in x.items() if k!="detail_json"} | {"detail":parse(x["detail_json"])} for x in db.all("SELECT * FROM audit_events WHERE project_id=? ORDER BY created_at DESC LIMIT 200",(pid,))]
