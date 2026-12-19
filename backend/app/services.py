"""Lógica de negocio compartida por REST, MCP y trabajador."""
from hashlib import sha256
from pathlib import Path
import tempfile
import logging

log=logging.getLogger("lab.media")
from .db import tx, uid, now, audit, dump, parse
from .schemas import PlanCreate
from .errors import LabError
from .config import settings
from .media import safe_path, store, synthesize, RESOLUTIONS

def required(row, message="Recurso no encontrado."):
    if row is None:raise LabError(404,message)
    return row

def project(db, pid):
    return required(db.one("SELECT * FROM projects WHERE id=?",(pid,)),"Proyecto no encontrado.")

def lock_project(db,pid):
    # Serializa cambios del catálogo con la creación de referencias inmutables.
    if db.sqlite:
        db.execute("UPDATE projects SET name=name WHERE id=?",(pid,))
    else:
        db.execute("SELECT id FROM projects WHERE id=? FOR UPDATE",(pid,))
    return project(db,pid)

def get_projects():
    with tx() as db:return db.all("SELECT * FROM projects ORDER BY created_at DESC LIMIT 200")

def create_project(body, actor):
    pid=uid()
    with tx() as db:
        db.execute("INSERT INTO projects VALUES (?,?,?,?)",(pid,body.name,body.description,now()))
        audit(db,pid,actor,"project.created",pid)
        return project(db,pid)

def asset_view(row):
    return {k:v for k,v in row.items() if k not in ("storage_key","meta_json")} | {"meta":parse(row["meta_json"])}

def media(db,pid,mid):
    return required(db.one("SELECT * FROM media_assets WHERE project_id=? AND id=?",(pid,mid)),"Recurso no encontrado en el proyecto.")

def list_media(pid):
    with tx() as db:
        project(db,pid)
        return [asset_view(x) for x in db.all("SELECT * FROM media_assets WHERE project_id=? ORDER BY created_at,id",(pid,))]

def add_media(pid,stream,name,actor,origin="imported"):
    if origin not in ("imported","demo"):raise ValueError("invalid origin")
    with tx() as db:
        project(db,pid)
        if db.one("SELECT COUNT(*) AS n FROM media_assets WHERE project_id=?",(pid,))["n"]>=60:
            raise LabError(409,"Límite de 60 recursos por proyecto.")
    mid=uid()
    a=store(stream,name,mid)
    try:
        with tx() as db:
            lock_project(db,pid)
            if db.one("SELECT COUNT(*) AS n FROM media_assets WHERE project_id=?",(pid,))["n"]>=60:
                raise LabError(409,"Límite de 60 recursos por proyecto.")
            db.execute("INSERT INTO media_assets(id,project_id,name,kind,storage_key,size_bytes,sha256,meta_json,created_at,origin) VALUES (?,?,?,?,?,?,?,?,?,?)",(mid,pid,a["name"],a["kind"],a["storage_key"],a["size_bytes"],a["sha256"],dump(a["meta"]),now(),origin))
            audit(db,pid,actor,"media.uploaded",mid,{"kind":a["kind"],"size_bytes":a["size_bytes"],"origin":origin})
            return asset_view(media(db,pid,mid))
    except BaseException:
        safe_path(a["storage_key"]).unlink(missing_ok=True)
        raise

def demo(pid,actor):
    with tx() as db:
        project(db,pid)
        if db.one("SELECT COUNT(*) AS n FROM media_assets WHERE project_id=?",(pid,))["n"]>55:
            raise LabError(409,"Se necesitan cinco espacios libres para generar el material de prueba.")
    with tempfile.TemporaryDirectory(prefix="lab-demo-",dir=settings().data_dir/"tmp") as work:
        paths=synthesize(Path(work))
        out=[]
        for path in paths:
            with path.open("rb") as f:out.append(add_media(pid,f,path.name,actor,"demo"))
        return out

def delete_media(pid,mid,actor):
    if actor!="user":raise LabError(403,"Operación reservada al usuario.")
    with tx() as db:
        lock_project(db,pid)
        row=media(db,pid,mid)
        for saved in db.all("SELECT plan_json FROM edit_plans WHERE project_id=?",(pid,)):
            plan=parse(saved["plan_json"])
            if any(seg["media_id"]==mid for seg in plan["segments"]) or (plan.get("audio") or {}).get("media_id")==mid:
                raise LabError(409,"Este recurso pertenece a un plan guardado. Se conserva para mantener su historial y reproducibilidad.")
        for study in db.all("SELECT request_json FROM document_studies WHERE project_id=?",(pid,)):
            if mid in parse(study["request_json"]).get("media_ids",[]):
                raise LabError(409,"Este PDF pertenece a un estudio guardado y se conserva como evidencia.")
        path=safe_path(row["storage_key"])
        db.execute("DELETE FROM media_assets WHERE project_id=? AND id=?",(pid,mid))
        audit(db,pid,actor,"media.deleted",mid,{"name":row["name"],"origin":row["origin"]})
    # El catálogo ya está confirmado; ante fallo de disco no quedan referencias rotas.
    try:
        path.unlink(missing_ok=True)
        return {"deleted":True,"file_removed":True}
    except OSError:
        log.warning("No se pudo eliminar el archivo huérfano del recurso %s",mid)
        return {"deleted":True,"file_removed":False}

