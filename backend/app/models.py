import datetime
import uuid
from sqlalchemy import Column, String, DateTime, Float, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base


def gen_uuid():
    return str(uuid.uuid4())


class Service(Base):
    __tablename__ = "services"

    id = Column(String, primary_key=True, default=gen_uuid)
    name = Column(String, nullable=False)
    environment = Column(String, nullable=False)
    health_url = Column(String, nullable=False)
    current_status = Column(String, nullable=True)
    last_checked_at = Column(DateTime, nullable=True)
    response_time_ms = Column(Float, nullable=True)

    deployments = relationship("Deployment", back_populates="service", cascade="all, delete-orphan")


class Deployment(Base):
    __tablename__ = "deployments"

    id = Column(String, primary_key=True, default=gen_uuid)
    service_id = Column(String, ForeignKey("services.id"), nullable=False)
    version = Column(String, nullable=False)
    commit_sha = Column(String, nullable=True)
    environment = Column(String, nullable=False)
    deployed_at = Column(DateTime, default=datetime.datetime.utcnow)

    service = relationship("Service", back_populates="deployments")
