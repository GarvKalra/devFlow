import datetime
import logging
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from . import models, crud, schemas
from .database import engine, Base, get_db
from .logger import configure_logging
from .scheduler import start_scheduler

configure_logging()
logger = logging.getLogger(__name__)

app = FastAPI(title="ServicePulse")


@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info("request_received", extra={"method": request.method, "path": request.url.path})
    response = await call_next(request)
    logger.info("request_completed", extra={"status_code": response.status_code})
    return response


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    start_scheduler()
    logger.info("startup_complete")


@app.get("/health")
def health():
    return {"status": "ok"}


# Service Management
@app.post("/services", response_model=schemas.ServiceOut)
def register_service(payload: schemas.ServiceCreate, db: Session = Depends(get_db)):
    svc = crud.create_service(db, name=payload.name, environment=payload.environment, health_url=str(payload.healthUrl))
    return {
        "id": svc.id,
        "name": svc.name,
        "environment": svc.environment,
        "healthUrl": svc.health_url,
        "currentStatus": svc.current_status,
        "lastCheckedAt": svc.last_checked_at,
    }


@app.get("/services")
def list_services(db: Session = Depends(get_db)):
    svcs = crud.list_services(db)
    out = []
    for s in svcs:
        out.append({
            "id": s.id,
            "name": s.name,
            "environment": s.environment,
            "healthUrl": s.health_url,
            "currentStatus": s.current_status,
            "lastCheckedAt": s.last_checked_at,
        })
    return out


@app.get("/services/{service_id}")
def get_service(service_id: str, db: Session = Depends(get_db)):
    svc = crud.get_service(db, service_id)
    if not svc:
        raise HTTPException(status_code=404, detail="Service not found")
    return {
        "id": svc.id,
        "name": svc.name,
        "environment": svc.environment,
        "healthUrl": svc.health_url,
        "currentStatus": svc.current_status,
        "lastCheckedAt": svc.last_checked_at,
    }


@app.delete("/services/{service_id}")
def delete_service(service_id: str, db: Session = Depends(get_db)):
    svc = crud.delete_service(db, service_id)
    if not svc:
        raise HTTPException(status_code=404, detail="Service not found")
    return JSONResponse(status_code=204, content={})


# Health Monitoring
@app.get("/services/{service_id}/health")
def service_health(service_id: str, db: Session = Depends(get_db)):
    svc = crud.get_service(db, service_id)
    if not svc:
        raise HTTPException(status_code=404, detail="Service not found")
    return {
        "service": svc.name,
        "status": svc.current_status,
        "lastCheckedAt": svc.last_checked_at,
        "responseTimeMs": svc.response_time_ms,
    }


# Deployment Integration
@app.post("/deployments", response_model=schemas.DeploymentOut)
def post_deployment(payload: schemas.DeploymentCreate, db: Session = Depends(get_db)):
    svc = crud.get_service(db, payload.serviceId)
    if not svc:
        raise HTTPException(status_code=404, detail="Service not found")
    dep = crud.create_deployment(db, service_id=payload.serviceId, version=payload.version, commit_sha=payload.commitSha, environment=payload.environment, deployed_at=payload.deployedAt)
    logger.info("deployment_received", extra={"service": svc.name, "version": dep.version})
    return {
        "id": dep.id,
        "serviceId": dep.service_id,
        "version": dep.version,
        "commitSha": dep.commit_sha,
        "environment": dep.environment,
        "deployedAt": dep.deployed_at,
    }


@app.get("/services/{service_id}/deployments")
def get_deployments(service_id: str, db: Session = Depends(get_db)):
    svc = crud.get_service(db, service_id)
    if not svc:
        raise HTTPException(status_code=404, detail="Service not found")
    deps = crud.list_deployments_for_service(db, service_id)
    out = []
    for d in deps:
        out.append({
            "id": d.id,
            "serviceId": d.service_id,
            "version": d.version,
            "commitSha": d.commit_sha,
            "environment": d.environment,
            "deployedAt": d.deployed_at,
        })
    return out
