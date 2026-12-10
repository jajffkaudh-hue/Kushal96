import os
import telebot
from telebot import types

BOT_TOKEN = os.getenv("BOT_TOKEN", "9197292396:AAHT6uU8WCNF47Wmxx8POXUE9V1ZqUyGsCQ")
ADMIN_CHAT_ID = int(os.getenv("ADMIN_CHAT_ID", "9154278073"))

bot = telebot.TeleBot(BOT_TOKEN)
waiting_complaint = set()


def get_start_buttons():
    markup = types.InlineKeyboardMarkup(row_width=2)
    b1 = types.InlineKeyboardButton("1️⃣ Button 1", callback_data="btn_1")
    b2 = types.InlineKeyboardButton("2️⃣ Button 2", callback_data="btn_2")
    b3 = types.InlineKeyboardButton("3️⃣ Button 3", callback_data="btn_3")
    b4 = types.InlineKeyboardButton("4️⃣ Button 4", callback_data="btn_4")
    b5 = types.InlineKeyboardButton("5️⃣ Button 5", callback_data="btn_5")
    b6 = types.InlineKeyboardButton("6️⃣ Button 6", callback_data="btn_6")
    b7 = types.InlineKeyboardButton("7️⃣ Button 7", callback_data="btn_7")

    markup.add(b1, b2)
    markup.add(b3, b4)
    markup.add(b5, b6)
    markup.add(b7)
    return markup


START_CAPTION = (
    "👋 Welcome! Neeche se koi bhi button chunein:\n\n"
    "📌 *How to Use*\n"
    "1. Neeche diye gaye 7 buttons mein se option chunein.\n"
    "2. Har button ka apna feature/action chalega.\n"
    "3. Kisi bhi waqt dobara menu ke liye /start bhejein.\n\n"
    "🆘 *How to Complain*\n"
    "• Agar koi issue ya complaint ho toh pehle /complain likhein (ya button/message se apni problem detail mein likhein).\n"
    "• Aapki complaint seedha admin ke paas bhej di jayegi."
)


@bot.message_handler(commands=["start"])
def cmd_start(message):
    waiting_complaint.discard(message.chat.id)
    bot.send_message(
        message.chat.id,
        START_CAPTION,
        reply_markup=get_start_buttons(),
        parse_mode="Markdown",
    )


@bot.message_handler(commands=["complain"])
def cmd_complain(message):
    waiting_complaint.add(message.chat.id)
    bot.reply_to(
        message,
        "✍️ Apni complaint likh kar bhejein. Main aapki complaint admin tak pahuncha dunga.",
    )


@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    data = call.data
    bot.answer_callback_query(call.id)

    messages = {
        "btn_1": "✅ Aapne Button 1 dabaya hai. (Yahan apna feature/link set kar sakte hain)",
        "btn_2": "✅ Aapne Button 2 dabaya hai.",
        "btn_3": "✅ Aapne Button 3 dabaya hai.",
        "btn_4": "✅ Aapne Button 4 dabaya hai.",
        "btn_5": "✅ Aapne Button 5 dabaya hai.",
        "btn_6": "✅ Aapne Button 6 dabaya hai.",
        "btn_7": "✅ Aapne Button 7 dabaya hai.",
    }
    reply_text = messages.get(data, "Option selected.")
    bot.send_message(call.message.chat.id, reply_text)


@bot.message_handler(func=lambda m: True, content_types=["text", "photo", "video", "document"])
def handle_messages(message):
    chat_id = message.chat.id
    user = message.from_user
    uname = f"@{user.username}" if user.username else "No username"

    if chat_id in waiting_complaint:
        waiting_complaint.discard(chat_id)
        complaint_body = message.text or message.caption or "[Media Complaint]"
        admin_alert = (
            "🚨 *New Complaint Aayi Hai!*\n"
            f"👤 Name: {user.first_name or ''}\n"
            f"🔗 User: {uname}\n"
            f"🆔 ID: `{user.id}`\n\n"
            f"📝 *Complaint:*\n{complaint_body}"
        )
        try:
            bot.send_message(ADMIN_CHAT_ID, admin_alert, parse_mode="Markdown")
            if message.content_type in ["photo", "video", "document"]:
                bot.forward_message(ADMIN_CHAT_ID, chat_id, message.message_id)
            bot.reply_to(message, "✅ Aapki complaint admin ko bhej di gayi hai!")
        except Exception as e:
            bot.reply_to(message, f"❌ Complaint bhejne mein error aaya: {e}")
        return

    bot.reply_to(
        message,
        "Menu dekhne ke liye /start bhejein ya complaint ke liye /complain likhein.",
    )


if __name__ == "__main__":
    print("Bot running...")
    bot.infinity_polling(skip_pending=True)
