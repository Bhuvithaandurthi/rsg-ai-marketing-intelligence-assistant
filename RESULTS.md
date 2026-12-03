# RESULTS — AI Marketing Intelligence Assistant

## Website selected

- **Website:** Nothing India
- **Starting URL:** [https://in.nothing.tech/](https://in.nothing.tech/)
- **Reason for selection:** I considered using other e-commerce websites as well, but chose Nothing India because I was more familiar with its website and products. Since the application focuses on technical SEO checks, I wanted a real consumer-electronics store where I could inspect product pages and review the audit findings across different page types. It also gave me a practical way to test whether the crawler could handle different page types and identify issues with titles, meta descriptions, structured data and headings.

## Preflight accessibility check

Before implementation, I checked whether some sample URLs were accessible from my development machine.

| URL | HTTP status | Content type |
|---|---|---|
| [https://in.nothing.tech/robots.txt](https://in.nothing.tech/robots.txt) | 200 | text/plain |
| [https://in.nothing.tech/](https://in.nothing.tech/) | 200 | text/html |
| [https://in.nothing.tech/collections/phones](https://in.nothing.tech/collections/phones) | 200 | text/html |
| [https://in.nothing.tech/products/phone-3a](https://in.nothing.tech/products/phone-3a) | 200 | text/html |

These were initial accessibility checks. The application fetches the website again when an audit is run and follows the robots.txt rules available at that time.

## Final audit results

I ran the audit on `https://in.nothing.tech/` with a maximum of 20 pages and a crawl depth of 2.

**Overall SEO score: 61.25 / 100**

**Result: Needs improvement**

### Crawl summary

| Item | Result |
|---|---:|
| Pages crawled | 20 |
| Internal links discovered | 87 |
| Internal links tested | 87 |
| Broken links | 0 |
| Unknown link outcomes | 0 |

### SEO metric results

| Metric | Score | Audit findings |
|---|---:|---|
| Title and meta description | 5 / 20 | 7 of 20 pages had valid titles; 3 of 20 had valid meta descriptions. |
| Broken internal links | 20 / 20 | 0 broken links out of 87 tested; 0 unknown outcomes. |
| Crawlability and indexability | 20 / 20 | No meta noindex or X-Robots-Tag noindex signals were found across the 20 crawled pages. |
| Structured data | 0 / 20 | 0 pages with JSON-LD, 0 valid JSON syntax results and 0 recognized types. |
| H1 heading quality | 16.25 / 20 | 18 of 20 pages had a non-empty H1; 11 had exactly one. |

### Prioritized recommendations

The recommendation source for this audit was Groq.

1. **High:** Write unique page titles between 30 and 60 characters for pages outside the target range.
2. **High:** Consider adding relevant JSON-LD structured data to important product and organization pages.
3. **Medium:** Add concise, page-specific meta descriptions between 70 and 160 characters.
4. **Low:** Ensure each important page has a clear, descriptive primary H1 heading.

### What I observed from the results

The audit gave full marks for broken internal links and the indexability signals checked by the application. The title and meta description scores were low because only a small number of the crawled pages met the configured length ranges.

The structured data check did not find JSON-LD on any of the 20 crawled pages. The H1 check showed that most pages had at least one non-empty heading, but not all had exactly one.

Based on these findings, the recommendations focused mainly on improving titles, meta descriptions, structured data and H1 headings.

## Automated test results

The project includes 17 automated tests covering crawler helpers, SEO metric calculations, recommendation handling and API behavior.

The latest recorded full test run passed all 17 tests.
