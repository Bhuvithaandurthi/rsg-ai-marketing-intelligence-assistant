# AI Marketing Intelligence Assistant

**RSG Second-Level Assignment**

An AI-powered technical SEO auditing tool that crawls websites, evaluates five key SEO metrics, calculates a transparent performance score, and uses the Groq LLM to prioritize actionable recommendations based on the audit results.

## Features

- Crawls internal pages on the same host with configurable page and depth limits.
- Checks `robots.txt` rules before crawling.
- Analyzes page titles and meta descriptions.
- Finds broken internal links and separates unknown outcomes such as timeouts and connection errors.
- Checks page-level `noindex` signals from meta robots and `X-Robots-Tag`.
- Performs basic JSON-LD structured data checks.
- Evaluates H1 heading quality.
- Calculates an overall SEO score using Python.
- Uses Groq to select and prioritize recommendations based on actual audit findings.
- Includes a rule-based fallback if the LLM request fails.
- Provides a browser interface and a FastAPI endpoint.

## Architecture

The application is organized into small modules, each responsible for a part of the audit.

```text
                    User
                      |
                      v
              Browser Interface
                   static/
                      |
                      v
                FastAPI
               app/main.py
                      |
                      v
                 Crawler
              app/crawler.py
                      |
                      v
              Collected Page Data
                      |
                      v
              Metric Calculation
              app/metrics.py
                      |
                      v
             Audit Findings & Score
                      |
                      v
              Recommendations
           app/recommendations.py
                      |
                +-----+-----+
                |           |
                v           v
             Groq LLM    Rule-based
                         fallback
                |           |
                +-----+-----+
                      |
                      v
                Audit Report
                      |
                      v
               Browser Interface
```

**Main project files:**

| File or folder | Responsibility |
|---|---|
| `app/main.py` | Handles API requests, input validation and connects the application modules. |
| `app/crawler.py` | Fetches website pages, follows permitted internal links and collects page information. |
| `app/metrics.py` | Calculates the five SEO metrics and overall score. |
| `app/recommendations.py` | Prepares recommendations and uses Groq to select and prioritize them, with a rule-based fallback. |
| `app/config.py` | Handles application configuration. |
| `static/` | Contains the HTML, CSS and JavaScript for the user interface. |
| `tests/` | Contains automated tests for the crawler, metrics, recommendations and API. |

The crawler collects website information, Python calculates the SEO scores, and the recommendation module uses the LLM to prioritize suggestions. The LLM does not perform the crawl or calculate the score.

## Technology stack

| Technology | Purpose |
|---|---|
| Python | Main application logic |
| FastAPI | API and request handling |
| Requests | Fetching website pages and checking links |
| BeautifulSoup | Extracting information from HTML |
| urllib.robotparser | Reading robots.txt rules |
| Groq API | LLM-based recommendation prioritization |
| HTML, CSS, JavaScript | Browser interface |
| Pytest | Automated testing |

## Setup and installation

The following instructions are for Ubuntu/Linux.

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

## Groq API configuration

The Groq API is used for LLM-based recommendation prioritization.

1. Copy the example environment file:

```bash
cp .env.example .env
```

2. Open `.env` and add your Groq API key and model configuration:

```text
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=your_configured_model
```

Keep `.env` private. Do not commit it to Git or expose the API key in screenshots or the demo.

Python prepares recommendations from the measured audit findings. Groq selects and prioritizes recommendations from that list. The application validates the response and retains the original recommendation text. If the API request fails or the key is unavailable, rule-based recommendations are used instead.

## Running the application

With the virtual environment activated and the Groq configuration added, start the server:

```bash
uvicorn app.main:app --reload
```

Open the application in your browser:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

## API example

An audit can also be requested directly through the API:

```bash
curl -X POST http://127.0.0.1:8000/api/audit \
  -H "Content-Type: application/json" \
  -d '{"url":"https://in.nothing.tech/","max_pages":20,"max_depth":2}'
```

## Scoring approach

The application evaluates five metrics, each with a maximum of 20 points.

| Metric | Scoring approach |
|---|---|
| Title and meta description | 10 points based on the percentage of pages with valid title lengths (30–60 characters), and 10 based on valid meta description lengths (70–160 characters). |
| Broken internal links | Based on the percentage of working links among tested working and broken links. Unknown outcomes are excluded. |
| Crawlability and indexability | 10 points for pages without a meta `noindex` signal and 10 for pages without an `X-Robots-Tag: noindex` signal. |
| Structured data | 5 points each for JSON-LD presence, valid JSON syntax, recognized schema types and relevant properties. |
| H1 heading quality | 15 points for pages with at least one non-empty H1 and 5 points for pages with exactly one. |

Python calculates the overall score using the available metric scores. If a metric cannot be scored, the overall score is normalized over the metrics with available results.

The score bands used in this project are:

- **90–100:** Strong
- **75–89:** Good
- **50–74:** Needs improvement
- **Below 50:** Poor

These are project-defined score bands, not official Google ratings or ranking predictions. The exactly-one-H1 check is a content-structure heuristic, not a claim that multiple H1 headings automatically cause a Google penalty.

## Running tests

With the virtual environment activated, run:

```bash
python -m pytest -q
```

The automated tests cover:

- **Crawler:** URL handling and crawler helper functions.
- **SEO metrics:** Metric calculations and scoring behavior.
- **Recommendations:** Missing API key, successful mocked Groq response, invalid LLM response and API failure fallback.
- **API:** Health endpoint, invalid input validation, successful audit requests and handling websites where no HTML pages can be crawled.

The latest recorded full test run passed all **17 tests**.

## Implementation notes

- The crawler follows internal links on the same host and respects `robots.txt` rules. Subdomains are treated as separate hosts.
- When a HEAD request returns an error, the crawler retries using GET because some pages may reject HEAD requests while still being accessible through GET.
- Timeouts and connection errors are treated as unknown link outcomes rather than automatically being marked broken.
- The indexability checks identify page-level `noindex` signals; they do not confirm actual Google index status.
- Structured data checks cover basic JSON-LD presence, syntax, recognized types and relevant properties.
