import os
import logging
import threading
from http.server import BaseHTTPRequestHandler, ThreadHTTPServer
import mysql.connector
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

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
    "welcome_text": "<b>Welcome!</b>\nNeeche se apna button chuniye:",
    "how_to_buy_text": "<b>How to Buy:</b>\nApna plan chunein aur payment complete karein.",
    "complaint_text": "<b>Complaint:</b>\nApni problem ya complaint message yahan bhejein.",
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


class StatusHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Bot Service Status</title>
<style>
  body {{
    margin: 0; min-height: 100vh; display: grid; place-items: center;
    font-family: system-ui, sans-serif; background: #070913; color: #f8fafc;
  }}
  .box {{
    max-width: 440px; padding: 28px; border-radius: 18px; text-align: center;
    background: #0f172a; border: 1px solid rgba(255,255,255,0.12);
  }}
  a.btn {{
    display: inline-block; margin-top: 16px; padding: 12px 20px; border-radius: 10px;
    text-decoration: none; font-weight: 700; color: #070913;
    background: linear-gradient(90deg, #ffd600, #ff2e93, #00e5ff);
  }}
  p {{ color: #94a3b8; font-size: 0.92rem; }}
</style>
</head>
<body>
  <div class="box">
    <h2>Telegram Bot is Running</h2>
    <p>Web service active on Render. Admin panel open karne ke liye neeche click karein:</p>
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
    server = ThreadHTTPServer(("0.0.0.0", WEB_PORT), StatusHandler)
    logger.info(f"Web server listening on port {WEB_PORT}")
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
        logger.warning(f"DB fallback used: {e}")
        return DEFAULT_SETTINGS, DEFAULT_BUTTONS


def make_btn(btn):
    text = f"{btn['badge_emoji']} {btn['label']}".strip()
    if btn["action_type"] == "url" and btn["action_value"].startswith(("http://", "https://")):
        return InlineKeyboardButton(text=text, url=btn["action_value"])
    return InlineKeyboardButton(text=text, callback_data=btn["action_value"] or f"slot_{btn['slot_order']}")


def build_keyboard(buttons):
    top_buttons = [b for b in buttons if b["section"] == "top"][:7]
    left_buttons = [b for b in buttons if b["section"] == "bottom_left"]
    right_buttons = [b for b in buttons if b["section"] == "bottom_right"]

    rows = []
    first_six = top_buttons[:6]
    for i in range(0, len(first_six), 2):
        pair = [make_btn(b) for b in first_six[i:i + 2]]
        rows.append(pair)

    if len(top_buttons) >= 7:
        rows.append([make_btn(top_buttons[6])])

    bottom_row = []
    if left_buttons:
        bottom_row.append(make_btn(left_buttons[0]))
    if right_buttons:
        bottom_row.append(make_btn(right_buttons[0]))
    if bottom_row:
        rows.append(bottom_row)

    return InlineKeyboardMarkup(rows)


async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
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
            logger.warning(f"Photo send failed, sending text instead: {e}")

    await update.message.reply_text(
        text=caption,
        parse_mode="HTML",
        reply_markup=keyboard,
    )


async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    settings, _ = get_panel_data()

    if data == "how_to_buy":
        await query.message.reply_text(settings.get("how_to_buy_text", ""), parse_mode="HTML")
    elif data == "complaint":
        context.user_data["awaiting_complaint"] = True
        await query.message.reply_text(settings.get("complaint_text", ""), parse_mode="HTML")
    else:
        await query.message.reply_text(f"Selected: <b>{data}</b>", parse_mode="HTML")


async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("awaiting_complaint"):
        context.user_data["awaiting_complaint"] = False
        user = update.effective_user
        text = update.message.text or "(Non-text message)"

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


def main():
    threading.Thread(target=start_web_server, daemon=True).start()
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CallbackQueryHandler(callback_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))
    logger.info("Bot is running...")
    app.run_polling(stop_signals=None)


if __name__ == "__main__":
    main()
