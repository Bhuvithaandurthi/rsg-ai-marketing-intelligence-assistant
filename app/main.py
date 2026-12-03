from dotenv import load_dotenv

load_dotenv()


from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, HttpUrl, field_validator

from .crawler import crawl_website, CrawlError
from .metrics import calculate_metrics
from .recommendations import generate_recommendations

app = FastAPI(
    title="AI Marketing Intelligence Assistant",
    description="Crawls a website, measures five technical SEO metrics, scores findings, and generates prioritized recommendations.",
    version="1.0.0",
)


class AuditRequest(BaseModel):
    url: HttpUrl
    max_pages: int = Field(default=20, ge=1, le=100)
    max_depth: int = Field(default=2, ge=0, le=5)

    @field_validator("url")
    @classmethod
    def require_http(cls, value):
        if value.scheme not in ("http", "https"):
            raise ValueError("Only HTTP and HTTPS website URLs are supported.")
        return value


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/audit")
def audit(request: AuditRequest):
    try:
        crawl = crawl_website(str(request.url), request.max_pages, request.max_depth)
        if not crawl["pages"]:
            raise HTTPException(status_code=422, detail={
                "message": "No HTML pages could be crawled.",
                "crawl_errors": crawl["crawl_errors"],
                "robots": crawl["robots"],
            })
        report = calculate_metrics(crawl)
        recommendations = generate_recommendations(report)
        return {
            "website": crawl["start_url"],
            "crawl_summary": crawl["crawl_summary"],
            "robots": crawl["robots"],
            "overall_score": report["overall_score"],
            "score_band": report["score_band"],
            "scored_metrics": report["scored_metrics"],
            "metrics": report["metrics"],
            "recommendations": recommendations,
            "internal_link_audit": crawl["internal_link_audit"],
            "crawl_errors": crawl["crawl_errors"],
            "disclaimer": "This is a limited technical audit of crawled pages, not a Google ranking or actual index-status report.",
        }
    except HTTPException:
        raise
    except (CrawlError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Audit failed: {exc}")


app.mount("/", StaticFiles(directory="static", html=True), name="static")
