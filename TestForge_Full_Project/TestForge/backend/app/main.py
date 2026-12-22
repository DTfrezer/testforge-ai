from pathlib import Path
import shutil
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from .database import Base, engine, get_db
from .models import Project, TestRun
from .schemas import ProjectCreate, ProjectOut, RunOut
from .config import settings
from .analyzer import analyze_python, retrieve_context
from .ai import generate_tests, AIUnavailable
from .runner import run_pytest

Base.metadata.create_all(bind=engine)
Path(settings.workspace_dir).mkdir(parents=True,exist_ok=True)
app=FastAPI(title="TestForge API",version="1.0.0",description="AI-assisted repository test generation and isolated execution")
app.add_middleware(CORSMiddleware,allow_origins=["http://localhost:5173"],allow_credentials=True,allow_methods=["*"],allow_headers=["*"])

@app.get("/health")
def health(): return {"status":"ok","service":"TestForge"}

@app.post("/api/projects",response_model=ProjectOut)
def create_project(data:ProjectCreate,db:Session=Depends(get_db)):
    # Import only public HTTPS Git repositories. Never accept arbitrary filesystem paths.
    path=Path(settings.workspace_dir)/f"project-{abs(hash(data.repo_url+data.name))}"
    if data.repo_url:
        if not data.repo_url.startswith("https://") or "github.com/" not in data.repo_url:
            raise HTTPException(400,"Use a public HTTPS GitHub repository URL.")
        if path.exists(): shutil.rmtree(path)
        p=__import__("subprocess").run(["git","clone","--depth","1",data.repo_url,str(path)],capture_output=True,text=True,timeout=90)
        if p.returncode: raise HTTPException(400,"Repository clone failed: "+p.stderr[-1000:])
    else:
        path.mkdir(parents=True,exist_ok=True)
    project=Project(name=data.name,repo_url=data.repo_url,local_path=str(path.resolve()))
    db.add(project);db.commit();db.refresh(project);return project

@app.get("/api/projects",response_model=list[ProjectOut])
def list_projects(db:Session=Depends(get_db)): return db.query(Project).order_by(Project.id.desc()).all()

@app.get("/api/projects/{project_id}/analysis")
def project_analysis(project_id:int,db:Session=Depends(get_db)):
    project=db.get(Project,project_id)
    if not project: raise HTTPException(404,"Project not found")
    chunks=analyze_python(Path(project.local_path))
    return {"files_indexed":len({c['file'] for c in chunks}),"symbols_found":len(chunks),"symbols":chunks[:30]}

@app.post("/api/projects/{project_id}/runs",response_model=RunOut)
def create_run(project_id:int,db:Session=Depends(get_db)):
    project=db.get(Project,project_id)
    if not project: raise HTTPException(404,"Project not found")
    chunks=analyze_python(Path(project.local_path))
    if not chunks: raise HTTPException(400,"No analyzable Python functions/classes found in this repository.")
    context=retrieve_context(chunks,"core functions business logic edge cases",top_k=8)
    try: tests=generate_tests(context,"Generate pytest unit tests for the retrieved functions, including normal and edge cases.")
    except AIUnavailable as exc: raise HTTPException(502,str(exc))
    run=TestRun(project_id=project.id,status="running",generated_tests=tests)
    db.add(run);db.commit();db.refresh(run)
    output,passed,failed=run_pytest(Path(project.local_path),tests)
    run.output=output;run.passed=passed;run.failed=failed;run.status="passed" if failed==0 else "failed"
    db.commit();db.refresh(run);return run

@app.get("/api/projects/{project_id}/runs",response_model=list[RunOut])
def list_runs(project_id:int,db:Session=Depends(get_db)):
    if not db.get(Project,project_id): raise HTTPException(404,"Project not found")
    return db.query(TestRun).filter(TestRun.project_id==project_id).order_by(TestRun.id.desc()).all()

@app.get("/api/runs/{run_id}",response_model=RunOut)
def get_run(run_id:int,db:Session=Depends(get_db)):
    run=db.get(TestRun,run_id)
    if not run: raise HTTPException(404,"Run not found")
    return run
