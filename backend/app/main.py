from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from .database import Base, engine
from .routers import auth, profile, jobs, admin, roadmap, tests, chat, dashboard, job_sources
from .services.job_sources import seed_official_sources

Base.metadata.create_all(bind=engine)
# Seed a small directory of official recruitment portals; never seed fabricated vacancies.
from .database import SessionLocal
with SessionLocal() as _seed_db:
    seed_official_sources(_seed_db)
app=FastAPI(title="PathPilot AI API",version="1.0.0",description="Universal career guidance and eligibility platform API")
app.add_middleware(CORSMiddleware,allow_origins=["*"],allow_credentials=False,allow_methods=["*"],allow_headers=["*"])
app.include_router(auth.router); app.include_router(profile.router); app.include_router(jobs.router)
app.include_router(admin.router); app.include_router(roadmap.router); app.include_router(tests.router)
app.include_router(chat.router); app.include_router(dashboard.router); app.include_router(job_sources.router)

@app.get("/api/health")
def health():
    return {"status":"ok","service":"PathPilot AI","vacancy_seed_data":False,"official_portal_sources_seeded":True}

frontend=Path(__file__).resolve().parents[2]/"frontend"
app.mount("/",StaticFiles(directory=str(frontend),html=True),name="frontend")
