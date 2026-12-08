import asyncio
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import html
import json
import logging
import os
import random
import re
import threading
import time
import urllib.parse
import urllib.request
from telegram import (
    BotCommand,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InputMediaPhoto,
    Update,
)
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

BOT_TOKEN = (
    os.getenv("7759009883")
    or "9025851054:AAH2VFWk_d-p8hOa1rAlQdKnjzXYmp6rF7A"
).strip()
ADMIN_ID = int(os.getenv("ADMIN_ID", "7759009883"))
PORT = int(os.getenv("PORT", "10000"))

RENDER_EXTERNAL_URL = (os.getenv("RENDER_EXTERNAL_URL") or "").strip().rstrip("/")
KEEP_ALIVE_INTERVAL = int(os.getenv("KEEP_ALIVE_INTERVAL", "240"))

UPI_ID = (os.getenv("UPI_ID") or "").strip()
UPI_NAME = (os.getenv("UPI_NAME") or "Kushal Store").strip()
DEFAULT_QR_URL = (os.getenv("QR_CODE_URL") or "").strip()
DEFAULT_DELIVERY_LINK = (os.getenv("DELIVERY_LINK") or "https://t.me/your_channel").strip()

# 4 minutes fallback auto-delete timer (in seconds)
AUTO_DELETE_SECONDS = 240

STATE_FILE = "bot_state.json"

RAW_BASE = "https://raw.githubusercontent.com/jajffkaudh-hue/Kushal96/main/Video"

PHOTO_FILES = [
    "IMG_20261121_204600_168.jpg",
    "IMG_20261121_204603_721.jpg",
    "IMG_20261121_204849_819.jpg",
    "IMG_20261121_204859_639.jpg",
    "IMG_20261121_204931_068.jpg",
    "IMG_20261121_205105_911.jpg",
    "IMG_20261121_205405_922.jpg",
    "IMG_20261121_205428_884.jpg",
    "IMG_20261121_205434_054.jpg",
    "IMG_20261121_205435_772.jpg",
]

PRICES = [150, 180, 199, 249, 299]

BUTTON_STYLES = {
    "primary": "Blue (Primary)",
    "success": "Green (Success)",
    "danger": "Red (Danger)",
    "default": "Default",
}

# All 101 user-provided Telegram Premium Custom Emoji IDs (Parts 1 to 4)
PREMIUM_EMOJI_IDS = [
    # Part 1 (33)
    "6089090515540644835",  # 👑
    "6089316228956952135",  # 🔥
    "6089051044791194782",  # 🌟
    "6086919156169448008",  # 💋
    "6086961431532541662",  # 🤤
    "6089105264458340678",  # ✅
    "6089255747227489442",  # 😍
    "6086628640286578838",  # 🎈
    "6089124067825162031",  # 👋
    "6089381486690047045",  # 🔪
    "6087016531667982161",  # 🚬
    "6089186666973500770",  # 🎶
    "6089212286453421366",  # 🖤
    "6088909942230619591",  # 🖤
    "6089133121616223156",  # 🖤
    "6089417392616642131",  # 🩷
    "6089263813176071139",  # 🩶
    "6089165857856952184",  # 🎵
    "6088973026710263072",  # 😠
    "6088871188740707275",  # 😈
    "6087136984025799555",  # 🩷
    "6088898908459635936",  # 🌟
    "6089173588798083951",  # 🪶
    "6088878198127334191",  # 🪶
    "6089359273119192647",  # 💎
    "6089220751833963193",  # 🌟
    "4956282853882069908",  # ➡️
    "4958689671950369798",  # 🔗
    "4958534696645428119",  # ‼️
    "4956420859771225351",  # 👑
    "4956721670690702265",  # ✔️
    "4956720180337050608",  # 🔽
    "4956582500865410174",  # 👍
    # Part 2 (33)
    "4956371914323920049",  # 🔄
    "4958925899446617075",  # 👍
    "4956232383721374836",  # 📌
    "4958503072801228000",  # 💌
    "4956283708580563433",  # 🌺
    "4956496816267854718",  # 🛍
    "4958719848390591540",  # 🦋
    "4956539525422646612",  # 💕
    "4956601622059813135",  # 🫦
    "6334453656334636625",  # ✅
    "6336742440111707494",  # ☄️
    "6336859529510131253",  # 👑
    "6337067942798170338",  # 👑
    "6336993747238131314",  # 😈
    "6336800052803015714",  # 💰
    "6336962647379940714",  # 💥
    "6334606943717430628",  # 🦆
    "6093698525822981832",  # 🤝
    "6093657680683996711",  # 🎅
    "6095655196958921406",  # ✅
    "6096017524694980154",  # 🎅
    "6073638554649498223",  # 🥰
    "6073292118292436049",  # 😏
    "6073454283372630712",  # 💀
    "6073339809609291217",  # 😘
    "6073512102222369546",  # ❤️
    "6073321555998282076",  # 😯
    "6073329201040070029",  # 🥲
    "5854724316385512963",  # ✔️
    "5983279499372924124",  # ➡️
    "5985574171550160682",  # ⬅️
    "6138480899982890432",  # 🗣️
    "6138812677616570473",  # 👍
    # Part 3 (33)
    "6138670183486591104",  # 🆕
    "6138791155535450401",  # 💯
    "6138530760258228554",  # ✨
    "6138735608723410432",  # 👑
    "6138839061600669940",  # 🌈
    "6138610616585162374",  # 😮
    "6269285159774720688",  # ✔️
    "6269222577806250516",  # 💙
    "6269207970622477644",  # ❤️‍🔥
    "6269085439500490277",  # 👀
    "6269230643754832867",  # 🫦
    "6269176896534091959",  # ⚠️
    "6269115585875939943",  # ⚠️
    "6271492064295260315",  # 🙂
    "6271496672795168606",  # ❤️‍🔥
    "6269489059052133223",  # 🎁
    "6271652704662065458",  # 🎁
    "6269396897643894197",  # 👑
    "6296142934601371497",  # ⬅️
    "6294282359063712308",  # ➡️
    "6296484719508852786",  # ⬆️
    "6296542791761662699",  # ⬇️
    "6294195033788650750",  # ⬅️
    "6296547383081701593",  # ➡️
    "6294154553721886084",  # ⬆️
    "6296035693562958687",  # ⬇️
    "6296410931970708253",  # 👍
    "6296148934670685060",  # 💸
    "6296482030859325649",  # ✅
    "6296368304420295069",  # ✅
    "6296459559590433278",  # ✅
    "6296241937892512535",  # ✅
    "6073328625514451235",  # 👼
    # Part 4 (2)
    "6073542544950563695",  # 👼
]

DEFAULT_PREMIUM_EMOJIS = {
    "sparkle": "6138530760258228554",   # ✨
    "user": "6073638554649498223",      # 🥰
    "globe": "6138839061600669940",     # 🌈
    "id": "4956232383721374836",        # 📌
    "admin": "6138735608723410432",     # 👑
    "box": "6269489059052133223",       # 🎁
    "note": "4958503072801228000",      # 💌
    "money": "6336800052803015714",     # 💰
    "qr": "6296148934670685060",        # 💸
    "order": "6138670183486591104",     # 🆕
    "bank": "6269222577806250516",      # 💙
    "check": "6089105264458340678",     # ✅
    "complain": "4958534696645428119",  # ‼️
    "guide": "6269085439500490277",     # 👀
    "timer": "4956371914323920049",     # 🔄
    "color": "4956283708580563433",     # 🌺
    "star": "6089051044791194782",      # 🌟
    "fire": "6089316228956952135",      # 🔥
    "crown": "6089090515540644835",     # 👑
}

DEFAULT_SLOTS = [
    {
        "num_label": "1st",
        "badge": "",
        "style": "primary",
        "button_name": "Black Pack",
        "text": "Special drop. Tap payment below to scan QR & confirm.",
        "price": 150,
        "qr": "",
        "link": "",
        "media_type": "",
        "media_value": "",
    },
    {
        "num_label": "2nd",
        "badge": "",
        "style": "danger",
        "button_name": "Orange Pack",
        "text": "Instant drop. Scan QR code after clicking payment.",
        "price": 180,
        "qr": "",
        "link": "",
        "media_type": "",
        "media_value": "",
    },
    {
        "num_label": "3rd",
        "badge": "",
        "style": "success",
        "button_name": "Green Pack",
        "text": "Premium pack. Complete QR payment & check status.",
        "price": 199,
        "qr": "",
        "link": "",
        "media_type": "",
        "media_value": "",
    },
    {
        "num_label": "4th",
        "badge": "",
        "style": "primary",
        "button_name": "Blue Pack",
        "text": "Featured drop. Fast admin verification available.",
        "price": 249,
        "qr": "",
        "link": "",
        "media_type": "",
        "media_value": "",
    },
    {
        "num_label": "5th",
        "badge": "",
        "style": "danger",
        "button_name": "Yellow/Purple Pack",
        "text": "Combo drop. Tap payment to get QR code.",
        "price": 299,
        "qr": "",
        "link": "",
        "media_type": "",
        "media_value": "",
    },
]

DEFAULT_HOW_TO_USE = (
    "<b>HOW TO USE THIS BOT</b>\n\n"
    "1. Neeche diye gaye buttons mein se apna option chunein.\n"
    "2. Photos/Video aur details check karke <b>Payment</b> button par click karein.\n"
    "3. QR code scan karke payment karein aur <b>Check Payment</b> dabayein.\n"
    "4. Payment screenshot bhejein; Admin approve karte hi aapko link mil jayega.\n"
    "5. Koi problem aaye toh neeche <b>Complain</b> button se admin ko message bhejein."
)

