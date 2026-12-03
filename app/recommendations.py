
import json
import os
import logging
import requests


logger = logging.getLogger(__name__)


def _fallback_recommendations(report: dict):
    metrics = report["metrics"]
    actions = []

    tm = metrics["title_and_meta"]

    if tm["pages_with_valid_title"] < tm["total_pages"]:
        actions.append({
            "priority": "High",
            "action": "Write unique page titles between 30 and 60 characters for pages outside the target range."
        })

    if tm["pages_with_valid_meta_description"] < tm["total_pages"]:
        actions.append({
            "priority": "Medium",
            "action": "Add concise, page-specific meta descriptions between 70 and 160 characters."
        })

    bl = metrics["broken_internal_links"]

    if bl["broken_links"]:
        actions.append({
            "priority": "High",
            "action": f"Fix or replace the {bl['broken_links']} internal links returning HTTP 4xx/5xx."
        })

    ix = metrics["crawlability_and_indexability_signals"]

    if ix["pages_with_meta_noindex"] or ix["pages_with_x_robots_noindex"]:
        actions.append({
            "priority": "High",
            "action": "Review noindex directives and confirm they are intentional on the affected pages."
        })

    sd = metrics["structured_data"]

    if sd["pages_with_jsonld"] < sd["total_pages"]:
        actions.append({
            "priority": "Medium",
            "action": "Consider adding relevant JSON-LD structured data to important product and organization pages."
        })

    h1 = metrics["h1_heading_quality"]

    if (h1["pages_with_nonempty_h1"] < h1["total_pages"]
            or h1["pages_with_exactly_one_nonempty_h1"] < h1["total_pages"]):
        actions.append({
            "priority": "Medium",
            "action": "Ensure each important page has a clear, descriptive primary H1 heading."
        })

    if not actions:
        actions.append({
            "priority": "Low",
            "action": "Maintain the current technical SEO hygiene and periodically rerun the audit."
        })

    return {
        "provider": "rule_based_fallback",
        "recommendations": actions[:6]
    }


def generate_recommendations(report: dict):
    """Use Groq to prioritize measured recommendations."""

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        return _fallback_recommendations(report)

    fallback = _fallback_recommendations(report)
    actions = fallback["recommendations"]

    candidates = [
        {"id": str(index + 1), "action": item["action"]}
        for index, item in enumerate(actions)
    ]

    prompt = (
        "You are an SEO analyst. Prioritize the supplied recommendations "
        "based on business impact. Do not create new recommendations or "
        "introduce new website problems. Use only the supplied IDs. "
        "Return valid JSON with a 'recommendations' array. "
        "Each item must contain an 'id' and a 'priority' "
        "(High, Medium, or Low). Include each selected ID only once. "
        "Recommendations:\n" + json.dumps(candidates)
    )

    try:
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": os.getenv(
                    "GROQ_MODEL",
                    "llama-3.3-70b-versatile"
                ),
                "temperature": 0.2,
                "messages": [
                    {"role": "user", "content": prompt}
                ]
            },
            timeout=25
        )

        response.raise_for_status()

        content = response.json()["choices"][0]["message"]["content"]

        start = content.find("{")
        end = content.rfind("}")

        if start == -1 or end == -1:
            raise ValueError("Invalid JSON response from Groq")

        parsed = json.loads(content[start:end + 1])
        recs = parsed.get("recommendations", [])

        if not isinstance(recs, list):
            raise ValueError("Invalid recommendations format")

        # Keep only recommendations that Python originally generated.
        action_map = {
            str(index + 1): item
            for index, item in enumerate(actions)
        }

        cleaned = []
        used_ids = set()

        for item in recs:
            if not isinstance(item, dict):
                continue

            item_id = str(item.get("id", ""))
            priority = item.get("priority", "Medium")

            if item_id not in action_map or item_id in used_ids:
                continue

            if priority not in ("High", "Medium", "Low"):
                priority = "Medium"

            original = action_map[item_id]

            cleaned.append({
                "priority": priority,
                "action": original["action"]
            })

            used_ids.add(item_id)

        if cleaned:
            return {
                "provider": "groq",
                "recommendations": cleaned
            }

        raise ValueError("Groq returned no valid recommendations")

    except Exception as error:
        logger.warning("Groq recommendation failed: %s", error)

        fallback["provider"] = "rule_based_fallback_after_llm_error"

        return fallback