def validate_plan(db,pid,p:PlanCreate):
    project(db,pid)
    total=0.0
    for seg in p.segments:
        row=media(db,pid,seg.media_id);meta=parse(row["meta_json"])
        if row["kind"]!="video":raise LabError(422,"Un segmento debe referirse a un vídeo.")
        if not (seg.end_s > seg.start_s and seg.end_s <= meta["duration_s"]+0.001):
            raise LabError(422,f"Intervalo inválido para {row['name']}.")
        if seg.end_s-seg.start_s < 1/p.output.fps:raise LabError(422,"Cada segmento debe durar al menos un fotograma.")
        total += seg.end_s - seg.start_s
    if total>settings().max_duration:raise LabError(422,"El montaje no puede superar 300 segundos.")
    if p.audio:
        track=media(db,pid,p.audio.media_id)
        if track["kind"]!="audio" or parse(track["meta_json"])["duration_s"]+0.001<total:
            raise LabError(422,"La pista debe ser de audio y cubrir la duración completa del montaje.")
    w,h=RESOLUTIONS[p.output.preset]
    return {"duration_s":round(total,6),"width":w,"height":h,"fps":p.output.fps}

def preview_plan(pid,p):
    with tx() as db:return validate_plan(db,pid,p)

def plan_view(row):
    return {k:v for k,v in row.items() if k!="plan_json"} | {"plan":parse(row["plan_json"])}

def list_plans(pid):
    with tx() as db:
        project(db,pid)
        return [plan_view(r) for r in db.all("SELECT * FROM edit_plans WHERE project_id=? ORDER BY created_at DESC LIMIT 100",(pid,))]

def get_plan(db,pid,plan_id):
    return required(db.one("SELECT * FROM edit_plans WHERE project_id=? AND id=?",(pid,plan_id)),"Plan no encontrado.")

def create_plan(pid,p,actor,source="manual"):
    if source not in ("manual","ollama","mcp"):raise ValueError("invalid source")
    plan_id=uid();raw=dump(p.model_dump());digest=sha256(raw.encode()).hexdigest()
    with tx() as db:
        lock_project(db,pid)
        facts=validate_plan(db,pid,p)
        db.execute("INSERT INTO edit_plans(id,project_id,plan_json,plan_hash,source,status,duration_s,created_at) VALUES (?,?,?,?,?,?,?,?)",
                   (plan_id,pid,raw,digest,source,"draft",facts["duration_s"],now()))
        audit(db,pid,actor,"plan.created",plan_id,{"hash":digest,"source":source})
        return plan_view(get_plan(db,pid,plan_id))

def approve(pid,plan_id,digest,actor):
    if actor!="user":raise LabError(403,"Solo el usuario puede aprobar un plan.")
    with tx() as db:
        row=get_plan(db,pid,plan_id)
        if row["plan_hash"]!=digest:raise LabError(409,"El hash no coincide con el plan revisado.")
        validate_plan(db,pid,PlanCreate.model_validate_json(row["plan_json"]))
        changed=db.execute("UPDATE edit_plans SET status='approved',approved_at=? WHERE id=? AND status='draft'",(now(),plan_id)).rowcount
        if changed:audit(db,pid,actor,"plan.approved",plan_id,{"hash":digest})
        return plan_view(get_plan(db,pid,plan_id))

def job_view(row):
    return {k:v for k,v in row.items() if k not in ("output_key","result_json")} | {"result":parse(row["result_json"])}

def get_job(db,pid,jid):
    return required(db.one("SELECT * FROM render_jobs WHERE project_id=? AND id=?",(pid,jid)),"Tarea no encontrada.")

def list_jobs(pid):
    with tx() as db:
        project(db,pid)
        return [job_view(r) for r in db.all("SELECT * FROM render_jobs WHERE project_id=? ORDER BY created_at DESC LIMIT 100",(pid,))]

def queue(pid,plan_id,digest,actor):
    jid=uid()
    with tx() as db:
        if not db.sqlite:
            db.execute("SELECT id FROM edit_plans WHERE project_id=? AND id=? FOR UPDATE",(pid,plan_id))
        row=get_plan(db,pid,plan_id)
        if row["status"]!="approved" or row["plan_hash"]!=digest:
            raise LabError(409,"La exportación requiere aprobación de este plan y su hash.")
        validate_plan(db,pid,PlanCreate.model_validate_json(row["plan_json"]))
        existing=db.one("SELECT * FROM render_jobs WHERE plan_id=? AND status IN ('queued','running') ORDER BY created_at DESC LIMIT 1",(plan_id,))
        if existing:return job_view(existing)
        if db.one("SELECT COUNT(*) AS n FROM render_jobs WHERE status IN ('queued','running')")["n"]>=10:
            raise LabError(429,"Cola llena; espera a que terminen las tareas.")
        db.execute("INSERT INTO render_jobs(id,project_id,plan_id,plan_hash,status,progress,created_at) VALUES (?,?,?,?,?,?,?)",
                   (jid,pid,plan_id,digest,"queued",0,now()))
        audit(db,pid,actor,"render.queued",jid,{"plan_id":plan_id})
        return job_view(get_job(db,pid,jid))
