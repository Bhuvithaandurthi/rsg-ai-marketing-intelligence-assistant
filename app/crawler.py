
from collections import deque
from urllib.parse import urljoin, urlparse, urldefrag, urlunparse
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

from .config import USER_AGENT, REQUEST_TIMEOUT, MAX_LINK_CHECKS


class CrawlError(ValueError):
    pass


def normalize_url(url: str) -> str:
    """Normalize a URL enough to avoid common duplicate crawl entries."""
    url, _ = urldefrag(url.strip())
    p = urlparse(url)

    if p.scheme not in ("http", "https") or not p.netloc:
        raise CrawlError("Only absolute HTTP/HTTPS URLs are supported.")

    path = p.path or "/"

    if path != "/" and path.endswith("/"):
        path = path[:-1]

    # Query strings are retained because they can identify distinct pages.
    return urlunparse(
        (p.scheme.lower(), p.netloc.lower(), path, "", p.query, "")
    )


def same_site(url: str, root_netloc: str) -> bool:
    return urlparse(url).netloc.lower() == root_netloc.lower()


def get_robots_parser(root_url: str, session: requests.Session):
    p = urlparse(root_url)
    robots_url = f"{p.scheme}://{p.netloc}/robots.txt"

    rp = RobotFileParser()
    rp.set_url(robots_url)

    try:
        response = session.get(
            robots_url,
            timeout=REQUEST_TIMEOUT,
            headers={"User-Agent": USER_AGENT}
        )

        if response.status_code == 200:
            rp.parse(response.text.splitlines())
            return rp, robots_url, response.status_code, None

        if response.status_code in (401, 403):
            rp.parse(["User-agent: *", "Disallow: /"])
            return (
                rp,
                robots_url,
                response.status_code,
                "Robots file access denied; crawling blocked conservatively."
            )

        # An unavailable robots file does not itself prohibit crawling.
        rp.parse(["User-agent: *", "Disallow:"])

        return (
            rp,
            robots_url,
            response.status_code,
            f"robots.txt returned HTTP {response.status_code}; "
            "no disallow rules were available."
        )

    except requests.RequestException as exc:
        rp.parse(["User-agent: *", "Disallow: /"])

        return (
            rp,
            robots_url,
            None,
            f"Could not retrieve robots.txt; crawling blocked conservatively: {exc}"
        )


def extract_page(url: str, html: str, status_code: int, headers: dict):
    soup = BeautifulSoup(html, "html.parser")

    title_tag = soup.find("title")
    title = title_tag.get_text(" ", strip=True) if title_tag else ""

    meta = soup.find(
        "meta",
        attrs={
            "name": lambda x: x and x.lower() == "description"
        }
    )

    description = (meta.get("content") or "").strip() if meta else ""

    h1s = [
        h.get_text(" ", strip=True)
        for h in soup.find_all("h1")
    ]

    canonical_tag = soup.find(
        "link",
        rel=lambda x: x and "canonical" in (
            [v.lower() for v in x]
            if isinstance(x, list)
            else str(x).lower()
        )
    )

    canonical = (
        urljoin(url, canonical_tag.get("href"))
        if canonical_tag and canonical_tag.get("href")
        else None
    )

    meta_robots_tag = soup.find(
        "meta",
        attrs={
            "name": lambda x: x and x.lower() in ("robots", "googlebot")
        }
    )

    meta_robots = (
        meta_robots_tag.get("content", "")
        if meta_robots_tag
        else ""
    )

    # Extract JSON-LD structured data.
    jsonld_blocks = []

    for script in soup.find_all(
        "script",
        attrs={"type": "application/ld+json"}
    ):
        if script.string:
            jsonld_blocks.append(script.string.strip())
        elif script.get_text(strip=True):
            jsonld_blocks.append(script.get_text(strip=True))

    # Extract same-site internal links.
    links = []

    for a in soup.find_all("a", href=True):
        raw = a.get("href", "").strip()

        if not raw or raw.startswith(
            ("#", "mailto:", "tel:", "javascript:")
        ):
            continue

        try:
            absolute = normalize_url(urljoin(url, raw))

            if same_site(absolute, urlparse(url).netloc):
                links.append(absolute)

        except CrawlError:
            continue

    x_robots = headers.get("X-Robots-Tag", "")

    return {
        "url": url,
        "http_status": status_code,
        "title": title,
        "title_length": len(title),
        "meta_description": description,
        "meta_description_length": len(description),
        "h1_headings": h1s,
        "h1_count": len(h1s),
        "canonical": canonical,
        "meta_robots": meta_robots,
        "x_robots_tag": x_robots,
        "jsonld_blocks": jsonld_blocks,
        "internal_links": sorted(set(links)),
    }


