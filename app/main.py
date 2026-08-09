import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from fastapi import BackgroundTasks, Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from .db import Base, engine, get_db, SessionLocal
from .models import ProcessingJob
from .services.analyzer import analyze_image, sha256_file

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"
RESULT_DIR = BASE_DIR / "results"
STATIC_DIR = BASE_DIR / "app" / "static"
UPLOAD_DIR.mkdir(exist_ok=True)
RESULT_DIR.mkdir(exist_ok=True)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Intelligent Media Processing Pipeline", version="1.0.0")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

ALLOWED = {"image/jpeg", "image/png", "image/webp"}

@app.get("/", include_in_schema=False)
def home():
    return FileResponse(STATIC_DIR / "index.html")

@app.get("/health")
def health():
    return {"status": "healthy"}

def process_job(job_id: str):
    db = SessionLocal()
    job = db.get(ProcessingJob, job_id)
    if not job:
        db.close(); return
    try:
        job.status = "processing"
        db.commit()
        duplicate = db.query(ProcessingJob).filter(ProcessingJob.sha256 == job.sha256, ProcessingJob.id != job.id).first() is not None
        analysis = analyze_image(Path(job.file_path), duplicate)
        job.analysis_json = json.dumps(analysis)
        job.status = "completed"
        job.completed_at = datetime.now(timezone.utc)
        db.commit()
        (RESULT_DIR / f"{job.id}.json").write_text(json.dumps(analysis, indent=2), encoding="utf-8")
    except Exception as exc:
        job.status = "failed"
        job.failure_reason = str(exc)
        db.commit()
    finally:
        db.close()

@app.post("/api/v1/images/upload")
async def upload_image(background_tasks: BackgroundTasks, file: UploadFile = File(...), db: Session = Depends(get_db)):
    if file.content_type not in ALLOWED:
        raise HTTPException(status_code=400, detail="Only JPEG, PNG and WEBP images are supported.")
    job_id = str(uuid.uuid4())
    ext = Path(file.filename or "image.jpg").suffix.lower() or ".jpg"
    stored_name = f"{job_id}{ext}"
    path = UPLOAD_DIR / stored_name
    content = await file.read()
    if len(content) > 15 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Maximum file size is 15 MB.")
    path.write_bytes(content)
    digest = sha256_file(path)
    job = ProcessingJob(id=job_id, original_filename=file.filename or stored_name, stored_filename=stored_name,
                        file_path=str(path), content_type=file.content_type, file_size=len(content), sha256=digest, status="pending")
    db.add(job); db.commit()
    background_tasks.add_task(process_job, job_id)
    return {"processing_id": job_id, "status": "pending", "message": "Image accepted and queued for analysis."}

@app.get("/api/v1/images/{processing_id}/status")
def status(processing_id: str, db: Session = Depends(get_db)):
    job = db.get(ProcessingJob, processing_id)
    if not job: raise HTTPException(status_code=404, detail="Processing ID not found")
    return {"processing_id": job.id, "status": job.status, "failure_reason": job.failure_reason}

@app.get("/api/v1/images/{processing_id}/results")
def results(processing_id: str, db: Session = Depends(get_db)):
    job = db.get(ProcessingJob, processing_id)
    if not job: raise HTTPException(status_code=404, detail="Processing ID not found")
    if job.status == "failed":
        return {"processing_id": job.id, "status": job.status, "failure_reason": job.failure_reason}
    if job.status != "completed":
        return {"processing_id": job.id, "status": job.status, "message": "Analysis is still in progress."}
    return {"processing_id": job.id, "status": job.status, "original_filename": job.original_filename, "analysis": json.loads(job.analysis_json or "{}")}

@app.get("/api/v1/images/{processing_id}/image")
def image(processing_id: str, db: Session = Depends(get_db)):
    job = db.get(ProcessingJob, processing_id)
    if not job: raise HTTPException(status_code=404, detail="Processing ID not found")
    return FileResponse(job.file_path, media_type=job.content_type, filename=job.original_filename)
