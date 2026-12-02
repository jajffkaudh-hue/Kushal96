import os
import logging
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from socketserver import ThreadingMixIn
import mysql.connector
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# Configuration (Environment variables with fallback defaults)
BOT_TOKEN = os.getenv("BOT_TOKEN", "9197292396:AAHT6uU8WCNF47Wmxx8POXUE9V1ZqUyGsCQ")
ADMIN_CHAT_ID = int(os.getenv("ADMIN_CHAT_ID", "9154278073"))
ADMIN_PANEL_URL = os.getenv("ADMIN_PANEL_URL", "https://your-vps-domain.com/admin/login.php")
WEB_PORT = int(os.getenv("PORT", "10000"))

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "bot_panel"),
    "port": int(os.getenv("DB_PORT", "3306")),
}

DEFAULT_SETTINGS = {
    "start_photo_url": "https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?w=1200",
    "welcome_text": "<b>Welcome to Official Bot!</b>\n\nNeeche diye gaye options mein se apna button chuniye:",
    "how_to_buy_text": "<b>How to Buy:</b>\n1. Apna plan ya item select karein.\n2. Payment complete karke screenshot bhejein.\n3. Admin confirmation ke baad service active ho jayegi.",
    "complaint_text": "<b>Complaint / Support:</b>\nApni complaint ya order details yahan likh kar bhejein. Admin team ko turant message mil jayega.",
}

DEFAULT_BUTTONS = [
    {"slot_order": 1, "section": "top", "badge_emoji": "🟨", "label": "Button 1", "action_type": "callback", "action_value": "btn_1"},
    {"slot_order": 2, "section": "top", "badge_emoji": "🟦", "label": "Button 2", "action_type": "callback", "action_value": "btn_2"},
    {"slot_order": 3, "section": "top", "badge_emoji": "🟪", "label": "Button 3", "action_type": "callback", "action_value": "btn_3"},
    {"slot_order": 4, "section": "top", "badge_emoji": "🟨", "label": "Button 4", "action_type": "callback", "action_value": "btn_4"},
    {"slot_order": 5, "section": "top", "badge_emoji": "🟦", "label": "Button 5", "action_type": "callback", "action_value": "btn_5"},
    {"slot_order": 6, "section": "top", "badge_emoji": "🟪", "label": "Button 6", "action_type": "callback", "action_value": "btn_6"},
    {"slot_order": 7, "section": "top", "badge_emoji": "🟩", "label": "Button 7", "action_type": "callback", "action_value": "btn_7"},
    {"slot_order": 8, "section": "bottom_left", "badge_emoji": "🛒", "label": "How to Buy", "action_type": "callback", "action_value": "how_to_buy"},
    {"slot_order": 9, "section": "bottom_right", "badge_emoji": "📩", "label": "Complaint", "action_type": "callback", "action_value": "complaint"},
]


class ThreadedHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True


class StatusHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Telegram Bot — Web Service</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, -apple-system, sans-serif; }}
  body {{
    min-height: 100vh;
    display: grid;
    place-items: center;
    background: radial-gradient(circle at 20% 20%, #ff2e932b, transparent 40%),
                radial-gradient(circle at 80% 80%, #00e5ff2b, transparent 40%),
                #070913;
    color: #f8fafc;
    padding: 20px;
  }}
  .card {{
    width: 100%;
    max-width: 440px;
    padding: 32px 26px;
    border-radius: 22px;
    text-align: center;
    background: rgba(15, 23, 42, 0.85);
    border: 1px solid rgba(255, 255, 255, 0.14);
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.5);
  }}
  .status {{
    display: inline-block;
    padding: 5px 12px;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 700;
    background: rgba(16, 185, 129, 0.18);
    color: #6ee7b7;
    border: 1px solid rgba(16, 185, 129, 0.4);
    margin-bottom: 14px;
  }}
  h1 {{ font-size: 1.45rem; margin-bottom: 10px; }}
  p {{ color: #94a3b8; font-size: 0.92rem; line-height: 1.5; margin-bottom: 22px; }}
  a.btn {{
    display: inline-block;
    width: 100%;
    padding: 13px 20px;
    border-radius: 12px;
    text-decoration: none;
    font-weight: 800;
    color: #070913;
    background: linear-gradient(90deg, #ffd600, #ff2e93, #00e5ff);
  }}
</style>
</head>
<body>
  <div class="card">
    <div class="status">BOT ONLINE</div>
    <h1>Telegram Bot Service</h1>
    <p>Web service successfully running hai. Bot settings, photo aur buttons control karne ke liye Admin Panel kholein:</p>
    <a class="btn" href="{ADMIN_PANEL_URL}" target="_blank" rel="noopener noreferrer">Open Admin Panel</a>
  </div>
</body>
</html>""".encode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(html)))
        self.end_headers()
        self.wfile.write(html)

    def log_message(self, format, *args):
        return


def start_web_server():
    server = ThreadedHTTPServer(("0.0.0.0", WEB_PORT), StatusHandler)
    logger.info(f"Web service listening on port {WEB_PORT}")
    server.serve_forever()


def get_panel_data():
    try:
        conn = mysql.connector.connect(**DB_CONFIG, connection_timeout=5)
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT * FROM bot_settings WHERE id = 1")
        settings_row = cursor.fetchone() or DEFAULT_SETTINGS

        cursor.execute("SELECT * FROM bot_buttons ORDER BY slot_order ASC")
        buttons_rows = cursor.fetchall() or DEFAULT_BUTTONS

        cursor.close()
        conn.close()
        return settings_row, buttons_rows
    except Exception as e:
        logger.warning(f"Database unavailable, using defaults: {e}")
        return DEFAULT_SETTINGS, DEFAULT_BUTTONS


def make_btn(btn):
    badge = (btn.get("badge_emoji") or "").strip()
    label = (btn.get("label") or "Button").strip()
    text = f"{badge} {label}".strip()

    action_type = btn.get("action_type", "callback")
    action_value = (btn.get("action_value") or "").strip()

    if action_type == "url" and action_value.startswith(("http://", "https://")):
        return InlineKeyboardButton(text=text, url=action_value)

    callback_data = action_value if action_value else f"slot_{btn.get('slot_order', 0)}"
    return InlineKeyboardButton(text=text, callback_data=callback_data[:64])


def build_keyboard(buttons):
    top_buttons = [b for b in buttons if b.get("section") == "top"][:7]
    left_buttons = [b for b in buttons if b.get("section") == "bottom_left"]
    right_buttons = [b for b in buttons if b.get("section") == "bottom_right"]

    rows = []

    # First 6 buttons in 2x3 grid
    first_six = top_buttons[:6]
    for i in range(0, len(first_six), 2):
        rows.append([make_btn(b) for b in first_six[i : i + 2]])

    # 7th button in its own row
    if len(top_buttons) >= 7:
        rows.append([make_btn(top_buttons[6])])

    # Bottom left & right row (How to Buy & Complaint)
    bottom_row = []
    if left_buttons:
        bottom_row.append(make_btn(left_buttons[0]))
    if right_buttons:
        bottom_row.append(make_btn(right_buttons[0]))
    if bottom_row:
        rows.append(bottom_row)

    return InlineKeyboardMarkup(rows)


async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return

    settings, buttons = get_panel_data()
    keyboard = build_keyboard(buttons)
    photo_url = (settings.get("start_photo_url") or "").strip()
    caption = settings.get("welcome_text") or "Welcome!"

    if photo_url.startswith(("http://", "https://")):
        try:
            await update.message.reply_photo(
                photo=photo_url,
                caption=caption,
                parse_mode="HTML",
                reply_markup=keyboard,
            )
            return
        except Exception as e:
            logger.warning(f"Photo send failed, falling back to text: {e}")

    await update.message.reply_text(
        text=caption,
        parse_mode="HTML",
        reply_markup=keyboard,
    )


async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return

    await query.answer()
    data = query.data or ""
    settings, _ = get_panel_data()

    if data == "how_to_buy":
        await query.message.reply_text(
            settings.get("how_to_buy_text", "How to Buy details."),
            parse_mode="HTML",
        )
    elif data == "complaint":
        context.user_data["awaiting_complaint"] = True
        await query.message.reply_text(
            settings.get("complaint_text", "Apni complaint likh kar bhejein."),
            parse_mode="HTML",
        )
    else:
        await query.message.reply_text(
            f"Aapne select kiya: <b>{data}</b>",
            parse_mode="HTML",
        )


async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return

    if context.user_data.get("awaiting_complaint"):
        context.user_data["awaiting_complaint"] = False
        user = update.effective_user
        text = update.message.text or "(Non-text message)"

        try:
            await context.bot.send_message(
                chat_id=ADMIN_CHAT_ID,
                text=(
                    f"<b>New Complaint Received</b>\n"
                    f"User: {user.full_name} (@{user.username or 'N/A'})\n"
                    f"User ID: <code>{user.id}</code>\n\n"
                    f"Message:\n{text}"
                ),
                parse_mode="HTML",
            )
            await update.message.reply_text("Aapki complaint admin ko bhej di gayi hai. Shukriya!")
        except Exception as e:
            logger.error(f"Failed to forward complaint: {e}")
            await update.message.reply_text("Complaint bhejne mein error aaya, kripya thodi der baad try karein.")


def main():
    web_thread = threading.Thread(target=start_web_server, daemon=True)
    web_thread.start()

    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CallbackQueryHandler(callback_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))

    logger.info("Telegram bot is starting polling...")
    app.run_polling(stop_signals=None)


if __name__ == "__main__":
    main()