DEFAULT_STATE = {
    "admin_chat_id": ADMIN_ID,
    "welcome_text": (
        "{em_sparkle} <b>WELCOME, {mention}!</b> {em_crown}\n\n"
        "{em_user} <b>User:</b> {mention}\n"
        "{em_globe} <b>Username:</b> {username}\n"
        "{em_id} <b>Chat ID:</b> <code>{chat_id}</code>\n\n"
        "{em_star} Neeche diye gaye buttons mein se kisi par click karein:"
    ),
    "how_to_use_text": DEFAULT_HOW_TO_USE,
    "global_qr": "",
    "global_link": DEFAULT_DELIVERY_LINK,
    "known_users": [],
    "premium_emojis": DEFAULT_PREMIUM_EMOJIS,
    "slots": DEFAULT_SLOTS,
}

STATE_LOCK = threading.Lock()
_CACHED_STATE: dict | None = None
KNOWN_USERS_CACHE: set[int] = set()


def format_premium_emoji(emoji_id: str, fallback: str) -> str:
    eid = (emoji_id or "").strip()
    if eid.isdigit():
        return f'<tg-emoji emoji-id="{eid}">{html.escape(fallback)}</tg-emoji>'
    return fallback


def strip_tg_emojis(text: str) -> str:
    return re.sub(r"<tg-emoji\b[^>]*>(.*?)</tg-emoji>", r"\1", text, flags=re.DOTALL)


def get_emoji_pack(state: dict, plain_fallback: bool = False) -> dict[str, str]:
    pe = state.get("premium_emojis") if isinstance(state, dict) else {}
    pe = pe if isinstance(pe, dict) else {}
    fallbacks = {
        "sparkle": "✨",
        "user": "👤",
        "globe": "🌐",
        "id": "🆔",
        "admin": "🛠️",
        "box": "📦",
        "note": "📝",
        "money": "💰",
        "qr": "📲",
        "order": "🧾",
        "bank": "🏦",
        "check": "✅",
        "complain": "📢",
        "guide": "📖",
        "timer": "⏳",
        "color": "🎨",
        "star": "⭐",
        "fire": "🔥",
        "crown": "👑",
    }
    if plain_fallback:
        return fallbacks
    return {
        key: format_premium_emoji(pe.get(key, DEFAULT_PREMIUM_EMOJIS[key]), fb)
        for key, fb in fallbacks.items()
    }


def get_target_admin_chat_id(state: dict) -> int:
    raw_cid = state.get("admin_chat_id")
    try:
        val = int(raw_cid)
        if val != 0:
            return val
    except Exception:
        pass
    return ADMIN_ID


def is_authorized_admin(user_id: int, state: dict) -> bool:
    if user_id == ADMIN_ID and ADMIN_ID != 0:
        return True
    target_cid = get_target_admin_chat_id(state)
    if user_id == target_cid and target_cid != 0:
        return True
    return False


def _read_state_from_disk() -> dict:
    if not os.path.exists(STATE_FILE):
        out = json.loads(json.dumps(DEFAULT_STATE))
        KNOWN_USERS_CACHE.update(out.get("known_users") or [])
        return out
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            raw = json.load(f)
        out = json.loads(json.dumps(DEFAULT_STATE))
        if isinstance(raw, dict):
            try:
                cid = int(raw.get("admin_chat_id"))
                if cid != 0:
                    out["admin_chat_id"] = cid
            except Exception:
                pass
            if isinstance(raw.get("welcome_text"), str) and raw["welcome_text"].strip():
                out["welcome_text"] = raw["welcome_text"]
            if isinstance(raw.get("how_to_use_text"), str) and raw["how_to_use_text"].strip():
                out["how_to_use_text"] = raw["how_to_use_text"]
            if isinstance(raw.get("global_qr"), str):
                out["global_qr"] = raw["global_qr"]
            if isinstance(raw.get("global_link"), str) and raw["global_link"].strip():
                out["global_link"] = raw["global_link"].strip()
            if isinstance(raw.get("known_users"), list):
                clean_users: list[int] = []
                for uid in raw["known_users"]:
                    try:
                        val = int(uid)
                        if val != 0 and val not in clean_users:
                            clean_users.append(val)
                    except Exception:
                        pass
                out["known_users"] = clean_users
                KNOWN_USERS_CACHE.update(clean_users)
            pe = raw.get("premium_emojis")
            if isinstance(pe, dict):
                for k, v in pe.items():
                    v_str = str(v).strip()
                    if v_str.isdigit():
                        out["premium_emojis"][k] = v_str
            slots = raw.get("slots")
            if isinstance(slots, list) and len(slots) == 5:
                for idx in range(5):
                    if isinstance(slots[idx], dict):
                        out["slots"][idx].update(slots[idx])
        return out
    except Exception as e:
        logger.warning(f"State load fallback: {e}")
        return json.loads(json.dumps(DEFAULT_STATE))


def load_state(force_reload: bool = False) -> dict:
    global _CACHED_STATE
    with STATE_LOCK:
        if _CACHED_STATE is None or force_reload:
            _CACHED_STATE = _read_state_from_disk()
        return _CACHED_STATE


