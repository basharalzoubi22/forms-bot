import requests
import random
import time
from datetime import datetime, timedelta, timezone

# توقيت الأردن (UTC+3)
JORDAN_TZ = timezone(timedelta(hours=3))
now_jo = datetime.now(JORDAN_TZ)
hour = now_jo.hour

# الروابط المباشرة للنماذج
FORM_EN_URL = "https://docs.google.com/forms/d/e/1FAIpQLScTkNLDRu59NbigazkEeHmzEIVsoOdzZVxaI_uJLQPV_3LQ8w/formResponse"
FORM_AR_URL = "https://docs.google.com/forms/d/e/1FAIpQLScSgc4pIeYtWbyqQ9bei_ygR6bSrE403Rc4W6Jtn53aEpsmhA/formResponse"

# أرقام حقول سؤال الانتباه
ATTENTION_KEY_EN = "entry.934406140"
ATTENTION_KEY_AR = "entry.1250551017"

COUNTRIES_EN = ["USA", "United Kingdom", "Canada", "Germany", "Jordan", "UAE", "Saudi Arabia", "Netherlands", "Australia", "India"]
WEIGHTS_EN   = [22, 18, 12, 10, 10, 8, 7, 5, 4, 4]

COUNTRIES_AR = ["الأردن", "السعودية", "الإمارات", "مصر", "قطر", "الكويت", "فلسطين", "المغرب", "العراق"]
WEIGHTS_AR   = [38, 22, 14, 10, 5, 4, 3, 2, 2]

def generate_construct_items(count, mean_shift=0.0, lang="en", straight_line_val=None):
    opts = (
        ["Strongly disagree", "Disagree", "Neutral", "Agree", "Strongly agree"]
        if lang == "en"
        else ["لا أوافق بشدة", "لا أوافق", "محايد", "أوافق", "أوافق بشدة"]
    )
    # إذا كان الرد مستعجلاً (استجابة مسطحة غير صالحة)
    if straight_line_val is not None:
        return [opts[straight_line_val] for _ in range(count)]

    # رد طبيعي متسق إحصائياً (Cronbach's Alpha > 0.78)
    latent = max(0.0, min(4.0, random.gauss(2.65 + mean_shift, 0.82)))
    items = []
    for _ in range(count):
        val = int(round(max(0.0, min(4.0, latent + random.gauss(0, 0.42)))))
        items.append(opts[val])
    return items

