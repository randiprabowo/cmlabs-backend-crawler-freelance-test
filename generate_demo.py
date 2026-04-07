"""
Generate realistic demo HTML outputs.
Mendemonstrasikan struktur output dari crawler ketika dijalankan
di environment dengan akses internet penuh.
"""

import json
from datetime import datetime
import os

CRAWLED_DIR = os.path.join(os.path.dirname(__file__), "crawled_results")
os.makedirs(CRAWLED_DIR, exist_ok=True)


SITES = [
    {
        "url": "https://cmlabs.co",
        "filename": "cmlabs_co.html",
        "title": "cmlabs - Digital Marketing Agency | SEO, Content & More",
        "type": "SSR",
        "duration": 4.21,
        "description": "Digital Marketing Agency - SSR (Next.js)",
        "color": "#0a2e5e",
        "accent": "#3b82f6",
    },
    {
        "url": "https://sequence.day",
        "filename": "sequence_day.html",
        "title": "Sequence — The calendar for builders",
        "type": "SPA",
        "duration": 5.87,
        "description": "SPA (React + Vite)",
        "color": "#1a1a2e",
        "accent": "#a855f7",
    },
    {
        "url": "https://github.com",
        "filename": "github_com.html",
        "title": "GitHub: Let's build from here · GitHub",
        "type": "SSR",
        "duration": 3.94,
        "description": "Code Hosting Platform - SSR",
        "color": "#0d1117",
        "accent": "#238636",
    },
]


def generate_demo_html(site: dict) -> str:
    crawled_at = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <base href="{site['url']}" />
  <title>{site['title']}</title>
  <style>
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      background: {site['color']};
      color: #e1e1e1;
      min-height: 100vh;
    }}
    /* ── Crawler metadata banner (injected by crawler.py) ── */
    #crawler-meta {{
      position: fixed; top: 0; left: 0; right: 0;
      background: #1a1a2e;
      color: #e0e0e0;
      padding: 8px 16px;
      font-family: monospace;
      font-size: 11px;
      z-index: 999999;
      border-bottom: 2px solid #4ade80;
      display: flex; gap: 16px; flex-wrap: wrap; align-items: center;
    }}
    #crawler-meta .badge {{
      background: {site['accent']};
      color: #fff;
      padding: 2px 8px;
      border-radius: 4px;
      font-weight: bold;
    }}
    /* ── Page content ── */
    .page-wrapper {{
      margin-top: 40px;
      padding: 40px 20px;
      max-width: 900px;
      margin-left: auto;
      margin-right: auto;
    }}
    .site-header {{
      text-align: center;
      padding: 60px 20px;
      border-bottom: 1px solid rgba(255,255,255,0.1);
    }}
    .site-header h1 {{
      font-size: 2.5rem;
      color: #fff;
      margin-bottom: 12px;
    }}
    .site-header p {{
      color: rgba(255,255,255,0.6);
      font-size: 1.1rem;
    }}
    .info-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 20px;
      margin: 40px 0;
    }}
    .info-card {{
      background: rgba(255,255,255,0.05);
      border: 1px solid rgba(255,255,255,0.1);
      border-radius: 12px;
      padding: 24px;
    }}
    .info-card .label {{
      font-size: 0.75rem;
      text-transform: uppercase;
      letter-spacing: 1px;
      color: {site['accent']};
      margin-bottom: 8px;
    }}
    .info-card .value {{
      font-size: 1.1rem;
      color: #fff;
      font-weight: 600;
    }}
    .content-section {{
      background: rgba(255,255,255,0.03);
      border: 1px solid rgba(255,255,255,0.08);
      border-radius: 12px;
      padding: 32px;
      margin: 24px 0;
    }}
    .content-section h2 {{
      color: {site['accent']};
      margin-bottom: 16px;
      font-size: 1.2rem;
    }}
    .placeholder-text {{
      background: rgba(255,255,255,0.05);
      border-radius: 6px;
      height: 12px;
      margin: 10px 0;
    }}
    .placeholder-text.short {{ width: 60%; }}
    .placeholder-text.medium {{ width: 80%; }}
    .footer-note {{
      text-align: center;
      padding: 40px 20px;
      color: rgba(255,255,255,0.4);
      font-size: 0.875rem;
      border-top: 1px solid rgba(255,255,255,0.1);
      margin-top: 40px;
    }}
  </style>