def save_state(state: dict) -> None:
    global _CACHED_STATE
    with STATE_LOCK:
        try:
            if isinstance(state.get("known_users"), list):
                deduped = []
                for x in state["known_users"]:
                    try:
                        xi = int(x)
                        if xi != 0 and xi not in deduped:
                            deduped.append(xi)
                    except Exception:
                        pass
                state["known_users"] = deduped
                KNOWN_USERS_CACHE.clear()
                KNOWN_USERS_CACHE.update(deduped)
            _CACHED_STATE = state
            with open(STATE_FILE, "w", encoding="utf-8") as f:
                json.dump(state, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.warning(f"State save failed: {e}")


def register_known_user(chat_id: int) -> None:
    if not chat_id or chat_id in KNOWN_USERS_CACHE:
        return
    KNOWN_USERS_CACHE.add(chat_id)
    state = load_state()
    users = state.get("known_users") or []
    if chat_id not in users:
        users.append(chat_id)
        state["known_users"] = users
        save_state(state)


def get_delivery_link_for_order(state: dict, slot_idx: int | None) -> str:
    slots = state.get("slots") or DEFAULT_SLOTS
    if slot_idx is not None and 0 <= slot_idx < len(slots):
        slot_link = (slots[slot_idx].get("link") or "").strip()
        if slot_link:
            return slot_link
    global_link = (state.get("global_link") or DEFAULT_DELIVERY_LINK or "").strip()
    return global_link or DEFAULT_DELIVERY_LINK


async def safe_reply_text(
    message,
    text: str,
    reply_markup: InlineKeyboardMarkup | None = None,
    disable_web_page_preview: bool = False,
):
    try:
        return await message.reply_text(
            text=text,
            parse_mode="HTML",
            reply_markup=reply_markup,
            disable_web_page_preview=disable_web_page_preview,
        )
    except Exception as exc:
        logger.warning(f"HTML reply fallback triggered: {exc}")
        cleaned = strip_tg_emojis(text)
        return await message.reply_text(
            text=cleaned,
            parse_mode="HTML",
            reply_markup=reply_markup,
            disable_web_page_preview=disable_web_page_preview,
        )


async def _safe_delete_single(bot, chat_id: int, mid: int) -> None:
    try:
        await bot.delete_message(chat_id=chat_id, message_id=mid)
    except Exception:
        pass


async def delete_message_ids(bot, chat_id: int, message_ids: list[int]) -> None:
    unique_ids = list(
        dict.fromkeys(
            m for m in message_ids if isinstance(m, int) and m > 0
        )
    )
    if not unique_ids:
        return
    await asyncio.gather(
        *(_safe_delete_single(bot, chat_id, mid) for mid in unique_ids),
        return_exceptions=True,
    )


def track_chat_messages(
    context: ContextTypes.DEFAULT_TYPE, chat_id: int, message_ids: list[int]
) -> None:
    valid_ids = [m for m in message_ids if isinstance(m, int) and m > 0]
    if not valid_ids:
        return
    tracked_map: dict[int, list[int]] = context.bot_data.setdefault("tracked_msgs", {})
    existing = tracked_map.setdefault(chat_id, [])
    for mid in valid_ids:
        if mid not in existing:
            existing.append(mid)


async def clear_previous_chat_messages(
    context: ContextTypes.DEFAULT_TYPE,
    chat_id: int,
    extra_ids: list[int] | None = None,
) -> None:
    tracked_map: dict[int, list[int]] = context.bot_data.setdefault("tracked_msgs", {})
    ids_to_delete: list[int] = list(tracked_map.get(chat_id) or [])
    if extra_ids:
        for eid in extra_ids:
            if isinstance(eid, int) and eid > 0 and eid not in ids_to_delete:
                ids_to_delete.append(eid)
    tracked_map[chat_id] = []
    if ids_to_delete:
        await delete_message_ids(context.bot, chat_id, ids_to_delete)


async def _delete_messages_job(context: ContextTypes.DEFAULT_TYPE) -> None:
    job_data = context.job.data if context.job else None
    if not isinstance(job_data, dict):
        return
    chat_id = job_data.get("chat_id")
    msg_ids = job_data.get("message_ids") or []
    if chat_id and msg_ids:
        await delete_message_ids(context.bot, chat_id, msg_ids)


async def _async_sleep_delete(
    bot, chat_id: int, msg_ids: list[int], delay: int = AUTO_DELETE_SECONDS
) -> None:
    await asyncio.sleep(delay)
    await delete_message_ids(bot, chat_id, msg_ids)


def schedule_auto_delete(
    context: ContextTypes.DEFAULT_TYPE,
    chat_id: int,
    message_ids: list[int],
    delay: int = AUTO_DELETE_SECONDS,
) -> None:
    valid_ids = [m for m in message_ids if isinstance(m, int) and m > 0]
    if not valid_ids:
        return
    track_chat_messages(context, chat_id, valid_ids)
    if context.job_queue is not None:
        context.job_queue.run_once(
            _delete_messages_job,
            when=delay,
            data={"chat_id": chat_id, "message_ids": valid_ids},
        )
    else:
        asyncio.create_task(
            _async_sleep_delete(context.bot, chat_id, valid_ids, delay)
        )


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path in ("/", "/health"):
            body = b'{"status":"ok","bot":"24x7-active"}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format: str, *args) -> None:
        return


def _self_ping_loop(base_url: str, interval: int) -> None:
    url = f"{base_url}/health"
    while True:
        try:
            with urllib.request.urlopen(url, timeout=10) as resp:
                logger.debug(f"Keep-alive ping: {resp.status}")
        except Exception as e:
            logger.debug(f"Keep-alive skipped: {e}")
        threading.Event().wait(max(60, interval))


def start_24x7_server(port: int) -> None:
    server = ThreadingHTTPServer(("0.0.0.0", port), HealthHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    logger.info(f"24/7 HTTP server running on port {port}...")
    if RENDER_EXTERNAL_URL:
        threading.Thread(
            target=_self_ping_loop,
            args=(RENDER_EXTERNAL_URL, KEEP_ALIVE_INTERVAL),
            daemon=True,
        ).start()


def make_styled_button(
    text: str,
    callback_data: str,
    style: str | None = None,
    custom_emoji_id: str | None = None,
) -> InlineKeyboardButton:
    raw_eid = str(custom_emoji_id).strip() if custom_emoji_id is not None else ""
    valid_eid = raw_eid if raw_eid.isdigit() else None
    has_style = style in ("primary", "success", "danger")

    if has_style or valid_eid:
        api_kw: dict = {}
        if has_style:
            api_kw["style"] = style
        if valid_eid:
            api_kw["icon_custom_emoji_id"] = valid_eid
        try:
            return InlineKeyboardButton(
                text=text,
                callback_data=callback_data,
                api_kwargs=api_kw,
            )
        except Exception:
            pass

    if has_style:
        try:
            return InlineKeyboardButton(
                text=text,
                callback_data=callback_data,
                api_kwargs={"style": style},
            )
        except Exception:
            pass

    return InlineKeyboardButton(text=text, callback_data=callback_data)


def build_five_numbered_buttons(state: dict) -> InlineKeyboardMarkup:
    slots = state.get("slots") or DEFAULT_SLOTS
    pe = state.get("premium_emojis") or DEFAULT_PREMIUM_EMOJIS
    rows = []
    for idx, slot in enumerate(slots):
        b_name = str(slot.get("button_name") or f"Pack {idx + 1}").strip()
        display_text = f"     {b_name}     "
        rows.append(
            [
                make_styled_button(
                    text=display_text,
                    callback_data=f"slot_pick:{idx}",
                    style=slot.get("style"),
                    custom_emoji_id=PREMIUM_EMOJI_IDS[idx % len(PREMIUM_EMOJI_IDS)],
                )
            ]
        )

    rows.append(
        [
            make_styled_button(
                text="   Complain   ",
                callback_data="user_complain",
                style="danger",
                custom_emoji_id=pe.get("complain"),
            ),
            make_styled_button(
                text="   Guide   ",
                callback_data="how_to_use",
                style="primary",
                custom_emoji_id=pe.get("guide"),
            ),
        ]
    )
    return InlineKeyboardMarkup(rows)


def build_single_payment_button(
    slot_idx: int,
    price: int,
    style: str | None = "success",
    state: dict | None = None,
) -> InlineKeyboardMarkup:
    pe = (state or {}).get("premium_emojis") or DEFAULT_PREMIUM_EMOJIS
    return InlineKeyboardMarkup(
        [
            [
                make_styled_button(
                    text=f"     Payment ₹{price}     ",
                    callback_data=f"pay_slot:{slot_idx}",
                    style=style if style in ("primary", "success", "danger") else "success",
                    custom_emoji_id=pe.get("money"),
                )
            ],
            [
                make_styled_button(
                    text="     Back     ",
                    callback_data="go_back",
                    style="danger",
                    custom_emoji_id=pe.get("sparkle"),
                ),
            ],
        ]
    )


def build_qr_back_check_keyboard(
    order_id: str, state: dict | None = None
) -> InlineKeyboardMarkup:
    pe = (state or {}).get("premium_emojis") or DEFAULT_PREMIUM_EMOJIS
    return InlineKeyboardMarkup(
        [
            [
                make_styled_button(
                    text="   Back   ",
                    callback_data="go_back",
                    style="danger",
                    custom_emoji_id=pe.get("sparkle"),
                ),
                make_styled_button(
                    text="   Check Payment   ",
                    callback_data=f"check_pay:{order_id}",
                    style="success",
                    custom_emoji_id=pe.get("check"),
                ),
            ]
        ]
    )


def build_admin_approve_keyboard(order_id: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                make_styled_button(
                    text="   Approve Payment & Send Link   ",
                    callback_data=f"approve_pay:{order_id}",
                    style="success",
                    custom_emoji_id=DEFAULT_PREMIUM_EMOJIS["check"],
                )
            ],
            [
                make_styled_button(
                    text="   Reject Payment   ",
                    callback_data=f"reject_pay:{order_id}",
                    style="danger",
                    custom_emoji_id=DEFAULT_PREMIUM_EMOJIS["complain"],
                )
            ],
        ]
    )


def get_qr_media(state: dict, slot: dict, amount: int, order_id: str) -> str:
    custom_qr = (slot.get("qr") or state.get("global_qr") or DEFAULT_QR_URL or "").strip()
    if custom_qr:
        return custom_qr
    if UPI_ID:
        upi_uri = (
            f"upi://pay?pa={urllib.parse.quote(UPI_ID)}"
            f"&pn={urllib.parse.quote(UPI_NAME)}"
            f"&am={amount}&cu=INR&tn={urllib.parse.quote(order_id)}"
        )
        return (
            "https://api.qrserver.com/v1/create-qr-code/?size=400x400&data="
            + urllib.parse.quote(upi_uri)
        )
    payload = f"ORDER:{order_id}|AMOUNT:INR {amount}"
    return (
        "https://api.qrserver.com/v1/create-qr-code/?size=400x400&data="
        + urllib.parse.quote(payload)
    )


async def send_three_random_photos_group(
    bot, chat_id: int, caption_for_group: str = ""
) -> list[int]:
    chosen = random.sample(PHOTO_FILES, k=min(3, len(PHOTO_FILES)))
    urls = [f"{RAW_BASE}/{fname}" for fname in chosen]
    sent_ids: list[int] = []
    media = []
    for i, u in enumerate(urls):
        if i == len(urls) - 1 and caption_for_group:
            media.append(
                InputMediaPhoto(media=u, caption=caption_for_group, parse_mode="HTML")
            )
        else:
            media.append(InputMediaPhoto(media=u))
    try:
        msgs = await bot.send_media_group(chat_id=chat_id, media=media)
        sent_ids.extend([m.message_id for m in msgs if m and m.message_id])
    except Exception as e:
        logger.warning(f"3x media group send fallback: {e}")

        async def _send_one(u: str):
            try:
                return await bot.send_photo(chat_id=chat_id, photo=u)
            except Exception:
                return None

        results = await asyncio.gather(*(_send_one(u) for u in urls))
        for m in results:
            if m and m.message_id:
                sent_ids.append(m.message_id)
    return sent_ids


async def send_slot_custom_or_default_media(
    bot, chat_id: int, slot: dict, em: dict[str, str]
) -> list[int]:
    m_type = (slot.get("media_type") or "").strip().lower()
    m_val = (slot.get("media_value") or "").strip()
    if m_type == "video" and m_val:
        try:
            msg = await bot.send_video(
                chat_id=chat_id,
                video=m_val,
                caption=f"{em['fire']} <b>Product Video</b> {em['crown']}",
                parse_mode="HTML",
            )
            return [msg.message_id] if msg and msg.message_id else []
        except Exception as e:
            logger.warning(f"Custom video send fallback: {e}")
    elif m_type == "photo" and m_val:
        try:
            msg = await bot.send_photo(
                chat_id=chat_id,
                photo=m_val,
                caption=f"{em['star']} <b>Product Photo</b> {em['crown']}",
                parse_mode="HTML",
            )
            return [msg.message_id] if msg and msg.message_id else []
        except Exception as e:
            logger.warning(f"Custom photo send fallback: {e}")

    return await send_three_random_photos_group(bot, chat_id)


async def send_start_screen(
    bot, user, chat_id: int, context: ContextTypes.DEFAULT_TYPE
) -> None:
    register_known_user(chat_id)
    state = load_state()
    em = get_emoji_pack(state)

    safe_name = html.escape(user.first_name or "User")
    mention = f'<a href="tg://user?id={user.id}">{safe_name}</a>'
    username = f"@{html.escape(user.username)}" if user.username else "Not set"

    tpl = state.get("welcome_text") or DEFAULT_STATE["welcome_text"]
    try:
        body_text = tpl.format(
            mention=mention,
            username=username,
            chat_id=chat_id,
            name=safe_name,
            em_sparkle=em["sparkle"],
            em_user=em["user"],
            em_globe=em["globe"],
            em_id=em["id"],
            em_star=em["star"],
            em_fire=em["fire"],
            em_crown=em["crown"],
        )
    except Exception:
        body_text = (
            f"{em['sparkle']} <b>WELCOME, {mention}!</b> {em['crown']}\n"
            f"{em['id']} <b>Chat ID:</b> <code>{chat_id}</code>\n\n"
            f"{em['star']} Neeche diye gaye buttons mein se chunein:"
        )

    async def _send_menu():
        try:
            return await bot.send_message(
                chat_id=chat_id,
                text=body_text,
                parse_mode="HTML",
                reply_markup=build_five_numbered_buttons(state),
                disable_web_page_preview=True,
            )
        except Exception:
            return await bot.send_message(
                chat_id=chat_id,
                text=strip_tg_emojis(body_text),
                parse_mode="HTML",
                reply_markup=build_five_numbered_buttons(state),
                disable_web_page_preview=True,
            )

    photo_ids, menu_msg = await asyncio.gather(
        send_three_random_photos_group(bot, chat_id),
        _send_menu(),
    )

    tracked_ids: list[int] = list(photo_ids)
    if menu_msg and menu_msg.message_id:
        tracked_ids.append(menu_msg.message_id)

    if tracked_ids:
        schedule_auto_delete(context, chat_id, tracked_ids, AUTO_DELETE_SECONDS)


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.effective_user or not update.effective_chat:
        return
    chat_id = update.effective_chat.id
    extra = [update.message.message_id] if update.message.message_id else []
    await clear_previous_chat_messages(context, chat_id, extra_ids=extra)
    context.user_data["awaiting_complain"] = False
    context.user_data["awaiting_screenshot_order_id"] = None
    await send_start_screen(context.bot, update.effective_user, chat_id, context)


