from datetime import timedelta
from radar.engine import score_item, match_company, now_utc

NOW = now_utc()
H = lambda h: NOW - timedelta(hours=h)

def test_bp_not_bpd():
    assert match_company("Iraq output rises to 4.2 million bpd") is None

def test_contract_ioc_kept_high():
    r = score_item("Iraq signs West Qurna 2 contract with Chevron", "", H(2), NOW)
    assert r and r["company"] == "Chevron" and r["category"] == "contract" and r["score"] >= 7

def test_arabic_hiring():
    r = score_item("شركة هاليبرتون تعلن عن وظائف في البصرة", "", H(5), NOW)
    assert r and r["category"] == "hiring" and r["company"] == "Halliburton"

def test_price_noise_dropped():
    assert score_item("Brent oil price rises as Iraq exports fall", "", H(1), NOW) is None

def test_old_dropped():
    assert score_item("BP signs Kirkuk contract in Iraq", "", H(100), NOW) is None

def test_unrelated_dropped():
    assert score_item("Football match in Baghdad", "", H(1), NOW) is None

def test_stem_matches_longer_word():
    r = score_item("CPECC recruiting Iraqi engineers for Basra project", "", H(3), NOW)
    assert r and r["category"] == "hiring"

def test_non_iraq_ioc_news_dropped():
    assert score_item("BP nears sale of North Sea assets to Serica Energy", "", H(2), NOW) is None

def test_field_name_counts_as_iraq_and_stake_is_contract():
    r = score_item("Lukoil says it sold West Qurna-2 stake to Chevron", "", H(2), NOW)
    assert r and r["company"] == "Chevron" and r["category"] == "contract"
