"""Trabajador durable de una sola instancia. No existe ejecución de instrucciones de IA."""
import logging
import os
import signal
import subprocess
import tempfile
import time
from pathlib import Path
from app.config import init_storage,settings
from app.db import tx,now,audit,dump
from app.errors import LabError
from app.media import probe,run,safe_path,RESOLUTIONS,FORMATS
from app.schemas import PlanCreate
from app.services import get_plan,validate_plan,media

log=logging.getLogger("worker")
STOP=False
MAX_JOB_SECONDS=900

def stop(*args):
    global STOP
    STOP=True

def claim():
    with tx() as db:
        lock=" FOR UPDATE SKIP LOCKED" if not db.sqlite else ""
        row=db.one("SELECT * FROM render_jobs WHERE status='queued' ORDER BY created_at LIMIT 1"+lock)
        if not row:return None
        changed=db.execute("UPDATE render_jobs SET status='running',started_at=?,progress=1 WHERE id=? AND status='queued'",(now(),row["id"])).rowcount
        if changed!=1:return None
        audit(db,row["project_id"],"worker","render.started",row["id"])
        return row

def progress(jid,n):
    with tx() as db:db.execute("UPDATE render_jobs SET progress=? WHERE id=? AND status='running'",(n,jid))

def finish(row,key,facts):
    with tx() as db:
        db.execute("UPDATE render_jobs SET status='succeeded',progress=100,finished_at=?,output_key=?,result_json=? WHERE id=? AND status='running'",
                   (now(),key,dump(facts),row["id"]))
        audit(db,row["project_id"],"worker","render.succeeded",row["id"],facts)

def fail(row,message):
    with tx() as db:
        db.execute("UPDATE render_jobs SET status='failed',finished_at=?,error=? WHERE id=? AND status='running'",(now(),message[:300],row["id"]))
        audit(db,row["project_id"],"worker","render.failed",row["id"],{"reason":message[:300]})

def recover():
    # One worker in Compose. A running row at startup belongs to an interrupted instance.
    # No automatic retry: human can request export again after verifying the system.
    with tx() as db:
        for row in db.all("SELECT * FROM render_jobs WHERE status='running'"):
            db.execute("UPDATE render_jobs SET status='failed',finished_at=?,error=? WHERE id=?",(now(),"Trabajador interrumpido; solicita una nueva exportación.",row["id"]))
            audit(db,row["project_id"],"worker","render.interrupted",row["id"])

def render(row):
    jid=row["id"];pid=row["project_id"]
    with tx() as db:
        saved=get_plan(db,pid,row["plan_id"])
        if saved["status"]!="approved" or saved["plan_hash"]!=row["plan_hash"]:raise LabError(409,"Aprobación no válida.")
        p=PlanCreate.model_validate_json(saved["plan_json"])
        expected=validate_plan(db,pid,p)
        clips=[safe_path(media(db,pid,i.media_id)["storage_key"]) for i in p.segments]
        track=safe_path(media(db,pid,p.audio.media_id)["storage_key"]) if p.audio else None
    width,height=RESOLUTIONS[p.output.preset]
    t0=time.monotonic()
    def ff(args):
        remaining=MAX_JOB_SECONDS-(time.monotonic()-t0)
        if remaining<=0 or STOP:raise LabError(500,"Exportación detenida o plazo agotado.")
        return run(["ffmpeg","-hide_banner","-loglevel","error","-nostdin","-y","-filter_threads","1"]+args,remaining)
    with tempfile.TemporaryDirectory(prefix=f"render-{jid}-",dir=settings().data_dir/"tmp") as work:
        tmp=Path(work)
        for i,(segment,path) in enumerate(zip(p.segments,clips)):
            dest=tmp/f"part-{i:03}.mp4"
            # Every segment is transcoded to the same size, frame rate and pixel format.
            filt=(f"scale={width}:{height}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
                  f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={p.output.fps}")
            ff(["-protocol_whitelist","file","-format_whitelist",FORMATS,"-ss",str(segment.start_s),"-i",str(path),
                "-t",str(segment.end_s-segment.start_s),"-map","0:V:0","-an","-vf",filt,
                "-c:v","libx264","-preset","veryfast","-crf","23","-pix_fmt","yuv420p","-threads","2",str(dest)])
            progress(jid,5+int((i+1)/len(clips)*70))
        (tmp/"concat.txt").write_text("".join(f"file 'part-{i:03}.mp4'\n" for i in range(len(clips))),encoding="utf-8")
        combined=tmp/"combined.mp4"
        ff(["-f","concat","-safe","1","-i",str(tmp/"concat.txt"),"-map","0:v:0","-c","copy",str(combined)])
        final=tmp/"output.mp4"
        if track:
            ff(["-i",str(combined),"-protocol_whitelist","file","-format_whitelist",FORMATS,"-i",str(track),
                "-map","0:v:0","-map","1:a:0","-t",str(expected["duration_s"]),"-c:v","copy","-c:a","aac",
                "-af",f"volume={p.audio.gain}","-b:a","128k","-movflags","+faststart",str(final)])
        else:
            ff(["-i",str(combined),"-c","copy","-movflags","+faststart",str(final)])
        progress(jid,90)
        facts=probe(final)
        # Allow frame-rounding accumulated over segments; demo four exact 8s clips target <=0.1s.
        tolerance=max(.1,len(clips)/p.output.fps+.03)
        if (facts["width"],facts["height"])!=(width,height) or abs(facts["duration_s"]-expected["duration_s"])>tolerance or bool(track)!=facts["has_audio"]:
            raise LabError(500,"El resultado no supera las comprobaciones de duración, dimensiones o audio.")
        key=f"exports/{jid}.mp4"
        facts["render_seconds"]=round(time.monotonic()-t0,3)
        facts["size_bytes"]=final.stat().st_size
        os.replace(final,safe_path(key))
        finish(row,key,facts)

def run_once():
    row=claim()
    if not row:return False
    try:render(row)
    except LabError as e:
        fail(row,e.message)
    except (subprocess.SubprocessError,OSError) as exc:
        log.error("Render %s: %s",row["id"],type(exc).__name__)
        fail(row,"Falló el procesamiento FFmpeg o el almacenamiento. Revisa los recursos y logs.")
    except Exception:
        log.exception("Error interno al ejecutar %s",row["id"])
        fail(row,"Error interno de procesamiento.")
    return True

def main():
    logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(message)s")
    signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop)
    init_storage();recover()
    log.info("Trabajador preparado")
    while not STOP:
        try:
            if not run_once():time.sleep(2)
        except Exception:
            log.exception("No se pudo consultar la cola; reintento en 5 s.")
            time.sleep(5)

if __name__=="__main__":main()
