from fastapi import FastAPI, Depends, Request, HTTPException, Security
from fastapi.security import APIKeyHeader
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime, timedelta
import uuid
import asyncio

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_

from database import SessionLocal, engine, Base
import models

# Security Imports
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

app = FastAPI()

# ---------------- SECURITY SETUP ----------------
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

API_KEY_NAME = "X-API-Key"
API_KEY_SECRET = "zeotap-ims-secret-key"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

async def verify_api_key(api_key: str = Security(api_key_header)):
    if api_key != API_KEY_SECRET:
        raise HTTPException(status_code=403, detail="Unauthorized: Invalid API Key")
    return api_key

# ---------------- MIDDLEWARE & DB SETUP ----------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def get_db():
    async with SessionLocal() as session:
        yield session

# ---------------- MODELS ----------------
class Signal(BaseModel):
    component_id: str
    error: str

class RCA(BaseModel):
    root_cause: str
    fix: str
    prevention: str

# ---------------- METRICS ----------------
signal_count = 0

async def log_metrics():
    global signal_count
    while True:
        print(f"Signals/sec: {signal_count}")
        signal_count = 0
        await asyncio.sleep(5)

@app.on_event("startup")
async def start_metrics():
    asyncio.create_task(log_metrics())

# ---------------- BASIC ENDPOINTS ----------------
@app.get("/")
async def home():
    return {"message": "IMS Backend Running 🚀"}

@app.get("/health")
async def health():
    return {"status": "OK", "time": str(datetime.utcnow())}

# ---------------- SIGNAL INGESTION (RATE LIMITED) ----------------
@app.post("/signal")
@limiter.limit("500/minute")
async def receive_signal(request: Request, signal: Signal, db: AsyncSession = Depends(get_db)):
    global signal_count
    signal_count += 1
    
    now = datetime.utcnow()
    ten_seconds_ago = now - timedelta(seconds=10)

    query = select(models.Incident).where(
        and_(
            models.Incident.component_id == signal.component_id,
            models.Incident.status == "OPEN",
            models.Incident.created_at >= ten_seconds_ago
        )
    )
    result = await db.execute(query)
    incident = result.scalars().first()

    if incident:
        updated_signals = list(incident.signals)
        updated_signals.append({
            "component_id": signal.component_id,
            "error": signal.error,
            "timestamp": str(now)
        })
        incident.signals = updated_signals
        await db.commit()
        return {"message": "Added to existing incident", "id": incident.id}

    new_incident = models.Incident(
        id=str(uuid.uuid4()),
        component_id=signal.component_id,
        error=signal.error,
        status="OPEN",
        created_at=now,
        resolved_at=None,
        rca=None,
        signals=[{
            "component_id": signal.component_id,
            "error": signal.error,
            "timestamp": str(now)
        }]
    )

    db.add(new_incident)
    await db.commit()
    return {"message": "New incident created", "id": new_incident.id}

# ---------------- GET INCIDENTS ----------------
@app.get("/incidents")
async def get_incidents(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(models.Incident))
    incidents = result.scalars().all()

    return [
        {
            "id": i.id,
            "component_id": i.component_id,
            "error": i.error,
            "status": i.status,
            "created_at": str(i.created_at),
            "resolved_at": str(i.resolved_at) if i.resolved_at else None,
            "mttr_seconds": i.mttr_seconds,
            "rca": i.rca,
            "signals": i.signals
        }
        for i in incidents
    ]

# ---------------- UPDATE STATUS ----------------
@app.put("/incident/{incident_id}/status")
async def update_status(incident_id: str, status: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(models.Incident).where(models.Incident.id == incident_id))
    incident = result.scalar_one_or_none()

    if not incident:
        return {"error": "Not found"}

    valid_states = ["OPEN", "INVESTIGATING", "RESOLVED", "CLOSED"]
    if status not in valid_states:
        return {"error": "Invalid status"}

    if status == "CLOSED" and incident.rca is None:
        return {"error": "Cannot close without RCA"}

    incident.status = status

    if status == "RESOLVED":
        incident.resolved_at = datetime.utcnow()

    await db.commit()
    return {"message": "Status updated"}

# ---------------- ADD RCA & CLOSE (API KEY SECURED) ----------------
@app.post("/incident/{incident_id}/rca")
async def add_rca(
    incident_id: str, 
    rca: RCA, 
    db: AsyncSession = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    result = await db.execute(select(models.Incident).where(models.Incident.id == incident_id))
    incident = result.scalar_one_or_none()

    if not incident:
        return {"error": "Not found"}

    now = datetime.utcnow()
    
    mttr_timedelta = now - incident.created_at
    incident.mttr_seconds = mttr_timedelta.total_seconds()

    incident.rca = rca.model_dump() 
    incident.status = "CLOSED" 
    incident.resolved_at = now

    await db.commit()
    return {"message": "RCA added and incident closed", "mttr_seconds": incident.mttr_seconds}