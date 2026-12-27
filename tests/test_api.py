import pytest
from fastapi.testclient import TestClient

from server import api
from utils.case_manager import AuditLog


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(api, "audit", AuditLog(tmp_path / "log.jsonl"))
    return TestClient(api.app)


def first_case(client, **params):
    case_id = client.get("/api/overview", params=params).json()["cases"][0]["case_id"]
    return client.get(f"/api/cases/{case_id}", params=params).json()


def test_case_recovery_and_report(client):
    case = first_case(client)
    hold = client.get(f"/api/cases/{case['case_id']}/hold", params={"txn": case["source"]}).json()
    assert hold["held"] + hold["left"] == pytest.approx(hold["amount"], abs=10)
    assert client.get(f"/api/cases/{case['case_id']}/report").json()["evidence"]
    assert client.get(f"/api/cases/{case['case_id']}/hold", params={"txn": "nope"}).status_code == 404


def test_masking_happens_on_the_server(client):
    case = first_case(client, mask=True)
    assert all("•••" in a["id"] for a in case["accounts"])
    assert all("•••" in t["sender"] or t["sender"].startswith("EXT-") for t in case["transfers"])


def test_decisions_are_validated_and_logged(client):
    url = f"/api/cases/{first_case(client)['case_id']}/decision"
    assert client.post(url, json={"decision": "Dismiss", "reason": ""}).status_code == 422
    assert client.post(url, json={"decision": "Escalate"}).status_code == 200
    trail = client.get("/api/audit").json()
    assert trail["valid"] and len(trail["entries"]) == 1


def test_other_views(client):
    for view in ["flagged", "communities", "exposure"]:
        assert client.get("/api/network", params={"view": view}).status_code == 200
    assert len(client.get("/api/evaluation").json()["rows"]) == 3
    assert "HIGH" in client.post("/api/chat", json={"question": "how many high risk"}).json()["answer"]


def test_upload(client):
    good = "txn_id,timestamp,sender,receiver,amount,channel\n1,2026-01-01 10:00,A,B,100,UPI\n"
    ds = client.post("/api/upload", files={"file": ("t.csv", good)}).json()["ds"]
    assert client.get("/api/overview", params={"ds": ds}).json()["transfers"] == 1
    assert client.get("/api/evaluation", params={"ds": ds}).json()["reason"]
    assert client.post("/api/upload", files={"file": ("t.csv", "a,b\n1,2\n")}).status_code == 422


def test_foreign_host_is_refused(client):
    assert client.get("/api/overview", headers={"host": "evil.example"}).status_code == 400


def test_public_demo_stores_nothing_and_refuses_uploads(client, monkeypatch):
    monkeypatch.setattr(api, "PUBLIC", True)
    url = f"/api/cases/{first_case(client)['case_id']}/decision"
    first = client.post(url, json={"decision": "Escalate"}).json()
    second = client.post(url, json={"decision": "Request context", "previous": first["hash"]}).json()
    assert client.post("/api/audit/verify", json={"entries": [first, second]}).json()["valid"]
    assert not client.post("/api/audit/verify", json={"entries": [second]}).json()["valid"]
    assert client.get("/api/audit").json()["entries"] == []
    assert client.post("/api/upload", files={"file": ("t.csv", "a")}).status_code == 403
