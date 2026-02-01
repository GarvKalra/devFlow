from typing import Optional, List
from pydantic import BaseModel, HttpUrl
import datetime


class ServiceCreate(BaseModel):
    name: str
    environment: str
    healthUrl: HttpUrl


class ServiceOut(BaseModel):
    id: str
    name: str
    environment: str
    healthUrl: HttpUrl
    currentStatus: Optional[str] = None
    lastCheckedAt: Optional[datetime.datetime] = None

    class Config:
        orm_mode = True


class DeploymentCreate(BaseModel):
    serviceId: str
    version: str
    commitSha: Optional[str] = None
    environment: str
    deployedAt: Optional[datetime.datetime] = None


class DeploymentOut(BaseModel):
    id: str
    serviceId: str
    version: str
    commitSha: Optional[str]
    environment: str
    deployedAt: datetime.datetime

    class Config:
        orm_mode = True
