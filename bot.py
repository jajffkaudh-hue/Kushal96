#!/usr/bin/env bash
set -e

PORT="${PORT:-10000}"
BOT_SCRIPT="/tmp/kushal_bot_runner.py"

cat <<'EOF' > "$BOT_SCRIPT"
import os
import requests
import telebot
from telebot import types

BOT_TOKEN = os.getenv("BOT_TOKEN", "9197292396:AAHT6uU8WCNF47Wmxx8POXUE9V1ZqUyGsCQ")
ADMIN_CHAT_ID = int(os.getenv("ADMIN_CHAT_ID", "9154278073"))
PANEL_URL = os.getenv("PANEL_URL", "")

FIREWORKS_API_KEY = os.getenv("FIREWORKS_API_KEY", "").strip()
FIREWORKS_MODEL = os.getenv("FIREWORKS_MODEL", "accounts/fireworks/models/gpt-oss-20b").strip()
FIREWORKS_URL = "https://api.fireworks.ai/inference/v1/chat/completions"

bot = telebot.TeleBot(BOT_TOKEN)
waiting_complaint = set()


def get_start_buttons():
    markup = types.InlineKeyboardMarkup()

    b1 = types.InlineKeyboardButton("First", callback_data="btn_first")
    b2 = types.InlineKeyboardButton("Second", callback_data="btn_second")
    b3 = types.InlineKeyboardButton("Third", callback_data="btn_third")
    b4 = types.InlineKeyboardButton("Fourth", callback_data="btn_fourth")
    b5 = types.InlineKeyboardButton("Fifth", callback_data="btn_fifth")
    b6 = types.InlineKeyboardButton("Sixth", callback_data="btn_sixth")
    b7 = types.InlineKeyboardButton("Seventh", callback_data="btn_seventh")

    btn_use = types.InlineKeyboardButton("How to Use", callback_data="how_to_use")
    btn_complain = types.InlineKeyboardButton("How to Complain", callback_data="how_to_complain")

    markup.row(b1)
    markup.row(b2)
    markup.row(b3)
    markup.row(b4)
    markup.row(b5)
    markup.row(b6)
    markup.row(b7)
    markup.row(btn_use, btn_complain)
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
    "3. Admin Panel ke liye apna PHP panel URL open karke login karein."
)

HOW_TO_COMPLAIN_TEXT = (
    "🆘 *How to Complain*\n\n"
    "Apni complaint abhi yahan message mein likh kar bhejein (ya photo/video/file ke saath caption likhein).\n"
    "Hamara *AI Assistant* aapki complaint samajh kar turant reply dega aur admin tak bhej dega."
)


def handle_complaint_with_ai(complaint_text: str, user_name: str, user_id: int):
    fallback_user_reply = (
        "✅ *Complaint Received!*\n\n"
        "Aapki complaint register kar li gayi hai aur admin ko bhej di gayi hai. "
        "Jald se jald iska solution kiya jayega."
    )
    fallback_admin_summary = (
        f"• User: {user_name} (`{user_id}`)\n"
        f"• Category: General Support\n"
        f"• Priority: Medium\n"
        f"• Summary: {complaint_text[:250]}"
    )

    if not FIREWORKS_API_KEY:
        return fallback_user_reply, fallback_admin_summary

    prompt = (
        "You are a polite, calm, and helpful support AI for a Telegram bot and web dashboard.\n"
        "A user submitted this complaint:\n"
        f"\"{complaint_text}\"\n\n"
        "Respond in natural Hinglish (matching simple Hindi/English mix) and format your output "
        "with EXACTLY two sections separated by '---ADMIN---':\n"
        "Section 1 (for the user): Acknowledge the complaint empathetically, give 1-2 quick helpful tips "
        "or next steps if applicable, and confirm it has been forwarded to the admin.\n"
        "Section 2 (after ---ADMIN---): Provide a crisp 3-line admin brief with Category, Priority "
        "(Low/Medium/High), and Action Needed."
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
        data = res.json()
        raw = (data["choices"][0]["message"]["content"] or "").strip()

        if "---ADMIN---" in raw:
            user_part, admin_part = raw.split("---ADMIN---", 1)
            return f"🤖 *AI Support Reply:*\n\n{user_part.strip()}", admin_part.strip()
        if raw:
            return f"🤖 *AI Support Reply:*\n\n{raw}", fallback_admin_summary
    except Exception as e:
        print("Fireworks AI error:", e)

    return fallback_user_reply, fallback_admin_summary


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

    btn_replies = {
        "btn_first": "✅ *First* button selected.",
        "btn_second": "✅ *Second* button selected.",
        "btn_third": "✅ *Third* button selected.",
        "btn_fourth": "✅ *Fourth* button selected.",
        "btn_fifth": "✅ *Fifth* button selected.",
        "btn_sixth": "✅ *Sixth* button selected.",
        "btn_seventh": "✅ *Seventh* button selected.",
    }

    if data in btn_replies:
        extra = f"\n🔗 Panel: {PANEL_URL}" if PANEL_URL else ""
        bot.send_message(chat_id, btn_replies[data] + extra, parse_mode="Markdown")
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
        complaint_body = (message.text or message.caption or "[Media attached without caption]").strip()

        user_reply, admin_summary = handle_complaint_with_ai(complaint_body, full_name, user.id)

        admin_alert = (
            "🚨 *New AI-Handled Complaint*\n"
            f"👤 Name: {full_name}\n"
            f"🔗 User: {uname}\n"
            f"🆔 ID: `{user.id}`\n\n"
            f"📝 *Complaint:*\n{complaint_body}\n\n"
            f"🧠 *AI Brief:*\n{admin_summary}"
        )

        try:
            bot.send_message(ADMIN_CHAT_ID, admin_alert, parse_mode="Markdown")
            if message.content_type in ["photo", "video", "document"]:
                bot.forward_message(ADMIN_CHAT_ID, chat_id, message.message_id)
            bot.reply_to(message, user_reply, parse_mode="Markdown")
        except Exception as e:
            bot.reply_to(message, f"❌ Complaint bhejne mein error: {e}")
        return

    bot.reply_to(
        message,
        "Menu ke liye /start bhejein ya complaint ke liye *How to Complain* button dabayein.",
        parse_mode="Markdown",
    )


if __name__ == "__main__":
    print("Embedded Telegram bot with Fireworks AI started...")
    bot.infinity_polling(skip_pending=True)
EOF

start_php() {
  while true; do
    php -S 0.0.0.0:"$PORT" -t . || true
    sleep 2
  done
}

start_bot() {
  while true; do
    python "$BOT_SCRIPT" || true
    sleep 3
  done
}

start_php &
start_bot