async def admin_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.effective_user:
        return
    state = load_state()
    em = get_emoji_pack(state)
    uid = update.effective_user.id

    if not is_authorized_admin(uid, state):
        await update.message.reply_text(
            f"Yeh Admin Panel sirf Admin ke liye hai. Aapki ID: <code>{uid}</code>",
            parse_mode="HTML",
        )
        return

    register_known_user(update.effective_chat.id if update.effective_chat else uid)
    context.user_data["adm_pending"] = None
    context.user_data["awaiting_complain"] = False

    target_cid = get_target_admin_chat_id(state)
    total_users = len(KNOWN_USERS_CACHE or set(state.get("known_users") or []))
    global_link = get_delivery_link_for_order(state, None)
    slots = state.get("slots") or DEFAULT_SLOTS

    lines = [
        f"{em['admin']} <b>ADMIN PANEL</b> {em['crown']}\n"
        f"{em['id']} <b>Active Admin Chat ID:</b> <code>{target_cid}</code>\n"
        f"{em['user']} <b>Total Users:</b> <b>{total_users}</b>\n"
        f"{em['globe']} <b>Default Link:</b> <code>{html.escape(global_link)}</code>\n"
    ]
    for idx, s in enumerate(slots):
        st_key = s.get("style") or "default"
        st_label = BUTTON_STYLES.get(st_key, st_key)
        m_type = s.get("media_type") or "3x Photos"
        s_link = (s.get("link") or "").strip() or "Global"
        lines.append(
            f"{em['star']} <code>{html.escape(str(s.get('button_name')))}</code> | "
            f"{em['money']} ₹<b>{s.get('price')}</b> | {em['color']} <b>{st_label}</b> | "
            f"🔗 <code>{html.escape(s_link)}</code> | {em['box']} <i>{html.escape(m_type)}</i>"
        )

    kb = InlineKeyboardMarkup(
        [
            [
                make_styled_button(
                    "   Broadcast All   ",
                    "adm_menu:broadcast",
                    "success",
                    custom_emoji_id=em["complain"],
                ),
                make_styled_button(
                    "   Change Link   ",
                    "adm_menu:link",
                    "primary",
                    custom_emoji_id=em["globe"],
                ),
            ],
            [
                make_styled_button(
                    "   Add New Product   ",
                    "adm_menu:new_prod",
                    "success",
                    custom_emoji_id=em["box"],
                ),
                make_styled_button(
                    "   Change Price   ",
                    "adm_menu:price",
                    "primary",
                    custom_emoji_id=em["money"],
                ),
            ],
            [
                make_styled_button(
                    "   Button Color   ",
                    "adm_menu:color",
                    "primary",
                    custom_emoji_id=em["color"],
                ),
                make_styled_button(
                    "   Button Name   ",
                    "adm_menu:btn",
                    "success",
                    custom_emoji_id=em["star"],
                ),
            ],
            [
                make_styled_button(
                    "   Change QR   ",
                    "adm_menu:qr",
                    "primary",
                    custom_emoji_id=em["qr"],
                ),
                make_styled_button(
                    "   Change Text   ",
                    "adm_menu:txt",
                    "danger",
                    custom_emoji_id=em["note"],
                ),
            ],
            [
                make_styled_button(
                    "   Change Chat ID   ",
                    "adm_menu:chat_id",
                    "success",
                    custom_emoji_id=em["id"],
                ),
                make_styled_button(
                    "   Reset Defaults   ",
                    "adm_reset",
                    "danger",
                    custom_emoji_id=em["timer"],
                ),
            ],
        ]
    )

    msg_text = "\n".join(lines) + f"\n\n{em['sparkle']} Kya change karna hai? Option chunein:"
    try:
        await update.message.reply_text(
            text=msg_text,
            parse_mode="HTML",
            reply_markup=kb,
            disable_web_page_preview=True,
        )
    except Exception as e:
        logger.error(f"admin_command full markup failed, using safe fallback: {e}")
        plain_kb = InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("Broadcast All", callback_data="adm_menu:broadcast"),
                    InlineKeyboardButton("Change Link", callback_data="adm_menu:link"),
                ],
                [
                    InlineKeyboardButton("Add New Product", callback_data="adm_menu:new_prod"),
                    InlineKeyboardButton("Change Price", callback_data="adm_menu:price"),
                ],
                [
                    InlineKeyboardButton("Button Color", callback_data="adm_menu:color"),
                    InlineKeyboardButton("Button Name", callback_data="adm_menu:btn"),
                ],
                [
                    InlineKeyboardButton("Change QR", callback_data="adm_menu:qr"),
                    InlineKeyboardButton("Change Text", callback_data="adm_menu:txt"),
                ],
                [
                    InlineKeyboardButton("Change Chat ID", callback_data="adm_menu:chat_id"),
                    InlineKeyboardButton("Reset Defaults", callback_data="adm_reset"),
                ],
            ]
        )
        await update.message.reply_text(
            text=strip_tg_emojis(msg_text),
            parse_mode="HTML",
            reply_markup=plain_kb,
            disable_web_page_preview=True,
        )


def build_slot_number_keyboard(
    action_prefix: str, state: dict | None = None
) -> InlineKeyboardMarkup:
    pe = (state or {}).get("premium_emojis") or DEFAULT_PREMIUM_EMOJIS
    slots = (state or {}).get("slots") or DEFAULT_SLOTS
    styles = ["primary", "danger", "success", "primary", "danger"]
    rows = []
    for idx in range(5):
        b_name = str(slots[idx].get("button_name") or f"Pack {idx + 1}").strip()
        rows.append(
            [
                make_styled_button(
                    text=f"     {b_name}     ",
                    callback_data=f"{action_prefix}:{idx}",
                    style=styles[idx],
                    custom_emoji_id=PREMIUM_EMOJI_IDS[idx % len(PREMIUM_EMOJI_IDS)],
                )
            ]
        )
    if action_prefix == "set_link":
        rows.append(
            [
                make_styled_button(
                    "     Global / Default Link (All Packs)     ",
                    "set_link:global",
                    "success",
                    custom_emoji_id=pe.get("globe"),
                )
            ]
        )
    if action_prefix == "set_txt":
        rows.append(
            [
                make_styled_button(
                    "     Welcome Text     ",
                    "set_txt:welcome",
                    "success",
                    custom_emoji_id=pe.get("sparkle"),
                )
            ]
        )
        rows.append(
            [
                make_styled_button(
                    "     How to Use Text     ",
                    "set_txt:guide",
                    "primary",
                    custom_emoji_id=pe.get("guide"),
                )
            ]
        )
    rows.append(
        [
            make_styled_button(
                "     Back to Menu     ",
                "go_back",
                "danger",
                custom_emoji_id=pe.get("crown"),
            )
        ]
    )
    return InlineKeyboardMarkup(rows)


def build_color_picker_keyboard(slot_idx: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                make_styled_button(
                    "   Blue   ",
                    f"apply_color:{slot_idx}:primary",
                    "primary",
                    custom_emoji_id=PREMIUM_EMOJI_IDS[15],
                ),
                make_styled_button(
                    "   Green   ",
                    f"apply_color:{slot_idx}:success",
                    "success",
                    custom_emoji_id=PREMIUM_EMOJI_IDS[11],
                ),
            ],
            [
                make_styled_button(
                    "   Red   ",
                    f"apply_color:{slot_idx}:danger",
                    "danger",
                    custom_emoji_id=PREMIUM_EMOJI_IDS[17],
                ),
                make_styled_button(
                    "   Default   ",
                    f"apply_color:{slot_idx}:default",
                    None,
                    custom_emoji_id=PREMIUM_EMOJI_IDS[16],
                ),
            ],
            [make_styled_button("     Back     ", "adm_menu:color", "danger")],
        ]
    )


async def perform_broadcast(
    context: ContextTypes.DEFAULT_TYPE,
    text: str = "",
    photo_file_id: str | None = None,
) -> tuple[int, int]:
    state = load_state()
    users = list(dict.fromkeys(list(KNOWN_USERS_CACHE) + list(state.get("known_users") or [])))
    sent = 0
    failed = 0
    sem = asyncio.Semaphore(15)

    async def _send_to_user(uid: int) -> bool:
        async with sem:
            try:
                if photo_file_id:
                    await context.bot.send_photo(
                        chat_id=uid,
                        photo=photo_file_id,
                        caption=text if text else None,
                        parse_mode="HTML" if text else None,
                    )
                else:
                    await context.bot.send_message(
                        chat_id=uid,
                        text=text,
                        parse_mode="HTML",
                        disable_web_page_preview=True,
                    )
                return True
            except Exception as e:
                logger.debug(f"Broadcast failed for {uid}: {e}")
                return False

    results = await asyncio.gather(*(_send_to_user(uid) for uid in users))
    for ok in results:
        if ok:
            sent += 1
        else:
            failed += 1
    return sent, failed


