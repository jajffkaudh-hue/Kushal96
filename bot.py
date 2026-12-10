import os
import threading
import time
import random
import requests
import telebot
from telebot import types
from flask import Flask, jsonify

BOT_TOKEN = os.getenv("BOT_TOKEN", "9197292396:AAHT6uU8WCNF47Wmxx8POXUE9V1ZqUyGsCQ").strip()
ADMIN_CHAT_ID = int(os.getenv("ADMIN_CHAT_ID", "9154278073"))

# PHP runs on Render's main PORT; bot's internal health server uses BOT_WEB_PORT (10001)
BOT_WEB_PORT = int(os.getenv("BOT_WEB_PORT", "10001"))
PUBLIC_PORT = int(os.getenv("PORT", "10000"))

PANEL_URL = (
    os.getenv("PANEL_URL", "").strip().rstrip("/")
    or os.getenv("RENDER_EXTERNAL_URL", "").strip().rstrip("/")
)

FIREWORKS_API_KEY = os.getenv("FIREWORKS_API_KEY", "").strip()
FIREWORKS_MODEL = os.getenv(
    "FIREWORKS_MODEL",
    "accounts/fireworks/models/deepseek-v4p1-flash",
).strip()
FIREWORKS_URL = "https://api.fireworks.ai/inference/v1/chat/completions"

app = Flask(__name__)
bot = telebot.TeleBot(BOT_TOKEN)
waiting_complaint = set()

COLOR_CYCLE = ["🟢", "🔵", "🟡", "🩷", "🔴", "🟣"]
BUTTON_TITLES = {
    "btn_first": "First",
    "btn_second": "Second",
    "btn_third": "Third",
    "btn_fourth": "Fourth",
    "btn_fifth": "Fifth",
    "btn_sixth": "Sixth",
    "btn_seventh": "Seventh",
    "how_to_use": "How to Use",
    "how_to_complain": "How to Complain",
}
active_colors = {k: random.choice(COLOR_CYCLE) for k in BUTTON_TITLES}


def next_color(current_badge: str) -> str:
    if current_badge in COLOR_CYCLE:
        idx = (COLOR_CYCLE.index(current_badge) + 1) % len(COLOR_CYCLE)
        return COLOR_CYCLE[idx]
    return random.choice(COLOR_CYCLE)


def strip_md(text: str) -> str:
    return text.replace("*", "").replace("_", "").replace("`", "")


def safe_send(chat_id: int, text: str, reply_markup=None):
    try:
        return bot.send_message(chat_id, text, reply_markup=reply_markup, parse_mode=None)
    except Exception:
        return bot.send_message(chat_id, strip_md(text), reply_markup=reply_markup, parse_mode=None)


def safe_reply(message, text: str):
    try:
        return bot.reply_to(message, text, parse_mode=None)
    except Exception:
        return bot.reply_to(message, strip_md(text), parse_mode=None)


def get_start_buttons():
    markup = types.InlineKeyboardMarkup()
    for cb in [
        "btn_first",
        "btn_second",
        "btn_third",
        "btn_fourth",
        "btn_fifth",
        "btn_sixth",
        "btn_seventh",
    ]:
        badge = active_colors.get(cb, "🔵")
        markup.row(types.InlineKeyboardButton(f"{badge} {BUTTON_TITLES[cb]}", callback_data=cb))

    markup.row(
        types.InlineKeyboardButton(
            f"{active_colors.get('how_to_use', '🟢')} {BUTTON_TITLES['how_to_use']}",
            callback_data="how_to_use",
        ),
        types.InlineKeyboardButton(
            f"{active_colors.get('how_to_complain', '🔴')} {BUTTON_TITLES['how_to_complain']}",
            callback_data="how_to_complain",
        ),
    )
    return markup


START_TEXT = (
    "👋 Welcome!\n\n"
    "Neeche diye gaye buttons mein se apna option chunein.\n"
    "Button dabane par uska color badge bhi live change hoga."
)

HOW_TO_USE_TEXT = (
    "📌 How to Use\n\n"
    "1. /start bhejein aur First se Seventh tak koi bhi button dabayein.\n"
    "2. Har button ka apna option/action open hoga aur button color update hoga.\n"
    "3. Admin Panel ke liye /login.php ya /admin.php link open karke login karein."
)

HOW_TO_COMPLAIN_TEXT = (
    "🆘 How to Complain\n\n"
    "Apni complaint abhi yahan message mein likh kar bhejein.\n"
    "Hamara AI Assistant aapki complaint samajh kar turant reply dega aur admin tak bhej dega."
)


