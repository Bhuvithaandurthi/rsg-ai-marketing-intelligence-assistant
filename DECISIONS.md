# DECISIONS

## Decisions I made while building the application

The assignment explained what the application should check, but left some implementation details open. I made the following decisions while planning, building and testing it.

1. **Choosing a website:** I selected Nothing India (`https://in.nothing.tech/`) for testing. It has a homepage, collection pages and product pages, allowing me to test the crawler on different page types.

2. **Keeping the crawl limited:** I set the default limit to 20 pages and a depth of 2. This keeps the audit within a reasonable time and avoids sending too many requests to the target website.

3. **Deciding which URLs to crawl:** I restricted crawling to the exact starting hostname. External links and sibling subdomains are not crawled. URLs are normalized and fragments are removed to avoid visiting the same page more than once.

4. **Handling robots.txt:** I decided to respect robots.txt. If it cannot be retrieved because of an access restriction or request failure, the crawler stops rather than assuming crawling is allowed.

5. **Checking internal links:** Some URLs returned an error for HEAD requests even though they worked with GET requests. To avoid incorrectly reporting these as broken, I changed the crawler to retry with GET whenever the HEAD response is 400 or higher. Timeouts and connection failures are reported as unknown because they do not confirm that a link is broken.

6. **Deciding the score:** The brief mentioned five metrics but did not specify their weights or calculations. I gave each metric 20 points, making the total 100.
   - **Title and meta:** 10 points each, based on the percentage of pages meeting the respective length ranges.
   - **Broken links:** 20 points based on the percentage of working links among confirmed working and broken links. Unknown results are excluded.
   - **Indexability:** 10 points each, based on the percentage of crawled pages without a meta robots `noindex` signal and without an `X-Robots-Tag` `noindex` signal.
   - **Structured data:** 5 points each for JSON-LD presence, valid JSON, recognized schema types and relevant properties.
   - **H1:** 15 points for having at least one non-empty H1 and 5 points for having exactly one.

   Python calculates these scores from the crawl results. The overall score is normalized over the metrics for which data is available. I kept this calculation independent of the LLM so the score is based on collected data, not generated opinions.

7. **Keeping indexability checks realistic:** Checking for `noindex` does not tell us whether Google has actually indexed a page. I report these as technical signals rather than claiming to know Google's index status.

8. **Keeping structured data checks simple:** I check JSON-LD presence, JSON syntax, recognized schema types and relevant properties. I did not build a complete schema validator for this assignment.

9. **Checking H1 headings:** I check for at least one non-empty H1 and whether there is exactly one. This is a content-structure check, not a claim that multiple H1 tags automatically affect Google rankings.

10. **Controlling the LLM's role:** During testing, I found that the LLM could suggest actions not directly supported by the audit. I changed the approach so Python prepares recommendations from actual findings, and Groq only selects and prioritizes those recommendations. If the API key is missing, Groq returns an invalid response or the API request fails, the application uses rule-based recommendations instead.

## What I would improve with more time

1. **JavaScript-rendered websites:** The current crawler reads HTML returned by HTTP requests. I would explore browser-based crawling for websites where important content is loaded through JavaScript.

2. **More complete SEO checks:** I would add canonical URL checks and more detailed structured data validation, especially for product pages.

3. **Performance analysis:** I would integrate Lighthouse or real performance data to better understand Core Web Vitals instead of relying only on basic HTTP requests.
