import requests
import datetime
import logging
from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import Session
from .database import SessionLocal
from . import crud, models

logger = logging.getLogger(__name__)


def poll_services():
    db: Session = SessionLocal()
    try:
        services = db.query(models.Service).all()
        for svc in services:
            try:
                start = datetime.datetime.utcnow()
                resp = requests.get(svc.health_url, timeout=5)
                end = datetime.datetime.utcnow()
                ms = (end - start).total_seconds() * 1000.0
                status = "UP" if resp.status_code < 400 else "DOWN"
                checked_at = end
                crud.update_service_health(db, svc, status, ms, checked_at)
                logger.info("Service health updated", extra={"service": svc.name, "status": status})
            except Exception as e:
                checked_at = datetime.datetime.utcnow()
                crud.update_service_health(db, svc, "DOWN", None, checked_at)
                logger.warning("Health check failed", extra={"service": svc.name, "error": str(e)})
    finally:
        db.close()


def start_scheduler():
    sched = BackgroundScheduler()
    sched.add_job(poll_services, "interval", seconds=30, id="poll_services", replace_existing=True)
    sched.start()
    return sched