def handle_complaint_with_ai(complaint_text: str, user_name: str, user_id: int):
    fallback_user = (
        "⚠️ AI Key Not Active Yet\n\n"
        "Aapki complaint admin ko bhej di gayi hai. Live AI reply ke liye Render par FIREWORKS_API_KEY set karein."
    )
    fallback_admin = f"• User: {user_name} ({user_id})\n• Summary: {complaint_text[:250]}"

    if not FIREWORKS_API_KEY:
        print("Fireworks AI warning: FIREWORKS_API_KEY is missing.")
        return fallback_user, fallback_admin

    prompt = (
        "You are a polite support AI for a Telegram bot and PHP admin panel.\n"
        "User complaint:\n"
        f"\"{complaint_text}\"\n\n"
        "Reply in plain Hinglish without markdown symbols (*, _, `) in TWO parts separated by ---ADMIN---:\n"
        "Part 1: Empathetic reply + quick helpful next step for the user.\n"
        "Part 2: Short 3-line admin brief (Category, Priority, Action Needed)."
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
        if not res.ok:
            print(f"Fireworks AI HTTP {res.status_code}: {res.text[:400]}")
            return fallback_user, fallback_admin

        raw = strip_md((res.json()["choices"][0]["message"]["content"] or "").strip())
        if "---ADMIN---" in raw:
            u_part, a_part = raw.split("---ADMIN---", 1)
            return f"🤖 AI Support Reply:\n\n{u_part.strip()}", a_part.strip()
        if raw:
            return f"🤖 AI Support Reply:\n\n{raw}", fallback_admin
    except Exception as e:
        print("Fireworks AI error:", e)

    return fallback_user, fallback_admin


@bot.message_handler(commands=["start"])
def cmd_start(message):
    waiting_complaint.discard(message.chat.id)
    safe_send(message.chat.id, START_TEXT, reply_markup=get_start_buttons())


@bot.message_handler(commands=["complain"])
def cmd_complain(message):
    waiting_complaint.add(message.chat.id)
    safe_send(message.chat.id, HOW_TO_COMPLAIN_TEXT)


@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    data = call.data
    chat_id = call.message.chat.id

    if data in active_colors:
        active_colors[data] = next_color(active_colors[data])
        try:
            bot.edit_message_reply_markup(
                chat_id=chat_id,
                message_id=call.message.message_id,
                reply_markup=get_start_buttons(),
            )
        except Exception as e:
            print("Button color update note:", e)

    try:
        bot.answer_callback_query(call.id, text=f"Color: {active_colors.get(data, '🔵')}")
    except Exception:
        pass

    replies = {
        "btn_first": "✅ First button selected.",
        "btn_second": "✅ Second button selected.",
        "btn_third": "✅ Third button selected.",
        "btn_fourth": "✅ Fourth button selected.",
        "btn_fifth": "✅ Fifth button selected.",
        "btn_sixth": "✅ Sixth button selected.",
        "btn_seventh": "✅ Seventh button selected.",
    }

    if data in replies:
        extra = f"\n🔗 Login: {PANEL_URL}/login.php" if PANEL_URL else ""
        safe_send(chat_id, replies[data] + extra)
    elif data == "how_to_use":
        safe_send(chat_id, HOW_TO_USE_TEXT)
    elif data == "how_to_complain":
        waiting_complaint.add(chat_id)
        safe_send(chat_id, HOW_TO_COMPLAIN_TEXT)


@bot.message_handler(func=lambda m: True, content_types=["text", "photo", "video", "document"])
def handle_messages(message):
    chat_id = message.chat.id
    user = message.from_user
    uname = f"@{user.username}" if user.username else "No username"
    full_name = strip_md(user.first_name or "User")

    if chat_id in waiting_complaint:
        waiting_complaint.discard(chat_id)
        clean_text = strip_md((message.text or message.caption or "[Media Complaint]").strip())
        user_reply, admin_summary = handle_complaint_with_ai(clean_text, full_name, user.id)

        alert = (
            "🚨 New AI Complaint\n"
            f"👤 Name: {full_name}\n"
            f"🔗 User: {uname}\n"
            f"🆔 ID: {user.id}\n\n"
            f"📝 Complaint:\n{clean_text}\n\n"
            f"🧠 AI Brief:\n{admin_summary}"
        )
        try:
            safe_send(ADMIN_CHAT_ID, alert)
            if message.content_type in ["photo", "video", "document"]:
                bot.forward_message(ADMIN_CHAT_ID, chat_id, message.message_id)
            safe_reply(message, user_reply)
        except Exception as e:
            safe_reply(message, f"❌ Error: {e}")
        return

    safe_reply(message, "Menu ke liye /start bhejein ya complaint ke liye How to Complain button dabayein.")


@app.route("/")
def home():
    return jsonify({
        "status": "online",
        "service": "Telegram Bot Worker",
        "panel_url": PANEL_URL or f"http://localhost:{PUBLIC_PORT}/login.php",
        "ai_enabled": bool(FIREWORKS_API_KEY),
    })


@app.route("/health")
def health():
    return "OK", 200


def run_bot_polling():
    try:
        bot.delete_webhook(drop_pending_updates=False)
    except Exception as e:
        print("Webhook note:", e)

    while True:
        try:
            bot.infinity_polling(skip_pending=True, timeout=20, long_polling_timeout=20)
        except Exception as e:
            print("Polling retry:", e)
            time.sleep(5)


def keep_alive_loop():
    target = f"{PANEL_URL}/login.php" if PANEL_URL else f"http://127.0.0.1:{BOT_WEB_PORT}/health"
    time.sleep(15)
    while True:
        try:
            requests.get(target, timeout=10)
        except Exception as e:
            print("Keep-alive ping note:", e)
        time.sleep(240)


if __name__ == "__main__":
    threading.Thread(target=run_bot_polling, daemon=True).start()
    threading.Thread(target=keep_alive_loop, daemon=True).start()
    app.run(host="127.0.0.1", port=BOT_WEB_PORT, debug=False)
