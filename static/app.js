
const form = document.getElementById("audit-form");
const statusEl = document.getElementById("status");
const button = document.getElementById("submit");
const results = document.getElementById("results");

const labels = [
  ["title_and_meta", "Title and meta description"],
  ["broken_internal_links", "Broken internal links"],
  ["crawlability_and_indexability_signals", "Crawlability and indexability signals"],
  ["structured_data", "Structured data"],
  ["h1_heading_quality", "H1 heading quality"]
];

// Convert different API error formats into readable messages.
function formatError(detail) {
  if (typeof detail === "string") return detail;

  if (Array.isArray(detail)) {
    return detail.map(item => {
      if (typeof item === "string") return item;
      if (item?.msg) return item.msg;
      return JSON.stringify(item);
    }).join("; ");
  }

  if (detail && typeof detail === "object") {
    if (detail.message) return formatError(detail.message);
    if (detail.msg) return detail.msg;
    return JSON.stringify(detail);
  }

  return "An unexpected error occurred.";
}

function metricSummary(key, m) {
  if (key === "title_and_meta")
    return `${m.pages_with_valid_title}/${m.total_pages} pages have valid titles; ${m.pages_with_valid_meta_description}/${m.total_pages} have valid meta descriptions.`;

  if (key === "broken_internal_links")
    return `${m.broken_links} broken of ${m.tested_links} tested links; ${m.unknown_links} unknown.`;

  if (key === "crawlability_and_indexability_signals")
    return `${m.pages_with_meta_noindex} meta noindex signals; ${m.pages_with_x_robots_noindex} X-Robots-Tag noindex signals.`;

  if (key === "structured_data")
    return `${m.pages_with_jsonld} pages with JSON-LD; ${m.pages_with_valid_jsonld_syntax} valid JSON syntax; ${m.pages_with_recognized_schema_type} recognized types.`;

  return `${m.pages_with_nonempty_h1}/${m.total_pages} pages have a non-empty H1; ${m.pages_with_exactly_one_nonempty_h1} have exactly one.`;
}

function createTextElement(tag, className, text) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  element.textContent = text ?? "";
  return element;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  button.disabled = true;
  statusEl.textContent =
    "Crawling website and analyzing pages. This may take a little while…";

  results.hidden = true;

  try {
    const response = await fetch("/api/audit", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        url: document.getElementById("url").value,
        max_pages: Number(document.getElementById("pages").value),
        max_depth: Number(document.getElementById("depth").value)
      })
    });

    // Read the response safely, even if the server returns non-JSON.
    const rawResponse = await response.text();
    let data;

    try {
      data = JSON.parse(rawResponse);
    } catch {
      throw new Error(
        `Server returned an invalid response (HTTP ${response.status}).`
      );
    }

    if (!response.ok) {
      const message = formatError(data.detail ?? data.message);
      throw new Error(message);
    }

    // Display overall score.
    document.getElementById("score").textContent =
      data.overall_score == null ? "N/A" : `${data.overall_score}/100`;

    document.getElementById("band").textContent =
      `${data.score_band} · ${data.scored_metrics}/5 metrics scored`;

    document.getElementById("site").textContent = data.website;

    document.getElementById("crawl-summary").textContent =
      `${data.crawl_summary.pages_crawled} pages crawled · ${data.crawl_summary.unique_internal_links_found} internal links discovered`;

    // Display individual SEO metrics.
    const metrics = document.getElementById("metrics");
    metrics.replaceChildren();

    for (const [key, title] of labels) {
      const m = data.metrics[key];

      const div = document.createElement("article");
      div.className = "metric";

      const score = m.score == null ? "N/A" : `${m.score}/20`;

      div.appendChild(createTextElement("h3", "", title));
      div.appendChild(createTextElement("div", "points", score));
      div.appendChild(createTextElement("p", "", metricSummary(key, m)));
      div.appendChild(createTextElement("p", "", m.note || ""));

      metrics.appendChild(div);
    }

    // Display recommendations.
    const recs = document.getElementById("recommendations");
    recs.replaceChildren();

    recs.appendChild(
      createTextElement(
        "p",
        "muted",
        `Recommendation source: ${data.recommendations.provider}`
      )
    );

    const ul = document.createElement("ul");

    for (const item of data.recommendations.recommendations) {
      const li = document.createElement("li");
      li.textContent = `[${item.priority}] ${item.action}`;
      ul.appendChild(li);
    }

    recs.appendChild(ul);

    // Display raw JSON.
    document.getElementById("raw").textContent =
      JSON.stringify(data, null, 2);

    results.hidden = false;
    statusEl.textContent = "Audit completed.";

  } catch (error) {
    statusEl.textContent = `Error: ${error.message}`;
  } finally {
    button.disabled = false;
  }
});

