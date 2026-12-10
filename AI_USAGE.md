# AI USAGE

## 1. AI Tools Used

### 1.1 ChatGPT

I used ChatGPT during development as a support tool. I used it to understand the requirements, discuss the project structure, understand crawler and scoring logic, troubleshoot errors and review parts of the code.

I also asked for explanations whenever I did not understand a suggested change.

### 1.2 Groq API

I used the Groq API separately in the application. Its role is limited to selecting and prioritizing recommendations prepared by Python.

The crawler, metric calculations and overall SEO score are handled by the application code, not by the LLM.

If the Groq API is unavailable, returns an invalid response or encounters an API error, the application uses rule-based recommendations as a fallback.

## 2. How I Used AI During Development

I used ChatGPT mainly to:
- Understand the assignment requirements and plan the project structure.
- Discuss the crawler workflow and URL handling.
- Understand the five SEO metrics and their scoring calculations.
- Troubleshoot errors encountered during development.
- Review parts of the code and understand suggested changes.
- Improve project documentation.

I did not rely on AI-generated output without checking it. I ran the application, tested different inputs and checked the results.

## 3. Problems Encountered with AI Suggestions

### 3.1 Recommendations Not Supported by Audit Results

During testing, Groq suggested removing duplicate sitemap URLs from robots.txt. However, this was not one of the problems measured by our five SEO metrics.

I did not want the application to give suggestions just because the LLM generated them. So I changed the approach: Python prepares a list of recommendations from the actual findings, and Groq can only select and prioritize those suggestions.

### 3.2 Code Suggestions That Needed Further Debugging

Some code changes suggested during development did not work correctly on the first attempt and needed further debugging.

For example, some URLs returned an error for HEAD requests even though they worked with GET requests. I corrected the crawler behavior to retry using GET when the HEAD response indicated an error.

I tested the changes by running the application and checking the results rather than assuming the suggested code was correct.

## 4. Decisions I Kept Independent of LLM Output

I kept the actual SEO calculations and overall scoring in Python instead of asking an LLM to evaluate the website.

For example:
- Title and meta scores are calculated from the number of crawled pages that meet the required length ranges.
- Broken-link scores come from the actual link-check results.
- The remaining metric scores are calculated using the collected page data.

I chose this because the score should be consistent and traceable. If an LLM calculated it, the same website findings could produce different scores depending on the response.

Keeping the calculations in Python also makes it easier to check where each point came from.

I verified this by checking the score breakdown from the Nothing India audit and comparing it with the metric counts.

## 5. How I Verified AI-Assisted Changes

I did not treat AI suggestions as automatically correct. I checked the changes by:
- Running the application after making changes.
- Testing different inputs and checking the responses.
- Comparing the audit findings with the calculated metric scores.
- Running automated tests to check crawler helpers, metric calculations, recommendation handling and API behavior.
- Checking the fallback behavior when Groq could not provide recommendations.

One example was checking whether the SEO score was actually based on the collected audit data rather than an LLM-generated evaluation.

In the Nothing India audit, the application reported 20 crawled pages. Only 7 pages met the title length requirement and 3 met the meta description length requirement. These counts were reflected in the title and meta score of 5 out of 20.

Similarly, all 87 tested internal links were reported as working, with no unknown outcomes, resulting in a full 20 out of 20 for the broken-link metric.

I compared these individual findings with the score breakdown. The scores matched the configured calculations, which helped me confirm that Python was calculating the results from the collected data.

I also checked the recommendation behavior. When Groq was unavailable, the application returned rule-based recommendations instead of failing to produce results.
