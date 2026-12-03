from app.metrics import calculate_metrics


def sample_crawl():
    return {
        "pages": [
            {"title_length": 40, "meta_description_length": 100, "h1_headings": ["Main"],
             "meta_robots": "", "x_robots_tag": "", "jsonld_blocks": ['{"@type":"Product","name":"Phone","offers":{}}']},
            {"title_length": 20, "meta_description_length": 50, "h1_headings": [],
             "meta_robots": "noindex", "x_robots_tag": "", "jsonld_blocks": ["not json"]},
        ],
        "robots": {"http_status": 200, "note": None},
        "internal_link_audit": {
            "checked": [{"url": "/ok", "status_code": 200}],
            "broken": [{"url": "/bad", "status_code": 404}],
            "unknown": [], "skipped_robots": []
        }
    }


def test_calculates_all_five_metrics():
    result = calculate_metrics(sample_crawl())
    assert set(result["metrics"]) == {
        "title_and_meta", "broken_internal_links",
        "crawlability_and_indexability_signals", "structured_data",
        "h1_heading_quality"
    }


def test_title_meta_score():
    result = calculate_metrics(sample_crawl())
    assert result["metrics"]["title_and_meta"]["score"] == 10.0


def test_broken_link_score_uses_tested_links():
    result = calculate_metrics(sample_crawl())
    assert result["metrics"]["broken_internal_links"]["score"] == 10.0


def test_noindex_is_counted():
    result = calculate_metrics(sample_crawl())
    assert result["metrics"]["crawlability_and_indexability_signals"]["pages_with_meta_noindex"] == 1


def test_h1_quality_score():
    result = calculate_metrics(sample_crawl())
    assert result["metrics"]["h1_heading_quality"]["pages_with_nonempty_h1"] == 1


def test_empty_pages_raise_error():
    import pytest
    with pytest.raises(ValueError):
        calculate_metrics({"pages": []})
