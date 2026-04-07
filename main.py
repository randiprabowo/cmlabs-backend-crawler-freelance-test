"""
cmlabs Backend Crawler API
FastAPI application for crawling SPA / SSR / PWA websites
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from pydantic import BaseModel, HttpUrl
from typing import Optional
import asyncio
import os
import uuid

from crawler import crawl_website, CRAWLED_DIR

app = FastAPI(
    title="cmlabs Backend Crawler API",
    description=(
        "Web Crawler API yang mendukung crawling website tipe SPA, SSR, dan PWA. "
        "Hasil crawling disimpan dalam file HTML."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# In-memory job store (use Redis/DB for production)
jobs: dict = {}


# ─── Request / Response Models ──────────────────────────────────────────────

class CrawlRequest(BaseModel):
    url: HttpUrl
    filename: Optional[str] = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"url": "https://cmlabs.co"},
                {"url": "https://sequence.day", "filename": "sequence_day.html"},
            ]
        }
    }


class CrawlResponse(BaseModel):
    success: bool
    url: str
    final_url: str
    title: str
    website_type: str
    output_file: str
    html_size_bytes: int
    duration_seconds: float
    crawled_at: str


class BatchCrawlRequest(BaseModel):
    urls: list[HttpUrl]

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "urls": [
                        "https://cmlabs.co",
                        "https://sequence.day",
                        "https://github.com",
                    ]
                }
            ]
        }
    }


# ─── Routes ─────────────────────────────────────────────────────────────────

@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint."""
    return {
        "status": "running",
        "service": "cmlabs-backend-crawler",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.post("/crawl", response_model=CrawlResponse, tags=["Crawler"])
async def crawl_single(request: CrawlRequest):
    """
    Crawl a single website and save the rendered HTML to a file.

    - Supports **SPA** (React, Vue, Angular, Next.js, etc.)
    - Supports **SSR** (traditional server-rendered pages)
    - Supports **PWA** (Progressive Web Apps with service workers/manifest)

    Returns crawl metadata including detected website type, file size, and duration.
    """
    result = await crawl_website(str(request.url), request.filename)
    
    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error", "Crawl failed"))
    
    return CrawlResponse(**result)


@app.post("/crawl/batch", tags=["Crawler"])
async def crawl_batch(request: BatchCrawlRequest):
    """
    Crawl multiple websites concurrently and save each as an HTML file.
    Returns a list of crawl results.
    """
    tasks = [crawl_website(str(url)) for url in request.urls]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    output = []
    for url, result in zip(request.urls, results):
        if isinstance(result, Exception):
            output.append({"success": False, "url": str(url), "error": str(result)})
        else:
            output.append(result)
    
    return {"total": len(output), "results": output}


@app.get("/results", tags=["Files"])
async def list_results():
    """List all crawled HTML files stored on the server."""
    files = []
    if os.path.exists(CRAWLED_DIR):
        for fname in os.listdir(CRAWLED_DIR):
            if fname.endswith(".html"):
                fpath = os.path.join(CRAWLED_DIR, fname)
                stat = os.stat(fpath)
                files.append({
                    "filename": fname,
                    "size_bytes": stat.st_size,
                    "download_url": f"/results/{fname}",
                })
    return {"total": len(files), "files": files}


@app.get("/results/{filename}", tags=["Files"])
async def get_result(filename: str):
    """Download or view a specific crawled HTML file."""
    fpath = os.path.join(CRAWLED_DIR, filename)
    if not os.path.exists(fpath):
        raise HTTPException(status_code=404, detail=f"File '{filename}' not found")
    return FileResponse(fpath, media_type="text/html", filename=filename)
