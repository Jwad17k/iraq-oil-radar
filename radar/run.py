"""One radar run: fetch feeds -> filter & score -> save to Firestore -> alert on Telegram.

Results go to docs/news.json (GitHub Pages page) and, if a key is set, Firestore.

Usage:
  python -m radar.run            # real run (Firestore mirror only if FIREBASE_SERVICE_ACCOUNT is set)
  python -m radar.run --dry-run  # print what would be saved, write nothing
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from calendar import timegm
from datetime import datetime, timezone

import feedparser

from . import config
from .engine import item_id, now_utc, score_item

UA = "Mozilla/5.0 (IraqOilRadar; +https://github.com)"


def feed_urls():
    for q in config.SEARCHES_EN:
        yield "en", q, ("https://news.google.com/rss/search?q="
                        + urllib.parse.quote(f"{q} when:1d") + "&hl=en-US&gl=US&ceid=US:en")
    for q in config.SEARCHES_AR:
        yield "ar", q, ("https://news.google.com/rss/search?q="
                        + urllib.parse.quote(f"{q} when:1d") + "&hl=ar&gl=IQ&ceid=IQ:ar")
    for url in config.EXTRA_FEEDS:
        yield "en", url, url


def fetch(url, tries=3):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return feedparser.parse(r.read())
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == tries - 1:
                raise
            time.sleep(10 * (attempt + 1))  # Google News rate limit: back off and retry


def published_of(entry):
    t = entry.get("published_parsed") or entry.get("updated_parsed")
    return datetime.fromtimestamp(timegm(t), tz=timezone.utc) if t else now_utc()


def collect():
    now, seen, items, errors = now_utc(), set(), [], []
    for lang, query, url in feed_urls():
        try:
            feed = fetch(url)
        except Exception as e:  # one bad feed must not stop the run
            errors.append(f"{query}: {e}")
            continue
        for e in feed.entries:
            link = e.get("link", "").strip()
            title = e.get("title", "").strip()
            if not link or not title:
                continue
            key = item_id(link)
            # Google News titles end with " - Source"; dedupe on the bare title too
            bare = title.rsplit(" - ", 1)[0].strip().lower()
            if key in seen or bare in seen:
                continue
            seen.update({key, bare})
            pub = published_of(e)
            result = score_item(title, e.get("summary", ""), pub, now)
            if not result:
                continue
            source = (e.get("source") or {}).get("title") or urllib.parse.urlparse(link).netloc
            items.append({
                "id": key, "title": title, "link": link, "source": source, "lang": lang,
                "query": query, "published": pub.isoformat(), "ts": int(pub.timestamp() * 1000),
                **result,
            })
        time.sleep(3)  # be polite to Google News
    items.sort(key=lambda x: (-x["score"], -x["ts"]))
    return items, errors


NEWS_JSON = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "news.json")


def save_json(items, errors):
    """Merge into docs/news.json (served by GitHub Pages). Returns only the new items."""
    try:
        with open(NEWS_JSON, encoding="utf-8") as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        data = {"items": []}
    known = {i["id"] for i in data["items"]}
    new = [i for i in items if i["id"] not in known]
    stamp = now_utc().isoformat()
    for i in new:
        i["addedAt"] = stamp
    merged = sorted(new + data["items"], key=lambda x: -x["ts"])[: config.KEEP_NEWS]
    data = {"lastRun": stamp, "added": len(new), "scanned": len(items), "errors": errors[:10], "items": merged}
    os.makedirs(os.path.dirname(NEWS_JSON), exist_ok=True)
    with open(NEWS_JSON, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    return new


def save_firestore(new, errors, scanned):
    """Mirror new items to Firestore. Skipped when FIREBASE_SERVICE_ACCOUNT is not set."""
    raw = os.environ.get("FIREBASE_SERVICE_ACCOUNT")
    if not raw:
        print("Firestore: no FIREBASE_SERVICE_ACCOUNT, skipped")
        return
    import firebase_admin
    from firebase_admin import credentials, firestore

    firebase_admin.initialize_app(credentials.Certificate(json.loads(raw)))
    db = firestore.client()
    batch = db.batch()
    for it in new:
        batch.set(db.collection("news").document(it["id"]), it)
    batch.set(db.document("meta/status"), {"lastRun": firestore.SERVER_TIMESTAMP, "scanned": scanned,
                                           "added": len(new), "errors": errors[:10]})
    batch.commit()
    old = db.collection("news").order_by("ts", direction=firestore.Query.DESCENDING).offset(config.KEEP_NEWS).stream()
    for d in old:
        d.reference.delete()
    print(f"Firestore: wrote {len(new)} items")


def notify_telegram(new, test=False):
    token = (os.environ.get("TELEGRAM_BOT_TOKEN") or "").strip()
    chat = (os.environ.get("TELEGRAM_CHAT_ID") or "").strip()
    hot = [i for i in new if i["score"] >= config.NOTIFY_MIN_SCORE]
    if test:  # manual check: send the top items whatever their score
        hot = sorted(new, key=lambda x: -x["score"])[:3]
    if not (token and chat and (hot or test)):
        return
    lines = ["✅ اختبار: الرادار متصل بتيليغرام" if test else "🛢️ رادار نفط العراق: أخبار مهمة جديدة"]
    for i in hot[:10]:
        lines.append(f"\n• [{i['category']}] {i['company'] or '—'} ({i['score']})\n{i['title']}\n{i['link']}")
    data = urllib.parse.urlencode({"chat_id": chat, "text": "\n".join(lines),
                                   "disable_web_page_preview": "true"}).encode()
    try:
        urllib.request.urlopen(f"https://api.telegram.org/bot{token}/sendMessage", data, timeout=20)
        print(f"Telegram: sent {len(hot)} items")
    except urllib.error.HTTPError as e:
        # 404 = bad token, 400/403 = wrong chat id or the user never pressed Start in the bot
        print(f"Telegram ERROR {e.code}: check TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID", file=sys.stderr)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--test-telegram", action="store_true", help="send a test message with the top items")
    args = ap.parse_args()

    items, errors = collect()
    print(f"kept {len(items)} items, {len(errors)} feed errors")
    for e in errors:
        print("  feed error:", e, file=sys.stderr)

    if args.dry_run:
        for i in items[:30]:
            print(f"{i['score']:>2} {i['category']:<9} {i['company']:<20} {i['title'][:90]}")
        return

    new = save_json(items, errors)
    print(f"added {len(new)} new items")
    save_firestore(new, errors, len(items))
    notify_telegram(items if args.test_telegram else new, test=args.test_telegram)


if __name__ == "__main__":
    main()
