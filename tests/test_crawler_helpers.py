import pytest
from app.crawler import normalize_url, CrawlError, same_site


def test_normalize_removes_fragment_and_trailing_slash():
    assert normalize_url("https://example.com/shop/#top") == "https://example.com/shop"


def test_normalize_rejects_non_http_scheme():
    with pytest.raises(CrawlError):
        normalize_url("ftp://example.com/file")


def test_same_site_checks_host():
    assert same_site("https://example.com/a", "example.com")
    assert not same_site("https://other.com/a", "example.com")
