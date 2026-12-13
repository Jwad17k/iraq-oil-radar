# Iraq Oil Radar 🛢️

A rule-based news radar for international oil companies and their contractors in Iraq. No AI: a Python script runs every 4 hours on GitHub Actions, pulls Google News RSS (English + Arabic), filters and scores items with keyword rules, publishes them to a GitHub Pages page and mirrors them to Firestore. Optional Telegram alerts for high-score items.

```
GitHub Actions (cron, every 4h)
   └─ radar/run.py ── Google News RSS + site feeds
         ├─ engine.py: match company → categorise → score → drop noise/old
         ├─ docs/news.json (committed) → GitHub Pages page docs/index.html
         ├─ Firestore mirror: news/{id}, meta/status (optional)
         └─ Telegram: alert when score ≥ 7
```

## How scoring works

| Signal | Points |
|---|---|
| Company group: oil company / services & EPC & recruitment / support | 3 / 2 / 1 |
| Category: hiring 4 · contract 3 · project 2 · people 1 · risk 1 (all that match add up) | 1–11 |
| Mentions Iraq or an Iraqi city | +1 |
| Fresh: under 12 h / under 36 h | +2 / +1 |

Dropped: price-only chatter, items older than 72 h, items with no tracked company and no Iraq hiring angle. Everything is tunable in `radar/config.py`.

---

## الإعداد خطوة بخطوة (عربي)

1. **الصفحة:** Settings → Pages → Deploy from a branch → `main` / `/docs`.
2. **تيليغرام:** سوّي بوت من `@BotFather`، وحط الـtoken كـ secret باسم `TELEGRAM_BOT_TOKEN`، وحط رقم محادثتك كـ variable باسم `TELEGRAM_CHAT_ID` (Settings → Secrets and variables → Actions).
3. **Firebase (اختياري):** مشروع + Firestore، وحط محتوى مفتاح Service Account كـ secret باسم `FIREBASE_SERVICE_ACCOUNT`، والصق `firestore.rules` بتبويب Rules. **المفتاح سر، لا ترفعه كملف.**
4. **أول تشغيل:** Actions → Iraq Oil Radar → Run workflow. بعدها يشتغل بروحه كل 4 ساعات.

### تجربة محلية
```bash
pip install -r requirements.txt pytest
python -m pytest -q tests          # الاختبارات
python -m radar.run --dry-run      # يطبع النتائج بدون ما يكتب شي
```

## Cost
GitHub Actions on a public repo: free. GitHub Pages: free. Firestore Spark plan: free up to 20k writes/day (this uses a few hundred).

## Limits (honest)
Keyword rules miss news phrased differently and sometimes keep false positives. No summaries or predictions, only title, source, category and score. LinkedIn is not scraped (against its terms).
