import os
import time
import subprocess
import threading
import requests
import telebot
from telebot import types

BOT_TOKEN = os.getenv("BOT_TOKEN", "9197292396:AAHT6uU8WCNF47Wmxx8POXUE9V1ZqUyGsCQ")
ADMIN_CHAT_ID = int(os.getenv("ADMIN_CHAT_ID", "9154278073"))
PANEL_URL = os.getenv("PANEL_URL", "")
PORT = int(os.getenv("PORT", "10000"))

FIREWORKS_API_KEY = os.getenv("FIREWORKS_API_KEY", "").strip()
FIREWORKS_MODEL = os.getenv("FIREWORKS_MODEL", "accounts/fireworks/models/gpt-oss-20b").strip()
FIREWORKS_URL = "https://api.fireworks.ai/inference/v1/chat/completions"

bot = telebot.TeleBot(BOT_TOKEN)
waiting_complaint = set()


def start_php_server():
    try:
        subprocess.Popen(["php", "-S", f"0.0.0.0:{PORT}", "-t", "."])
    except Exception as e:
        print("PHP server note:", e)


def get_start_buttons():
    markup = types.InlineKeyboardMarkup()
    for label, cb in [
        ("First", "btn_first"),
        ("Second", "btn_second"),
        ("Third", "btn_third"),
        ("Fourth", "btn_fourth"),
        ("Fifth", "btn_fifth"),
        ("Sixth", "btn_sixth"),
        ("Seventh", "btn_seventh"),
    ]:
        markup.row(types.InlineKeyboardButton(label, callback_data=cb))

    markup.row(
        types.InlineKeyboardButton("How to Use", callback_data="how_to_use"),
        types.InlineKeyboardButton("How to Complain", callback_data="how_to_complain"),
    )
    return markup


START_TEXT = (
    "👋 *Welcome!*\n\n"
    "Neeche diye gaye buttons mein se apna option chunein.\n"
    "Left mein *How to Use* aur right mein *How to Complain* diya gaya hai."
)

HOW_TO_USE_TEXT = (
    "📌 *How to Use*\n\n"
    "1. /start bhejein aur First se Seventh tak koi bhi button dabayein.\n"
    "2. Har button ka apna option/action open hoga.\n"
    "3. Admin Panel ke liye `admin.php` link open karke login karein."
)

HOW_TO_COMPLAIN_TEXT = (
    "🆘 *How to Complain*\n\n"
    "Apni complaint abhi yahan message mein likh kar bhejein.\n"
    "Hamara *AI Assistant* aapki complaint samajh kar turant reply dega aur admin tak bhej dega."
)


def handle_complaint_with_ai(complaint_text: str, user_name: str, user_id: int):
    fallback_user = (
        "✅ *Complaint Received!*\n\n"
        "Aapki complaint register kar li gayi hai aur admin ko bhej di gayi hai."
    )
    fallback_admin = (
        f"• User: {user_name} (`{user_id}`)\n"
        f"• Summary: {complaint_text[:250]}"
    )

    if not FIREWORKS_API_KEY:
        return fallback_user, fallback_admin

    prompt = (
        "You are a polite support AI for a Telegram bot and PHP admin panel.\n"
        "User complaint:\n"
        f"\"{complaint_text}\"\n\n"
        "Reply in Hinglish with TWO sections separated by '---ADMIN---':\n"
        "1) Empathetic reply + quick helpful next step for the user.\n"
        "2) Short 3-line admin brief (Category, Priority, Action Needed)."
    )

    try:
        res = requests.post(
            FIREWORKS_URL,
            headers={
                "Authorization": f"Bearer {FIREWORKS_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": FIREWORKS_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.4,
                "max_tokens": 450,
            },
            timeout=25,
        )
        res.raise_for_status()
        raw = (res.json()["choices"][0]["message"]["content"] or "").strip()
        if "---ADMIN---" in raw:
            u_part, a_part = raw.split("---ADMIN---", 1)
            return f"🤖 *AI Support Reply:*\n\n{u_part.strip()}", a_part.strip()
        if raw:
            return f"🤖 *AI Support Reply:*\n\n{raw}", fallback_admin
    except Exception as e:
        print("Fireworks AI error:", e)

    return fallback_user, fallback_admin


@bot.message_handler(commands=["start"])
def cmd_start(message):
    waiting_complaint.discard(message.chat.id)
    bot.send_message(
        message.chat.id,
        START_TEXT,
        reply_markup=get_start_buttons(),
        parse_mode="Markdown",
    )


@bot.message_handler(commands=["complain"])
def cmd_complain(message):
    waiting_complaint.add(message.chat.id)
    bot.send_message(message.chat.id, HOW_TO_COMPLAIN_TEXT, parse_mode="Markdown")


@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    data = call.data
    chat_id = call.message.chat.id
    bot.answer_callback_query(call.id)

    replies = {
        "btn_first": "✅ *First* button selected.",
        "btn_second": "✅ *Second* button selected.",
        "btn_third": "✅ *Third* button selected.",
        "btn_fourth": "✅ *Fourth* button selected.",
        "btn_fifth": "✅ *Fifth* button selected.",
        "btn_sixth": "✅ *Sixth* button selected.",
        "btn_seventh": "✅ *Seventh* button selected.",
    }

    if data in replies:
        extra = f"\n🔗 Panel: {PANEL_URL}" if PANEL_URL else ""
        bot.send_message(chat_id, replies[data] + extra, parse_mode="Markdown")
    elif data == "how_to_use":
        bot.send_message(chat_id, HOW_TO_USE_TEXT, parse_mode="Markdown")
    elif data == "how_to_complain":
        waiting_complaint.add(chat_id)
        bot.send_message(chat_id, HOW_TO_COMPLAIN_TEXT, parse_mode="Markdown")


@bot.message_handler(func=lambda m: True, content_types=["text", "photo", "video", "document"])
def handle_messages(message):
    chat_id = message.chat.id
    user = message.from_user
    uname = f"@{user.username}" if user.username else "No username"
    full_name = user.first_name or "User"

    if chat_id in waiting_complaint:
        waiting_complaint.discard(chat_id)
        text = (message.text or message.caption or "[Media Complaint]").strip()
        user_reply, admin_summary = handle_complaint_with_ai(text, full_name, user.id)

        alert = (
            "🚨 *New AI Complaint*\n"
            f"👤 Name: {full_name}\n"
            f"🔗 User: {uname}\n"
            f"🆔 ID: `{user.id}`\n\n"
            f"📝 *Complaint:*\n{text}\n\n"
            f"🧠 *AI Brief:*\n{admin_summary}"
        )
        try:
            bot.send_message(ADMIN_CHAT_ID, alert, parse_mode="Markdown")
            if message.content_type in ["photo", "video", "document"]:
                bot.forward_message(ADMIN_CHAT_ID, chat_id, message.message_id)
            bot.reply_to(message, user_reply, parse_mode="Markdown")
        except Exception as e:
            bot.reply_to(message, f"❌ Error: {e}")
        return

    bot.reply_to(
        message,
        "Menu ke liye /start bhejein ya complaint ke liye *How to Complain* button dabayein.",
        parse_mode="Markdown",
    )


if __name__ == "__main__":
    threading.Thread(target=start_php_server, daemon=True).start()
    try:
        bot.delete_webhook(drop_pending_updates=False)
    except Exception as e:
        print("Webhook clear note:", e)

    while True:
        try:
            bot.infinity_polling(skip_pending=True, timeout=20, long_polling_timeout=20)
        except Exception as e:
            print("Polling retry:", e)
            time.sleep(5)
