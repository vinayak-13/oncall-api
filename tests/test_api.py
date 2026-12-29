def test_health_check(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok", "service": "oncall-api"}


def test_create_and_duplicate_service(client):
    payload = {"name": "auth-service", "owner_team": "Identity Team"}

    first = client.post("/services", json=payload)
    assert first.status_code == 201
    assert first.json()["id"] == 1

    duplicate = client.post("/services", json=payload)
    assert duplicate.status_code == 409


def test_create_incident_missing_service_returns_404(client):
    res = client.post(
        "/incidents",
        json={"service_id": 999, "title": "DB timeout", "severity": "P1"},
    )
    assert res.status_code == 404


def test_incident_lifecycle_and_conflicts(client):
    svc = client.post("/services", json={"name": "billing-api", "owner_team": "Payments"})
    service_id = svc.json()["id"]

    incident = client.post(
        "/incidents",
        json={"service_id": service_id, "title": "Webhook 502", "severity": "P1"},
    )
    assert incident.status_code == 201
    assert incident.json()["status"] == "open"
    incident_id = incident.json()["id"]

    ack = client.patch(f"/incidents/{incident_id}/acknowledge")
    assert ack.status_code == 200
    assert ack.json()["status"] == "acknowledged"

    ack_again = client.patch(f"/incidents/{incident_id}/acknowledge")
    assert ack_again.status_code == 409

    res = client.patch(f"/incidents/{incident_id}/resolve")
    assert res.status_code == 200
    assert res.json()["status"] == "resolved"
    assert res.json()["resolved_at"] is not None

    res_again = client.patch(f"/incidents/{incident_id}/resolve")
    assert res_again.status_code == 409


def test_incident_filtering(client):
    svc = client.post("/services", json={"name": "search-api", "owner_team": "Core"})
    service_id = svc.json()["id"]

    client.post("/incidents", json={"service_id": service_id, "title": "High latency", "severity": "P1"})
    client.post("/incidents", json={"service_id": service_id, "title": "Cache miss spike", "severity": "P3"})

    filtered = client.get("/incidents", params={"severity": "P1"})
    assert filtered.status_code == 200
    data = filtered.json()
    assert len(data) == 1
    assert data[0]["severity"] == "P1"