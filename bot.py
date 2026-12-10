import os
import time
import random
import subprocess
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import requests
import telebot
from telebot import types

# ================= CONFIG =================
BOT_TOKEN = os.getenv("BOT_TOKEN", "9197292396:AAHT6uU8WCNF47Wmxx8POXUE9V1ZqUyGsCQ")
ADMIN_CHAT_ID = int(os.getenv("ADMIN_CHAT_ID", "9154278073"))
PANEL_URL = os.getenv("PANEL_URL", "").strip().rstrip("/")
PORT = int(os.getenv("PORT", "10000"))
PHP_INTERNAL_PORT = int(os.getenv("PHP_INTERNAL_PORT", "8080"))

FIREWORKS_API_KEY = os.getenv("FIREWORKS_API_KEY", "").strip()
FIREWORKS_MODEL = os.getenv("FIREWORKS_MODEL", "accounts/fireworks/models/gpt-oss-20b").strip()
FIREWORKS_URL = "https://api.fireworks.ai/inference/v1/chat/completions"

bot = telebot.TeleBot(BOT_TOKEN)
waiting_complaint = set()

# Button styles (green="success", pink/red="danger", blue="primary")
BUTTON_STYLES = ["success", "danger", "primary"]


def make_random_button(text: str, callback_data: str):
    chosen_style = random.choice(BUTTON_STYLES)
    try:
        return types.InlineKeyboardButton(text, callback_data=callback_data, style=chosen_style)
    except TypeError:
        btn = types.InlineKeyboardButton(text, callback_data=callback_data)
        try:
            setattr(btn, "style", chosen_style)
        except Exception:
            pass
        return btn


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
        markup.row(make_random_button(label, cb))

    markup.row(
        make_random_button("How to Use", "how_to_use"),
        make_random_button("How to Complain", "how_to_complain"),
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
    "3. Admin Panel ke liye web link open karke login karein."
)

HOW_TO_COMPLAIN_TEXT = (
    "🆘 *How to Complain*\n\n"
    "Apni complaint abhi yahan message mein likh kar bhejein.\n"
    "Hamara *AI Assistant* aapki complaint samajh kar turant reply dega aur admin tak bhej dega."
)


# ================= AI COMPLAINT HANDLER =================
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


# ================= TELEGRAM BOT HANDLERS =================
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
        extra = f"\n🔗 Panel: {PANEL_URL}/admin.php" if PANEL_URL else ""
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


# ================= RENDER PORT + PHP PROXY SERVER =================
def run_php_worker():
    while True:
        try:
            proc = subprocess.Popen(
                ["php", "-S", f"127.0.0.1:{PHP_INTERNAL_PORT}", "-t", "."],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            proc.wait()
        except Exception as e:
            print("PHP worker note:", e)
        time.sleep(2)


class RenderBridgeHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def _proxy_or_status(self, method: str):
        target_path = self.path if self.path != "/" else "/admin.php"
        php_url = f"http://127.0.0.1:{PHP_INTERNAL_PORT}{urllib.parse.quote(target_path, safe='/?=&')}"

        length = int(self.headers.get("Content-Length", "0") or "0")
        body = self.rfile.read(length) if length > 0 else None

        forward_headers = {}
        for h_name in ("Cookie", "Content-Type", "User-Agent"):
            val = self.headers.get(h_name)
            if val:
                forward_headers[h_name] = val

        try:
            resp = requests.request(
                method=method,
                url=php_url,
                data=body,
                headers=forward_headers,
                allow_redirects=False,
                timeout=10,
            )
            self.send_response(resp.status_code)
            for k, v in resp.headers.items():
                lk = k.lower()
                if lk in ("content-type", "location", "set-cookie"):
                    self.send_header(k, v)
            content = resp.content
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
        except Exception:
            host = self.headers.get("Host", f"localhost:{PORT}")
            scheme = "https" if "onrender.com" in host else "http"
            link = PANEL_URL or f"{scheme}://{host}"
            html = (
                f"<html><body style='background:#070b14;color:#e2e8f0;font-family:sans-serif;padding:24px;'>"
                f"<h3>Service Running</h3>"
                f"<p>Admin Panel Link: <a style='color:#60a5fa;' href='{link}/admin.php'>{link}/admin.php</a></p>"
                f"</body></html>"
            ).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)

    def do_GET(self):
        self._proxy_or_status("GET")

    def do_POST(self):
        self._proxy_or_status("POST")

    def do_HEAD(self):
        self._proxy_or_status("HEAD")


def start_port_server():
    server = ThreadingHTTPServer(("0.0.0.0", PORT), RenderBridgeHandler)
    print(f"Listening on 0.0.0.0:{PORT}")
    server.serve_forever()


def run_bot_loop():
    try:
        bot.delete_webhook(drop_pending_updates=False)
    except Exception as e:
        print("Webhook note:", e)

    while True:
        try:
            bot.infinity_polling(skip_pending=True, timeout=20, long_polling_timeout=20)
        except Exception as e:
            print("Bot polling retry:", e)
            time.sleep(5)


if __name__ == "__main__":
    threading.Thread(target=run_php_worker, daemon=True).start()
    threading.Thread(target=run_bot_loop, daemon=True).start()
    start_port_server()
