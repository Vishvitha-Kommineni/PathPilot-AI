import os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
os.environ["DATABASE_URL"]="sqlite:///./test_pathpilot.db"
os.environ["SECRET_KEY"]="test-secret"
from fastapi.testclient import TestClient
from app.main import app
client=TestClient(app)

def token():
    r=client.post("/api/auth/register",json={"name":"Test User","email":"test-user@example.com","password":"StrongPass123"})
    if r.status_code==409:
        r=client.post("/api/auth/login",json={"email":"test-user@example.com","password":"StrongPass123"})
    assert r.status_code==200
    return r.json()["access_token"]

def test_health():
    assert client.get("/api/health").json()["status"]=="ok"

def test_register_profile_and_dashboard():
    t=token(); h={"Authorization":"Bearer "+t}
    p=client.get("/api/profile",headers=h)
    assert p.status_code==200
    updated=client.put("/api/profile",headers=h,json={"education_level":"Undergraduate","degree":"B.Tech","skills":["Python"],"preferred_domain":"IT","preferred_location":"India"})
    assert updated.status_code==200
    d=client.get("/api/dashboard",headers=h)
    assert d.status_code==200 and d.json()["profile_completion"]>0

def test_mock_test_flow():
    t=token(); h={"Authorization":"Bearer "+t}
    q=client.get("/api/tests/English",headers=h)
    assert q.status_code==200 and len(q.json()["questions"])>0
    result=client.post("/api/tests/English/submit",headers=h,json={"answers":{"0":2,"1":0,"2":1}})
    assert result.status_code==200
    assert result.json()["total"]==3


def test_official_job_sources_are_seeded_and_profile_filtered():
    t=token(); h={"Authorization":"Bearer "+t}
    all_sources=client.get("/api/jobs/sources",headers=h)
    assert all_sources.status_code==200
    data=all_sources.json()
    assert data["count"] >= 8
    assert {x["sector"] for x in data["sources"]} == {"Government", "Private"}
    assert all(x["official_url"].startswith("https://") for x in data["sources"])
    client.put("/api/profile",headers=h,json={"job_preference":"Government","skills":["Python"]})
    government=client.get("/api/jobs/sources",headers=h).json()
    assert government["sources"]
    assert all(x["sector"]=="Government" for x in government["sources"])
