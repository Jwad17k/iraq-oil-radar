import feedparser
from email.utils import format_datetime
from radar import run, engine

def _rss(items):
    now = format_datetime(engine.now_utc())
    body = "".join(f"<item><title>{t}</title><link>{l}</link><pubDate>{now}</pubDate><source url='x'>Reuters</source></item>" for t, l in items)
    return feedparser.parse(f"<rss><channel>{body}</channel></rss>")

def test_collect_dedupes_and_filters(monkeypatch):
    feed = _rss([
        ("Iraq signs Majnoon deal with ExxonMobil - Reuters", "https://a/1"),
        ("Iraq signs Majnoon deal with ExxonMobil - Reuters", "https://a/1"),
        ("Oil price climbs on OPEC+ talk", "https://a/2"),
        ("KBR hiring Iraqi national graduates in Basra", "https://a/3"),
    ])
    monkeypatch.setattr(run, "fetch", lambda url: feed)
    monkeypatch.setattr(run.time, "sleep", lambda s: None)
    items, errors = run.collect()
    titles = [i["title"] for i in items]
    assert len(items) == 2 and not errors
    assert items[0]["category"] in ("hiring", "contract")
    assert all("price" not in t for t in titles)

def test_fetch_retries_on_429(monkeypatch):
    import urllib.error
    calls = {"n": 0}
    class R:
        def __enter__(self): return self
        def __exit__(self, *a): pass
        def read(self): return b"<rss><channel></channel></rss>"
    def fake(req, timeout):
        calls["n"] += 1
        if calls["n"] == 1:
            raise urllib.error.HTTPError(req.full_url, 429, "Too Many", {}, None)
        return R()
    monkeypatch.setattr(run.urllib.request, "urlopen", fake)
    monkeypatch.setattr(run.time, "sleep", lambda s: None)
    run.fetch("https://x")
    assert calls["n"] == 2