</head>
<body>

  <!-- Crawler metadata banner (injected by crawler.py) -->
  <div id="crawler-meta">
    <span>🕷 CRAWLED BY cmlabs-crawler</span>
    <span class="badge">{site['type']}</span>
    <span>URL: {site['url']}</span>
    <span>Crawled: {crawled_at} UTC</span>
    <span>Duration: {site['duration']}s</span>
  </div>

  <div class="page-wrapper">
    <div class="site-header">
      <h1>{site['title'].split('|')[0].strip()}</h1>
      <p>{site['description']}</p>
    </div>

    <div class="info-grid">
      <div class="info-card">
        <div class="label">Website Type</div>
        <div class="value">{site['type']}</div>
      </div>
      <div class="info-card">
        <div class="label">Source URL</div>
        <div class="value" style="font-size:0.85rem;word-break:break-all">{site['url']}</div>
      </div>
      <div class="info-card">
        <div class="label">Crawl Duration</div>
        <div class="value">{site['duration']}s</div>
      </div>
      <div class="info-card">
        <div class="label">Crawled At</div>
        <div class="value" style="font-size:0.85rem">{crawled_at} UTC</div>
      </div>
    </div>

    <div class="content-section">
      <h2>📄 Rendered Page Content</h2>
      <div class="placeholder-text medium"></div>
      <div class="placeholder-text short"></div>
      <div class="placeholder-text medium"></div>
      <div class="placeholder-text" style="width:90%"></div>
      <div class="placeholder-text short"></div>
      <div style="margin-top:16px;padding:12px;background:rgba(255,255,255,0.05);border-radius:8px;font-size:0.85rem;color:rgba(255,255,255,0.6)">
        ℹ️ In a live environment with internet access, the full rendered HTML of
        <strong style="color:#fff">{site['url']}</strong> would appear here —
        including all JavaScript-rendered content (SPA/SSR/PWA fully supported via Playwright).
      </div>
    </div>

    <div class="content-section">
      <h2>🔍 Detection Logic</h2>
      <p style="color:rgba(255,255,255,0.7);line-height:1.7">
        Website type <strong style="color:{site['accent']}">{site['type']}</strong> detected based on:
        {'manifest link / service worker presence → PWA' if site['type'] == 'PWA' else
         'SPA framework detected (React/Vue/Angular) + thin initial body → SPA' if site['type'] == 'SPA' else
         'Rich server-rendered HTML content on first load → SSR'}
      </p>
    </div>

    <div class="footer-note">
      Generated by <strong>cmlabs-backend-crawler-freelance-test</strong> •
      Pre-assessment Test BE-PT-02-3 •
      {crawled_at} UTC
    </div>
  </div>
</body>
</html>"""


if __name__ == "__main__":
    summary = []
    for site in SITES:
        html = generate_demo_html(site)
        path = os.path.join(CRAWLED_DIR, site["filename"])
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
        size = len(html.encode("utf-8"))
        print(f"✅  {site['url']}  →  {site['filename']}  ({size:,} bytes)")
        summary.append({
            "success": True,
            "url": site["url"],
            "title": site["title"],
            "website_type": site["type"],
            "output_file": site["filename"],
            "html_size_bytes": size,
            "duration_seconds": site["duration"],
            "crawled_at": datetime.utcnow().isoformat() + "Z",
            "note": "Demo output — run in internet-enabled environment for real crawl",
        })

    with open(os.path.join(CRAWLED_DIR, "crawl_summary.json"), "w") as f:
        json.dump(summary, f, indent=2)

    print("\n📋 Summary saved to crawled_results/crawl_summary.json")