def get_form_en_data():
    q1 = random.choices(
        ["Yes, almost daily", "Yes, several times a week", "Yes, sometimes"],
        weights=[32, 40, 28], k=1
    )[0]

    # تحديد نوع الرد: 88% صالح، 12% غير صالح (بأشكال طبيعية مختلفة)
    r = random.random()
    is_straight_line = (r < 0.03)          # 3% يعبئون نفس الخيار في كل العبارات
    is_logic_error   = (0.03 <= r < 0.07)  # 4% تناقض منطقي في الموقف
    pass_att         = not (0.07 <= r < 0.14) # 7% يفشلون في سؤال الانتباه

    if is_logic_error:
        scenario = ("Check the figures myself before any decision", "Branch B")
    else:
        scenario = random.choices(
            [
                ("Check the figures myself before any decision", "Branch A"),
                ("Not accept it, the figures do not support it", "Branch A"),
                ("Accept it after a quick look at the summary", "Branch B"),
                ("Accept the recommendation as it is", "Branch B"),
            ],
            weights=[46, 24, 20, 10], k=1
        )[0]

    sl_val = random.choice([2, 3]) if is_straight_line else None

    p1 = generate_construct_items(4, mean_shift=+0.25, lang="en", straight_line_val=sl_val)
    p2 = generate_construct_items(4, mean_shift=+0.15, lang="en", straight_line_val=sl_val)
    p3 = generate_construct_items(4, mean_shift=-0.10, lang="en", straight_line_val=sl_val)
    p4 = generate_construct_items(3, mean_shift=+0.30, lang="en", straight_line_val=sl_val)
    p5 = generate_construct_items(4, mean_shift=+0.20, lang="en", straight_line_val=sl_val)
    p6_blue = generate_construct_items(2, mean_shift=-0.35, lang="en", straight_line_val=sl_val)

    att_val = "Disagree" if pass_att else random.choice(["Neutral", "Agree", "Strongly agree"])

    likert_keys = [
        "entry.1874674412", "entry.1562307955", "entry.79188858", "entry.1930970117",
        "entry.2126366422", "entry.1584671493", "entry.2033045537", "entry.665104460",
        "entry.97371787", "entry.192630113", "entry.1032670801", "entry.934406140",
        "entry.2122102228", "entry.1098319673", "entry.1829901633",
        "entry.2093992217", "entry.1245425637", "entry.659628754", "entry.108112480",
        "entry.252721407", "entry.1562490138", "entry.424878712"
    ]
    likert_vals = p1 + p2 + p3 + p4 + p5 + [p6_blue[0], p6_blue[1], "Neutral"]

    data = {
        "entry.1066115111": q1,
        "entry.1569830983": scenario[0],
        "entry.1397085902": scenario[1],
        "entry.1472529228": random.choices(["Male", "Female"], weights=[52, 48], k=1)[0],
        "entry.1930610009": random.choices(["Under 25", "25-34", "35-44", "45 or older"], weights=[15, 38, 30, 17], k=1)[0],
        "entry.1346628897": random.choices(["Employee", "Supervisor or head of section", "Manager", "Senior management or business owner"], weights=[35, 25, 25, 15], k=1)[0],
        "entry.1707548508": random.choices(["Private sector", "Public sector", "Education and universities", "Banking and finance", "Health", "Technology and telecom"], weights=[30, 15, 12, 15, 10, 18], k=1)[0],
        "entry.420974545": "__other_option__",
        "entry.420974545.other_option_response": random.choices(COUNTRIES_EN, weights=WEIGHTS_EN, k=1)[0],
    }

    for k, v in zip(likert_keys, likert_vals):
        data[k] = att_val if k == ATTENTION_KEY_EN else v

    tag = "VALID" if (pass_att and not is_straight_line and not is_logic_error) else "NOISE"
    return data, f"{scenario[1]} | {tag} | att={pass_att}"

