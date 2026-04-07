"""
CLI Script - Run all required crawls for the pre-assessment test.

Crawls:
  a. https://cmlabs.co
  b. https://sequence.day
  c. https://github.com  (bebas / free choice)
"""

import asyncio
import json
from crawler import crawl_website


TARGET_URLS = [
    ("https://cmlabs.co",    "cmlabs_co.html"),
    ("https://sequence.day", "sequence_day.html"),
    ("https://github.com",   "github_com.html"),    # website bebas
]


async def main():
    print("=" * 60)
    print("  cmlabs Backend Crawler - Pre-assessment Test")
    print("=" * 60)

    results = []
    for url, filename in TARGET_URLS:
        print(f"\n🕷  Crawling: {url}")
        result = await crawl_website(url, filename)
        results.append(result)

        if result["success"]:
            print(f"   ✅ Done  | Type: {result['website_type']}")
            print(f"   📄 File : crawled_results/{result['output_file']}")
            print(f"   📦 Size : {result['html_size_bytes']:,} bytes")
            print(f"   ⏱  Time : {result['duration_seconds']}s")
        else:
            print(f"   ❌ Error: {result.get('error')}")

    print("\n" + "=" * 60)
    print("  Summary")
    print("=" * 60)
    for r in results:
        status = "✅" if r["success"] else "❌"
        print(f"  {status}  {r['url']}  →  {r.get('output_file', 'FAILED')}")

    # Save summary JSON
    with open("crawled_results/crawl_summary.json", "w") as f:
        json.dump(results, f, indent=2)
    print("\n📋 Summary saved to: crawled_results/crawl_summary.json")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
