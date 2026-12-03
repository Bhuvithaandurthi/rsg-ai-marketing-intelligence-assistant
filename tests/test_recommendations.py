
import json

from app.recommendations import generate_recommendations


def sample_report():
    return {
        "metrics": {
            "title_and_meta": {
                "pages_with_valid_title": 0,
                "pages_with_valid_meta_description": 0,
                "total_pages": 1
            },
            "broken_internal_links": {
                "broken_links": 0
            },
            "crawlability_and_indexability_signals": {
                "pages_with_meta_noindex": 0,
                "pages_with_x_robots_noindex": 0
            },
            "structured_data": {
                "pages_with_jsonld": 0,
                "total_pages": 1
            },
            "h1_heading_quality": {
                "pages_with_nonempty_h1": 1,
                "pages_with_exactly_one_nonempty_h1": 1,
                "total_pages": 1
            }
        }
    }


def test_missing_api_key_uses_fallback(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    result = generate_recommendations(sample_report())

    assert result["provider"] == "rule_based_fallback"
    assert len(result["recommendations"]) > 0


def test_successful_groq_response(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")

    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                "choices": [
                    {
                        "message": {
                            "content": json.dumps({
                                "recommendations": [
                                    {"id": "1", "priority": "High"},
                                    {"id": "2", "priority": "Medium"}
                                ]
                            })
                        }
                    }
                ]
            }

    def fake_post(*args, **kwargs):
        return FakeResponse()

    monkeypatch.setattr("app.recommendations.requests.post", fake_post)

    result = generate_recommendations(sample_report())

    assert result["provider"] == "groq"
    assert len(result["recommendations"]) == 2


def test_invalid_groq_response_uses_fallback(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")

    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                "choices": [
                    {
                        "message": {
                            "content": "This is not valid JSON"
                        }
                    }
                ]
            }

    monkeypatch.setattr(
        "app.recommendations.requests.post",
        lambda *args, **kwargs: FakeResponse()
    )

    result = generate_recommendations(sample_report())

    assert result["provider"] == "rule_based_fallback_after_llm_error"


def test_groq_api_failure_uses_fallback(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")

    def fake_post(*args, **kwargs):
        raise Exception("API connection failed")

    monkeypatch.setattr("app.recommendations.requests.post", fake_post)

    result = generate_recommendations(sample_report())

    assert result["provider"] == "rule_based_fallback_after_llm_error"