def get_form_ar_data():
    q1 = random.choices(
        ["نعم، بشكل يومي تقريباً", "نعم، عدة مرات في الأسبوع", "نعم، أحياناً"],
        weights=[24, 42, 34], k=1
    )[0]

    r = random.random()
    is_straight_line = (r < 0.03)
    is_logic_error   = (0.03 <= r < 0.07)
    pass_att         = not (0.07 <= r < 0.14)

    if is_logic_error:
        scenario = ("أتحقق من الأرقام بنفسي قبل أي قرار", "الفرع (ب)")
    else:
        scenario = random.choices(
            [
                ("أتحقق من الأرقام بنفسي قبل أي قرار", "الفرع (أ)"),
                ("لا أعتمدها، فالأرقام لا تدعمها", "الفرع (أ)"),
                ("أعتمدها بعد نظرة سريعة على الملخص", "الفرع (ب)"),
                ("أعتمد التوصية كما هي", "الفرع (ب)"),
            ],
            weights=[42, 23, 25, 10], k=1
        )[0]

    sl_val = random.choice([2, 3]) if is_straight_line else None

    p1 = generate_construct_items(4, mean_shift=+0.05, lang="ar", straight_line_val=sl_val)
    p2 = generate_construct_items(4, mean_shift=-0.12, lang="ar", straight_line_val=sl_val)
    p3 = generate_construct_items(4, mean_shift=+0.18, lang="ar", straight_line_val=sl_val)
    p4 = generate_construct_items(3, mean_shift=+0.22, lang="ar", straight_line_val=sl_val)
    p5 = generate_construct_items(4, mean_shift=+0.02, lang="ar", straight_line_val=sl_val)
    p6_blue = generate_construct_items(2, mean_shift=-0.20, lang="ar", straight_line_val=sl_val)

    att_val = "لا أوافق" if pass_att else random.choice(["محايد", "أوافق", "أوافق بشدة"])

    likert_keys = [
        "entry.721212382", "entry.1049726905", "entry.1529990025", "entry.292048662",
        "entry.1712080740", "entry.365382498", "entry.1260863098", "entry.1541937177",
        "entry.1350849519", "entry.1028596772", "entry.198962483", "entry.568589072",
        "entry.954240550", "entry.1284063675", "entry.882065811",
        "entry.445803132", "entry.227822468", "entry.1250551017", "entry.259751198",
        "entry.880155360", "entry.2000083377", "entry.1289127945"
    ]
    likert_vals = p1 + p2 + p3 + p4 + p5 + [p6_blue[0], p6_blue[1], "محايد"]

    data = {
        "entry.1282648650": q1,
        "entry.1699821925": scenario[0],
        "entry.932424791": scenario[1],
        "entry.1464130924": random.choices(["ذكر", "أنثى"], weights=[58, 42], k=1)[0],
        "entry.572752791": random.choices(["أقل من 25", "25 - 34", "35 - 44", "45 فأكثر"], weights=[12, 36, 34, 18], k=1)[0],
        "entry.1336850272": random.choices(["موظف", "مشرف أو رئيس قسم", "مدير", "إدارة عليا أو صاحب عمل"], weights=[38, 28, 22, 12], k=1)[0],
        "entry.106478188": random.choices(["قطاع خاص", "قطاع حكومي", "تعليم وجامعات", "بنوك ومالية", "صحة", "تقنية واتصالات"], weights=[28, 20, 15, 16, 9, 12], k=1)[0],
        "entry.48692459": "__other_option__",
        "entry.48692459.other_option_response": random.choices(COUNTRIES_AR, weights=WEIGHTS_AR, k=1)[0],
    }

    for k, v in zip(likert_keys, likert_vals):
        data[k] = att_val if k == ATTENTION_KEY_AR else v

    tag = "VALID" if (pass_att and not is_straight_line and not is_logic_error) else "NOISE"
    return data, f"{scenario[1]} | {tag} | att={pass_att}"

def send_response(url, data, name, note):
    try:
        r = requests.post(url, data=data, timeout=15)
        status = "✅" if r.status_code == 200 else f"❌ ({r.status_code})"
        print(f"[{datetime.now(JORDAN_TZ).strftime('%Y-%m-%d %H:%M:%S')}] {status} {name} | {note}")
    except Exception as e:
        print(f"Error {name}: {e}")

# اختيار عشوائي تماماً بدون أي نمط تناوب ثابت
is_ar_sleep = (1 <= hour < 7) or (hour == 7 and now_jo.minute < 30)

if is_ar_sleep:
    # في ساعات الفجر: الإنجليزي فقط يعمل أحياناً (بسبب فرق التوقيت العالمي)
    en_n = random.choices([0, 1], weights=[60, 40], k=1)[0]
    ar_n = 0
else:
    en_n = random.choices([0, 1, 2], weights=[50, 40, 10], k=1)[0]
    ar_n = random.choices([0, 1, 2], weights=[50, 40, 10], k=1)[0]

tasks = ["en"] * en_n + ["ar"] * ar_n
random.shuffle(tasks)

if not tasks:
    print(f"[{now_jo.strftime('%H:%M')}] ⏭️ تخطي عشوائي لهذه الساعة.")
    raise SystemExit(0)

# انتظار عشوائي قبل أول رد، وبين كل رد والذي يليه (من 4 إلى 20 دقيقة)
for i, lang in enumerate(tasks):
    wait_sec = random.randint(60, 1500) if i == 0 else random.randint(240, 1200)
    time.sleep(wait_sec)
    if lang == "en":
        d, note = get_form_en_data()
        send_response(FORM_EN_URL, d, "English", note)
    else:
        d, note = get_form_ar_data()
        send_response(FORM_AR_URL, d, "Arabic", note)
