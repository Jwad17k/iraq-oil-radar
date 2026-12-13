import json
from radar import run

def test_save_json_merges(tmp_path, monkeypatch):
    p = tmp_path / "news.json"
    monkeypatch.setattr(run, "NEWS_JSON", str(p))
    a = {"id": "a", "ts": 2, "title": "A"}; b = {"id": "b", "ts": 1, "title": "B"}
    assert len(run.save_json([a], [])) == 1
    assert [i["id"] for i in run.save_json([a, b], [])] == ["b"]
    d = json.loads(p.read_text())
    assert [i["id"] for i in d["items"]] == ["a", "b"] and d["added"] == 1
