"""Imágenes multimedia sintéticas, inspección y almacenamiento de originales."""
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
from .config import settings, init_storage
from .errors import LabError

VIDEO = {".mp4", ".mov", ".mkv", ".webm", ".m4v"}
AUDIO = {".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg"}
FORMATS = "mov,mp4,m4a,3gp,3g2,mj2,matroska,webm,wav,mp3,ogg,flac,aac"
RESOLUTIONS={"vertical_1080p":(1080,1920),"vertical_720p":(720,1280),"horizontal_720p":(1280,720),"square_720p":(720,720)}

def safe_path(key: str) -> Path:
    base=settings().data_dir.resolve()
    # Only internally generated relative paths; no external absolute paths or symlinks.
    p=(base/key).resolve()
    if not p.is_relative_to(base) or p==base:
        raise LabError(400,"Ruta de almacenamiento inválida.")
    return p

def run(args, timeout=120):
    return subprocess.run(args, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)

def probe(path: Path):
    try:
        p=run(["ffprobe","-v","error","-protocol_whitelist","file","-format_whitelist",FORMATS,
               "-show_streams","-show_format","-of","json",str(path)], 30)
        raw=json.loads(p.stdout)
        streams=raw.get("streams",[])
        video=next((x for x in streams if x.get("codec_type")=="video" and not x.get("disposition",{}).get("attached_pic")),None)
        audio=next((x for x in streams if x.get("codec_type")=="audio"),None)
        dur=float(raw["format"]["duration"])
        if not math.isfinite(dur) or not (0 < dur <= 3600):raise ValueError("invalid duration")
        width=int(video.get("width",0)) if video else None
        height=int(video.get("height",0)) if video else None
        if video and (not width or not height or width>4096 or height>4096):raise ValueError("invalid dimensions")
        return {"duration_s":round(dur,6),"width":width,"height":height,
                "has_video":bool(video),"has_audio":bool(audio),
                "video_codec":video.get("codec_name") if video else None,
                "audio_codec":audio.get("codec_name") if audio else None}
    except (ValueError, KeyError, TypeError, subprocess.SubprocessError, OSError):
        raise LabError(422,"Archivo multimedia inválido, demasiado largo, no compatible o ilegible.")

def store(stream, name, ident):
    init_storage()
    name=Path(name.replace("\\","/")).name[:200]
    ext=Path(name).suffix.lower()
    kind = "video" if ext in VIDEO else "audio" if ext in AUDIO else "pdf" if ext==".pdf" else None
    if not kind:raise LabError(415,"Formato no admitido. Usa MP4, MOV, MKV, WebM, WAV, MP3, M4A, FLAC, AAC, OGG o PDF.")
    s=settings()
    limit=s.max_pdf if kind=="pdf" else s.max_upload
    key=f"media/{ident}{ext}"
    final=safe_path(key);temp=safe_path(f"tmp/{ident}.upload")
    h=hashlib.sha256();length=0
    try:
        with temp.open("xb") as f:
            while chunk:=stream.read(1024*1024):
                length+=len(chunk)
                if length>limit:raise LabError(413,"El archivo supera el límite permitido.")
                h.update(chunk);f.write(chunk)
        if length==0:raise LabError(422,"Archivo vacío.")
        if kind=="pdf":
            with temp.open("rb") as f:
                if not f.read(5)==b"%PDF-":raise LabError(422,"PDF inválido.")
            meta={"extraction":"pending"}
        else:
            meta=probe(temp)
            if kind=="video" and not meta["has_video"]:raise LabError(422,"No se detectó una pista de vídeo.")
            if kind=="audio" and not meta["has_audio"]:raise LabError(422,"No se detectó una pista de audio.")
        os.replace(temp,final)
        return {"name":name,"kind":kind,"storage_key":key,"size_bytes":length,"sha256":h.hexdigest(),"meta":meta}
    finally:
        temp.unlink(missing_ok=True)

def synthesize(directory: Path):
    """Genera recursos propios con colores y una onda sinusoidal; sin imágenes o música de terceros."""
    directory.mkdir(parents=True,exist_ok=True)
    colors=["0x1D5365","0x416A59","0xB67A32","0x684D89"]
    result=[]
    for i,color in enumerate(colors,1):
        p=directory/f"clip-{i:02}.mp4"
        run(["ffmpeg","-hide_banner","-loglevel","error","-nostdin","-y","-f","lavfi","-i",
             f"color=c={color}:s=360x640:r=30:d=8","-an","-c:v","libx264","-preset","ultrafast","-pix_fmt","yuv420p","-threads","2",str(p)],90)
        result.append(p)
    p=directory/"audio-01.wav"
    run(["ffmpeg","-hide_banner","-loglevel","error","-nostdin","-y","-f","lavfi","-i","sine=frequency=440:sample_rate=44100:duration=32",
         "-af","volume=0.15","-c:a","pcm_s16le",str(p)],45)
    return result+[p]

def thumbnail(path: Path, duration: float):
    if not path.is_file():raise LabError(404,"Archivo no disponible.")
    try:
        data=run(["ffmpeg","-v","error","-nostdin","-protocol_whitelist","file","-format_whitelist",FORMATS,
                  "-ss",str(min(.5,duration/2)),"-i",str(path),"-map","0:V:0","-frames:v","1",
                  "-vf","scale=160:160:force_original_aspect_ratio=decrease:force_divisible_by=2",
                  "-an","-threads","1","-c:v","mjpeg","-f","image2pipe","pipe:1"],30).stdout
        if not data:raise ValueError("missing frame")
        return data
    except (ValueError,subprocess.SubprocessError,OSError):
        raise LabError(422,"No se pudo generar la miniatura.")
