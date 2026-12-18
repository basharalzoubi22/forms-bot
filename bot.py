import requests
import random
import time
from datetime import datetime, timedelta, timezone

# توقيت الأردن (UTC+3)
JORDAN_TZ = timezone(timedelta(hours=3))
now_jo = datetime.now(JORDAN_TZ)

# الروابط المباشرة
FORM_EN_URL = "https://docs.google.com/forms/d/e/1FAIpQLScTkNLDRu59NbigazkEeHmzEIVsoOdzZVxaI_uJLQPV_3LQ8w/formResponse"
FORM_AR_URL = "https://docs.google.com/forms/d/e/1FAIpQLScSgc4pIeYtWbyqQ9bei_ygR6bSrE403Rc4W6Jtn53aEpsmhA/formResponse"

# أرقام حقول سؤال الانتباه (تأكد منها من نموذجك)
ATTENTION_KEY_EN = "entry.934406140"
ATTENTION_KEY_AR = "entry.1250551017"

# قوائم الدول (عربية وعالمية)
COUNTRIES_EN = [
    "Jordan", "Saudi Arabia", "UAE", "Egypt", "Qatar", "Kuwait", "Bahrain", "Oman",
    "Morocco", "Tunisia", "Lebanon", "Iraq", "Palestine", "USA", "UK", "Canada",
    "Germany", "France", "Turkey", "Netherlands", "Sweden", "Australia", "India"
]

COUNTRIES_AR = [
    "الأردن", "السعودية", "الإمارات", "مصر", "قطر", "الكويت", "البحرين",
    "سلطنة عمان", "المغرب", "تونس", "الجزائر", "لبنان", "العراق", "فلسطين",
    "أمريكا", "بريطانيا", "كندا", "ألمانيا", "فرنسا", "تركيا", "أستراليا"
]

def random_likert(lang="en"):
    opts = (
        ["Strongly disagree", "Disagree", "Neutral", "Agree", "Strongly agree"]
        if lang == "en"
        else ["لا أوافق بشدة", "لا أوافق", "محايد", "أوافق", "أوافق بشدة"]
    )
    # 70% إجابات متسقة حول مزاج عشوائي، و30% عشوائية تماماً
    if random.random() < 0.70:
        base = random.randint(0, 4)
        return lambda: opts[max(0, min(4, base + random.choice([-1, 0, 1])))]
    else:
        return lambda: random.choice(opts)

def get_form_en_data():
    likert_keys = [
        "entry.1874674412", "entry.1562307955", "entry.79188858", "entry.1930970117",
        "entry.2126366422", "entry.1584671493", "entry.2033045537", "entry.665104460",
        "entry.97371787", "entry.192630113", "entry.1032670801", "entry.934406140",
        "entry.2122102228", "entry.1098319673", "entry.1829901633", "entry.2093992217",
        "entry.1245425637", "entry.659628754", "entry.108112480", "entry.252721407",
        "entry.1562490138", "entry.424878712"
    ]
    pick = random_likert("en")
    pass_att = random.random() < 0.85

    data = {
        "entry.1066115111": random.choice(["Yes, almost daily", "Yes, several times a week", "Sometimes"]),
        "entry.1569830983": random.choice(["Accept it after a quick look at the summary", "Check the numbers myself before any decision"]),
        "entry.1397085902": "Branch B",
        "entry.1472529228": random.choice(["Female", "Male"]),
        "entry.1930610009": random.choice(["Under 25", "25-34", "35-44", "45 or older"]),
        "entry.1346628897": random.choice(["Employee", "Supervisor", "Manager", "Executive"]),
        "entry.1707548508": random.choice(["Private sector", "Public sector", "Banking and finance"]),
        "entry.420974545": "__other_option__",
        "entry.420974545.other_option_response": random.choice(COUNTRIES_EN),
    }
    for k in likert_keys:
        if k == ATTENTION_KEY_EN:
            data[k] = "Disagree" if pass_att else random.choice(["Neutral", "Agree", "Strongly agree"])
        else:
            data[k] = pick()
    return data

def get_form_ar_data():
    likert_keys = [
        "entry.721212382", "entry.1049726905", "entry.1529990025", "entry.292048662",
        "entry.1712080740", "entry.365382498", "entry.1260863098", "entry.1541937177",
        "entry.1350849519", "entry.1028596772", "entry.198962483", "entry.568589072",
        "entry.954240550", "entry.1284063675", "entry.882065811", "entry.445803132",
        "entry.227822468", "entry.1250551017", "entry.259751198", "entry.880155360",
        "entry.2000083377", "entry.1289127945"
    ]
    pick = random_likert("ar")
    pass_att = random.random() < 0.85

    data = {
        "entry.1282648650": random.choice(["نعم، بشكل يومي تقريباً", "نعم، عدة مرات في الأسبوع", "أحياناً"]),
        "entry.1699821925": random.choice(["أقبلها بعد نظرة سريعة على الملخص", "أتحقق من الأرقام بنفسي قبل أي قرار"]),
        "entry.932424791": "الفرع (ب)",
        "entry.1464130924": random.choice(["ذكر", "أنثى"]),
        "entry.572752791": random.choice(["أقل من 25", "25 - 34", "35 - 44", "45 فأكثر"]),
        "entry.1336850272": random.choice(["موظف", "مشرف أو رئيس قسم", "مدير", "إدارة عليا"]),
        "entry.106478188": random.choice(["قطاع خاص", "قطاع عام", "بنوك ومالية"]),
        "entry.48692459": "__other_option__",
        "entry.48692459.other_option_response": random.choice(COUNTRIES_AR),
    }
    for k in likert_keys:
        if k == ATTENTION_KEY_AR:
            data[k] = "لا أوافق" if pass_att else random.choice(["محايد", "أوافق", "أوافق بشدة"])
        else:
            data[k] = pick()
    return data

def send_response(url, data, name):
    try:
        r = requests.post(url, data=data, timeout=15)
        status = "✅" if r.status_code == 200 else f"❌ ({r.status_code})"
        print(f"[{datetime.now(JORDAN_TZ).strftime('%Y-%m-%d %H:%M:%S')}] {status} {name}")
    except Exception as e:
        print(f"Error {name}: {e}")

# تحديد عشوائي تماماً لعدد الردود في هذه التشغيلـة (0 إلى 2 لكل نموذج)
en_count = random.choices([0, 1, 2], weights=[35, 45, 20], k=1)[0]
ar_count = random.choices([0, 1, 2], weights=[35, 45, 20], k=1)[0]

tasks = ["en"] * en_count + ["ar"] * ar_count
random.shuffle(tasks)

if not tasks:
    print(f"[{now_jo.strftime('%H:%M')}] ⏭️ تخطي عشوائي (0 ردود).")
    raise SystemExit(0)

# إرسال كل رد بعد انتظار عشوائي تماماً (من دقيقة إلى 20 دقيقة بين كل رد والآخر)
for lang in tasks:
    wait_seconds = random.randint(60, 1200)
    time.sleep(wait_seconds)
    if lang == "en":
        send_response(FORM_EN_URL, get_form_en_data(), "English")
    else:
        send_response(FORM_AR_URL, get_form_ar_data(), "Arabic")
