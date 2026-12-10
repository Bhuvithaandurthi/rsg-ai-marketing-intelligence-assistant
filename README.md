# AI Marketing Intelligence Assistant

**RSG Second-Level Assignment**

An AI-powered technical SEO auditing tool that analyzes a website's technical SEO signals and provides a structured audit report with an overall score and prioritized recommendations.

The application crawls internal website pages, evaluates five SEO metrics, and uses Python to calculate the scores. Groq is integrated to help prioritize recommendations based on the audit findings.

## Features

- Crawls internal pages on the same host with configurable page and crawl-depth limits.
- Checks `robots.txt` rules before crawling pages.
- Analyzes page titles and meta descriptions.
- Checks internal links and identifies broken links while keeping timeouts and connection errors as unknown outcomes.
- Detects page-level `noindex` signals from meta robots tags and `X-Robots-Tag` headers.
- Checks JSON-LD structured data for its presence, syntax, recognized types and relevant properties.
- Evaluates H1 heading structure.
- Calculates an overall SEO score using Python.
- Uses Groq to select and prioritize recommendations based on the audit findings.
- Provides rule-based recommendations if the LLM service is unavailable or returns an invalid response.
- Includes a browser interface, FastAPI endpoint and automated tests.

## How the Application Works

The user enters a website URL and selects the maximum number of pages and crawl depth.

The application then crawls the permitted internal pages and collects the information needed for the audit. Python evaluates the collected data against five technical SEO metrics and calculates the overall score.

After scoring, the recommendation module prepares possible actions based on the findings. Groq helps select and prioritize these recommendations. If the LLM request fails, the application uses its rule-based fallback.

The final report displays the score, individual metric results and recommended actions in the browser.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main application logic, crawling and score calculation |
| FastAPI | Handles API requests and connects the application modules |
| Requests | Fetches website pages and checks internal links |
| BeautifulSoup | Extracts titles, meta tags, headings and structured data from HTML |
| urllib.robotparser | Reads and checks robots.txt crawling rules |
| Groq API | Helps select and prioritize recommendations |
| HTML | Defines the browser interface structure |
| CSS | Styles the application interface |
| JavaScript | Handles user input and displays audit results |
| Pytest | Tests application logic and API behavior |
| HTTPX | Supports API testing through FastAPI TestClient |

## Project Structure

```text
rsg_ai_marketing_intelligence_assistant/
│
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── crawler.py
│   ├── metrics.py
│   ├── recommendations.py
│   └── main.py
│
├── tests/
│   ├── test_metrics.py
│   ├── test_crawler_helpers.py
│   ├── test_recommendations.py
│   └── test_api.py
│
├── static/
│   ├── index.html
│   ├── style.css
│   └── app.js
│
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
├── RESULTS.md
├── DECISIONS.md
└── AI_USAGE.md
```

### Main Files and Their Responsibilities

- **`app/main.py`** – Handles API requests, validates the input and connects the crawler, metric calculation and recommendation modules.
- **`app/crawler.py`** – Fetches website pages, follows permitted internal links and collects the information required for the audit.
- **`app/metrics.py`** – Evaluates the collected page data and calculates the five SEO metric scores and overall score.
- **`app/recommendations.py`** – Prepares recommendations from audit findings, uses Groq for prioritization and provides a rule-based fallback.
- **`app/config.py`** – Handles application configuration and environment variables.
- **`static/`** – Contains the HTML, CSS and JavaScript files used to build the browser interface.
- **`tests/`** – Contains automated tests for the crawler, scoring logic, recommendations and API.

## SEO Metrics and Scoring Approach

The application evaluates five technical SEO metrics. Each metric has a maximum score of 20 points, giving a total possible score of 100.

### 1. Title and Meta Description

The application checks whether each crawled page has a title and meta description within the project's chosen character-length ranges.

- Title length: 30–60 characters.
- Meta description length: 70–160 characters.

Each check contributes up to 10 points, based on the percentage of crawled pages meeting the respective range.

### 2. Broken Internal Links

The application checks internal links and identifies links returning HTTP 4xx or 5xx responses as broken.

The score is calculated using:

`Score = (Working Links / (Working Links + Broken Links)) × 20`

Timeouts and connection errors are classified as unknown rather than broken. Unknown links are excluded from the calculation because their actual status could not be confirmed.

If no links can be tested, this metric is reported as unavailable rather than assigning an assumed score.

### 3. Crawlability and Indexability Signals

The application checks two page-level signals:

- Meta robots tags containing `noindex`.
- `X-Robots-Tag` response headers containing `noindex`.

Each check contributes up to 10 points based on the percentage of crawled pages without the respective signal.