async def handle_admin_text_input(
    update: Update, context: ContextTypes.DEFAULT_TYPE, text: str
) -> bool:
    if not update.message or not update.effective_user:
        return False
    state = load_state()
    em = get_emoji_pack(state)
    if not is_authorized_admin(update.effective_user.id, state):
        return False

    pending = context.user_data.get("adm_pending")
    if not isinstance(pending, dict):
        return False

    mode = pending.get("mode")
    target = pending.get("target")

    if mode == "broadcast":
        context.user_data["adm_pending"] = None
        status_msg = await safe_reply_text(
            update.message,
            f"{em['timer']} Sabhi users ko broadcast message bheja ja raha hai...",
        )
        sent, failed = await perform_broadcast(context, text=text)
        if status_msg:
            try:
                await status_msg.delete()
            except Exception:
                pass
        await safe_reply_text(
            update.message,
            f"{em['check']} <b>Broadcast Complete!</b>\n"
            f"{em['star']} Sent: <b>{sent}</b> | Failed/Blocked: <b>{failed}</b>",
        )
        return True

    if mode == "link":
        context.user_data["adm_pending"] = None
        clean_link = text.strip()
        if not (clean_link.startswith("http://") or clean_link.startswith("https://") or clean_link.startswith("tg://")):
            await safe_reply_text(
                update.message,
                f"{em['complain']} Sahi link bhejein jo <code>https://</code>, <code>http://</code> ya <code>tg://</code> se shuru ho.",
            )
            return True
        if target == "global":
            state["global_link"] = clean_link
            save_state(state)
            await safe_reply_text(
                update.message,
                f"{em['check']} Global / Default delivery link update ho gaya:\n<code>{html.escape(clean_link)}</code>",
                disable_web_page_preview=True,
            )
            return True
        idx = int(target)
        p_name = state["slots"][idx].get("button_name") or f"Pack {idx + 1}"
        state["slots"][idx]["link"] = clean_link
        save_state(state)
        await safe_reply_text(
            update.message,
            f"{em['check']} <b>{html.escape(str(p_name))}</b> ka delivery link update ho gaya:\n<code>{html.escape(clean_link)}</code>",
            disable_web_page_preview=True,
        )
        return True

    if mode == "chat_id":
        context.user_data["adm_pending"] = None
        clean_cid = text.strip()
        try:
            new_cid = int(clean_cid)
            if new_cid == 0:
                raise ValueError("Zero chat ID")
        except ValueError:
            await safe_reply_text(
                update.message,
                f"{em['complain']} Sahi numeric Chat ID likhein (jaise <code>6632236983</code>).",
            )
            return True
        state["admin_chat_id"] = new_cid
        save_state(state)
        await safe_reply_text(
            update.message,
            f"{em['check']} Admin Chat ID badal kar <code>{new_cid}</code> set ho gayi!",
        )
        return True

    if mode == "price":
        context.user_data["adm_pending"] = None
        clean_price = text.replace("₹", "").replace(",", "").strip()
        try:
            new_price = int(clean_price)
            if new_price <= 0:
                raise ValueError("Price must be positive")
        except ValueError:
            await safe_reply_text(
                update.message,
                f"{em['complain']} Sahi number mein price likhein (jaise <code>199</code> ya <code>250</code>).",
            )
            return True
        idx = int(target)
        p_name = state["slots"][idx].get("button_name") or f"Pack {idx + 1}"
        state["slots"][idx]["price"] = new_price
        save_state(state)
        await safe_reply_text(
            update.message,
            f"{em['check']} <b>{html.escape(str(p_name))}</b> ka price badal kar <b>₹{new_price}</b> ho gaya!",
        )
        return True

    if mode == "new_prod_name":
        idx = int(target)
        draft = pending.get("draft") or {}
        draft["button_name"] = text
        context.user_data["adm_pending"] = {
            "mode": "new_prod_text",
            "target": idx,
            "draft": draft,
        }
        await safe_reply_text(
            update.message,
            f"{em['note']} Ab naye product ka <b>Text / Description</b> likh kar bhejein:",
        )
        return True

    if mode == "new_prod_text":
        idx = int(target)
        draft = pending.get("draft") or {}
        draft["text"] = text
        context.user_data["adm_pending"] = {
            "mode": "new_prod_price",
            "target": idx,
            "draft": draft,
        }
        await safe_reply_text(
            update.message,
            f"{em['money']} Ab naye product ka <b>Price</b> (sirf number, jaise <code>199</code>) likh kar bhejein:",
        )
        return True

    if mode == "new_prod_price":
        idx = int(target)
        clean_price = text.replace("₹", "").replace(",", "").strip()
        try:
            p_val = int(clean_price)
            if p_val <= 0:
                raise ValueError()
        except ValueError:
            await safe_reply_text(
                update.message,
                f"{em['complain']} Kripya sahi price number bhejein (jaise <code>199</code>).",
            )
            return True
        draft = pending.get("draft") or {}
        draft["price"] = p_val
        context.user_data["adm_pending"] = {
            "mode": "new_prod_media",
            "target": idx,
            "draft": draft,
        }
        await safe_reply_text(
            update.message,
            f"{em['box']} Ab naye product ka <b>Photo</b> ya <b>Video</b> bhejein (ya koi <b>Photo/Video URL</b> likh kar bhejein, ya <code>skip</code> likh dein):",
        )
        return True

    if mode == "new_prod_media":
        idx = int(target)
        draft = pending.get("draft") or {}
        context.user_data["adm_pending"] = None
        low = text.lower()
        if low == "skip":
            draft["media_type"] = ""
            draft["media_value"] = ""
        elif low.endswith((".mp4", ".mov", ".mkv", ".webm")):
            draft["media_type"] = "video"
            draft["media_value"] = text
        else:
            draft["media_type"] = "photo"
            draft["media_value"] = text

        state["slots"][idx].update(draft)
        save_state(state)
        await safe_reply_text(
            update.message,
            f"{em['check']} Naya product save ho gaya!\n"
            f"{em['star']} Naam: <b>{html.escape(str(draft.get('button_name')))}</b>\n"
            f"{em['money']} Price: <b>₹{draft.get('price')}</b>\n"
            f"{em['box']} Media: <b>{html.escape(draft.get('media_type') or 'Default 3x Photos')}</b>",
        )
        return True

    context.user_data["adm_pending"] = None

    if mode == "qr":
        if target == "global":
            state["global_qr"] = text
            save_state(state)
            await safe_reply_text(update.message, f"{em['check']} Global QR URL update ho gaya.")
            return True
        idx = int(target)
        p_name = state["slots"][idx].get("button_name") or f"Pack {idx + 1}"
        state["slots"][idx]["qr"] = text
        save_state(state)
        await safe_reply_text(
            update.message,
            f"{em['check']} <b>{html.escape(str(p_name))}</b> ka QR update ho gaya!",
        )
        return True

    if mode == "btn":
        idx = int(target)
        state["slots"][idx]["button_name"] = text
        save_state(state)
        await safe_reply_text(
            update.message,
            f"{em['check']} Button ka naam badal kar <b>{html.escape(text)}</b> ho gaya!",
        )
        return True

    if mode == "txt":
        if target == "welcome":
            state["welcome_text"] = text
            save_state(state)
            await safe_reply_text(update.message, f"{em['check']} Welcome text update ho gaya!")
            return True
        if target == "guide":
            state["how_to_use_text"] = text
            save_state(state)
            await safe_reply_text(update.message, f"{em['check']} How to Use text update ho gaya!")
            return True
        idx = int(target)
        p_name = state["slots"][idx].get("button_name") or f"Pack {idx + 1}"
        state["slots"][idx]["text"] = text
        save_state(state)
        await safe_reply_text(
            update.message,
            f"{em['check']} <b>{html.escape(str(p_name))}</b> ka text update ho gaya!",
        )
        return True

    return False


async def handle_user_complain_text(
    update: Update, context: ContextTypes.DEFAULT_TYPE, text: str
) -> bool:
    if not update.message or not update.effective_user or not update.effective_chat:
        return False
    if not context.user_data.get("awaiting_complain"):
        return False

    context.user_data["awaiting_complain"] = False
    chat_id = update.effective_chat.id
    register_known_user(chat_id)
    state = load_state()
    em = get_emoji_pack(state)
    target_admin = get_target_admin_chat_id(state)
    user = update.effective_user
    safe_name = html.escape(user.full_name or "User")
    uname = f"@{html.escape(user.username)}" if user.username else "Not set"
    safe_complain = html.escape(text)

    await clear_previous_chat_messages(
        context, chat_id, extra_ids=[update.message.message_id]
    )

    if target_admin != 0:
        admin_alert = (
            f"{em['complain']} <b>NEW USER COMPLAIN</b> {em['fire']}\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"{em['user']} <b>User:</b> {safe_name}\n"
            f"{em['globe']} <b>Username:</b> {uname}\n"
            f"{em['id']} <b>Chat ID:</b> <code>{chat_id}</code>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"{em['note']} <b>Complain:</b>\n{safe_complain}"
        )
        try:
            await context.bot.send_message(
                chat_id=target_admin,
                text=admin_alert,
                parse_mode="HTML",
            )
        except Exception as e:
            logger.error(f"Complain forward to admin failed: {e}")

    confirm_msg = await safe_reply_text(
        update.message,
        f"{em['check']} <b>Aapki complain admin ko bhej di gayi hai!</b>\n"
        f"{em['star']} Jald hi aapki problem check ki jayegi.",
        reply_markup=InlineKeyboardMarkup(
            [
                [
                    make_styled_button(
                        "     Back to Menu     ",
                        "go_back",
                        "primary",
                        custom_emoji_id=em["sparkle"],
                    )
                ]
            ]
        ),
    )
    if confirm_msg and confirm_msg.message_id:
        track_chat_messages(context, chat_id, [confirm_msg.message_id])
    return True


