import os
from google import genai
from rubpy import Client, filters

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    raise RuntimeError("GEMINI_API_KEY تنظیم نشده است!")

client_ai = genai.Client(api_key=api_key)
bot = Client(name="rubika_bot")

@bot.on_message_updates(filters.is_private)
async def handle_message(update):
    text = getattr(update, "text", None) or getattr(getattr(update, "message", None), "text", None)
    if not text:
        return
    try:
        response = client_ai.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=text,
        )
        await update.reply(response.text or "پاسخی دریافت نشد.")
    except Exception as e:
        msg = str(e)
        if "403" in msg:
            await update.reply("خطای 403 از سمت گوگل.")
        elif "404" in msg:
            await update.reply("خطای 404: نام مدل در دسترس نیست.")
        else:
            await update.reply(f"خطا: {msg[:180]}")

bot.run()
