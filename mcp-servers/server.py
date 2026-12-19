"""Servidor MCP stdio: SDK 1.29.0 fijado. Usa únicamente la API del producto."""
import os
from urllib.parse import quote
import httpx
from mcp.server.fastmcp import FastMCP

mcp=FastMCP("pensar-y-crear-lab")
API=os.environ.get("API_URL","http://api:8000").rstrip("/")+"/api/v1"
TOKEN=os.environ.get("MCP_TOKEN","")

def q(s):return quote(s,safe="")
def call(method,path,body=None):
    if not TOKEN:raise RuntimeError("Configura MCP_TOKEN mediante setup.")
    try:
        r=httpx.request(method,API+path,headers={"Authorization":"Bearer "+TOKEN},json=body,timeout=30,trust_env=False)
        if not r.is_success:
            error=r.json().get("detail","Error de API")
            raise RuntimeError(f"API {r.status_code}: {error}")
        return r.json()
    except httpx.HTTPError as e:raise RuntimeError("API no disponible") from e

@mcp.tool()
def list_projects()->list[dict]:
    """Lista los proyectos locales disponibles."""
    return call("GET","/projects")

@mcp.tool()
def list_project_media(project_id:str)->list[dict]:
    """Lista los recursos y metadatos de un proyecto."""
    return call("GET",f"/projects/{q(project_id)}/media")

@mcp.tool()
def get_media_info(project_id:str,media_id:str)->dict:
    """Consulta duración, dimensiones y pistas de un recurso del proyecto."""
    return call("GET",f"/projects/{q(project_id)}/media/{q(media_id)}")

@mcp.tool()
def validate_editing_plan(project_id:str,plan:dict)->dict:
    """Valida un plan estructurado: segments [{media_id,start_s,end_s}], audio {media_id,gain} o null, preserve_original_audio (true por defecto), output {preset,fps}."""
    return call("POST",f"/projects/{q(project_id)}/plans/validate",plan)

@mcp.tool()
def create_editing_plan(project_id:str,plan:dict)->dict:
    """Crea un borrador de edición. No aprueba ni exporta."""
    return call("POST",f"/projects/{q(project_id)}/plans",plan)

@mcp.tool()
def get_editing_plan(project_id:str,plan_id:str)->dict:
    """Consulta estado y hash del plan para efectuar una revisión."""
    return call("GET",f"/projects/{q(project_id)}/plans/{q(plan_id)}")

@mcp.tool()
def request_export(project_id:str,plan_id:str,plan_hash:str)->dict:
    """Solicita una exportación únicamente si el usuario aprobó antes el plan exacto en la interfaz."""
    return call("POST",f"/projects/{q(project_id)}/plans/{q(plan_id)}/export",{"plan_hash":plan_hash})

@mcp.tool()
def get_render_status(project_id:str,job_id:str)->dict:
    """Consulta el estado observado de una tarea."""
    return call("GET",f"/projects/{q(project_id)}/jobs/{q(job_id)}")

@mcp.tool()
def get_document_studies(project_id:str)->list[dict]:
    """Consulta estudios documentales existentes; no envía datos a otro servicio."""
    return call("GET",f"/projects/{q(project_id)}/studies")

if __name__=="__main__":mcp.run(transport="stdio")
