import json


def _ratio(numerator, denominator):
    return numerator / denominator if denominator else None


def calculate_metrics(crawl: dict):
    pages = crawl.get("pages", [])
    n = len(pages)
    if n == 0:
        raise ValueError("No HTML pages were successfully crawled; cannot calculate SEO metrics.")

    # 1. Title + meta description: 10 points each.
    title_ok = sum(30 <= p["title_length"] <= 60 for p in pages)
    meta_ok = sum(70 <= p["meta_description_length"] <= 160 for p in pages)
    title_score = 10 * title_ok / n
    meta_score = 10 * meta_ok / n
    title_meta_score = title_score + meta_score

    # 2. Broken internal links: score only links that were successfully checked.
    link_audit = crawl.get("internal_link_audit", {})
    checked = link_audit.get("checked", [])
    broken = link_audit.get("broken", [])
    tested = len(checked) + len(broken)
    broken_link_score = 20 * (len(checked) / tested) if tested else None

    # 3. Technical indexability signals: 10 points for fetchable pages without
    # explicit noindex, 10 points for pages not carrying X-Robots-Tag noindex.
    # robots.txt is reported separately as crawl-policy context, not treated as
    # proof of indexability or a Google index-status check.
    meta_noindex = sum("noindex" in (p.get("meta_robots") or "").lower() for p in pages)
    header_noindex = sum("noindex" in (p.get("x_robots_tag") or "").lower() for p in pages)
    meta_index_score = 10 * (n - meta_noindex) / n
    header_index_score = 10 * (n - header_noindex) / n
    indexability_score = meta_index_score + header_index_score

    # 4. Structured data: simple transparent checks, not full schema.org validation.
    has_jsonld = valid_jsonld = recognized_type = relevant_fields = 0
    recognized = {"Product", "Organization", "WebSite", "WebPage", "BreadcrumbList",
                  "Article", "BlogPosting", "FAQPage", "LocalBusiness"}
    for page in pages:
        blocks = page.get("jsonld_blocks", [])
        if blocks:
            has_jsonld += 1
        page_valid = False
        page_recognized = False
        page_relevant = False
        for block in blocks:
            try:
                data = json.loads(block)
                page_valid = True
                objects = data if isinstance(data, list) else [data]
                for obj in objects:
                    if not isinstance(obj, dict):
                        continue
                    graph = obj.get("@graph", [])
                    candidates = [obj] + (graph if isinstance(graph, list) else [])
                    for candidate in candidates:
                        if not isinstance(candidate, dict):
                            continue
                        types = candidate.get("@type", [])
                        types = types if isinstance(types, list) else [types]
                        if any(str(t).split("/")[-1] in recognized for t in types):
                            page_recognized = True
                        keys = {str(k).lower() for k in candidate.keys()}
                        if ("name" in keys and ("offers" in keys or "description" in keys or "url" in keys)):
                            page_relevant = True
            except (json.JSONDecodeError, TypeError):
                continue
        valid_jsonld += int(page_valid)
        recognized_type += int(page_recognized)
        relevant_fields += int(page_relevant)
    structured_score = 5 * (has_jsonld / n) + 5 * (valid_jsonld / n) + \
                       5 * (recognized_type / n) + 5 * (relevant_fields / n)

    # 5. H1: 15 points for at least one non-empty H1; 5 for exactly one.
    has_h1 = sum(any(h.strip() for h in p.get("h1_headings", [])) for p in pages)
    exactly_one_h1 = sum(sum(bool(h.strip()) for h in p.get("h1_headings", [])) == 1 for p in pages)
    h1_score = 15 * has_h1 / n + 5 * exactly_one_h1 / n

    components = {
        "title_meta": title_meta_score,
        "broken_internal_links": broken_link_score,
        "indexability_signals": indexability_score,
        "structured_data": structured_score,
        "h1_quality": h1_score,
    }
    available = [v for v in components.values() if v is not None]
    total = (sum(available) / (20 * len(available)) * 100) if available else None
    metrics = {
        "title_and_meta": {
            "score": round(title_meta_score, 2), "max_score": 20,
            "pages_with_valid_title": title_ok, "pages_with_valid_meta_description": meta_ok,
            "total_pages": n, "rules": {"title_chars": "30-60", "meta_description_chars": "70-160"},
        },
        "broken_internal_links": {
            "score": round(broken_link_score, 2) if broken_link_score is not None else None,
            "max_score": 20, "tested_links": tested, "working_links": len(checked),
            "broken_links": len(broken), "unknown_links": len(link_audit.get("unknown", [])),
            "note": "Timeouts and connection errors are reported as unknown, not broken."
        },
        "crawlability_and_indexability_signals": {
            "score": round(indexability_score, 2), "max_score": 20,
            "pages_with_meta_noindex": meta_noindex, "pages_with_x_robots_noindex": header_noindex,
            "total_pages": n,
            "robots_txt": crawl.get("robots", {}),
            "note": "This checks page-level noindex directives; it does not verify actual Google index status. Robots.txt restrictions are reported separately."
        },
        "structured_data": {
            "score": round(structured_score, 2), "max_score": 20,
            "pages_with_jsonld": has_jsonld, "pages_with_valid_jsonld_syntax": valid_jsonld,
            "pages_with_recognized_schema_type": recognized_type,
            "pages_with_basic_relevant_properties": relevant_fields, "total_pages": n,
            "note": "Basic JSON-LD syntax/type/property checks only; not a complete Schema.org or Google rich-result validation."
        },
        "h1_heading_quality": {
            "score": round(h1_score, 2), "max_score": 20,
            "pages_with_nonempty_h1": has_h1, "pages_with_exactly_one_nonempty_h1": exactly_one_h1,
            "total_pages": n,
            "note": "One H1 is used as a content-structure heuristic, not a claim that multiple H1s cause a Google penalty."
        },
    }
    return {
        "overall_score": round(total, 2) if total is not None else None,
        "score_band": _score_band(total),
        "scored_metrics": len(available),
        "total_metrics": 5,
        "metrics": metrics,
    }


def _score_band(score):
    if score is None:
        return "Not available"
    if score >= 90:
        return "Strong"
    if score >= 75:
        return "Good - improvements recommended"
    if score >= 50:
        return "Needs improvement"
    return "Poor"
