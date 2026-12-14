# Quest 2: Daily trends digest agent (Gemini)

Industry: **tech**. Reads 5 RSS feeds (TechCrunch, The Verge, Ars Technica, Hacker News, Wired), then Gemini picks the 5 most relevant trends and writes a post idea for a brand.

## Run
```bash
pip install -r ../requirements.txt
export GEMINI_API_KEY=your_key
BRAND="a developer-tools startup" python digest_agent.py
```
Output is printed and saved to `digests/YYYY-MM-DD.md`.

## How it works
1. `fetch_items()` pulls the latest 8 entries from each feed with `feedparser`.
2. `build_digest()` sends them to Gemini with a **JSON schema** (`Digest` / `Bullet`), so output is always 5 bullets with headline, why it matters, post idea and source link.
3. `to_markdown()` formats and saves the digest.

## Runs daily
`.github/workflows/daily-digest.yml` runs it every day at 03:30 UTC (09:00 IST) and commits the new digest. Add `GEMINI_API_KEY` under repo Settings > Secrets and variables > Actions.

## Sample output
See the latest file in [`digests/`](digests).
