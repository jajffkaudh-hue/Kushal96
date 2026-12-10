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

PANEL_URL = (
    os.getenv("PANEL_URL", "").strip().rstrip("/")
    or os.getenv("RENDER_EXTERNAL_URL", "").strip().rstrip("/")
    or f"http://localhost:{PORT}"
)

app = Flask(__name__)
bot = telebot.TeleBot(BOT_TOKEN)
waiting_complaint = set()

# Matches first screenshot color feel: Green (success), Blue (primary), Red (danger)
COLOR_MODES = [
    ("🟢", "success"),
    ("🔵", "primary"),
    ("🔴", "danger"),
]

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

# Initial layout matching your second screenshot
button_styles = {
    "btn_first": 0,       # Green
    "btn_second": 1,      # Blue
    "btn_third": 2,       # Red
    "btn_fourth": 0,      # Green
    "btn_fifth": 1,       # Blue
    "btn_sixth": 2,       # Red
    "btn_seventh": 0,     # Green
    "how_to_use": 1,      # Blue
    "how_to_complain": 2, # Red
}


def cycle_style(cb_key: str) -> tuple[str, str]:
    idx = (button_styles.get(cb_key, 0) + 1) % len(COLOR_MODES)
    button_styles[cb_key] = idx
    return COLOR_MODES[idx]


def make_btn(cb_key: str) -> dict:
    emoji, style_name = COLOR_MODES[button_styles.get(cb_key, 0)]
    label = BUTTON_TITLES[cb_key]
    return {
        "text": f"{emoji} {label}",
        "callback_data": cb_key,
        "style": style_name,
    }


def get_start_markup_dict() -> dict:
    rows = [[make_btn(k)] for k in [
        "btn_first",
        "btn_second",
        "btn_third",
        "btn_fourth",
        "btn_fifth",
        "btn_sixth",
        "btn_seventh",
    ]]
    rows.append([make_btn("how_to_use"), make_btn("how_to_complain")])
    return {"inline_keyboard": rows}


def tg_api(method: str, payload: dict):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/{method}"
    res = requests.post(url, json=payload, timeout=20)
    data = res.json()
    # Fallback if Telegram server rejects custom 'style' field on buttons
    if not data.get("ok") and "reply_markup" in payload:
        cleaned_rows = []
        for row in payload["reply_markup"].get("inline_keyboard", []):
            cleaned_rows.append([
                {"text": b["text"], "callback_data": b["callback_data"]}
                for b in row
            ])
        fallback_payload = dict(payload)
        fallback_payload["reply_markup"] = {"inline_keyboard": cleaned_rows}
        res = requests.post(url, json=fallback_payload, timeout=20)
        data = res.json()
    return data


def safe_send(chat_id: int, text: str, reply_markup_dict=None):
    payload = {"chat_id": chat_id, "text": text}
    if reply_markup_dict is not None:
        payload["reply_markup"] = reply_markup_dict
    return tg_api("sendMessage", payload)


def safe_reply(message, text: str):
    return tg_api("sendMessage", {
        "chat_id": message.chat.id,
        "text": text,
        "reply_to_message_id": message.message_id,
    })


START_TEXT = (
    "👋 Welcome!\n\n"
    "Neeche diye gaye buttons mein se apna option chunein.\n"
    "Button dabane par uska color change hoga."
)

HOW_TO_USE_TEXT = (
    "📌 How to Use\n\n"
    "1. /start bhejein aur First se Seventh tak koi bhi button dabayein.\n"
    "2. Button dabane par color change hoga aur option/link milega.\n"
    "3. Complaint bhejne ke liye How to Complain dabayein."
)

HOW_TO_COMPLAIN_TEXT = (
    "📩 How to Complain\n\n"
    "Apni complaint abhi yahan message, photo, video ya file mein likh kar bhejein.\n"
    "Aapki complaint seedha admin ko bhej di jayegi."
)


@bot.message_handler(commands=["start"])
def cmd_start(message):
    waiting_complaint.discard(message.chat.id)
    safe_send(message.chat.id, START_TEXT, reply_markup_dict=get_start_markup_dict())


@bot.message_handler(commands=["admin"])
def cmd_admin(message):
    if message.from_user.id != ADMIN_CHAT_ID:
        safe_reply(message, "⛔ Ye command sirf admin ke liye hai.")
        return
    safe_send(
        message.chat.id,
        f"🛠️ Admin Access\n\n🔗 Link: {PANEL_URL}\n🆔 Admin ID: {ADMIN_CHAT_ID}",
    )


@bot.message_handler(commands=["complain"])
def cmd_complain(message):
    waiting_complaint.add(message.chat.id)
    safe_send(message.chat.id, HOW_TO_COMPLAIN_TEXT)


@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    data = call.data
    chat_id = call.message.chat.id

    new_emoji, new_style = ("🔵", "primary")
    if data in button_styles:
        new_emoji, new_style = cycle_style(data)
        tg_api("editMessageReplyMarkup", {
            "chat_id": chat_id,
            "message_id": call.message.message_id,
            "reply_markup": get_start_markup_dict(),
        })

    try:
        bot.answer_callback_query(call.id, text=f"{new_emoji} {new_style}")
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
