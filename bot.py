import os
import telebot
from telebot import types

BOT_TOKEN = os.getenv("BOT_TOKEN", "9197292396:AAHT6uU8WCNF47Wmxx8POXUE9V1ZqUyGsCQ")
ADMIN_CHAT_ID = int(os.getenv("ADMIN_CHAT_ID", "9154278073"))
PANEL_URL = os.getenv("PANEL_URL", "")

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
    "👋 Welcome!\n\n"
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
    "Apni complaint abhi yahan message mein likh kar bhejein (ya photo/video ke saath caption likhein).\n"
    "Aapki complaint seedha admin ke paas bhej di jayegi."
)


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

    if chat_id in waiting_complaint:
        waiting_complaint.discard(chat_id)
        complaint_body = message.text or message.caption or "[Media Complaint]"
        admin_msg = (
            "🚨 *New Complaint*\n"
            f"👤 Name: {user.first_name or ''}\n"
            f"🔗 User: {uname}\n"
            f"🆔 ID: `{user.id}`\n\n"
            f"📝 *Details:*\n{complaint_body}"
        )
        try:
            bot.send_message(ADMIN_CHAT_ID, admin_msg, parse_mode="Markdown")
            if message.content_type in ["photo", "video", "document"]:
                bot.forward_message(ADMIN_CHAT_ID, chat_id, message.message_id)
            bot.reply_to(message, "✅ Aapki complaint admin ko bhej di gayi hai!")
        except Exception as e:
            bot.reply_to(message, f"❌ Complaint bhejne mein error: {e}")
        return

    bot.reply_to(
        message,
        "Menu ke liye /start bhejein ya complaint ke liye *How to Complain* button dabayein.",
        parse_mode="Markdown",
    )


if __name__ == "__main__":
    print("Bot polling started...")
    bot.infinity_polling(skip_pending=True)
