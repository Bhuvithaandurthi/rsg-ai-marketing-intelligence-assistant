
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_invalid_audit_request():
    response = client.post(
        "/api/audit",
        json={
            "url": "https://example.com",
            "max_pages": 0
        }
    )

    assert response.status_code == 422


def test_valid_audit_request(monkeypatch):
    crawl_result = {
        "start_url": "https://example.com/",
        "crawl_summary": {},
        "robots": {},
        "pages": [{"url": "https://example.com/"}],
        "internal_link_audit": {},
        "crawl_errors": []
    }

    metrics_result = {
        "overall_score": 80,
        "score_band": "Good",
        "scored_metrics": {},
        "metrics": {}
    }

    recommendations_result = {
        "provider": "rule_based_fallback",
        "recommendations": []
    }

    monkeypatch.setattr(
        "app.main.crawl_website",
        lambda *args: crawl_result
    )

    monkeypatch.setattr(
        "app.main.calculate_metrics",
        lambda crawl: metrics_result
    )

    monkeypatch.setattr(
        "app.main.generate_recommendations",
        lambda report: recommendations_result
    )

    response = client.post(
        "/api/audit",
        json={"url": "https://example.com"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["website"] == "https://example.com/"
    assert data["overall_score"] == 80
    assert data["score_band"] == "Good"
    assert "metrics" in data
    assert "recommendations" in data
    assert "internal_link_audit" in data


def test_no_html_pages_returns_clear_error(monkeypatch):
    crawl_result = {
        "start_url": "https://example.com/",
        "crawl_summary": {},
        "robots": {},
        "pages": [],
        "internal_link_audit": {},
        "crawl_errors": ["No HTML pages found"]
    }

    monkeypatch.setattr(
        "app.main.crawl_website",
        lambda *args: crawl_result
    )

    response = client.post(
        "/api/audit",
        json={"url": "https://example.com"}
    )

    assert response.status_code == 422
    assert response.json()["detail"]["message"] == (
        "No HTML pages could be crawled."
    )
