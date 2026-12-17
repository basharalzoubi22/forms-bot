import requests
import random
import time
from datetime import datetime, timedelta, timezone

# توقيت الأردن (UTC+3)
JORDAN_TZ = timezone(timedelta(hours=3))
now_jo = datetime.now(JORDAN_TZ)
hour = now_jo.hour

# الروابط المباشرة
FORM_EN_URL = "https://docs.google.com/forms/d/e/1FAIpQLScTkNLDRu59NbigazkEeHmzEIVsoOdzZVxaI_uJLQPV_3LQ8w/formResponse"
FORM_AR_URL = "https://docs.google.com/forms/d/e/1FAIpQLScSgc4pIeYtWbyqQ9bei_ygR6bSrE403Rc4W6Jtn53aEpsmhA/formResponse"

# قوائم الدول
COUNTRIES_EN = [
    "USA", "United Kingdom", "Canada", "Germany", "France", "Australia",
    "Turkey", "Netherlands", "Sweden", "Spain", "Italy", "India", "Malaysia",
    "Jordan", "Saudi Arabia", "UAE", "Egypt", "Qatar", "Kuwait", "Bahrain",
    "Oman", "Morocco", "Tunisia", "Lebanon", "Iraq", "Palestine"
]

COUNTRIES_AR = [
    "الأردن", "السعودية", "الإمارات", "مصر", "قطر", "الكويت", "البحرين",
    "سلطنة عمان", "المغرب", "تونس", "الجزائر", "لبنان", "العراق", "فلسطين",
    "أمريكا", "بريطانيا", "كندا", "ألمانيا", "فرنسا", "تركيا", "أستراليا", "هولندا"
]

def pick_persona():
    return random.choices(
        ["balanced", "positive", "critical", "messy_random", "straight_line"],
        weights=[55, 15, 15, 10, 5],
        k=1
    )[0]

def get_likert_value(persona, lang="en", fixed_val=None):
    opts = (
        ["Strongly disagree", "Disagree", "Neutral", "Agree", "Strongly agree"]
        if lang == "en"
        else ["لا أوافق بشدة", "لا أوافق", "محايد", "أوافق", "أوافق بشدة"]
    )
    if persona == "straight_line":
        return fixed_val
    elif persona == "messy_random":
        return random.choice(opts)
    elif persona == "positive":
        return random.choices(opts, weights=[2, 5, 15, 38, 40], k=1)[0]
    elif persona == "critical":
        return random.choices(opts, weights=[30, 35, 20, 10, 5], k=1)[0]
    else:
        return random.choices(opts, weights=[5, 10, 25, 40, 20], k=1)[0]

def get_form_en_data():
    persona = pick_persona()
    fixed = random.choice(["Neutral", "Agree", "Disagree"]) if persona == "straight_line" else None
    likert_keys = [
        "entry.1874674412", "entry.1562307955", "entry.79188858", "entry.1930970117",
        "entry.2126366422", "entry.1584671493", "entry.2033045537", "entry.665104460",
        "entry.97371787", "entry.192630113", "entry.1032670801", "entry.934406140",
        "entry.2122102228", "entry.1098319673", "entry.1829901633", "entry.2093992217",
        "entry.1245425637", "entry.659628754", "entry.108112480", "entry.252721407",
        "entry.1562490138", "entry.424878712"
    ]
    data = {
        "entry.1066115111": "Yes, almost daily",
        "entry.1569830983": "Accept it after a quick look at the summary",
        "entry.1397085902": "Branch B",
        "entry.1472529228": "Female",
        "entry.1930610009": "45 or older",
        "entry.1346628897": "Manager",
        "entry.1707548508": "Private sector",
        "entry.420974545": "__other_option__",
        "entry.420974545.other_option_response": random.choice(COUNTRIES_EN),
    }
    for k in likert_keys:
        data[k] = get_likert_value(persona, "en", fixed)
    return data, persona

def get_form_ar_data():
    persona = pick_persona()
    fixed = random.choice(["محايد", "أوافق", "لا أوافق"]) if persona == "straight_line" else None
    likert_keys = [
        "entry.721212382", "entry.1049726905", "entry.1529990025", "entry.292048662",
        "entry.1712080740", "entry.365382498", "entry.1260863098", "entry.1541937177",
        "entry.1350849519", "entry.1028596772", "entry.198962483", "entry.568589072",
        "entry.954240550", "entry.1284063675", "entry.882065811", "entry.445803132",
        "entry.227822468", "entry.1250551017", "entry.259751198", "entry.880155360",
        "entry.2000083377", "entry.1289127945"
    ]
    data = {
        "entry.1282648650": "نعم، عدة مرات في الأسبوع",
        "entry.1699821925": "أتحقق من الأرقام بنفسي قبل أي قرار",
        "entry.932424791": "الفرع (ب)",
        "entry.1464130924": "ذكر",
        "entry.572752791": "35 - 44",
        "entry.1336850272": "مشرف أو رئيس قسم",
        "entry.106478188": "بنوك ومالية",
        "entry.48692459": "__other_option__",
        "entry.48692459.other_option_response": random.choice(COUNTRIES_AR),
    }
    for k in likert_keys:
        data[k] = get_likert_value(persona, "ar", fixed)
    return data, persona

def send_response(url, data, name, persona):
    try:
        r = requests.post(url, data=data, timeout=15)
        status = "✅" if r.status_code == 200 else f"❌ ({r.status_code})"
        print(f"[{datetime.now(JORDAN_TZ).strftime('%H:%M:%S')}] {status} {name} | {persona}")
    except Exception as e:
        print(f"Error {name}: {e}")

# تحديد عدد الردود في هذه الدفعة حسب وقت الأردن
if 1 <= hour < 7:
    # وقت النوم: رد واحد أو صفر فقط
    en_count = random.choice([0, 1])
    ar_count = random.choice([0, 1])
else:
    # أوقات النشاط: من 3 إلى 6 ردود عشوائية لكل نموذج
    en_count = random.randint(3, 6)
    ar_count = random.randint(3, 6)

print(f"تشغيل الدفعة ({now_jo.strftime('%Y-%m-%d %H:%M')}) | EN: {en_count} | AR: {ar_count}")

# إرسال الإجابات بتوقيت عشوائي متفرق
tasks = [("en", i) for i in range(en_count)] + [("ar", i) for i in range(ar_count)]
random.shuffle(tasks)

for idx, (lang, _) in enumerate(tasks):
    if lang == "en":
        d, p = get_form_en_data()
        send_response(FORM_EN_URL, d, "English", p)
    else:
        d, p = get_form_ar_data()
        send_response(FORM_AR_URL, d, "Arabic", p)
    if idx < len(tasks) - 1:
        time.sleep(random.randint(15, 75))
