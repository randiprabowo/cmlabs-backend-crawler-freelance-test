"""
Web Crawler Module
Supports SPA (Single Page Application), SSR (Server Side Rendered), and PWA (Progressive Web App)
Uses Playwright for JavaScript rendering + BeautifulSoup for HTML parsing
"""

import asyncio
import os
import re
import time
from datetime import datetime
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup
from playwright.async_api import async_playwright


CRAWLED_DIR = os.path.join(os.path.dirname(__file__), "crawled_results")
os.makedirs(CRAWLED_DIR, exist_ok=True)


def sanitize_filename(url: str) -> str:
    """Convert URL to a safe filename."""
    parsed = urlparse(url)
    name = parsed.netloc.replace("www.", "") + parsed.path
    name = re.sub(r"[^\w\-]", "_", name).strip("_")
    return name[:100] if name else "page"


def detect_website_type(html: str, headers: dict) -> str:
    """Detect if website is SPA, SSR, or PWA based on content and headers."""
    soup = BeautifulSoup(html, "lxml")

    has_manifest = bool(soup.find("link", rel="manifest"))
    has_service_worker = "serviceWorker" in html or "service-worker" in html.lower()
    is_pwa = has_manifest or has_service_worker

    script_tags = soup.find_all("script")
    has_spa_framework = any(
        keyword in str(tag)
        for tag in script_tags
        for keyword in ["react", "vue", "angular", "next", "nuxt", "gatsby", "__NEXT_DATA__", "__NUXT__"]
    )

    body_text = soup.body.get_text(strip=True) if soup.body else ""
    has_rich_ssr_content = len(body_text) > 500

    if is_pwa:
        return "PWA"
    elif has_spa_framework and not has_rich_ssr_content:
        return "SPA"
    else:
        return "SSR"


async def crawl_website(url: str, output_filename: str = None) -> dict:
    """
    Crawl a website using Playwright for full JS rendering.
    Supports SPA, SSR, and PWA.
    
    Args:
        url: Target URL to crawl
        output_filename: Optional custom filename for the output HTML
    
    Returns:
        dict with status, filename, website_type, and metadata
    """
    start_time = time.time()
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=[
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-dev-shm-usage",
                "--disable-gpu",
            ]
        )
        
        context = await browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            viewport={"width": 1366, "height": 768},
            ignore_https_errors=True,
        )
        
        page = await context.new_page()
        
        response_headers = {}
        
        async def handle_response(response):
            nonlocal response_headers
            if response.url == url or response.url.rstrip("/") == url.rstrip("/"):
                try:
                    response_headers = dict(await response.all_headers())
                except Exception:
                    pass

        page.on("response", handle_response)

        nav_error = None
        try:
            await page.goto(url, wait_until="networkidle", timeout=30000)
        except Exception as e1:
            nav_error = str(e1)
            try:
                await page.goto(url, wait_until="domcontentloaded", timeout=20000)
                await page.wait_for_timeout(3000)
                nav_error = None  # recovered
            except Exception as e2:
                # Last resort: try load event
                try:
                    await page.goto(url, wait_until="load", timeout=15000)
                    await page.wait_for_timeout(2000)
                    nav_error = None
                except Exception as e3:
                    await browser.close()
                    return {
                        "success": False,
                        "error": str(e3),
                        "url": url,
                        "output_file": None,
                        "crawled_at": datetime.utcnow().isoformat() + "Z",
                    }

        # Scroll to trigger lazy loading
        await page.evaluate("""
            async () => {
                await new Promise(resolve => {
                    let total = 0;
                    const distance = 300;
                    const timer = setInterval(() => {
                        window.scrollBy(0, distance);
                        total += distance;
                        if (total >= document.body.scrollHeight) {
                            clearInterval(timer);
                            resolve();
                        }
                    }, 200);
                    setTimeout(() => { clearInterval(timer); resolve(); }, 8000);
                });
            }
        """)
        
        await page.evaluate("window.scrollTo(0, 0)")
        await page.wait_for_timeout(1000)

        html_content = await page.content()
        page_title = await page.title()
        final_url = page.url

        await browser.close()

    website_type = detect_website_type(html_content, response_headers)

    soup = BeautifulSoup(html_content, "lxml")

    # Inject metadata banner
    crawl_meta = soup.new_tag("div")
    crawl_meta["style"] = (
        "position:fixed;top:0;left:0;right:0;background:#1a1a2e;color:#e0e0e0;"
        "padding:8px 16px;font-family:monospace;font-size:12px;z-index:999999;"
        "border-bottom:2px solid #4ade80;display:flex;gap:20px;flex-wrap:wrap;"
    )
    crawl_meta.string = (
        f"🕷 CRAWLED BY cmlabs-crawler | "
        f"URL: {final_url} | "
        f"Type: {website_type} | "
        f"Crawled: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC | "
        f"Duration: {time.time() - start_time:.2f}s"
    )

    if soup.body:
        soup.body.insert(0, crawl_meta)
    
    # Add base tag so relative assets still load
    if soup.head:
        existing_base = soup.head.find("base")
        if not existing_base:
            base_tag = soup.new_tag("base")
            base_tag["href"] = url
            soup.head.insert(0, base_tag)

    final_html = str(soup)

    if not output_filename:
        output_filename = sanitize_filename(url) + ".html"
    
    output_path = os.path.join(CRAWLED_DIR, output_filename)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(final_html)

    elapsed = time.time() - start_time
    return {
        "success": True,
        "url": url,
        "final_url": final_url,
        "title": page_title,
        "website_type": website_type,
        "output_file": output_filename,
        "output_path": output_path,
        "html_size_bytes": len(final_html.encode("utf-8")),
        "duration_seconds": round(elapsed, 2),
        "crawled_at": datetime.utcnow().isoformat() + "Z",
    }
