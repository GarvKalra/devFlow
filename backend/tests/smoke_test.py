from fastapi.testclient import TestClient
from app.main import app
import time


client = TestClient(app)


def run():
    print("GET /health")
    r = client.get("/health")
    print(r.status_code, r.json())

    print("POST /services")
    svc_payload = {"name": "user-service", "environment": "staging", "healthUrl": "http://example.com/health"}
    r = client.post("/services", json=svc_payload)
    print(r.status_code, r.json())
    svc = r.json()
    svc_id = svc.get("id")

    print("GET /services")
    r = client.get("/services")
    print(r.status_code, r.json())

    print("GET /services/{id}/health")
    r = client.get(f"/services/{svc_id}/health")
    print(r.status_code, r.json())

    print("POST /deployments")
    dep_payload = {"serviceId": svc_id, "version": "1.3.0", "commitSha": "abc123f", "environment": "staging"}
    r = client.post("/deployments", json=dep_payload)
    print(r.status_code, r.json())

    print("GET /services/{id}/deployments")
    r = client.get(f"/services/{svc_id}/deployments")
    print(r.status_code, r.json())


if __name__ == '__main__':
    run()
