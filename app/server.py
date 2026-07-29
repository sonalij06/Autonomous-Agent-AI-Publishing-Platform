"""FastAPI server."""
from __future__ import annotations
import os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from app.models import BlogRequest, BlogResponse
from app.pipeline import generate_blog, get_job, list_jobs

app = FastAPI(title="Enhanced Multi-Agent Blog System", version="2.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

static_dir = Path(__file__).parent.parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def root():
    idx = static_dir / "index.html"
    return FileResponse(str(idx)) if idx.exists() else HTMLResponse("<h1>API Running</h1><a href='/docs'>Docs</a>")

@app.post("/api/generate", status_code=202)
async def api_generate(req: BlogRequest):
    job_id = await generate_blog(req.topic, req.audience, req.tone, req.export_format.value)
    return {"job_id": job_id, "status": "running"}

@app.get("/api/jobs/{job_id}", response_model=BlogResponse)
async def api_get_job(job_id: str):
    job = get_job(job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    return job

@app.get("/api/jobs", response_model=list[BlogResponse])
async def api_list_jobs():
    return list_jobs()

@app.get("/api/download/{job_id}/{format}")
async def api_download(job_id: str, format: str):
    job = get_job(job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    if job.status != "completed":
        raise HTTPException(409, "Not yet completed")
    path = job.export_urls.get(format)
    if not path or not os.path.exists(path):
        raise HTTPException(404, f"Format '{format}' not available")
    media = "text/html" if format == "html" else "text/markdown"
    return FileResponse(path, media_type=media, filename=f"blog.{'md' if format=='markdown' else format}")

@app.get("/api/health")
async def health():
    return {"status": "ok", "version": "2.0.0"}
