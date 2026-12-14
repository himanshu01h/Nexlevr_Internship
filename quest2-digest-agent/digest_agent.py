"""Quest 2: daily tech-trends digest. 5 RSS feeds -> Gemini -> 5 bullets with post ideas."""
import datetime as dt
import os
from pathlib import Path

import feedparser
from google import genai
from dotenv import load_dotenv
from google.genai import types
from pydantic import BaseModel

load_dotenv(Path(__file__).resolve().parent.parent / ".env")  # project-root .env
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
BRAND = os.getenv("BRAND", "a developer-tools startup")
FEEDS = [
    "https://techcrunch.com/feed/",
    "https://www.theverge.com/rss/index.xml",
    "https://feeds.arstechnica.com/arstechnica/index",
    "https://hnrss.org/frontpage",
    "https://www.wired.com/feed/rss",
]
PER_FEED = 8


class Bullet(BaseModel):
    headline: str
    why_it_matters: str
    post_idea: str
    source_url: str


class Digest(BaseModel):
    bullets: list[Bullet]


def fetch_items() -> list[dict]:
    items = []
    for url in FEEDS:
        feed = feedparser.parse(url)
        for e in feed.entries[:PER_FEED]:
            items.append({
                "source": feed.feed.get("title", url),
                "title": e.get("title", ""),
                "summary": (e.get("summary", "") or "")[:300],
                "link": e.get("link", ""),
            })
    return items


def build_digest(items: list[dict]) -> Digest:
    listing = "\n".join(
        f"- [{i['source']}] {i['title']} | {i['summary']} | {i['link']}" for i in items
    )
    prompt = f"""You are a social media strategist for {BRAND}.
From the news items below, pick the 5 most relevant and distinct tech trends.
For each: a headline, one sentence on why it matters, a concrete social post idea
the brand could publish, and the exact source_url copied from the item. Use only URLs from the list.

NEWS ITEMS:
{listing}"""
    client = genai.Client(
        http_options=types.HttpOptions(
            retry_options=types.HttpRetryOptions(attempts=5)  # backs off on 429/503
        )
    )
    resp = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=Digest,
        ),
    )
    return resp.parsed


def to_markdown(digest: Digest) -> str:
    today = dt.date.today().isoformat()
    lines = [f"# Daily Tech Digest: {today}", ""]
    for n, b in enumerate(digest.bullets[:5], 1):
        lines += [
            f"{n}. **{b.headline}**: {b.why_it_matters}",
            f"   - Post idea: {b.post_idea}",
            f"   - Source: {b.source_url}",
            "",
        ]
    return "\n".join(lines)


if __name__ == "__main__":
    items = fetch_items()
    print(f"Fetched {len(items)} items from {len(FEEDS)} feeds")
    md = to_markdown(build_digest(items))
    out = Path(__file__).parent / "digests" / f"{dt.date.today().isoformat()}.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text(md, encoding="utf-8")
    print(md)
    print(f"Saved to {out}")