def crawl_website(
    start_url: str,
    max_pages: int = 20,
    max_depth: int = 2
):
    if not 1 <= max_pages <= 100:
        raise CrawlError("max_pages must be between 1 and 100.")

    if not 0 <= max_depth <= 5:
        raise CrawlError("max_depth must be between 0 and 5.")

    start_url = normalize_url(start_url)
    root_netloc = urlparse(start_url).netloc.lower()

    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})

    robots, robots_url, robots_status, robots_note = (
        get_robots_parser(start_url, session)
    )

    queue = deque([(start_url, 0)])
    seen = set()
    pages = []
    errors = []

    # Crawl website pages.
    while queue and len(pages) < max_pages:
        url, depth = queue.popleft()

        if url in seen:
            continue

        seen.add(url)

        if not same_site(url, root_netloc):
            continue

        if not robots.can_fetch(USER_AGENT, url):
            errors.append({
                "url": url,
                "reason": "Disallowed by robots.txt",
                "kind": "robots"
            })
            continue

        try:
            response = session.get(
                url,
                timeout=REQUEST_TIMEOUT,
                allow_redirects=True
            )

            final_url = normalize_url(response.url)

            if not same_site(final_url, root_netloc):
                errors.append({
                    "url": url,
                    "reason": "Redirected outside the starting host; not followed.",
                    "kind": "external_redirect"
                })
                continue

            content_type = response.headers.get(
                "Content-Type", ""
            ).lower()

            if response.status_code >= 400:
                errors.append({
                    "url": url,
                    "reason": f"HTTP {response.status_code}",
                    "kind": "http"
                })
                continue

            if "text/html" not in content_type:
                errors.append({
                    "url": url,
                    "reason": (
                        "Skipped non-HTML content "
                        f"({content_type or 'unknown content type'})."
                    ),
                    "kind": "content_type"
                })
                continue

            page = extract_page(
                final_url,
                response.text,
                response.status_code,
                response.headers
            )

            page["depth"] = depth
            pages.append(page)

            if depth < max_depth:
                queued_urls = {item[0] for item in queue}

                for link in page["internal_links"]:
                    if link not in seen and link not in queued_urls:
                        queue.append((link, depth + 1))
                        queued_urls.add(link)

        except requests.Timeout:
            errors.append({
                "url": url,
                "reason": "Request timed out.",
                "kind": "timeout"
            })

        except requests.RequestException as exc:
            errors.append({
                "url": url,
                "reason": str(exc),
                "kind": "request"
            })

        except CrawlError as exc:
            errors.append({
                "url": url,
                "reason": str(exc),
                "kind": "url"
            })

    # Check a bounded number of discovered internal links.
    all_links = sorted({
        link
        for page in pages
        for link in page["internal_links"]
    })

    checked = []
    broken = []
    skipped = []
    unknown = []

    for link in all_links[:MAX_LINK_CHECKS]:

        if not robots.can_fetch(USER_AGENT, link):
            skipped.append({
                "url": link,
                "reason": "Disallowed by robots.txt"
            })
            continue

        try:
            # First try HEAD.
            r = session.head(
                link,
                timeout=REQUEST_TIMEOUT,
                allow_redirects=True
            )

            # Retry with GET if HEAD returns an HTTP error.
            if r.status_code >= 400:
                r.close()

                r = session.get(
                    link,
                    timeout=REQUEST_TIMEOUT,
                    allow_redirects=True,
                    stream=True
                )

            item = {
                "url": link,
                "status_code": r.status_code
            }

            if r.status_code >= 400:
                broken.append(item)
            else:
                checked.append(item)

            r.close()

        except requests.Timeout:
            unknown.append({
                "url": link,
                "reason": "Timeout; not classified as broken."
            })

        except requests.RequestException as exc:
            unknown.append({
                "url": link,
                "reason": (
                    "Request error; not classified as broken: "
                    f"{exc}"
                )
            })

    # Record which pages contain each internal link.
    found_on = {}

    for page in pages:
        for link in page["internal_links"]:
            found_on.setdefault(link, []).append(page["url"])

    for item in broken:
        item["found_on"] = found_on.get(item["url"], [])

    # Collect sitemap directives.
    sitemap_directives = []

    if robots_status == 200:
        try:
            robots_response = session.get(
                robots_url,
                timeout=REQUEST_TIMEOUT
            )

            if robots_response.status_code == 200:
                sitemap_directives = [
                    line.split(":", 1)[1].strip()
                    for line in robots_response.text.splitlines()
                    if line.lower().startswith("sitemap:")
                ]

            robots_response.close()

        except requests.RequestException:
            pass

    return {
        "start_url": start_url,

        "robots": {
            "url": robots_url,
            "http_status": robots_status,
            "note": robots_note,
            "sitemap_directives": sitemap_directives,
        },

        "pages": pages,

        "crawl_errors": errors,

        "internal_link_audit": {
            "checked": checked,
            "broken": broken,
            "skipped_robots": skipped,
            "unknown": unknown,
            "not_checked_due_to_limit": max(
                0,
                len(all_links) - MAX_LINK_CHECKS
            ),
        },

        "crawl_summary": {
            "pages_crawled": len(pages),
            "max_pages": max_pages,
            "max_depth": max_depth,
            "unique_internal_links_found": len(all_links),
        },
    }