These checks identify page-level signals; they do not confirm whether a page is actually indexed by Google.

### 4. Structured Data

The application performs basic JSON-LD checks on crawled pages.

It evaluates:

- Whether JSON-LD is present.
- Whether the JSON content is syntactically valid.
- Whether recognized structured-data types are present.
- Whether relevant properties are available.

Each check contributes up to 5 points.

These are basic implementation checks and do not replace full Schema.org validation or Google's rich-results testing.

### 5. H1 Heading Quality

The application checks the H1 headings present on each page.

- 15 points are based on pages having at least one non-empty H1.
- 5 points are based on pages having exactly one H1.

The exactly-one-H1 check is used as a content-structure heuristic. It is not treated as a direct Google ranking rule.

### Overall SEO Score

Python calculates the overall score using the available metric scores.

When a metric cannot be calculated, the overall score is normalized over the metrics with available results.

The score categories used by the application are:

- **90–100:** Strong
- **75–89:** Good
- **50–74:** Needs improvement
- **Below 50:** Poor

These score ranges are defined for this project. They are not official Google ratings or predictions of search rankings.

## Groq API Integration

The application uses the Groq API for recommendation prioritization.

Python first prepares a set of possible recommendations based on the audit findings. The LLM receives these candidates and helps select the relevant recommendations and assign priorities.

The LLM does not crawl websites, calculate metric scores or generate SQL or other executable operations. The recommendation text is prepared by the application, and the selected recommendations are validated before being returned.

If the API key is missing, the response is invalid or the API request fails, the application uses its built-in rule-based fallback.

This keeps the auditing and scoring process independent of the availability of the LLM service.

## Setup and Execution on Ubuntu/Linux

### 1. Open the project directory

```bash
cd rsg_ai_marketing_intelligence_assistant
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

If virtual environment creation fails because `ensurepip` is missing:

```bash
sudo apt update
sudo apt install python3-venv
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Groq API integration

Copy the example environment file:

```bash
cp .env.example .env
```

Open `.env` and configure:

```text
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=your_configured_model
```

Groq configuration is optional. Without an API key, the application uses rule-based recommendations.

Keep `.env` private. Never commit it to GitHub or expose the API key in screenshots or the demo.

### 5. Start the application

With the virtual environment activated, run:

```bash
uvicorn app.main:app --reload
```

### 6. Open the application

Open the following address in your browser:

`http://127.0.0.1:8000`

Interactive API documentation is available at:

`http://127.0.0.1:8000/docs`

## API Documentation

The application provides a REST API for running website audits.

### POST `/api/audit`

Accepts a website URL and optional crawl settings.

**Example request:**

```json
{
  "url": "https://in.nothing.tech/",
  "max_pages": 20,
  "max_depth": 2
}
```

The parameters are:

- `url` – Website URL to audit.
- `max_pages` – Maximum number of pages to crawl. Default: 20; allowed range: 1–100.
- `max_depth` – Maximum crawl depth. Default: 2; allowed range: 0–5.

The response includes the overall SEO score, individual metric results, crawl information and prioritized recommendations.

### GET `/api/health`

Returns the application health status.

## Automated Tests

The project includes automated tests using Pytest and FastAPI TestClient.

Run the tests using:

```bash
python -m pytest -v
```

The tests cover:

- **Crawler:** URL normalization, internal-link handling and crawler helper functions.
- **Metrics:** SEO metric calculations and score behavior.
- **Recommendations:** Successful mocked Groq responses, missing API keys, invalid responses and API failure fallback.
- **API:** Health endpoint, input validation, successful audit requests and handling websites where no HTML pages can be crawled.

The latest recorded full test run passed all **17 tests**.

## Implementation Notes

Some implementation decisions were made to keep the audit results meaningful:

- The crawler follows pages on the same host. Sibling subdomains are treated as separate hosts.
- URL fragments are removed during normalization to avoid treating the same page as multiple URLs.
- The crawler respects `robots.txt` rules. If robots information cannot be retrieved or access is denied, crawling is blocked conservatively.
- When a HEAD request returns an error, the crawler retries using GET because some servers may reject HEAD requests while still allowing GET.
- Timeouts and connection errors are reported as unknown link outcomes rather than confirmed broken links.
- JavaScript-rendered page content is not processed; the audit is based on the HTML returned by website requests.
- The scoring thresholds and score categories are project-defined and can be adjusted in future versions.

## Additional Documentation

The repository also includes the following documents:

- **RESULTS.md** – Records the audit results and observations from testing.
- **DECISIONS.md** – Explains important implementation and design decisions.
- **AI_USAGE.md** – Describes how AI tools were used during development, the challenges encountered and possible improvements.
