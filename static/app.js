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
  if (key === "title_and_meta") {
    return `${m.pages_with_valid_title}/${m.total_pages} pages have valid titles; ${m.pages_with_valid_meta_description}/${m.total_pages} have valid meta descriptions.`;
  }

  if (key === "broken_internal_links") {
    return `${m.broken_links} broken of ${m.tested_links} tested links; ${m.unknown_links} unknown.`;
  }

  if (key === "crawlability_and_indexability_signals") {
    return `${m.pages_with_meta_noindex} meta noindex signals; ${m.pages_with_x_robots_noindex} X-Robots-Tag noindex signals.`;
  }

  if (key === "structured_data") {
    return `${m.pages_with_jsonld} pages with JSON-LD; ${m.pages_with_valid_jsonld_syntax} valid JSON syntax; ${m.pages_with_recognized_schema_type} recognized types.`;
  }

  return `${m.pages_with_nonempty_h1}/${m.total_pages} pages have a non-empty H1; ${m.pages_with_exactly_one_nonempty_h1} have exactly one.`;
}

function createTextElement(tag, className, text) {
  const element = document.createElement(tag);

  if (className) element.className = className;

  element.textContent = text ?? "";
  return element;
}

function displayMetrics(data) {
  const metrics = document.getElementById("metrics");
  metrics.replaceChildren();

  for (const [key, title] of labels) {
    const metric = data.metrics[key];
    const card = document.createElement("article");
    card.className = "metric";

    const score = metric.score == null
      ? "N/A"
      : `${metric.score}/20`;

    card.appendChild(createTextElement("h3", "", title));
    card.appendChild(createTextElement("div", "points", score));
    card.appendChild(createTextElement("p", "", metricSummary(key, metric)));
    card.appendChild(createTextElement("p", "", metric.note || ""));

    metrics.appendChild(card);
  }
}

function displayRecommendations(data) {
  const container = document.getElementById("recommendations");
  const recommendations = data.recommendations.recommendations;

  container.replaceChildren();

  container.appendChild(
    createTextElement(
      "p",
      "muted",
      `Recommendation source: ${data.recommendations.provider} · ${recommendations.length} actions`
    )
  );

  for (const item of recommendations) {
    const card = document.createElement("article");
    card.className = "recommendation-item";

    const priority = createTextElement(
      "span",
      `priority priority-${String(item.priority).toLowerCase()}`,
      item.priority
    );

    const description = createTextElement(
      "p",
      "recommendation-text",
      item.action
    );

    card.appendChild(priority);
    card.appendChild(description);
    container.appendChild(card);
  }
}

function displayResults(data) {
  document.getElementById("score").textContent =
    data.overall_score == null
      ? "N/A"
      : `${data.overall_score}/100`;

  document.getElementById("band").textContent =
    `${data.score_band} · ${data.scored_metrics}/5 metrics scored`;

  document.getElementById("site").textContent = data.website;

  document.getElementById("crawl-summary").textContent =
    `${data.crawl_summary.pages_crawled} pages crawled · ${data.crawl_summary.unique_internal_links_found} internal links discovered`;

  displayMetrics(data);
  displayRecommendations(data);

  document.getElementById("raw").textContent =
    JSON.stringify(data, null, 2);

  results.hidden = false;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  button.disabled = true;
  button.textContent = "Analyzing website...";

  statusEl.textContent =
    "Crawling website and analyzing pages. This may take a little while.";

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
      throw new Error(formatError(data.detail ?? data.message));
    }

    displayResults(data);
    statusEl.textContent = "Audit completed successfully.";

  } catch (error) {
    statusEl.textContent = `Error: ${error.message}`;

  } finally {
    button.disabled = false;
    button.innerHTML = 'Run SEO audit <span aria-hidden="true">→</span>';
  }
});
