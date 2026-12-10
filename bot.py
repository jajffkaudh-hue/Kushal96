import os
import threading
import time
import random
import html
import requests
import telebot
from telebot import types
from flask import Flask, Response

BOT_TOKEN = os.getenv("BOT_TOKEN", "9197292396:AAHT6uU8WCNF47Wmxx8POXUE9V1ZqUyGsCQ").strip()
ADMIN_CHAT_ID = int(os.getenv("ADMIN_CHAT_ID", "9154278073"))
PORT = int(os.getenv("PORT", "10000"))

# Apna panel / website link yahan env mein set karein (e.g. https://your-panel-link.com)
PANEL_URL = (
    os.getenv("PANEL_URL", "").strip().rstrip("/")
    or os.getenv("RENDER_EXTERNAL_URL", "").strip().rstrip("/")
    or f"http://localhost:{PORT}"
)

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


def safe_send(chat_id: int, text: str, reply_markup=None):
    return bot.send_message(chat_id, text, reply_markup=reply_markup, parse_mode=None)


def safe_reply(message, text: str):
    return bot.reply_to(message, text, parse_mode=None)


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
    "Button dabane par uska color change hoga."
)

HOW_TO_USE_TEXT = (
    "📌 How to Use\n\n"
    "1. /start bhejein aur First se Seventh tak koi bhi button dabayein.\n"
    "2. Button dabane par color badge badlega aur link/option milega.\n"
    "3. Complaint bhejne ke liye How to Complain button dabayein."
)

HOW_TO_COMPLAIN_TEXT = (
    "📩 How to Complain\n\n"
    "Apni complaint abhi yahan message, photo, video ya file mein likh kar bhejein.\n"
    "Aapki complaint seedha admin ko bhej di jayegi."
)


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
        bot.answer_callback_query(call.id, text=f"Color changed: {active_colors.get(data, '🔵')}")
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
        safe_send(chat_id, f"{replies[data]}\n🔗 Link: {PANEL_URL}")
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
    full_name = user.first_name or "User"

    if chat_id in waiting_complaint:
        waiting_complaint.discard(chat_id)
        complaint_body = (message.text or message.caption or "[Media Complaint]").strip()

        admin_msg = (
            "📩 New Complaint\n"
            f"👤 Name: {full_name}\n"
            f"🔗 User: {uname}\n"
            f"🆔 ID: {user.id}\n\n"
            f"📝 Complaint:\n{complaint_body}"
        )
        try:
            safe_send(ADMIN_CHAT_ID, admin_msg)
            if message.content_type in ["photo", "video", "document"]:
                bot.forward_message(ADMIN_CHAT_ID, chat_id, message.message_id)
            safe_reply(message, "✅ Aapki complaint admin ko bhej di gayi hai.")
        except Exception as e:
            safe_reply(message, f"❌ Complaint bhejne mein error aaya: {e}")
        return

    safe_reply(message, "Menu ke liye /start bhejein ya complaint ke liye How to Complain dabayein.")


@app.route("/")
def home():
    safe_url = html.escape(PANEL_URL, quote=True)
    html_page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Bot Web Service</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, sans-serif; }}
  body {{
    min-height: 100vh;
    background: radial-gradient(circle at top, #1d4ed8 0%, #070b14 65%);
    color: #f8fafc;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
  }}
  .box {{
    width: 100%;
    max-width: 440px;
    background: rgba(13, 20, 36, 0.85);
    border: 1px solid rgba(56, 189, 248, 0.35);
    border-radius: 18px;
    padding: 26px;
    text-align: center;
  }}
  h1 {{ font-size: 1.3rem; margin-bottom: 10px; color: #38bdf8; }}
  p {{ font-size: 0.9rem; color: #cbd5e1; margin-bottom: 18px; line-height: 1.45; }}
  .link-box {{
    background: #070b14;
    border: 1px solid #243249;
    padding: 10px 12px;
    border-radius: 10px;
    font-size: 0.82rem;
    color: #facc15;
    word-break: break-all;
    margin-bottom: 16px;
  }}
  a.btn {{
    display: inline-block;
    text-decoration: none;
    background: linear-gradient(90deg, #38bdf8, #facc15);
    color: #070b14;
    font-weight: 800;
    padding: 11px 18px;
    border-radius: 10px;
    font-size: 0.9rem;
  }}
</style>
</head>
<body>
  <div class="box">
    <h1>🤖 Telegram Bot Online</h1>
    <p>Web service active hai. Neeche diye gaye link par click karke apna page/panel open karein.</p>
    <div class="link-box">{safe_url}</div>
    <a class="btn" href="{safe_url}" target="_blank" rel="noopener">Open Link</a>
  </div>
</body>
</html>"""
    return Response(html_page, status=200, mimetype="text/html")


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
    target = f"{PANEL_URL}/health" if PANEL_URL.startswith("http") else f"http://127.0.0.1:{PORT}/health"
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
    app.run(host="0.0.0.0", port=PORT, debug=False)
