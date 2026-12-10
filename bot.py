import os
import time
import telebot
import mysql.connector

BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_TELEGRAM_BOT_TOKEN")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "root")
DB_PASS = os.getenv("DB_PASS", "")
DB_NAME = os.getenv("DB_NAME", "kushal_media_db")
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./upload")

os.makedirs(UPLOAD_DIR, exist_ok=True)
bot = telebot.TeleBot(BOT_TOKEN)


def get_db():
    return mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASS,
        database=DB_NAME,
        autocommit=True,
    )


def save_user(msg):
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            """
            INSERT IGNORE INTO bot_users (id, username, first_name)
            VALUES (%s, %s, %s)
            """,
            (msg.from_user.id, msg.from_user.username or "", msg.from_user.first_name or ""),
        )
        cur.close()
        conn.close()
    except Exception as e:
        print("DB user error:", e)


def save_media_record(title: str, media_type: str, filename: str):
    rel_path = f"upload/{filename}"
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO media_items (title, media_type, file_path, source)
        VALUES (%s, %s, %s, 'bot')
        """,
        (title, media_type, rel_path),
    )
    cur.close()
    conn.close()


@bot.message_handler(commands=["start"])
def cmd_start(message):
    save_user(message)
    bot.reply_to(
        message,
        "Namaste! Mujhe koi Photo ya Video bhejo — main use `upload/` aur database mein save kar dunga.\n"
        "Command: /latest se latest media dekho.",
    )


@bot.message_handler(commands=["latest"])
def cmd_latest(message):
    save_user(message)
    try:
        conn = get_db()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT title, media_type, file_path FROM media_items ORDER BY id DESC LIMIT 5")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        if not rows:
            bot.reply_to(message, "Abhi koi media upload nahi hai.")
            return
        text = "📌 Latest Media:\n\n" + "\n".join(
            f"• [{r['media_type'].upper()}] {r['title']} ({r['file_path']})" for r in rows
        )
        bot.reply_to(message, text)
    except Exception as e:
        bot.reply_to(message, f"Error: {e}")


@bot.message_handler(content_types=["photo"])
def handle_photo(message):
    save_user(message)
    try:
        file_info = bot.get_file(message.photo[-1].file_id)
        downloaded = bot.download_file(file_info.file_path)
        fname = f"photo_{int(time.time())}_{message.message_id}.jpg"
        full_path = os.path.join(UPLOAD_DIR, fname)
        with open(full_path, "wb") as f:
            f.write(downloaded)
        caption = (message.caption or "Telegram Photo").strip()
        save_media_record(caption, "photo", fname)
        bot.reply_to(message, f"✅ Photo save ho gayi: `{fname}`", parse_mode="Markdown")
    except Exception as e:
        bot.reply_to(message, f"❌ Photo save error: {e}")


@bot.message_handler(content_types=["video"])
def handle_video(message):
    save_user(message)
    try:
        file_info = bot.get_file(message.video.file_id)
        downloaded = bot.download_file(file_info.file_path)
        fname = f"video_{int(time.time())}_{message.message_id}.mp4"
        full_path = os.path.join(UPLOAD_DIR, fname)
        with open(full_path, "wb") as f:
            f.write(downloaded)
        caption = (message.caption or "Telegram Video").strip()
        save_media_record(caption, "video", fname)
        bot.reply_to(message, f"✅ Video save ho gayi: `{fname}`", parse_mode="Markdown")
    except Exception as e:
        bot.reply_to(message, f"❌ Video save error: {e}")


if __name__ == "__main__":
    print("Bot running...")
    bot.infinity_polling(skip_pending=True)
