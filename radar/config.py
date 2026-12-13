"""Everything you tune lives here: companies, searches, keyword rules, thresholds."""

# group -> weight. IOCs move the most money, so they score highest.
GROUP_WEIGHT = {"ioc": 3, "ofs": 2, "epc": 2, "support": 1, "recruit": 2}

# name shown on the page, group, aliases matched in titles (lowercase, English + Arabic)
COMPANIES = [
    ("BP", "ioc", ["bp", "رميلة", "rumaila", "بي بي"]),
    ("TotalEnergies", "ioc", ["totalenergies", "total energies", "توتال", "ggip", "ratawi", "أرطاوي", "ارطاوي"]),
    ("Chevron", "ioc", ["chevron", "شيفرون", "west qurna 2", "غرب القرنة 2"]),
    ("ExxonMobil", "ioc", ["exxon", "إكسون", "اكسون", "majnoon", "مجنون"]),
    ("Shell / Basrah Gas", "ioc", ["shell", "basrah gas", "basra gas", "غاز البصرة"]),
    ("Eni", "ioc", ["eni", "إيني", "zubair field", "حقل الزبير"]),
    ("PetroChina / CNPC", "ioc", ["petrochina", "cnpc", "بتروتشاينا", "halfaya", "الحلفاية", "west qurna 1"]),
    ("CNOOC", "ioc", ["cnooc", "سينوك"]),
    ("Lukoil", "ioc", ["lukoil", "لوك أويل", "لوك اويل"]),
    ("ConocoPhillips", "ioc", ["conocophillips", "كونوكو"]),
    ("TPAO", "ioc", ["tpao", "turkish petroleum"]),
    ("Kuwait Energy", "ioc", ["kuwait energy", "block 9", "بلوك 9"]),
    ("PETRONAS", "ioc", ["petronas", "بتروناس", "garraf", "الغراف"]),
    ("DNO", "ioc", ["dno"]),
    ("Gulf Keystone", "ioc", ["gulf keystone", "shaikan", "شيخان"]),
    ("HKN Energy", "ioc", ["hkn", "hamrin", "حمرين"]),
    ("Dana Gas / Pearl", "ioc", ["dana gas", "pearl petroleum", "khor mor", "خورمور"]),
    ("Halliburton", "ofs", ["halliburton", "هاليبرتون", "bin umar", "بن عمر", "sindbad", "السندباد"]),
    ("KBR", "ofs", ["kbr"]),
    ("SLB", "ofs", ["slb", "schlumberger", "شلمبرجير"]),
    ("Baker Hughes", "ofs", ["baker hughes", "بيكر هيوز"]),
    ("Weatherford", "ofs", ["weatherford", "ويذرفورد"]),
    ("Petrofac", "epc", ["petrofac", "بتروفاك"]),
    ("Wood", "epc", ["wood group", "wood plc", "woodplc"]),
    ("Tekfen", "epc", ["tekfen", "تكفن"]),
    ("ENKA", "epc", ["enka", "إنكا"]),
    ("CPECC", "epc", ["cpecc"]),
    ("Bonatti", "epc", ["bonatti", "بوناتي"]),
    ("Kent", "epc", ["kent plc", "kentplc"]),
    ("International SOS", "support", ["international sos"]),
    ("Control Risks", "support", ["control risks"]),
    ("GardaWorld", "support", ["gardaworld", "garda world"]),
    ("Airswift", "recruit", ["airswift"]),
    ("NES Fircroft", "recruit", ["nes fircroft", "nesfircroft"]),
]

# Google News RSS searches. "when:1d" = last 24 h.
SEARCHES_EN = [
    "Iraq oil contract", "Basra Oil Company", "Iraq oilfield",
    "Kurdistan oil company", "Iraq oil jobs", "Iraq gas project",
    "Chevron Iraq", "ExxonMobil Iraq", "TotalEnergies Iraq", "BP Iraq Kirkuk",
    "Halliburton Iraq", "KBR Majnoon", "PetroChina Iraq",
]
SEARCHES_AR = [
    "شركة نفط البصرة عقد", "وزارة النفط توقيع عقد شركة", "شركة نفط الشمال",
    "وظائف شركات نفطية البصرة", "حقل نفطي شركة أجنبية العراق",
]

# Extra plain RSS feeds (no search). Add any site that offers RSS.
EXTRA_FEEDS = [
    "https://www.iraq-businessnews.com/feed/",
]

# category -> (points, keywords). English word ending in * matches any ending (recruit* = recruiting).
# First match in this order wins the label;
# points from every matched category are added to the score.
CATEGORIES = [
    ("hiring", 4, ["hiring", "vacanc*", "recruit*", "job", "jobs", "internship*", "graduate program",
                   "iraqi national", "توظيف", "وظائف", "تعيين", "فرص عمل", "تدريب", "خريجين"]),
    ("contract", 3, ["contract*", "agreement*", "award*", "sign*", "mou", "deal*", "tender*", "stake*", "acquir*", "sold", "sell*",
                     "عقد", "عقود", "اتفاق", "اتفاقية", "مذكرة تفاهم", "توقيع", "مناقصة", "إحالة", "حصة", "استحواذ"]),
    ("project", 2, ["project*", "field development", "start-up", "starts production", "pipeline",
                    "plant", "مشروع", "تطوير حقل", "افتتاح", "محطة", "أنبوب", "انبوب"]),
    ("people", 1, ["appoint*", "ceo", "country manager", "managing director", "minister",
                   "تعيين مدير", "مدير عام", "وزير النفط"]),
    ("risk", 1, ["shut*", "suspend*", "halt*", "evacuat*", "attack*", "force majeure", "layoff*",
                 "توقف", "إيقاف", "ايقاف", "هجوم", "إخلاء", "تسريح"]),
]

IRAQ_WORDS = ["iraq*", "basra*", "kirkuk", "erbil", "kurdistan", "missan", "maysan",
              "dhi qar", "qurna", "rumaila", "majnoon", "zubair", "halfaya", "nasiriyah", "ratawi",
              "غرب القرنة", "الرميلة", "مجنون", "الحلفاية", "الناصرية", "العراق", "البصرة", "كركوك", "أربيل", "اربيل", "كردستان", "ميسان", "ذي قار"]

# Titles with these words and no category hit are dropped (price chatter).
NOISE_WORDS = ["brent", "oil price", "prices", "opec+", "أسعار النفط", "سعر برميل"]

MAX_AGE_HOURS = 72        # ignore items older than this
NOTIFY_MIN_SCORE = 7      # Telegram alert threshold
KEEP_NEWS = 500           # prune oldest beyond this many docs
