import json, os, random, re
from rubpy import Client, filters

FILE = "brain.json"
base = {
    "replies": {
        "سلام": ["سلام داداش، خوبی؟", "سلام! چه خبرا؟", "علیک سلام، خوش اومدی"],
        "چطوری": ["خوبم داداش، تو چطوری؟"],
        "خوبی": ["آره خوبم، تو خوبی؟"],
        "اسمت چیه": ["ربات مستقل خودتم، بدون فیلترشکن اینجام."]
    },
    "fallback": ["جالب بود، بیشتر بگو.", "اینو بهم یاد ندادی. مثلاً بنویس:\nسلام چطوری = خوبم تو چطوری"]
}

def load():
    if not os.path.exists(FILE):
        save(base)
    with open(FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save(d):
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)

def norm(t):
    t = re.sub(r"[؟!?.،؛:«»\"\x27()\[\]]+", "", t.strip().lower())
    return re.sub(r"\s+", " ", t).strip()

brain = load()
bot = Client(name="rubika_bot")

@bot.on_message_updates(filters.is_private)
async def run_bot(update):
    text = getattr(update, "text", None) or getattr(getattr(update, "message", None), "text", None)
    if not text:
        return

    raw = text.strip()

    # اولویت اول: اگر علامت = داشت، یعنی در حال یاد گرفتن است
    if "=" in raw:
        parts = raw.split("=", 1)
        q_raw = parts[0].strip()
        a_raw = parts[1].lstrip(">").strip()
        k = norm(q_raw)
        if k and a_raw:
            brain["replies"][k] = [a_raw]
            save(brain)
            await update.reply(f"یاد گرفتم ✅\nهر وقت بگی «{q_raw}» می‌گم:\n«{a_raw}»")
            return

    n = norm(raw)

    # اولویت دوم: تطابق دقیق عبارت
    if n in brain["replies"] and brain["replies"][n]:
        await update.reply(random.choice(brain["replies"][n]))
        return

    # اولویت سوم: اگر عبارت کامل داخل پیام بود (نه فقط یک حرف تک‌کلمه‌ای)
    for k, ans in brain["replies"].items():
        if ans and len(k) >= 2 and re.search(r"(^|\s)" + re.escape(k) + r"(\s|$)", n):
            await update.reply(random.choice(ans))
            return

    await update.reply(random.choice(brain["fallback"]))

print("Bot ready with = teaching!")
bot.run()
