def test_duplicate_jobs_are_not_inserted(client, monkeypatch):
    async def fake_discovery():
        job = {
            "external_id": "1",
            "source": "greenhouse:test",
            "title": "Operations Manager",
            "company": "Example",
            "location": "London",
            "country": "United Kingdom",
            "url": "https://example.test/job/1",
            "description": "Role",
            "salary_text": None,
            "sponsorship_text": None,
            "posted_at": None,
        }
        return {
            "jobs": [job],
            "boards_checked": 1,
            "board_results": {"test": 1},
            "errors": [],
        }

    monkeypatch.setattr("app.api.local.discover_greenhouse_jobs", fake_discovery)
    first = client.post("/api/local/discover/greenhouse").json()
    second = client.post("/api/local/discover/greenhouse").json()
    assert first["inserted"] == 1
    assert second["inserted"] == 0
    assert second["skipped"] == 1


def test_health_reports_v5(client):
    assert client.get("/health").json() == {"status": "ok", "version": "5.0.0"}
