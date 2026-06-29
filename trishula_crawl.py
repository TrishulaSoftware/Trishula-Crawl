"""
Trishula-Crawl: Sovereign Web Intelligence Crawler
Trishula Software — Built on crawl4ai (Apache-2.0)

Converts any URL into clean, LLM-ready markdown.
Zero per-call costs. Local-first. Async-native.

Usage:
    from trishula_crawl import TrishulaCrawl
    crawler = TrishulaCrawl()
    result = await crawler.fetch("https://example.com")
    print(result.markdown)
"""

import asyncio
import datetime
from dataclasses import dataclass, field
from typing import Optional
from pathlib import Path


@dataclass
class CrawlResult:
    url: str
    markdown: str
    title: str
    success: bool
    fetched_at: str = field(default_factory=lambda: datetime.datetime.now().isoformat())
    error: Optional[str] = None

    def preview(self, chars: int = 500) -> str:
        return self.markdown[:chars] + ("..." if len(self.markdown) > chars else "")

    def save(self, path: str) -> None:
        Path(path).write_text(self.markdown, encoding="utf-8")


class TrishulaCrawl:
    """
    Trishula sovereign web crawler.
    Wraps crawl4ai with a clean, consistent interface.
    Apache-2.0 — fully commercial-safe.
    """

    def __init__(
        self,
        threshold: float = 0.4,
        timeout: int = 30000,
        wait_until: str = "domcontentloaded",
    ):
        self.threshold = threshold
        self.timeout = timeout
        self.wait_until = wait_until

    async def fetch(self, url: str) -> CrawlResult:
        """Crawl a single URL and return clean markdown."""
        try:
            from crawl4ai import AsyncWebCrawler, CrawlerRunConfig
            from crawl4ai.content_filter_strategy import PruningContentFilter
            from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator

            config = CrawlerRunConfig(
                markdown_generator=DefaultMarkdownGenerator(
                    content_filter=PruningContentFilter(threshold=self.threshold)
                ),
                page_timeout=self.timeout,
                wait_until=self.wait_until,
            )
            async with AsyncWebCrawler() as crawler:
                raw = await crawler.arun(url=url, config=config)

            return CrawlResult(
                url=url,
                markdown=raw.markdown.raw_markdown if raw.markdown else "",
                title=raw.metadata.get("title", "") if raw.metadata else "",
                success=raw.success,
                error=None if raw.success else "Crawl returned failure",
            )
        except Exception as e:
            return CrawlResult(url=url, markdown="", title="", success=False, error=str(e))

    async def fetch_many(self, urls: list[str]) -> list[CrawlResult]:
        """Crawl multiple URLs concurrently."""
        return await asyncio.gather(*[self.fetch(url) for url in urls])

    def fetch_sync(self, url: str) -> CrawlResult:
        """Synchronous wrapper for fetch()."""
        return asyncio.run(self.fetch(url))


# ── CLI ────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import sys
    import json

    if len(sys.argv) < 2:
        print("Usage: python trishula_crawl.py <url> [output.md]")
        sys.exit(1)

    url = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else None

    print(f"Trishula-Crawl — fetching: {url}")
    crawler = TrishulaCrawl()
    result = crawler.fetch_sync(url)

    if result.success:
        print(f"✅  Title: {result.title}")
        print(f"    Length: {len(result.markdown):,} chars")
        if out:
            result.save(out)
            print(f"    Saved → {out}")
        else:
            print("\n" + result.preview(1000))
    else:
        print(f"❌  Failed: {result.error}")
        sys.exit(1)
