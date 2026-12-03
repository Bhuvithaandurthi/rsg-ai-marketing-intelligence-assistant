# AI USAGE

## AI tools used and how I used them

I used ChatGPT during development as a support tool. I used it to understand the requirements, discuss the project structure, understand crawler and scoring logic, troubleshoot errors and review parts of the code.

I did not rely on AI output without checking it. I ran the application, tested different inputs, checked the results and asked for explanations whenever I did not understand a change.

I used the Groq API separately in the application. Its role is limited to selecting and prioritizing recommendations prepared by Python. The crawler, metric calculations and overall score are handled by the application code.

If the Groq API is unavailable or returns an invalid response, the application uses rule-based recommendations as a fallback.

## Problems I noticed with AI output

1. **Recommendations not supported by audit results:** During testing, Groq suggested removing duplicate sitemap URLs from robots.txt. However, this was not one of the problems measured by our five SEO metrics. I did not want the application to give suggestions just because the LLM generated them. So I changed the approach: Python prepares a list of recommendations from the actual findings, and Groq can only select and prioritize those suggestions.

2. **Code suggestions need to be tested:** Some code changes suggested during development did not work correctly on the first attempt and needed further debugging. For example, I had to correct crawler behavior when some URLs returned an error for HEAD requests but worked with GET requests. I tested the changes by running the application and checking the results rather than assuming the suggested code was correct.

## One part I kept independent of LLM decisions

I kept the actual SEO calculations and overall scoring in Python instead of asking an LLM to evaluate the website. For example, the title and meta scores are calculated from the number of crawled pages that meet the required length ranges. Broken-link scores come from the actual link-check results. The other metrics are also calculated using the collected page data.

I chose this because the score should be consistent and traceable. If an LLM calculated it, the same website findings could produce different scores depending on the response. Keeping the calculations in Python also makes it easier to check where each point came from.

I verified this by checking the score breakdown from the Nothing India audit and comparing it with the metric counts.

## What I would improve with one more day

- Test the crawler on more websites, especially JavaScript-heavy websites.
- Improve JSON-LD validation and add canonical URL checks.
- Add better retry handling and more detailed crawl logs.
- Manually inspect more of the crawled pages and compare their results with the audit report.
