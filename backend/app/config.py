from dataclasses import dataclass
import os
from pathlib import Path

@dataclass(frozen=True)
class Settings:
    data_dir: Path
    lab_token: str
    mcp_token: str
    ollama_url: str
    ollama_model: str
    max_upload: int = 256 * 1024 * 1024
    max_pdf: int = 15 * 1024 * 1024
    max_duration: float = 300.0

def settings() -> Settings:
    return Settings(Path(os.environ.get("DATA_DIR", "/data")), os.environ.get("LAB_TOKEN", ""),
        os.environ.get("MCP_TOKEN", ""), os.environ.get("OLLAMA_URL", "http://ollama:11434").rstrip("/"),
        os.environ.get("OLLAMA_MODEL", "qwen2.5:3b"))

def init_storage():
    for path in ("media", "exports", "tmp"):
        (settings().data_dir / path).mkdir(parents=True, exist_ok=True)

def require_tokens():
    s = settings()
    if min(len(s.lab_token), len(s.mcp_token)) < 24 or s.lab_token == s.mcp_token or "CHANGE_ME" in (s.lab_token, s.mcp_token):
        raise RuntimeError("LAB_TOKEN y MCP_TOKEN deben ser distintos y aleatorios (mín. 24 caracteres). Ejecuta setup.")
