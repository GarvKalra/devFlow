from sqlalchemy.orm import Session
import datetime
from . import models


def create_service(db: Session, name: str, environment: str, health_url: str) -> models.Service:
    svc = models.Service(name=name, environment=environment, health_url=health_url)
    db.add(svc)
    db.commit()
    db.refresh(svc)
    return svc


def get_service(db: Session, service_id: str):
    return db.query(models.Service).filter(models.Service.id == service_id).first()


def list_services(db: Session):
    return db.query(models.Service).all()


def delete_service(db: Session, service_id: str):
    svc = get_service(db, service_id)
    if svc:
        db.delete(svc)
        db.commit()
    return svc


def create_deployment(db: Session, service_id: str, version: str, commit_sha: str, environment: str, deployed_at=None):
    if deployed_at is None:
        deployed_at = datetime.datetime.utcnow()
    dep = models.Deployment(service_id=service_id, version=version, commit_sha=commit_sha, environment=environment, deployed_at=deployed_at)
    db.add(dep)
    db.commit()
    db.refresh(dep)
    return dep


def list_deployments_for_service(db: Session, service_id: str):
    return db.query(models.Deployment).filter(models.Deployment.service_id == service_id).order_by(models.Deployment.deployed_at.desc()).all()


def update_service_health(db: Session, service: models.Service, status: str, response_time_ms: float, checked_at: datetime.datetime):
    service.current_status = status
    service.response_time_ms = response_time_ms
    service.last_checked_at = checked_at
    db.add(service)
    db.commit()
    db.refresh(service)
    return service