async def handle_user_payment_screenshot(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> bool:
    if not update.message or not update.effective_user or not update.effective_chat or not update.message.photo:
        return False
    order_id = context.user_data.get("awaiting_screenshot_order_id")
    if not order_id:
        return False

    context.user_data["awaiting_screenshot_order_id"] = None
    chat_id = update.effective_chat.id
    register_known_user(chat_id)
    state = load_state()
    em = get_emoji_pack(state)
    target_admin = get_target_admin_chat_id(state)

    orders_store: dict = context.bot_data.setdefault("orders", {})
    order = orders_store.get(order_id) or {
        "order_id": order_id,
        "user_id": update.effective_user.id,
        "chat_id": chat_id,
        "slot_idx": None,
        "full_name": update.effective_user.full_name,
        "username": update.effective_user.username or "Not set",
        "title": "Selected Pack",
        "price": PRICES[0],
    }
    orders_store[order_id] = order

    photo_file_id = update.message.photo[-1].file_id
    await clear_previous_chat_messages(
        context, chat_id, extra_ids=[update.message.message_id]
    )

    uname = (
        f"@{html.escape(str(order['username']))}"
        if order.get("username") and order.get("username") != "Not set"
        else "Not set"
    )
    safe_name = html.escape(str(order.get("full_name") or "User"))
    delivery_link = get_delivery_link_for_order(state, order.get("slot_idx"))

    if target_admin != 0:
        admin_caption = (
            f"{em['check']} <b>PAYMENT SCREENSHOT RECEIVED</b> {em['fire']}\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"{em['user']} <b>User:</b> {safe_name}\n"
            f"{em['globe']} <b>Username:</b> {uname}\n"
            f"{em['id']} <b>Chat ID:</b> <code>{order['chat_id']}</code>\n"
            f"{em['order']} <b>Order ID:</b> <code>{html.escape(str(order_id))}</code>\n"
            f"{em['box']} <b>Pack:</b> {html.escape(str(order['title']))}\n"
            f"{em['money']} <b>Amount:</b> <b>₹{order['price']}</b>\n"
            f"🔗 <b>Link to Send:</b> <code>{html.escape(delivery_link)}</code>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"Approve karne ke liye neeche button dabayein:"
        )
        try:
            await context.bot.send_photo(
                chat_id=target_admin,
                photo=photo_file_id,
                caption=admin_caption,
                parse_mode="HTML",
                reply_markup=build_admin_approve_keyboard(str(order_id)),
            )
        except Exception as e:
            logger.error(f"Admin screenshot forward failed: {e}")

    wait_msg = await safe_reply_text(
        update.message,
        f"{em['check']} <b>Screenshot Admin ko bhej diya gaya hai!</b>\n\n"
        f"{em['order']} <b>Order ID:</b> <code>{html.escape(str(order_id))}</code>\n"
        f"{em['money']} <b>Amount:</b> <b>₹{order['price']}</b>\n\n"
        f"{em['timer']} Admin payment verify karke approve karega, uske baad aapko link mil jayega.",
        reply_markup=InlineKeyboardMarkup(
            [
                [
                    make_styled_button(
                        "     Back to Menu     ",
                        "go_back",
                        "primary",
                        custom_emoji_id=em["sparkle"],
                    )
                ]
            ]
        ),
    )
    if wait_msg and wait_msg.message_id:
        track_chat_messages(context, chat_id, [wait_msg.message_id])
    return True


async def handle_photo_input(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.message or not update.effective_user or not update.message.photo:
        return

    if await handle_user_payment_screenshot(update, context):
        return

    state = load_state()
    em = get_emoji_pack(state)
    if not is_authorized_admin(update.effective_user.id, state):
        return

    pending = context.user_data.get("adm_pending")
    if not isinstance(pending, dict):
        return

    mode = pending.get("mode")
    target = pending.get("target")
    file_id = update.message.photo[-1].file_id

    if mode == "broadcast":
        context.user_data["adm_pending"] = None
        cap = (update.message.caption or "").strip()
        status_msg = await safe_reply_text(
            update.message,
            f"{em['timer']} Sabhi users ko photo broadcast kiya ja raha hai...",
        )
        sent, failed = await perform_broadcast(
            context, text=cap, photo_file_id=file_id
        )
        if status_msg:
            try:
                await status_msg.delete()
            except Exception:
                pass
        await safe_reply_text(
            update.message,
            f"{em['check']} <b>Photo Broadcast Complete!</b>\n"
            f"{em['star']} Sent: <b>{sent}</b> | Failed/Blocked: <b>{failed}</b>",
        )
        return

    if mode == "new_prod_media":
        idx = int(target)
        draft = pending.get("draft") or {}
        draft["media_type"] = "photo"
        draft["media_value"] = file_id
        context.user_data["adm_pending"] = None
        state["slots"][idx].update(draft)
        save_state(state)
        p_name = state["slots"][idx].get("button_name") or f"Pack {idx + 1}"
        await safe_reply_text(
            update.message,
            f"{em['check']} <b>{html.escape(str(p_name))}</b> ke naye product mein <b>Photo</b> save ho gayi!",
        )
        return

    if mode != "qr":
        return

    context.user_data["adm_pending"] = None
    if target == "global":
        state["global_qr"] = file_id
        save_state(state)
        await safe_reply_text(update.message, f"{em['check']} Global QR photo save ho gayi!")
        return

    idx = int(target)
    p_name = state["slots"][idx].get("button_name") or f"Pack {idx + 1}"
    state["slots"][idx]["qr"] = file_id
    save_state(state)
    await safe_reply_text(
        update.message,
        f"{em['check']} <b>{html.escape(str(p_name))}</b> ke liye nayi QR photo save ho gayi!",
    )


async def handle_admin_video_input(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.message or not update.effective_user or not update.message.video:
        return
    state = load_state()
    em = get_emoji_pack(state)
    if not is_authorized_admin(update.effective_user.id, state):
        return

    pending = context.user_data.get("adm_pending")
    if not isinstance(pending, dict) or pending.get("mode") != "new_prod_media":
        return

    idx = int(pending.get("target"))
    draft = pending.get("draft") or {}
    draft["media_type"] = "video"
    draft["media_value"] = update.message.video.file_id
    context.user_data["adm_pending"] = None

    state["slots"][idx].update(draft)
    save_state(state)
    p_name = state["slots"][idx].get("button_name") or f"Pack {idx + 1}"
    await safe_reply_text(
        update.message,
        f"{em['check']} <b>{html.escape(str(p_name))}</b> ke naye product mein <b>Video</b> save ho gayi!",
    )


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return
    if update.effective_chat:
        register_known_user(update.effective_chat.id)
    text = update.message.text.strip()
    if not text:
        return
    if await handle_admin_text_input(update, context, text):
        return
    if await handle_user_complain_text(update, context, text):
        return


async def on_button_click(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if not query or not query.message or not query.from_user:
        return

    await query.answer()
    data = query.data or ""
    caller = query.from_user
    chat_id = query.message.chat.id
    register_known_user(chat_id)

    state = load_state()
    em = get_emoji_pack(state)
    slots = state.get("slots") or DEFAULT_SLOTS

    if data.startswith("approve_pay:"):
        if not is_authorized_admin(caller.id, state):
            return
        order_id = data.split(":", 1)[1].strip()
        orders_store: dict = context.bot_data.setdefault("orders", {})
        order = orders_store.get(order_id)
        if not order:
            await query.answer("Order record not found or already processed.", show_alert=True)
            return

        target_user_chat = int(order["chat_id"])
        link = get_delivery_link_for_order(state, order.get("slot_idx"))
        await clear_previous_chat_messages(context, target_user_chat)

        user_msg = (
            f"{em['check']} <b>PAYMENT APPROVED!</b> {em['crown']}\n\n"
            f"{em['order']} <b>Order ID:</b> <code>{html.escape(order_id)}</code>\n"
            f"{em['box']} <b>Pack:</b> {html.escape(str(order.get('title') or 'Pack'))}\n"
            f"{em['money']} <b>Amount:</b> <b>₹{order.get('price') or ''}</b>\n\n"
            f"🔗 <b>Aapka Access Link:</b>\n{html.escape(link)}"
        )
        rows = []
        if link.startswith("https://") or link.startswith("http://"):
            rows.append([InlineKeyboardButton(text="Open Link", url=link)])
        rows.append(
            [
                make_styled_button(
                    "     Back to Menu     ",
                    "go_back",
                    "primary",
                    custom_emoji_id=em["sparkle"],
                )
            ]
        )
        try:
            delivered_msg = await context.bot.send_message(
                chat_id=target_user_chat,
                text=user_msg,
                parse_mode="HTML",
                reply_markup=InlineKeyboardMarkup(rows),
            )
            if delivered_msg and delivered_msg.message_id:
                track_chat_messages(context, target_user_chat, [delivered_msg.message_id])
        except Exception as e:
            logger.error(f"Failed to send delivery link to user {target_user_chat}: {e}")

        try:
            base_cap = query.message.caption or query.message.text or ""
            updated_cap = f"{base_cap}\n\n✅ <b>APPROVED & LINK SENT</b>"
            if query.message.caption is not None:
                await query.edit_message_caption(caption=updated_cap, parse_mode="HTML")
            else:
                await query.edit_message_text(text=updated_cap, parse_mode="HTML")
        except Exception:
            pass
        return

    if data.startswith("reject_pay:"):
        if not is_authorized_admin(caller.id, state):
            return
        order_id = data.split(":", 1)[1].strip()
        orders_store: dict = context.bot_data.setdefault("orders", {})
        order = orders_store.get(order_id)
        if order:
            target_user_chat = int(order["chat_id"])
            try:
                rej_msg = await context.bot.send_message(
                    chat_id=target_user_chat,
                    text=(
                        f"{em['complain']} <b>Payment Reject / Not Verified</b>\n\n"
                        f"{em['order']} <b>Order ID:</b> <code>{html.escape(order_id)}</code>\n"
                        f"Kripya sahi payment screenshot bhejein ya <b>Complain</b> se admin se sampark karein."
                    ),
                    parse_mode="HTML",
                    reply_markup=InlineKeyboardMarkup(
                        [
                            [
                                make_styled_button(
                                    "     Back to Menu     ",
                                    "go_back",
                                    "primary",
                                    custom_emoji_id=em["sparkle"],
                                )
                            ]
                        ]
                    ),
                )
                if rej_msg and rej_msg.message_id:
                    track_chat_messages(context, target_user_chat, [rej_msg.message_id])
            except Exception:
                pass
        try:
            base_cap = query.message.caption or query.message.text or ""
            updated_cap = f"{base_cap}\n\n❌ <b>REJECTED</b>"
            if query.message.caption is not None:
                await query.edit_message_caption(caption=updated_cap, parse_mode="HTML")
            else:
                await query.edit_message_text(text=updated_cap, parse_mode="HTML")
        except Exception:
            pass
        return

    if data.startswith("adm_menu:"):
        if not is_authorized_admin(caller.id, state):
            return
        kind = data.split(":", 1)[1]
        if kind == "broadcast":
            context.user_data["adm_pending"] = {"mode": "broadcast", "target": "all"}
            await safe_reply_text(
                query.message,
                f"{em['complain']} <b>BROADCAST ALL USERS</b> {em['fire']}\n\n"
                f"{em['note']} Jo message ya photo sabhi users ko bhejna hai, woh yahan bhejein (photo ke saath caption bhi likh sakte hain):",
            )
        elif kind == "link":
            kb = build_slot_number_keyboard("set_link", state)
            await safe_reply_text(
                query.message,
                f"{em['globe']} <b>CHANGE DELIVERY LINK</b> {em['crown']}\n"
                f"{em['star']} Kis pack ka ya global link badalna hai? Chunein:",
                reply_markup=kb,
            )
        elif kind == "chat_id":
            cur_cid = get_target_admin_chat_id(state)
            context.user_data["adm_pending"] = {"mode": "chat_id", "target": "admin"}
            await safe_reply_text(
                query.message,
                f"{em['id']} <b>CHANGE CHAT ID</b> {em['crown']}\n\n"
                f"Current Chat ID: <code>{cur_cid}</code>\n"
                f"{em['star']} Nayi Chat ID likh kar bhejein:",
            )
        elif kind == "new_prod":
            kb = build_slot_number_keyboard("new_prod_slot", state)
            await safe_reply_text(
                query.message,
                f"{em['box']} <b>NEW PRODUCT LIST</b> {em['crown']}\n"
                f"{em['star']} Kis option mein naya product add karna hai? Chunein:",
                reply_markup=kb,
            )
        elif kind == "price":
            kb = build_slot_number_keyboard("set_price_slot", state)
            await safe_reply_text(
                query.message,
                f"{em['money']} <b>PRICE CHANGE LIST</b> {em['crown']}\n"
                f"{em['star']} Kis option ka price change karna hai? Chunein:",
                reply_markup=kb,
            )
        elif kind == "qr":
            kb = build_slot_number_keyboard("set_qr", state)
            await safe_reply_text(
                query.message,
                f"{em['qr']} <b>Kis option ka QR change karna hai?</b>\n"
                "Option chunein, phir naya <b>QR photo</b> ya <b>QR image URL</b> bhejein:",
                reply_markup=kb,
            )
        elif kind == "btn":
            kb = build_slot_number_keyboard("set_btn", state)
            await safe_reply_text(
                query.message,
                f"{em['star']} <b>Kis button ka naam change karna hai?</b>\n"
                "Option chunein:",
                reply_markup=kb,
            )
        elif kind == "color":
            kb = build_slot_number_keyboard("set_color_slot", state)
            await safe_reply_text(
                query.message,
                f"{em['color']} <b>Kis button ka color change karna hai?</b>\n"
                "Option chunein:",
                reply_markup=kb,
            )
        elif kind == "txt":
            kb = build_slot_number_keyboard("set_txt", state)
            await safe_reply_text(
                query.message,
                f"{em['note']} <b>Kis option ka text change karna hai?</b>\n"
                "Option, Welcome Text, ya How to Use Text chunein:",
                reply_markup=kb,
            )
        return

    if data.startswith("set_link:"):
        if not is_authorized_admin(caller.id, state):
            return
        target = data.split(":", 1)[1]
        context.user_data["adm_pending"] = {"mode": "link", "target": target}
        if target == "global":
            cur = get_delivery_link_for_order(state, None)
            lbl = "Global / Default Link"
        else:
            idx = int(target)
            cur = get_delivery_link_for_order(state, idx)
            lbl = f"{slots[idx].get('button_name') or 'Pack'} Link"
        await safe_reply_text(
            query.message,
            f"{em['globe']} <b>{html.escape(lbl)}</b>\n"
            f"Current Link: <code>{html.escape(cur)}</code>\n\n"
            f"{em['star']} Naya link likh kar bhejein:",
            disable_web_page_preview=True,
        )
        return

    if data.startswith("new_prod_slot:"):
        if not is_authorized_admin(caller.id, state):
            return
        idx = int(data.split(":", 1)[1])
        context.user_data["adm_pending"] = {
            "mode": "new_prod_name",
            "target": idx,
            "draft": {},
        }
        await safe_reply_text(
            query.message,
            f"{em['box']} <b>Naya Product</b>\n"
            f"{em['star']} Sabse pehle button/product ka <b>Naam</b> likh kar bhejein:",
        )
        return

    if data.startswith("set_price_slot:"):
        if not is_authorized_admin(caller.id, state):
            return
        idx = int(data.split(":", 1)[1])
        p_name = slots[idx].get("button_name") or f"Pack {idx + 1}"
        cur_price = slots[idx].get("price") or PRICES[idx % len(PRICES)]
        context.user_data["adm_pending"] = {"mode": "price", "target": idx}
        await safe_reply_text(
            query.message,
            f"{em['money']} <b>{html.escape(str(p_name))}</b> ka current price: <b>₹{cur_price}</b>\n"
            f"{em['star']} Naya price number likh kar bhejein (jaise <code>199</code>):",
        )
        return

    if data.startswith("set_color_slot:"):
        if not is_authorized_admin(caller.id, state):
            return
        idx = int(data.split(":", 1)[1])
        p_name = slots[idx].get("button_name") or f"Pack {idx + 1}"
        cur_style = BUTTON_STYLES.get(slots[idx].get("style") or "default", "Default")
        await safe_reply_text(
            query.message,
            f"{em['color']} <b>{html.escape(str(p_name))}</b> ka current color: <b>{cur_style}</b>\n"
            f"{em['star']} Naya color chunein:",
            reply_markup=build_color_picker_keyboard(idx),
        )
        return

    if data.startswith("apply_color:"):
        if not is_authorized_admin(caller.id, state):
            return
        parts = data.split(":")
        idx = int(parts[1])
        new_style = parts[2]
        state["slots"][idx]["style"] = new_style
        save_state(state)
        p_name = state["slots"][idx].get("button_name") or f"Pack {idx + 1}"
        await safe_reply_text(
            query.message,
            f"{em['check']} <b>{html.escape(str(p_name))}</b> ka button color <b>{BUTTON_STYLES.get(new_style, new_style)}</b> set ho gaya!",
        )
        return

    if data.startswith("set_qr:"):
        if not is_authorized_admin(caller.id, state):
            return
        target = data.split(":", 1)[1]
        context.user_data["adm_pending"] = {"mode": "qr", "target": target}
        title_txt = (
            "Global QR"
            if target == "global"
            else f"{slots[int(target)].get('button_name') or 'Pack'} QR"
        )
        await safe_reply_text(
            query.message,
            f"{em['qr']} Ab <b>{html.escape(str(title_txt))}</b> ke liye QR photo ya image URL bhejein:",
        )
        return

    if data.startswith("set_btn:"):
        if not is_authorized_admin(caller.id, state):
            return
        idx = int(data.split(":", 1)[1])
        context.user_data["adm_pending"] = {"mode": "btn", "target": idx}
        await safe_reply_text(
            query.message,
            f"{em['star']} Ab button ka naya naam likh kar bhejein:",
        )
        return

    if data.startswith("set_txt:"):
        if not is_authorized_admin(caller.id, state):
            return
        target = data.split(":", 1)[1]
        context.user_data["adm_pending"] = {"mode": "txt", "target": target}
        if target == "welcome":
            lbl = "Welcome Text"
        elif target == "guide":
            lbl = "How to Use Text"
        else:
            lbl = f"{slots[int(target)].get('button_name') or 'Pack'} Text"
        await safe_reply_text(
            query.message,
            f"{em['note']} Ab <b>{html.escape(str(lbl))}</b> ke liye naya text likh kar bhejein:",
        )
        return

    if data == "adm_reset":
        if not is_authorized_admin(caller.id, state):
            return
        old_users = list(dict.fromkeys(list(KNOWN_USERS_CACHE) + list(state.get("known_users") or [])))
        fresh = json.loads(json.dumps(DEFAULT_STATE))
        fresh["known_users"] = old_users
        save_state(fresh)
        await safe_reply_text(
            query.message,
            f"{em['check']} Sabhi slots, colors, prices, products, chat ID aur text default par reset ho gaye.",
        )
        return

    clicked_msg_id = query.message.message_id if query.message else None
    await clear_previous_chat_messages(
        context,
        chat_id,
        extra_ids=[clicked_msg_id] if clicked_msg_id else None,
    )

    if data == "go_back":
        context.user_data["awaiting_complain"] = False
        context.user_data["awaiting_screenshot_order_id"] = None
        context.user_data["adm_pending"] = None
        await send_start_screen(context.bot, caller, chat_id, context)
        return

    if data == "how_to_use":
        guide_txt = state.get("how_to_use_text") or DEFAULT_HOW_TO_USE
        try:
            msg = await context.bot.send_message(
                chat_id=chat_id,
                text=f"{em['guide']} {guide_txt}",
                parse_mode="HTML",
                reply_markup=InlineKeyboardMarkup(
                    [
                        [
                            make_styled_button(
                                "     Back     ",
                                "go_back",
                                "primary",
                                custom_emoji_id=em["sparkle"],
                            )
                        ]
                    ]
                ),
            )
        except Exception:
            msg = await context.bot.send_message(
                chat_id=chat_id,
                text=strip_tg_emojis(f"{em['guide']} {guide_txt}"),
                parse_mode="HTML",
                reply_markup=InlineKeyboardMarkup(
                    [
                        [
                            make_styled_button(
                                "     Back     ",
                                "go_back",
                                "primary",
                                custom_emoji_id=em["sparkle"],
                            )
                        ]
                    ]
                ),
            )
        if msg and msg.message_id:
            schedule_auto_delete(context, chat_id, [msg.message_id], AUTO_DELETE_SECONDS)
        return

    if data == "user_complain":
        context.user_data["awaiting_complain"] = True
        try:
            msg = await context.bot.send_message(
                chat_id=chat_id,
                text=(
                    f"{em['complain']} <b>COMPLAIN BOX</b>\n\n"
                    f"{em['note']} Apni complain ya problem yahan likh kar bhejein. Yeh seedha Admin ke paas jayegi:"
                ),
                parse_mode="HTML",
                reply_markup=InlineKeyboardMarkup(
                    [
                        [
                            make_styled_button(
                                "     Cancel / Back     ",
                                "go_back",
                                "danger",
                                custom_emoji_id=em["complain"],
                            )
                        ]
                    ]
                ),
            )
        except Exception:
            msg = await context.bot.send_message(
                chat_id=chat_id,
                text=strip_tg_emojis(
                    f"{em['complain']} <b>COMPLAIN BOX</b>\n\n"
                    f"{em['note']} Apni complain ya problem yahan likh kar bhejein. Yeh seedha Admin ke paas jayegi:"
                ),
                parse_mode="HTML",
                reply_markup=InlineKeyboardMarkup(
                    [
                        [
                            make_styled_button(
                                "     Cancel / Back     ",
                                "go_back",
                                "danger",
                                custom_emoji_id=em["complain"],
                            )
                        ]
                    ]
                ),
            )
        if msg and msg.message_id:
            track_chat_messages(context, chat_id, [msg.message_id])
        return

    if data.startswith("slot_pick:"):
        try:
            idx = int(data.split(":", 1)[1])
        except ValueError:
            idx = 0
        idx = max(0, min(4, idx))
        slot = slots[idx]
        btn_title = str(slot.get("button_name") or f"Pack {idx + 1}")
        slot_text = str(
            slot.get("text")
            or random.choice(
                [
                    "Selection ready. Tap payment below to view QR code.",
                    "Fresh drop loaded. Proceed to payment below.",
                ]
            )
        )
        price = int(slot.get("price") or PRICES[idx % len(PRICES)])

        item_caption = (
            f"{em['box']} <b>{html.escape(btn_title)}</b> {em['fire']}\n\n"
            f"{em['note']} <b>Text:</b> {html.escape(slot_text)}\n"
            f"{em['money']} <b>Price:</b> <b>₹{price}</b>\n\n"
            f"{em['timer']} <i>Naya button dabate hi yeh messages auto-delete ho jayenge.</i>"
        )

        async def _send_info():
            try:
                return await context.bot.send_message(
                    chat_id=chat_id,
                    text=item_caption,
                    parse_mode="HTML",
                    reply_markup=build_single_payment_button(idx, price, slot.get("style"), state),
                )
            except Exception:
                return await context.bot.send_message(
                    chat_id=chat_id,
                    text=strip_tg_emojis(item_caption),
                    parse_mode="HTML",
                    reply_markup=build_single_payment_button(idx, price, slot.get("style"), state),
                )

        media_ids, info_msg = await asyncio.gather(
            send_slot_custom_or_default_media(context.bot, chat_id, slot, em),
            _send_info(),
        )
        tracked_ids: list[int] = list(media_ids)
        if info_msg and info_msg.message_id:
            tracked_ids.append(info_msg.message_id)

        if tracked_ids:
            schedule_auto_delete(context, chat_id, tracked_ids, AUTO_DELETE_SECONDS)
        return

    if data.startswith("pay_slot:"):
        try:
            idx = int(data.split(":", 1)[1])
        except ValueError:
            idx = 0
        idx = max(0, min(4, idx))
        slot = slots[idx]
        title = str(slot.get("button_name") or f"Pack {idx + 1}")
        price = int(slot.get("price") or PRICES[idx % len(PRICES)])
        order_id = f"ORD{int(time.time())}{caller.id % 1000}"

        orders_store: dict = context.bot_data.setdefault("orders", {})
        orders_store[order_id] = {
            "order_id": order_id,
            "user_id": caller.id,
            "chat_id": chat_id,
            "slot_idx": idx,
            "full_name": caller.full_name,
            "username": caller.username or "Not set",
            "title": title,
            "price": price,
        }

        qr_media = get_qr_media(state, slot, price, order_id)
        upi_line = (
            f"{em['bank']} <b>UPI ID:</b> <code>{html.escape(UPI_ID)}</code>\n" if UPI_ID else ""
        )

        qr_text = (
            f"{em['qr']} <b>PAYMENT QR CODE</b> {em['crown']}\n\n"
            f"{em['order']} <b>Order ID:</b> <code>{html.escape(order_id)}</code>\n"
            f"{em['box']} <b>Option:</b> {html.escape(title)}\n"
            f"{em['money']} <b>Price:</b> <b>₹{price}</b>\n"
            f"{upi_line}"
            f"{em['note']} <b>Text:</b> QR scan karke payment karein aur neeche <b>Check Payment</b> dabayein, ya <b>Back</b> dabayein."
        )

        qr_kb = build_qr_back_check_keyboard(order_id, state)
        qr_msg = None
        try:
            qr_msg = await context.bot.send_photo(
                chat_id=chat_id,
                photo=qr_media,
                caption=qr_text,
                parse_mode="HTML",
                reply_markup=qr_kb,
            )
        except Exception as e:
            logger.warning(f"QR media send fallback: {e}")
            try:
                qr_msg = await context.bot.send_message(
                    chat_id=chat_id,
                    text=qr_text,
                    parse_mode="HTML",
                    reply_markup=qr_kb,
                )
            except Exception:
                qr_msg = await context.bot.send_message(
                    chat_id=chat_id,
                    text=strip_tg_emojis(qr_text),
                    parse_mode="HTML",
                    reply_markup=qr_kb,
                )
        if qr_msg and qr_msg.message_id:
            schedule_auto_delete(context, chat_id, [qr_msg.message_id], AUTO_DELETE_SECONDS)
        return

    if data.startswith("check_pay:"):
        order_id = data.split(":", 1)[1].strip()
        orders_store: dict = context.bot_data.setdefault("orders", {})
        order = orders_store.get(order_id) or {
            "order_id": order_id,
            "user_id": caller.id,
            "chat_id": chat_id,
            "slot_idx": None,
            "full_name": caller.full_name,
            "username": caller.username or "Not set",
            "title": "Selected Pack",
            "price": random.choice(PRICES),
        }
        orders_store[order_id] = order
        context.user_data["awaiting_screenshot_order_id"] = order_id

        ask_text = (
            f"{em['qr']} <b>PAYMENT SCREENSHOT BHEJEIN</b> {em['fire']}\n\n"
            f"{em['order']} <b>Order ID:</b> <code>{html.escape(order_id)}</code>\n"
            f"{em['money']} <b>Amount:</b> <b>₹{order['price']}</b>\n\n"
            f"{em['note']} Pehle payment ka <b>Screenshot (Photo)</b> yahan bhejein. "
            f"Screenshot aate hi yeh Admin ke paas approval ke liye bhej diya jayega."
        )
        try:
            ask_msg = await context.bot.send_message(
                chat_id=chat_id,
                text=ask_text,
                parse_mode="HTML",
                reply_markup=InlineKeyboardMarkup(
                    [
                        [
                            make_styled_button(
                                "     Back     ",
                                "go_back",
                                "danger",
                                custom_emoji_id=em["sparkle"],
                            ),
                        ]
                    ]
                ),
            )
        except Exception:
            ask_msg = await context.bot.send_message(
                chat_id=chat_id,
                text=strip_tg_emojis(ask_text),
                parse_mode="HTML",
                reply_markup=InlineKeyboardMarkup(
                    [
                        [
                            make_styled_button(
                                "     Back     ",
                                "go_back",
                                "danger",
                                custom_emoji_id=em["sparkle"],
                            ),
                        ]
                    ]
                ),
            )
        if ask_msg and ask_msg.message_id:
            track_chat_messages(context, chat_id, [ask_msg.message_id])
        return


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.error("Unhandled exception:", exc_info=context.error)
    if isinstance(update, Update) and update.effective_message:
        try:
            await update.effective_message.reply_text(
                f"Error aa gaya: <code>{html.escape(str(context.error))}</code>",
                parse_mode="HTML",
            )
        except Exception:
            pass


async def post_init(application: Application) -> None:
    await application.bot.set_my_commands(
        [
            BotCommand("start", "Start menu (3x photos + buttons)"),
            BotCommand("admin", "Admin panel (Broadcast, Link, Product, Price, QR, Text)"),
        ]
    )


def main() -> None:
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN missing!")

    load_state(force_reload=True)
    start_24x7_server(PORT)
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    app = Application.builder().token(BOT_TOKEN).post_init(post_init).build()
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("admin", admin_command))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo_input))
    app.add_handler(MessageHandler(filters.VIDEO, handle_admin_video_input))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    app.add_handler(CallbackQueryHandler(on_button_click))
    app.add_error_handler(error_handler)

    logger.info("24/7 Bot started cleanly...")
    app.run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)


if __name__ == "__main__":
    main()
