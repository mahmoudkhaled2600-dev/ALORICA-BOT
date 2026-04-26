import time
import requests
from datetime import datetime

BOT_TOKEN = "8741648815:AAEckO16-6JgcVVbHTLm_RLdniVM9IuQwV8"

RECIPIENTS = [
    {"name": "Mahmoud", "chat_id": "1492722048"},
]

STANDARD = "🌡 درجة الحرارة: 24°C\n💨 الفان: متوسط\n🔄 المروحة: Swing"

def t(frac):
    total = round(frac * 24 * 60)
    return total % (24 * 60)

SCHEDULE = [
    {"floor": "الطابق 1", "account": "Aer Lingus",             "peak": (t(0.291), t(0.125)), "offpeak": (t(0.125), t(0.291))},
    {"floor": "الطابق 1", "account": "Training Room 1",        "peak": (t(0.291), t(0.0833)),"offpeak": (t(0.0833),t(0.291))},
    {"floor": "الطابق 1", "account": "Training Room 2",        "peak": (t(0.291), t(0)),     "offpeak": (t(0),    t(0.291))},
    {"floor": "الطابق 2", "account": "DiDi",                   "peak": (t(0.0833),t(0.458)), "offpeak": (t(0.75), t(0.916))},
    {"floor": "الطابق 2", "account": "Mood Media",             "peak": (t(0.625), t(0.125)), "offpeak": (t(0.125),t(0.625))},
    {"floor": "الطابق 2", "account": "Lenovo",                 "peak": (t(0.416), t(0.791)), "offpeak": (t(0.791),t(0.416))},
    {"floor": "الطابق 2", "account": "Training Room 1",        "peak": (t(0.291), t(0.0833)),"offpeak": (t(0.0833),t(0.291))},
    {"floor": "الطابق 2", "account": "Training Room 2",        "peak": (t(0.458), t(0.25)),  "offpeak": (t(0.25), t(0.458))},
    {"floor": "الطابق 3", "account": "JetBlue",                "peak": (t(0.5),   t(0.0416)),"offpeak": (t(0.0416),t(0.25))},
    {"floor": "الطابق 3", "account": "Priceline",              "peak": (t(0.583), t(0.958)), "offpeak": (t(0.958),t(0.583))},
    {"floor": "الطابق 3", "account": "Priceline — Training",   "peak": (t(0.291), t(0.0833)),"offpeak": (t(0.0833),t(0.291))},
    {"floor": "الطابق 3", "account": "Stub — Right",           "peak": (t(0.458), t(0.125)), "offpeak": (t(0.25), t(0.458))},
    {"floor": "الطابق 3", "account": "Stub — Left",            "peak": (t(0.458), t(0.125)), "offpeak": (t(0.25), t(0.458))},
    {"floor": "الطابق 4", "account": "QVC EN",                 "peak": (t(0.666), t(0.375)), "offpeak": (t(0.375),t(0.666))},
    {"floor": "الطابق 4", "account": "HSN",                    "peak": (t(0.708), t(0.291)), "offpeak": (t(0.291),t(0.708))},
    {"floor": "الطابق 4", "account": "Jamaica",                "peak": (t(0.375), t(0.125)), "offpeak": (t(0.125),t(0.375))},
    {"floor": "الطابق 4", "account": "Cubao",                  "peak": (t(0.583), t(0.958)), "offpeak": (t(0.958),t(0.583))},
    {"floor": "الطابق 4", "account": "Daveo",                  "peak": (t(0.583), t(0.958)), "offpeak": (t(0.958),t(0.583))},
    {"floor": "الطابق 5", "account": "Damac Training",         "peak": (t(0.375), t(0.75)),  "offpeak": (t(0.75), t(0.375))},
    {"floor": "الطابق 5", "account": "QVC GR",                 "peak": (t(0.708), t(0.0833)),"offpeak": (t(0.0833),t(0.666))},
    {"floor": "الطابق 5", "account": "UHC",                    "peak": (t(0.708), t(0.0833)),"offpeak": (t(0.0833),t(0.666))},
    {"floor": "الطابق 5", "account": "Wizz Air",               "peak": (t(0.375), t(0.875)), "offpeak": (t(0.875),t(0.375))},
    {"floor": "الطابق 5", "account": "Training Room 1",        "peak": (t(0.375), t(0.125)), "offpeak": (t(0.125),t(0.375))},
    {"floor": "الطابق 5", "account": "Training Room 2",        "peak": (t(0.458), t(0.25)),  "offpeak": (t(0.25), t(0.458))},
]

def fmt(minutes):
    h = (minutes // 60) % 24
    m = minutes % 60
    return f"{h:02d}:{m:02d}"

def now_minutes():
    n = datetime.now()
    return n.hour * 60 + n.minute

def diff_to(target):
    return (target - now_minutes() + 1440) % 1440

def send_telegram(text):
    for r in RECIPIENTS:
        try:
            requests.post(
                f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
                json={"chat_id": r["chat_id"], "text": text, "parse_mode": "HTML"},
                timeout=10
            )
            print(f"[{datetime.now().strftime('%H:%M')}] Sent to {r['name']}")
        except Exception as e:
            print(f"[{datetime.now().strftime('%H:%M')}] Error: {e}")

sent_today = set()

def check():
    today = datetime.now().strftime("%Y-%m-%d")
    now = now_minutes()

    for row in SCHEDULE:
        floor = row["floor"]
        acc = row["account"]

        for shift_type, shift in [("peak", row["peak"]), ("offpeak", row["offpeak"])]:
            start, end = shift

            # إشعار تشغيل (5 دقائق قبل)
            on_key = f"ON-{today}-{floor}-{acc}-{shift_type}-{start}"
            d_start = diff_to(start)
            if 0 < d_start <= 5 and on_key not in sent_today:
                sent_today.add(on_key)
                msg = (
                    f"🟢 <b>تشغيل تكييف</b>\n\n"
                    f"🏢 {floor}\n"
                    f"📍 {acc}\n"
                    f"⏰ الشيفت يبدأ: {fmt(start)}\n\n"
                    f"⚙️ الإعدادات المطلوبة:\n{STANDARD}\n\n"
                    f"⏱ باقي: {d_start} دقيقة"
                )
                send_telegram(msg)

            # إشعار إيقاف (5 دقائق قبل)
            off_key = f"OFF-{today}-{floor}-{acc}-{shift_type}-{end}"
            d_end = diff_to(end)
            if 0 < d_end <= 5 and off_key not in sent_today:
                sent_today.add(off_key)
                msg = (
                    f"🔴 <b>إيقاف تكييف</b>\n\n"
                    f"🏢 {floor}\n"
                    f"📍 {acc}\n"
                    f"⏰ الشيفت ينتهي: {fmt(end)}\n\n"
                    f"⏱ باقي على الإيقاف: {d_end} دقيقة"
                )
                send_telegram(msg)

    # مسح الـ cache القديم عند منتصف الليل
    old_keys = [k for k in sent_today if not k.startswith(f"ON-{today}") and not k.startswith(f"OFF-{today}")]
    for k in old_keys:
        sent_today.discard(k)

print("✅ Alorica AC Bot started!")
send_telegram("✅ <b>Alorica AC Bot</b> شغال دلوقتي!\nهتوصلك إشعارات تشغيل وإيقاف التكييف تلقائياً 🎉")

while True:
    check()
    time.sleep(60)
