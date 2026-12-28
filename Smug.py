import asyncio
import html
import io
import logging
import math
import os
import random
import re
import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

import aiohttp
import dns.resolver
from aiohttp import web
from bson.binary import Binary
from motor.motor_asyncio import AsyncIOMotorClient
from PIL import Image, ImageDraw, ImageFont
from telegram import (
    Bot,
    BotCommand,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InlineQueryResultArticle,
    InputTextMessageContent,
    Update,
)
from telegram.constants import ParseMode
from telegram.error import Forbidden, RetryAfter
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    ChosenInlineResultHandler,
    CommandHandler,
    ContextTypes,
    Defaults,
    InlineQueryHandler,
    MessageHandler,
    filters,
)
from telethon import TelegramClient, events
from telethon.sessions import StringSession
from telethon.tl.types import (
    MessageEntityMention,
    MessageEntityMentionName,
    MessageEntityTextUrl,
)

# ================= PYDROID 3 / ANDROID DNS FIX =================
try:
    dns.resolver.default_resolver = dns.resolver.Resolver(configure=False)
    dns.resolver.default_resolver.nameservers = ["8.8.8.8", "8.8.4.4"]
except Exception:
    pass

# ==============================================================================
# 1. CONFIGURATION
# ==============================================================================

BOT_TOKEN = os.environ.get("BOT_TOKEN", "9197645627:AAFj1G_9hGE-oNH-FwPMnVKbdcqDWxlCBxs")
HELPER_BOT_TOKEN = os.environ.get("HELPER_BOT_TOKEN", "8972071288:AAGnK0eqiUsR8wqchEdFU7A2akY9ey2eM7I")
LOAD_HELPER_BOT_TOKEN = os.environ.get("LOAD_HELPER_BOT_TOKEN", "9169779260:AAGpfKDk0qPNnvpF1bz5ePGJnxZQ_D9Htw0")
GIFT_BOT_TOKEN = os.environ.get("GIFT_BOT_TOKEN", "9276888973:AAFCH80lHNC9mO4dQl5fE93CTJgx4bSJi9w")
GIFT_BOT_USERNAME = "Redcube_giftbot"

# Telethon Userbot API Credentials
API_ID = int(os.environ.get("API_ID", "32598458"))
API_HASH = os.environ.get("API_HASH", "80a50d56d73c6e2a6d3174c7d9edadc3")

CWALLET_BOT_USERNAME = os.environ.get("CWALLET_BOT_USERNAME", "Smugcctip_bot")

MONGO_URI = os.environ.get(
    "MONGO_URI",
    "mongodb+srv://Cricket_231:Rohit1616%40@zolmdho.mongodb.net/?appName=Cluster0",
)
DB_NAME = os.environ.get("DB_NAME", "pvp_game_bot")
PORT = int(os.environ.get("PORT", 8080))

LOG_CHANNEL_ID = int(os.environ.get("LOG_CHANNEL_ID", "-1006093507724"))

OWNER_IDS = [8686340235]
DYNAMIC_ADMINS: set[int] = set(OWNER_IDS)

CHANNEL_ID = -1003918702250
CHANNEL_URL = "https://t.me/cinexrc"

GROUP_ID = -1004466368420
GROUP_URL = "https://t.me/smugllar"

# xRocket Pay API v1 Settings
XROCKET_API_KEY = os.environ.get(
    "XROCKET_API_KEY",
    "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhcHBJZCI6IjMxNTIwMCIsImp0aSI6ImFwcDozMTUyMDA6N2E1ZDFiZDUtZWE2Zi00OWRlLWFiZmUtOTJhYTY5ZTQ2MTIyIiwiaWF0IjoxNzk4MDU0MzUwfQ.2MM2p0Cjr_V7r6l8vDHWId4rX-tpRjzVOQ4b3QJYeIc",
)
XROCKET_BASE_URL = "https://pay.api.xrocket.exchange/api/v1"
XROCKET_CURRENCY = "USDT"
APP_NAME = "Smug Store"

MIN_DEPOSIT = 0.1
MIN_WITHDRAW = 1.0
MIN_CHEQUE = 0.1
MIN_BET = 0.1
ADMIN_APPROVE_WITHDRAW_LIMIT = 50.0  # > $50 requires admin approval

PAYOUT_MULTIPLIER = 1.9
MAX_ACTIVE_GAMES = 1   # 1 user = max 1 active game
MAX_GROUP_GAMES = 2    # Group = max 2 active games at once
AUTO_ROLL_SECONDS = 40 # 5 minutes

# ==============================================================================
# 2. PREMIUM EMOJI IDs
# ==============================================================================

EMOJI_IDS = {
    "welcome":  ("5841551282321497604", "🎮"),
    "lang":     ("5776233299424843260", "🌐"),
    "en":       ("5395560546865013953", "🇬🇧"),
    "ru":       ("5465212997871901991", "🇷🇺"),
    "join":     ("5298609030321691620", "📢"),
    "group":    ("5944970130554359187", "👥"),
    "check":    ("5798517767304912593", "✅"),
    "cross":    ("6003397916461371465", "❌"),
    "wallet":   ("5798678875823153004", "💰"),
    "trophy":   ("5280769763398671636", "🏆"),
    "fire":     ("5906755813657025883", "🔥"),
    "clock":    ("5891211339170326418", "⏳"),
    "lock":     ("5776227595708273495", "🔒"),
    "unlock":   ("5857233543654022716", "🔓"),
    "stats":    ("5854798142578368552", "📊"),
    "megaph":   ("6039422865189638057", "📣"),
    "back":     ("5411456195057724616", "🔙"),
    "plus":     ("5882207227997066107", "➕"),
    "list":     ("5197269100878907942", "📋"),
    "dice":     ("5260732383753180763", "🎲"),
    "dart":     ("5260384740510310194", "🎯"),
    "bask":     ("5260654017779896858", "🏀"),
    "football": ("5260399343399114637", "⚽"),
    "bowl":     ("5258431372204217532", "🎳"),
    "user":     ("5258011929993026890", "👤"),
    "point":    ("5415758949129404605", "👉"),
    "gear":     ("5812216909092887942", "⚙️"),
    "draw":     ("5348262863762890787", "🤝"),
    "r1":       ("5440539497383087970", "🥇"),
    "r2":       ("5447203607294265305", "🥈"),
    "r3":       ("5453902265922376865", "🥉"),
    "r4":       ("5474457803307359926", "4️⃣"),
    "r5":       ("5348041191910808740", "5️⃣"),
}

GAMES = {
    "dice":     {"emoji": "🎲", "key": "dice",     "en": "Dice",       "ru": "Кубик"},
    "dart":     {"emoji": "🎯", "key": "dart",     "en": "Darts",      "ru": "Дартс"},
    "bask":     {"emoji": "🏀", "key": "bask",     "en": "Basketball", "ru": "Баскетбол"},
    "football": {"emoji": "⚽", "key": "football", "en": "Football",   "ru": "Футбол"},
    "bowl":     {"emoji": "🎳", "key": "bowl",     "en": "Bowling",    "ru": "Боулинг"},
}

EMOJI_TO_GAME = {v["emoji"]: k for k, v in GAMES.items()}
PENDING_SETUPS = {}
INLINE_CHEQUE_DRAFTS: dict[str, dict] = {}

# Global Runtime State
USERBOT_CLIENT: Optional[TelegramClient] = None
USERBOT_INFO = {"id": None, "username": None}
MAIN_BOT: Optional[Bot] = None
BOT_USERNAME: str = ""
LOAD_HELPER_BOT: Optional[Bot] = None
HTTP_SESSION: Optional[aiohttp.ClientSession] = None
STATS_TEMPLATE_CACHE: Optional[bytes] = None
LOG_QUEUE: asyncio.Queue[str] = asyncio.Queue(maxsize=1000)


def is_admin(user_id: int) -> bool:
    return user_id in OWNER_IDS or user_id in DYNAMIC_ADMINS


def is_allowed_chat(chat) -> bool:
    if not chat:
        return False
    if chat.type == "private":
        return True
    return chat.id == GROUP_ID


# ==============================================================================
# 3. XROCKET PAY API v1 & TELEGRAM GIFT BOT HELPERS
# ==============================================================================

async def get_http_session() -> aiohttp.ClientSession:
    global HTTP_SESSION
    if HTTP_SESSION is None or HTTP_SESSION.closed:
        HTTP_SESSION = aiohttp.ClientSession()
    return HTTP_SESSION


async def xrocket_create_invoice(amount: float, description: str = f"Pay for {APP_NAME}") -> dict:
    url = f"{XROCKET_BASE_URL}/invoices"
    headers = {
        "Authorization": f"Bearer {XROCKET_API_KEY}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    payload = {
        "priceAmount": str(amount),
        "priceCurrency": XROCKET_CURRENCY,
        "payCurrencies": [XROCKET_CURRENCY],
        "description": description,
    }
    session = await get_http_session()
    async with session.post(url, json=payload, headers=headers, timeout=15) as resp:
        try:
            data = await resp.json()
        except Exception:
            data = {"message": await resp.text()}
        if isinstance(data, dict):
            data["_status"] = resp.status
            return data
        return {"_status": resp.status, "data": data}


async def xrocket_get_invoice(invoice_id: str) -> dict:
    url = f"{XROCKET_BASE_URL}/invoice"
    headers = {
        "Authorization": f"Bearer {XROCKET_API_KEY}",
        "Accept": "application/json",
    }
    session = await get_http_session()
    async with session.get(url, headers=headers, params={"invoiceId": invoice_id}, timeout=10) as resp:
        try:
            data = await resp.json()
        except Exception:
            data = {"message": await resp.text()}
        if isinstance(data, dict):
            data["_status"] = resp.status
            return data
        return {"_status": resp.status, "data": data}


async def xrocket_get_invoice_payments(invoice_id: str) -> dict:
    url = f"{XROCKET_BASE_URL}/invoice/payments"
    headers = {
        "Authorization": f"Bearer {XROCKET_API_KEY}",
        "Accept": "application/json",
    }
    session = await get_http_session()
    async with session.get(url, headers=headers, params={"invoiceId": invoice_id}, timeout=10) as resp:
        try:
            data = await resp.json()
        except Exception:
            data = {"message": await resp.text()}
        if isinstance(data, dict):
            data["_status"] = resp.status
            return data
        return {"_status": resp.status, "data": data}


async def xrocket_transfer(tg_user_id: int, amount: float, transfer_id: str) -> dict:
    url = f"{XROCKET_BASE_URL}/payouts"
    headers = {
        "Authorization": f"Bearer {XROCKET_API_KEY}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    payload = {
        "clientPayoutId": transfer_id,
        "target": str(tg_user_id),
        "targetType": "telegram_user_id",
        "asset": XROCKET_CURRENCY,
        "amount": str(amount),
        "description": f"{APP_NAME} Withdraw",
    }
    session = await get_http_session()
    async with session.post(url, json=payload, headers=headers, timeout=15) as resp:
        try:
            data = await resp.json()
        except Exception:
            data = {"message": await resp.text()}
        if isinstance(data, dict):
            data["_status"] = resp.status
            return data
        return {"_status": resp.status, "data": data}


async def send_new_50_star_teddy(target_user_id: int) -> tuple[bool, str]:
    if not GIFT_BOT_TOKEN or GIFT_BOT_TOKEN == "YAHAN_GIFT_BOT_TOKEN_DAALO":
        return False, "GIFT_BOT_TOKEN configured nahi hai."

    session = await get_http_session()
    base = f"https://api.telegram.org/bot{GIFT_BOT_TOKEN}"

    async with session.get(f"{base}/getAvailableGifts", timeout=15) as resp:
        data = await resp.json()
        if not data.get("ok"):
            return False, data.get("description", "getAvailableGifts failed")

    gifts = data.get("result", {}).get("gifts", [])
    teddy_50 = [
        g for g in gifts
        if g.get("star_count") == 50 and (g.get("sticker", {}).get("emoji") == "🧸")
    ]
    if not teddy_50:
        teddy_50 = [g for g in gifts if g.get("star_count") == 50]

    if not teddy_50:
        return False, "50 Stars wala new Teddy gift available list me nahi mila."

    limited = [g for g in teddy_50 if g.get("total_count")]
    chosen_gift = limited[-1] if limited else teddy_50[-1]
    gift_id = chosen_gift["id"]

    payload = {"user_id": target_user_id, "gift_id": gift_id}
    async with session.post(f"{base}/sendGift", json=payload, timeout=15) as resp:
        res = await resp.json()
        if res.get("ok"):
            return True, str(gift_id)
        return False, res.get("description", "sendGift failed")


async def gift_bot_send_msg(chat_id: int, text: str):
    session = await get_http_session()
    base = f"https://api.telegram.org/bot{GIFT_BOT_TOKEN}"
    try:
        await session.post(
            f"{base}/sendMessage",
            json={"chat_id": chat_id, "text": text, "parse_mode": "HTML"},
            timeout=10,
        )
    except Exception as e:
        logging.warning(f"Gift bot sendMessage failed: {e}")


async def gift_bot_poller():
    if not GIFT_BOT_TOKEN or GIFT_BOT_TOKEN == "YAHAN_GIFT_BOT_TOKEN_DAALO":
        return

    session = await get_http_session()
    base = f"https://api.telegram.org/bot{GIFT_BOT_TOKEN}"
    offset = 0

    try:
        async with session.get(f"{base}/getUpdates", params={"offset": -1, "timeout": 1}, timeout=10) as resp:
            d = await resp.json()
            if d.get("ok") and d.get("result"):
                offset = d["result"][-1]["update_id"] + 1
    except Exception:
        pass

    logging.info("Gift Bot poller started!")
    while True:
        try:
            async with session.get(
                f"{base}/getUpdates",
                params={"offset": offset, "timeout": 25, "allowed_updates": '["message"]'},
                timeout=35,
            ) as resp:
                data = await resp.json()
                if not data.get("ok"):
                    await asyncio.sleep(3)
                    continue

                for upd in data.get("result", []):
                    offset = upd["update_id"] + 1
                    msg = upd.get("message")
                    if not msg or msg.get("chat", {}).get("type") != "private":
                        continue
                    text = (msg.get("text") or "").strip()
                    if not text.startswith("/start gift_"):
                        continue

                    code = text.split("/start gift_", 1)[1].strip()
                    if not code:
                        continue

                    from_u = msg.get("from", {})
                    uid = from_u.get("id")
                    uname = (from_u.get("username") or "").lstrip("@").lower()
                    if not uid:
                        continue

                    gdoc = await pending_gifts_col.find_one({"code": code, "status": "pending"})
                    if not gdoc:
                        continue

                    t_id = gdoc.get("target_id")
                    t_uname = (gdoc.get("target_username") or "").lower()

                    if t_id and uid != t_id:
                        continue
                    if not t_id and t_uname and uname != t_uname:
                        continue

                    locked = await pending_gifts_col.find_one_and_update(
                        {"code": code, "status": "pending"},
                        {"$set": {"status": "processing", "claimed_by": uid}},
                    )
                    if not locked:
                        continue

                    udoc = await users_col.find_one({"user_id": uid})
                    lang = (udoc.get("lang") if udoc else None) or "en"

                    ok, info = await send_new_50_star_teddy(uid)
                    if ok:
                        await pending_gifts_col.update_one(
                            {"code": code},
                            {"$set": {"status": "claimed", "claimed_at": datetime.now(timezone.utc)}},
                        )
                        await gift_bot_send_msg(uid, t(lang, "gift_claimed_ok"))
                    else:
                        await pending_gifts_col.update_one({"code": code}, {"$set": {"status": "pending"}})
                        await gift_bot_send_msg(uid, t(lang, "gift_claim_fail", reason=html.escape(info)))
        except Exception as e:
            logging.error(f"Gift Bot poller error: {e}")
            await asyncio.sleep(3)


# ==============================================================================
# 4. HELPER FUNCTIONS, SANITIZER, LOAD HELPER & LOG HELPER
# ==============================================================================

def parse_amount(raw: str, min_val: float = 0.01, max_val: float = 1_000_000.0) -> Optional[float]:
    """Blocks nan, inf, -inf, negative numbers, and non-numeric strings."""
    if not raw or not isinstance(raw, str):
        return None
    cleaned = raw.strip().replace(",", ".")
    if not re.fullmatch(r"\d+(?:\.\d+)?", cleaned):
        return None
    try:
        val = float(cleaned)
        if not math.isfinite(val):
            return None
        val = round(val, 2)
        if val < min_val or val > max_val:
            return None
        return val
    except (ValueError, TypeError):
        return None


def pe(key: str) -> str:
    eid, fallback = EMOJI_IDS.get(key, ("0", ""))
    if eid and eid.isdigit() and eid != "0":
        return f'<tg-emoji emoji-id="{eid}">{fallback}</tg-emoji>'
    return fallback


def mention_html(user_id: int, name: str) -> str:
    return f'<a href="tg://user?id={user_id}">{html.escape(name or "Player")}</a>'


def safe_log_name(name: str) -> str:
    clean = (name or "Player").replace("@", "").strip()
    return html.escape(clean or "Player")


async def smart_send_message(
    bot: Bot,
    chat_id: int,
    text: str,
    reply_markup=None,
    reply_to_message_id: Optional[int] = None,
):
    """
    Fast send via main bot; if Telegram rate-limits (RetryAfter) OR sending takes >2.5s
    (heavy load), automatically fails over to LOAD_HELPER_BOT with HTML parse mode.
    """
    try:
        return await asyncio.wait_for(
            bot.send_message(
                chat_id=chat_id,
                text=text,
                parse_mode=ParseMode.HTML,
                reply_markup=reply_markup,
                reply_to_message_id=reply_to_message_id,
            ),
            timeout=2.5,
        )
    except (RetryAfter, asyncio.TimeoutError) as e:
        if LOAD_HELPER_BOT:
            try:
                logging.info(f"Main bot busy/slow ({type(e).__name__}) -> failover to Load Helper Bot.")
                return await LOAD_HELPER_BOT.send_message(
                    chat_id=chat_id,
                    text=text,
                    parse_mode=ParseMode.HTML,
                    reply_markup=reply_markup,
                    reply_to_message_id=reply_to_message_id,
                )
            except Exception as he:
                logging.warning(f"Load Helper Bot failed: {he}")
        if isinstance(e, RetryAfter):
            await asyncio.sleep(min(e.retry_after, 2) + 0.3)
        return await bot.send_message(
            chat_id=chat_id,
            text=text,
            parse_mode=ParseMode.HTML,
            reply_markup=reply_markup,
            reply_to_message_id=reply_to_message_id,
        )
    except Exception:
        # Fallback without reply_to_message_id if replied message was deleted
        if reply_to_message_id:
            return await bot.send_message(
                chat_id=chat_id,
                text=text,
                parse_mode=ParseMode.HTML,
                reply_markup=reply_markup,
            )
        raise


def enqueue_log(title: str, lines: list[str], icon: str = "megaph") -> None:
    if not LOG_CHANNEL_ID:
        return
    body = "\n".join(f"┃ {line}" for line in lines)
    entry = (
        f"╭─── {pe(icon)} <b>{html.escape(title)}</b> ───\n"
        f"{body}\n"
        f"╰────────────────────"
    )
    try:
        LOG_QUEUE.put_nowait(entry)
    except asyncio.QueueFull:
        try:
            LOG_QUEUE.get_nowait()
            LOG_QUEUE.put_nowait(entry)
        except Exception:
            pass


def log_game_result(game_name: str, game_key: str, winner_name: str, loser_name: str, bet: float, payout: float, score_text: str) -> None:
    enqueue_log(
        f"{game_name} Match Result",
        [
            f"{pe('trophy')} <b>Winner:</b> <b>{safe_log_name(winner_name)}</b>",
            f"{pe('user')} <b>Opponent:</b> {safe_log_name(loser_name)}",
            f"{pe('stats')} <b>Score:</b> <code>{score_text}</code>",
            f"{pe('wallet')} <b>Bet:</b> <code>${bet:,.2f}</code>  •  <b>Won:</b> <code>+${payout:,.2f}</code>",
        ],
        icon=game_key,
    )


async def log_worker(main_bot) -> None:
    if HELPER_BOT_TOKEN and HELPER_BOT_TOKEN != "YAHAN_HELPER_BOT_TOKEN_DAALO":
        log_bot = Bot(token=HELPER_BOT_TOKEN)
        await log_bot.initialize()
        logging.info("Log Helper Bot initialized.")
    else:
        log_bot = main_bot
        logging.warning("HELPER_BOT_TOKEN not set; using main bot for logs.")

    while True:
        entry = await LOG_QUEUE.get()
        try:
            if not LOG_CHANNEL_ID:
                continue
            try:
                await log_bot.send_message(chat_id=LOG_CHANNEL_ID, text=entry, parse_mode=ParseMode.HTML)
            except RetryAfter as e:
                await asyncio.sleep(e.retry_after + 0.5)
                await log_bot.send_message(chat_id=LOG_CHANNEL_ID, text=entry, parse_mode=ParseMode.HTML)
            except Exception as e:
                logging.warning(f"Log channel send failed: {e}")
            await asyncio.sleep(0.35)
        finally:
            LOG_QUEUE.task_done()


def styled_btn(
    text: str,
    callback_data: Optional[str] = None,
    url: Optional[str] = None,
    switch_inline_query: Optional[str] = None,
    emoji_key: Optional[str] = None,
    color: Optional[str] = None,
) -> InlineKeyboardButton:
    kwargs = {}
    if callback_data:
        kwargs["callback_data"] = callback_data
    if url:
        kwargs["url"] = url
    if switch_inline_query is not None:
        kwargs["switch_inline_query"] = switch_inline_query

    if emoji_key and emoji_key in EMOJI_IDS:
        eid, fallback = EMOJI_IDS[emoji_key]
        if eid and eid.isdigit() and eid != "0":
            kwargs["icon_custom_emoji_id"] = eid
        else:
            text = f"{fallback} {text}"

    if color in ("primary", "success", "danger"):
        kwargs["style"] = color

    return InlineKeyboardButton(text=text, **kwargs)


def get_fair_score(game_type: str, raw_val: int) -> int:
    if game_type == "bask":
        return 1 if raw_val in (4, 5) else 0
    if game_type == "football":
        return 1 if raw_val in (3, 4, 5) else 0
    return raw_val


def format_roll_display(game_type: str, score: int) -> str:
    if game_type == "bask":
        return f"{pe('bask')}1" if score == 1 else "0"
    if game_type == "football":
        return f"{pe('football')}1" if score == 1 else "0"
    return str(score)


# ==============================================================================
# 5. PROFILE CARD RENDERER (PILLOW)
# ==============================================================================

def _load_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    bold_paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/system/fonts/Roboto-Bold.ttf",
        "/system/fonts/DroidSans-Bold.ttf",
        "/data/user/0/ru.iiec.pydroid3/files/aarch64-linux-android/share/fonts/DejaVuSans-Bold.ttf",
    ]
    reg_paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/system/fonts/Roboto-Regular.ttf",
        "/system/fonts/DroidSans.ttf",
        "/data/user/0/ru.iiec.pydroid3/files/aarch64-linux-android/share/fonts/DejaVuSans.ttf",
    ]
    for path in (bold_paths if bold else reg_paths) + bold_paths + reg_paths:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    try:
        return ImageFont.load_default(size=size)
    except Exception:
        return ImageFont.load_default()


def _fit_text(draw: ImageDraw.ImageDraw, text: str, max_width: int, start_size: int, min_size: int = 14, bold: bool = True):
    size = start_size
    while size >= min_size:
        font = _load_font(size, bold=bold)
        bbox = draw.textbbox((0, 0), text, font=font)
        if (bbox[2] - bbox[0]) <= max_width:
            return font, text
        size -= 2
    font = _load_font(min_size, bold=bold)
    trimmed = text
    while len(trimmed) > 3:
        bbox = draw.textbbox((0, 0), trimmed + "…", font=font)
        if (bbox[2] - bbox[0]) <= max_width:
            return font, trimmed + "…"
        trimmed = trimmed[:-1]
    return font, trimmed


def render_profile_card(
    template_bytes: bytes,
    avatar_bytes: Optional[bytes],
    full_name: str,
    username: str,
    member_since: str,
    total_wins: int,
    total_wagered: float,
    total_games: int,
    win_rate: float,
    biggest_win: float,
    fav_game: str,
) -> io.BytesIO:
    bg = Image.open(io.BytesIO(template_bytes)).convert("RGBA")
    W, H = bg.size
    draw = ImageDraw.Draw(bg)

    cx = int(W * 0.192)
    cy = int(H * 0.408)
    diam = int(H * 0.272)

    if avatar_bytes:
        try:
            av = Image.open(io.BytesIO(avatar_bytes)).convert("RGBA")
            min_side = min(av.size)
            left = (av.width - min_side) // 2
            top = (av.height - min_side) // 2
            av = av.crop((left, top, left + min_side, top + min_side)).resize((diam, diam), Image.Resampling.LANCZOS)
        except Exception:
            av = None
    else:
        av = None

    if av is None:
        av = Image.new("RGBA", (diam, diam), (28, 22, 46, 255))
        av_draw = ImageDraw.Draw(av)
        initial = (full_name.strip()[:1] or "P").upper()
        f_init = _load_font(int(diam * 0.45), bold=True)
        bb = av_draw.textbbox((0, 0), initial, font=f_init)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        av_draw.text(((diam - tw) // 2 - bb[0], (diam - th) // 2 - bb[1]), initial, font=f_init, fill=(255, 216, 102, 255))

    mask = Image.new("L", (diam, diam), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, diam - 1, diam - 1), fill=255)
    bg.paste(av, (cx - diam // 2, cy - diam // 2), mask)

    clean_name = re.sub(r"[^\x20-\x7E\u0400-\u04FF]", "", full_name or "").strip() or "Player"
    max_name_w = int(W * 0.195)
    f_name, disp_name = _fit_text(draw, clean_name, max_name_w, int(H * 0.036), min_size=14, bold=True)

    if username:
        uname_txt = f"@{username.lstrip('@')}"
        f_uname, disp_uname = _fit_text(draw, uname_txt, max_name_w, int(H * 0.023), min_size=12, bold=False)
        draw.text((cx, int(H * 0.610)), disp_name, font=f_name, fill=(255, 255, 255, 255), anchor="mm")
        draw.text((cx, int(H * 0.644)), disp_uname, font=f_uname, fill=(185, 192, 212, 255), anchor="mm")
    else:
        draw.text((cx, int(H * 0.625)), disp_name, font=f_name, fill=(255, 255, 255, 255), anchor="mm")

    f_date = _load_font(int(H * 0.030), bold=True)
    draw.text((int(W * 0.180), int(H * 0.816)), member_since, font=f_date, fill=(240, 244, 255, 255), anchor="lm")

    col1_x = int(W * 0.385)
    col2_x = int(W * 0.700)
    val_size = int(H * 0.062)
    max_val_w = int(W * 0.235)

    stats_layout = [
        (col1_x, int(H * 0.328), f"{total_wins:,}",           (255, 216, 102, 255)),
        (col2_x, int(H * 0.328), f"${total_wagered:,.2f}",    (92, 225, 230, 255)),
        (col1_x, int(H * 0.558), f"{total_games:,}",          (82, 242, 155, 255)),
        (col2_x, int(H * 0.546), f"{win_rate:.2f}%",          (255, 169, 77, 255)),
        (col1_x, int(H * 0.788), f"${biggest_win:,.2f}",      (255, 107, 157, 255)),
        (col2_x, int(H * 0.788), fav_game,                    (183, 132, 255, 255)),
    ]

    for x, y, val_text, color in stats_layout:
        f_val, txt = _fit_text(draw, val_text, max_val_w, val_size, min_size=18, bold=True)
        draw.text((x + 2, y + 2), txt, font=f_val, fill=(0, 0, 0, 140), anchor="lm")
        draw.text((x, y), txt, font=f_val, fill=color, anchor="lm")

    bar_x1 = col2_x
    bar_x2 = int(W * 0.925)
    bar_y1 = int(H * 0.594)
    bar_y2 = int(H * 0.608)
    bar_r = max(2, (bar_y2 - bar_y1) // 2)
    draw.rounded_rectangle((bar_x1, bar_y1, bar_x2, bar_y2), radius=bar_r, fill=(55, 42, 32, 220))
    fill_w = int((bar_x2 - bar_x1) * max(0.0, min(100.0, win_rate)) / 100.0)
    if fill_w > bar_r * 2:
        draw.rounded_rectangle((bar_x1, bar_y1, bar_x1 + fill_w, bar_y2), radius=bar_r, fill=(255, 178, 72, 255))

    out = io.BytesIO()
    bg.convert("RGB").save(out, format="PNG", optimize=True)
    out.seek(0)
    return out


# ==============================================================================
# 6. TRANSLATIONS (ENGLISH & RUSSIAN)
# ==============================================================================

TEXTS = {
    "en": {
        "force_join": (
            f"{pe('join')} <b>Subscription Required</b>\n\n"
            "To use this bot, please join both our <b>Channel</b> and <b>Group</b> first.\n"
            "After joining, tap <b>Check Subscription</b> below."
        ),
        "btn_channel": "Join Channel",
        "btn_group": "Join Group",
        "btn_check_sub": "Check Subscription",
        "btn_deposit": "Deposit",
        "btn_withdraw": "Withdraw",
        "not_joined_alert": "❌ You haven't joined both the channel and group yet!",
        "invalid_amount": f"{pe('cross')} <b>Invalid amount!</b> Please enter a valid number.",
        "min_bet_err": f"{pe('cross')} Minimum bet is <code>{MIN_BET}</code> {XROCKET_CURRENCY}.",
        "start_msg": (
            f"{pe('welcome')} <b>Smug Games — PvP Bot</b>\n\n"
            f"Play real-time <b>1v1 PvP Games</b> and win <b>{PAYOUT_MULTIPLIER}x</b> on every victory!\n\n"
            f"{pe('dice')} <b>Available Games (<code>/games</code>):</b>\n"
            f"<blockquote>• {pe('dice')} <code>/dice amount</code> — Dice\n"
            f"• {pe('dart')} <code>/dart amount</code> — Darts\n"
            f"• {pe('bask')} <code>/bask amount</code> — Basketball\n"
            f"• {pe('football')} <code>/football amount</code> — Football\n"
            f"• {pe('bowl')} <code>/bowl amount</code> — Bowling</blockquote>\n\n"
            f"{pe('fire')} <b>Wallet & Commands:</b>\n"
            f"• <code>/race</code> — $10 Race & Event History\n"
            f"• <code>/cheque</code> — Create & manage cheques\n"
            f"• <code>/cancel</code> — Cancel waiting match & refund\n"
            f"• <code>/profile</code> / <code>stats</code> — Player Profile Card\n"
            f"• <code>/deposit</code> / <code>/withdraw</code> / <code>/bal</code>\n"
            f"• <code>/tip amount</code> (reply) — Send tip\n\n"
            f"{pe('wallet')} <b>Your Balance:</b> <code>{{balance}}</code> {XROCKET_CURRENCY}"
        ),
        "games_list": (
            f"{pe('welcome')} <b>Available PvP Games</b>\n\n"
            f"<blockquote>• {pe('dice')} <b>Dice</b> — <code>/dice amount</code> (1–6)\n"
            f"• {pe('dart')} <b>Darts</b> — <code>/dart amount</code> (1–6)\n"
            f"• {pe('bask')} <b>Basketball</b> — <code>/bask amount</code> (0/1)\n"
            f"• {pe('football')} <b>Football</b> — <code>/football amount</code> (0/1)\n"
            f"• {pe('bowl')} <b>Bowling</b> — <code>/bowl amount</code> (1–6)</blockquote>\n\n"
            f"{pe('fire')} <b>Quick:</b> <code>/dice all</code> | <code>/dice half</code> | <code>/dice 10 2d3w c</code>\n"
            f"{pe('trophy')} <b>Win Payout:</b> <b>{PAYOUT_MULTIPLIER}x</b> | <b>Min Bet:</b> <code>{MIN_BET}</code>"
        ),
        "play_in_group_only": (
            f"{pe('group')} <b>Games can only be played in our official group!</b>\n\n"
            "Join the group below and send your game command there."
        ),
        "no_waiting_match": f"{pe('cross')} You don't have any waiting match to cancel.",
        "cancelled_all": f"{pe('check')} Cancelled <b>{{count}}</b> waiting match(es) and refunded <code>{{refund}}</code> {XROCKET_CURRENCY}.",
        "unlocked": "Unlocked",
        "locked": "Locked",
        # --- Gifts ---
        "btn_claim_gift": "Claim Gift 🧸",
        "gift_claim_prompt": (
            f"{pe('trophy')} <b>Special Gift for {{target}}!</b>\n\n"
            "<blockquote>Click on the button below to claim your <b>50⭐ New Teddy</b> gift.\n"
            "<i>Only {{target}} can claim this gift.</i></blockquote>"
        ),
        "gift_claimed_ok": (
            f"{pe('check')} <b>Gift Claimed!</b>\n\n"
            "🧸 Your <b>50⭐ New Teddy</b> gift has been sent to your Telegram profile!"
        ),
        "gift_claim_fail": f"{pe('cross')} Could not send gift right now: <code>{{reason}}</code>. Please try again later.",
        # --- Deposit Flow ---
        "dep_choose_opt": (
            f"{pe('wallet')} <b>Deposit — Choose an option</b>\n\n"
            f"{pe('point')} Minimum deposit: <b>{MIN_DEPOSIT} {XROCKET_CURRENCY}</b>\n"
            "Select a payment method below:"
        ),
        "dep_choose_amt": (
            f"{pe('wallet')} <b>xRocket Deposit</b>\n\n"
            f"{pe('point')} Choose an amount below or <b>type your custom amount</b> (Min: <code>{MIN_DEPOSIT}</code> {XROCKET_CURRENCY}):"
        ),
        "dep_cwallet_info": (
            f"{pe('wallet')} <b>CWallet Deposit</b>\n\n"
            f"{pe('point')} <b>In the group:</b>\n"
            "<code>/tip AMOUNT COIN {{recipient}}</code>\n"
            "<i>or</i> <code>cc AMOUNT COIN {{recipient}}</code>\n\n"
            f"{pe('user')} <b>Recipient:</b> <code>{{recipient}}</code>\n"
            f"{pe('check')} <b>All coins accepted</b> (except <b>BLK</b> — ignored).\n"
            f"{pe('clock')} Balance credits <b>automatically</b> as soon as tip is confirmed!"
        ),
        "dep_created": (
            f"<b>Deposit amount:</b> <code>{{amount}}</code> {pe('wallet')}\n\n"
            "<b>Tap below to pay the invoice!</b>"
        ),
        "btn_pay": "Pay",
        "btn_change_amt": "Change amount",
        "btn_back": "< Back",
        "invalid_dep_amt": f"{pe('cross')} Invalid amount! Minimum deposit is <code>{MIN_DEPOSIT}</code> {XROCKET_CURRENCY}.",
        "dep_success": (
            f"{pe('check')} <b>Deposit Confirmed!</b>\n\n"
            f"{pe('wallet')} <b>Added:</b> <code>+{{amount}}</code> {XROCKET_CURRENCY}\n"
            f"{pe('stats')} <b>New Balance:</b> <code>{{balance}}</code> {XROCKET_CURRENCY}"
        ),
        # --- Withdraw Flow ---
        "wd_choose_opt": (
            f"{pe('wallet')} <b>Withdraw — Choose an option</b>\n\n"
            f"{pe('stats')} <b>Your Balance:</b> <code>{{balance}}</code> {XROCKET_CURRENCY}\n"
            f"{pe('point')} Minimum withdraw: <b>{MIN_WITHDRAW} {XROCKET_CURRENCY}</b>\n\n"
            "Select a withdrawal method below:"
        ),
        "wd_enter_amt": (
            f"{pe('wallet')} <b>{{method}} Auto Withdraw ({XROCKET_CURRENCY} only)</b>\n\n"
            f"{pe('stats')} <b>Available Balance:</b> <code>{{balance}}</code> {XROCKET_CURRENCY}\n"
            f"{pe('point')} <b>Type the amount</b> you want to withdraw (Min: <code>{MIN_WITHDRAW}</code> {XROCKET_CURRENCY}):"
        ),
        "wd_need_username": (
            f"{pe('cross')} <b>Telegram @username Required!</b>\n\n"
            "To withdraw via <b>CWallet</b>, please set a Telegram <b>@username</b> in your profile settings first, then try again."
        ),
        "wd_cwallet_offline": f"{pe('cross')} CWallet userbot is currently offline. Please contact admin.",
        "wd_cwallet_nofunds": f"{pe('cross')} CWallet reserve is currently low. Please try again later or use xRocket.",
        "invalid_wd_amt": f"{pe('cross')} Invalid amount! Minimum withdraw is <code>{MIN_WITHDRAW}</code> {XROCKET_CURRENCY}.",
        "wd_locked": f"{pe('lock')} <b>Withdraw is locked on your account!</b> Contact admin.",
        "wd_pending_admin": (
            f"{pe('clock')} <b>Withdrawal Pending Admin Approval</b>\n\n"
            f"<blockquote>{pe('wallet')} <b>Amount:</b> <code>{{amount}}</code> {XROCKET_CURRENCY}\n"
            f"{pe('gear')} <b>Method:</b> {{method}}\n"
            f"{pe('list')} <b>ID:</b> <code>{{wd_id}}</code></blockquote>\n\n"
            f"Withdrawals above <b>${ADMIN_APPROVE_WITHDRAW_LIMIT:g}</b> require admin approval. You will be notified once processed."
        ),
        "wd_rejected_user": (
            f"{pe('cross')} <b>Withdrawal Rejected</b>\n\n"
            f"Your withdrawal of <code>{{amount}}</code> {XROCKET_CURRENCY} was rejected by admin and refunded to your balance."
        ),
        "wd_success": (
            f"{pe('check')} <b>Withdrawal Sent via {{method}}!</b>\n\n"
            f"{pe('wallet')} <b>Amount:</b> <code>{{amount}}</code> {XROCKET_CURRENCY}\n"
            f"{pe('stats')} <b>Remaining Balance:</b> <code>{{balance}}</code> {XROCKET_CURRENCY}"
        ),
        "wd_failed": f"{pe('cross')} <b>Withdrawal failed:</b> {{reason}}\nYour balance has been refunded.",
        # --- Cheques ---
        "chq_locked": f"{pe('lock')} <b>Cheques are locked on your account!</b> Contact admin.",
        "cheque_panel": (
            f"{pe('wallet')} <b>Cheques Panel</b>\n\n"
            f"<blockquote>Create single or multi-user cheques and share them anywhere!\n"
            f"Inline shortcut: <code>@{{bot_user}} amount [@user] [message]</code></blockquote>\n\n"
            f"{pe('stats')} <b>Your Balance:</b> <code>{{balance}}</code> {XROCKET_CURRENCY}"
        ),
        "btn_chq_create": "Create Cheque",
        "btn_chq_active": "Active Cheques",
        "btn_chq_share": "Share Cheque",
        "btn_chq_delete": "Delete & Refund",
        "btn_chq_claim": "Claim Cheque",
        "chq_ask_amt": (
            f"{pe('wallet')} <b>Create Cheque — Step 1/2</b>\n\n"
            f"{pe('stats')} <b>Balance:</b> <code>{{balance}}</code> {XROCKET_CURRENCY}\n"
            f"{pe('point')} Enter total cheque amount (Min: <code>{MIN_CHEQUE}</code> {XROCKET_CURRENCY}):"
        ),
        "chq_ask_users": (
            f"{pe('user')} <b>Create Cheque — Step 2/2</b>\n\n"
            f"{pe('wallet')} <b>Amount:</b> <code>{{amount}}</code> {XROCKET_CURRENCY}\n"
            f"{pe('point')} How many users can collect this cheque? (Enter <code>1</code> for single or e.g. <code>5</code> for multi-cheque):"
        ),
        "chq_invalid_amt": f"{pe('cross')} Invalid amount! Minimum cheque is <code>{MIN_CHEQUE}</code> {XROCKET_CURRENCY}.",
        "chq_invalid_users": f"{pe('cross')} Enter a valid number of users (1 to 1000) such that each user gets at least 0.01.",
        "chq_created": (
            f"{pe('check')} <b>Cheque Created!</b>\n\n"
            f"<blockquote>{pe('wallet')} <b>Total:</b> <code>{{amount}}</code> {XROCKET_CURRENCY}\n"
            f"{pe('user')} <b>Activations:</b> <code>0/{{max_claims}}</code> (<code>{{per_claim}}</code> each)\n"
            f"{pe('list')} <b>Code:</b> <code>{{code}}</code></blockquote>\n\n"
            "Tap <b>Share Cheque</b> below or type <code>@{{bot_user}} {{code}}</code> in any chat!"
        ),
        "chq_no_active": f"{pe('list')} You have no active cheques right now.",
        "chq_active_list": f"{pe('list')} <b>Your Active Cheques</b>\n\nTap a cheque to view, share, or delete & refund:",
        "chq_detail": (
            f"{pe('wallet')} <b>Cheque Details</b>\n\n"
            f"<blockquote>{pe('list')} <b>Code:</b> <code>{{code}}</code>\n"
            f"{pe('wallet')} <b>Remaining:</b> <code>{{remaining}}</code> / <code>{{amount}}</code> {XROCKET_CURRENCY}\n"
            f"{pe('user')} <b>Claimed:</b> <code>{{claimed}}</code> / <code>{{max_claims}}</code> (<code>{{per_claim}}</code> each)"
            "{{target_line}}</blockquote>"
        ),
        "chq_deleted": f"{pe('check')} Cheque deleted and <code>{{refund}}</code> {XROCKET_CURRENCY} refunded to your balance!",
        "chq_claimed_you": (
            f"{pe('check')} <b>Cheque Activated!</b>\n\n"
            f"{pe('wallet')} <b>Received:</b> <code>+{{amount}}</code> {XROCKET_CURRENCY}\n"
            f"{pe('stats')} <b>New Balance:</b> <code>{{balance}}</code> {XROCKET_CURRENCY}"
        ),
        "chq_activated_notify": (
            f"{pe('check')} <b>{{claimer}}</b> activated your cheque of <code>{{amount}}</code> {XROCKET_CURRENCY}!"
        ),
        "chq_not_found": f"{pe('cross')} Cheque not found or already fully claimed.",
        "chq_already_claimed": f"{pe('cross')} You have already claimed this cheque!",
        "chq_wrong_user": f"{pe('lock')} This personal cheque is only for <b>@{{target}}</b>!",
        # --- Games (Quoted & Compact) ---
        "cmd_usage": (
            f"{pe('dice')} <b>Usage:</b>\n"
            "<blockquote>• <code>/{cmd} 10</code> | <code>/{cmd} all</code> | <code>/{cmd} half</code>\n"
            "• <code>/{cmd} 10 1d1w</code> (Normal)\n"
            "• <code>/{cmd} 10 3d3w c</code> (Crazy)</blockquote>"
        ),
        "btn_normal": "Normal",
        "btn_crazy": "Crazy",
        "btn_1_roll": "1 Roll",
        "btn_2_rolls": "2 Rolls",
        "btn_3_rolls": "3 Rolls",
        "btn_restart": "Restart Match",
        "choose_mode": (
            "{emoji} <b>{game_name} — Select Mode</b>\n"
            f"<blockquote>{pe('wallet')} <b>Bet:</b> <code>{{bet}}</code>\n"
            f"{pe('fire')} <b>Normal:</b> Highest score wins\n"
            f"{pe('dice')} <b>Crazy:</b> Lowest score wins</blockquote>"
        ),
        "choose_points": (
            "{emoji} <b>{game_name} — Target Points</b>\n"
            f"<blockquote>{pe('wallet')} <b>Bet:</b> <code>{{bet}}</code> | <b>Mode:</b> {{mode_name}}</blockquote>"
        ),
        "choose_rolls": (
            "{emoji} <b>{game_name} — Rolls Per Round</b>\n"
            f"<blockquote>{pe('wallet')} <b>Bet:</b> <code>{{bet}}</code> | <b>Mode:</b> {{mode_name}} | <b>Points:</b> {{points}}</blockquote>"
        ),
        "mode_normal": "Normal",
        "mode_crazy": "Crazy",
        "match_open": (
            f"{pe('fire')} <b>New PvP Match — {{game_name}}</b>\n"
            f"<blockquote>{pe('user')} <b>Creator:</b> {{p1_name}}\n"
            f"{pe('wallet')} <b>Bet:</b> <code>{{bet}}</code> | {pe('trophy')} <b>Win:</b> <code>{{win}}</code>\n"
            f"{pe('gear')} <b>Mode:</b> {{mode_name}} | <b>Format:</b> {{rolls}}d{{wins}}w</blockquote>"
        ),
        "btn_accept": "Accept Match",
        "btn_cancel": "Cancel",
        "match_started": (
            f"{pe('fire')} <b>Match Started — {{game_name}} ({{mode_name}})</b>\n"
            f"<blockquote>{pe('user')} <b>{{p1_name}}</b> vs <b>{{p2_name}}</b>\n"
            f"{pe('wallet')} <b>Bet:</b> <code>{{bet}}</code> | {pe('trophy')} <b>Win:</b> <code>{{win}}</code>\n"
            f"{pe('dart')} <b>Target:</b> {{wins}} pts ({{rolls}} roll/round)</blockquote>\n"
            f"{pe('point')} Both send {{raw_emoji}} (<b>{{rolls}}x</b>) | {pe('clock')} 40sec auto-roll"
        ),
        "roll_remaining": f"{pe('point')} {{mention}}, <b>{{rem}}</b> roll(s) left! Send {{raw_emoji}}",
        "extra_roll_wait": f"{pe('clock')} {{mention}}, wait for {{opp_mention}} to roll.",
        "your_turn_roll": f"{pe('point')} {{mention}}, your turn! Send {{raw_emoji}} (<b>{{rem}}x</b>).",
        "round_draw": f"{pe('draw')} <b>Draw! Roll again.</b>",
        "round_win_line": f"{pe('fire')} <b>{{winner}}</b> wins the round!",
        "round_result": (
            "{emoji} <b>Round {rnum} Result</b>\n"
            f"<blockquote>{pe('user')} <b>{{p1_name}}:</b> [{{r1_list}}] = <b>{{s1}}</b>\n"
            f"{pe('user')} <b>{{p2_name}}:</b> [{{r2_list}}] = <b>{{s2}}</b>\n"
            f"{pe('megaph')} {{round_outcome}}\n"
            f"{pe('stats')} <b>Score:</b> {{p1_name}} <b>{{w1}}</b> — <b>{{w2}}</b> {{p2_name}} (Target: {{target}})</blockquote>\n"
            f"{pe('point')} Send {{raw_emoji}} (<b>{{rolls}}x</b>) for Round {{next_rnum}}!"
        ),
        "match_finished": (
            f"{pe('trophy')} <b>MATCH FINISHED — {{game_name}} ({{mode_name}})</b>\n"
            f"<blockquote>{pe('user')} <b>{{p1_name}}:</b> [{{r1_list}}] = <b>{{s1}}</b>\n"
            f"{pe('user')} <b>{{p2_name}}:</b> [{{r2_list}}] = <b>{{s2}}</b>\n"
            f"{pe('stats')} <b>Final Score:</b> {{p1_name}} <b>{{w1}}</b> — <b>{{w2}}</b> {{p2_name}}\n"
            f"{pe('trophy')} <b>Winner:</b> {{winner_name}} | <code>+{{payout}}</code></blockquote>"
        ),
        "bal_msg": f"{pe('wallet')} <b>Your Balance:</b> <code>{{balance}}</code> {XROCKET_CURRENCY}",
        "low_balance": f"{pe('cross')} Insufficient balance! Your balance: <code>{{balance}}</code>",
        "max_games": f"{pe('cross')} You can only play <b>{MAX_ACTIVE_GAMES} game</b> at a time! Finish your current match first.",
        "group_max_games": f"{pe('clock')} Already <b>{MAX_GROUP_GAMES} games</b> are running in the group! Please wait for one to finish.",
        "match_cancelled": f"{pe('check')} Match cancelled and <code>{{bet}}</code> refunded.",
        "tip_usage": f"{pe('wallet')} Reply to a user with <code>/tip amount</code> or <code>tip amount</code>.",
        "tip_locked": f"{pe('lock')} <b>Tip is locked on your account!</b> Contact admin.",
        "tip_success": (
            f"{pe('check')} <b>Tip Sent!</b>\n"
            f"{pe('user')} <b>From:</b> {{sender}}\n"
            f"{pe('user')} <b>To:</b> {{receiver}}\n"
            f"{pe('wallet')} <b>Amount:</b> <code>{{amount}}</code>"
        ),
        # --- Race ---
        "race_title": f"{pe('trophy')} <b>Smug Games — $10 Race</b>",
        "race_no_active": (
            f"{pe('trophy')} <b>Smug Games — $10 Race</b>\n\n"
            "<blockquote>No active race right now. Check <b>Event History</b> below for past winners!</blockquote>"
        ),
        "race_body": (
            f"{pe('trophy')} <b>Smug Games — $10 Race</b>\n\n"
            "<blockquote>{board}</blockquote>\n\n"
            f"{pe('clock')} <b>Ends in:</b> <code>{{time_left}}</code>\n"
            f"{pe('wallet')} <b>Prizes:</b> 1st <code>$5</code> • 2nd <code>$3</code> • 3rd <code>$2</code>"
        ),
        "race_empty_board": "No wagers yet. Play PvP games to enter the Top 5!",
        "btn_event_history": "Event History",
        "race_history_title": f"{pe('list')} <b>Race Event History</b>\n\n",
        "race_no_history": f"{pe('list')} <b>Race Event History</b>\n\n<blockquote>No completed races yet.</blockquote>",
    },
    "ru": {
        "force_join": (
            f"{pe('join')} <b>Требуется подписка</b>\n\n"
            "Чтобы пользоваться ботом, сначала подпишитесь на наш <b>Канал</b> и <b>Группу</b>.\n"
            "После подписки нажмите <b>Проверить подписку</b> ниже."
        ),
        "btn_channel": "Подписаться на канал",
        "btn_group": "Вступить в группу",
        "btn_check_sub": "Проверить подписку",
        "btn_deposit": "Пополнить",
        "btn_withdraw": "Вывести",
        "not_joined_alert": "❌ Вы ещё не подписались на канал и группу!",
        "invalid_amount": f"{pe('cross')} <b>Неверная сумма!</b> Введите корректное число.",
        "min_bet_err": f"{pe('cross')} Минимальная ставка: <code>{MIN_BET}</code> {XROCKET_CURRENCY}.",
        "start_msg": (
            f"{pe('welcome')} <b>Smug Games — PvP Bot</b>\n\n"
            f"Играйте в <b>1v1 PvP игры</b> и выигрывайте <b>{PAYOUT_MULTIPLIER}x</b>!\n\n"
            f"{pe('dice')} <b>Игры (<code>/games</code>):</b>\n"
            f"<blockquote>• {pe('dice')} <code>/dice сумма</code> — Кубик\n"
            f"• {pe('dart')} <code>/dart сумма</code> — Дартс\n"
            f"• {pe('bask')} <code>/bask сумма</code> — Баскетбол\n"
            f"• {pe('football')} <code>/football сумма</code> — Футбол\n"
            f"• {pe('bowl')} <code>/bowl сумма</code> — Боулинг</blockquote>\n\n"
            f"{pe('fire')} <b>Кошелёк и команды:</b>\n"
            f"• <code>/race</code> — Гонка на $10 и история\n"
            f"• <code>/cheque</code> — Создать и управлять чеками\n"
            f"• <code>/cancel</code> — Отменить игру и вернуть ставку\n"
            f"• <code>/profile</code> / <code>stats</code> — Карточка профиля\n"
            f"• <code>/deposit</code> / <code>/withdraw</code> / <code>/bal</code>\n"
            f"• <code>/tip сумма</code> (ответом) — Чаевые\n\n"
            f"{pe('wallet')} <b>Ваш баланс:</b> <code>{{balance}}</code> {XROCKET_CURRENCY}"
        ),
        "games_list": (
            f"{pe('welcome')} <b>Доступные PvP Игры</b>\n\n"
            f"<blockquote>• {pe('dice')} <b>Кубик</b> — <code>/dice сумма</code> (1–6)\n"
            f"• {pe('dart')} <b>Дартс</b> — <code>/dart сумма</code> (1–6)\n"
            f"• {pe('bask')} <b>Баскетбол</b> — <code>/bask сумма</code> (0/1)\n"
            f"• {pe('football')} <b>Футбол</b> — <code>/football сумма</code> (0/1)\n"
            f"• {pe('bowl')} <b>Боулинг</b> — <code>/bowl сумма</code> (1–6)</blockquote>\n\n"
            f"{pe('fire')} <b>Быстро:</b> <code>/dice all</code> | <code>/dice half</code> | <code>/dice 10 2d3w c</code>\n"
            f"{pe('trophy')} <b>Выплата:</b> <b>{PAYOUT_MULTIPLIER}x</b> | <b>Мин. ставка:</b> <code>{MIN_BET}</code>"
        ),
        "play_in_group_only": (
            f"{pe('group')} <b>Играть можно только в нашей официальной группе!</b>\n\n"
            "Перейдите в группу ниже и отправьте команду игры там."
        ),
        "no_waiting_match": f"{pe('cross')} У вас нет активных ожидающих игр для отмены.",
        "cancelled_all": f"{pe('check')} Отменено <b>{{count}}</b> игр(ы) и возвращено <code>{{refund}}</code> {XROCKET_CURRENCY}.",
        "unlocked": "Открыт",
        "locked": "Заблокирован",
        # --- Gifts ---
        "btn_claim_gift": "Забрать подарок 🧸",
        "gift_claim_prompt": (
            f"{pe('trophy')} <b>Специальный подарок для {{target}}!</b>\n\n"
            "<blockquote>Нажмите на кнопку ниже, чтобы забрать подарок <b>50⭐ New Teddy</b>.\n"
            "<i>Только {{target}} может забрать этот подарок.</i></blockquote>"
        ),
        "gift_claimed_ok": (
            f"{pe('check')} <b>Подарок получен!</b>\n\n"
            "🧸 Ваш подарок <b>50⭐ New Teddy</b> отправлен в ваш профиль Telegram!"
        ),
        "gift_claim_fail": f"{pe('cross')} Не удалось отправить подарок: <code>{{reason}}</code>. Попробуйте позже.",
        # --- Deposit Flow ---
        "dep_choose_opt": (
            f"{pe('wallet')} <b>Пополнение — Выберите способ</b>\n\n"
            f"{pe('point')} Минимум: <b>{MIN_DEPOSIT} {XROCKET_CURRENCY}</b>\n"
            "Выберите способ оплаты ниже:"
        ),
        "dep_choose_amt": (
            f"{pe('wallet')} <b>Пополнение через xRocket</b>\n\n"
            f"{pe('point')} Выберите сумму ниже или <b>введите свою сумму</b> (Мин: <code>{MIN_DEPOSIT}</code> {XROCKET_CURRENCY}):"
        ),
        "dep_cwallet_info": (
            f"{pe('wallet')} <b>Пополнение через CWallet</b>\n\n"
            f"{pe('point')} <b>В группе отправьте:</b>\n"
            "<code>/tip СУММА МОНЕТА {{recipient}}</code>\n"
            "<i>или</i> <code>cc СУММА МОНЕТА {{recipient}}</code>\n\n"
            f"{pe('user')} <b>Получатель:</b> <code>{{recipient}}</code>\n"
            f"{pe('check')} <b>Принимаются все монеты</b> (кроме <b>BLK</b> — игнорируется).\n"
            f"{pe('clock')} Баланс зачислится <b>автоматически</b> после подтверждения!"
        ),
        "dep_created": (
            f"<b>Сумма депозита:</b> <code>{{amount}}</code> {pe('wallet')}\n\n"
            "<b>Нажмите ниже, чтобы оплатить счёт!</b>"
        ),
        "btn_pay": "Оплатить",
        "btn_change_amt": "Изменить сумму",
        "btn_back": "< Назад",
        "invalid_dep_amt": f"{pe('cross')} Неверная сумма! Минимальный депозит: <code>{MIN_DEPOSIT}</code> {XROCKET_CURRENCY}.",
        "dep_success": (
            f"{pe('check')} <b>Депозит зачислен!</b>\n\n"
            f"{pe('wallet')} <b>Пополнено:</b> <code>+{{amount}}</code> {XROCKET_CURRENCY}\n"
            f"{pe('stats')} <b>Новый баланс:</b> <code>{{balance}}</code> {XROCKET_CURRENCY}"
        ),
        # --- Withdraw Flow ---
        "wd_choose_opt": (
            f"{pe('wallet')} <b>Вывод — Выберите способ</b>\n\n"
            f"{pe('stats')} <b>Ваш баланс:</b> <code>{{balance}}</code> {XROCKET_CURRENCY}\n"
            f"{pe('point')} Минимум: <b>{MIN_WITHDRAW} {XROCKET_CURRENCY}</b>\n\n"
            "Выберите способ вывода ниже:"
        ),
        "wd_enter_amt": (
            f"{pe('wallet')} <b>Авто-вывод {{method}} (только {XROCKET_CURRENCY})</b>\n\n"
            f"{pe('stats')} <b>Доступный баланс:</b> <code>{{balance}}</code> {XROCKET_CURRENCY}\n"
            f"{pe('point')} <b>Введите сумму</b> для вывода (Мин: <code>{MIN_WITHDRAW}</code> {XROCKET_CURRENCY}):"
        ),
        "wd_need_username": (
            f"{pe('cross')} <b>Нужен Telegram @username!</b>\n\n"
            "Чтобы вывести через <b>CWallet</b>, сначала установите <b>@username</b> в настройках Telegram и попробуйте снова."
        ),
        "wd_cwallet_offline": f"{pe('cross')} CWallet юзербот сейчас не в сети. Свяжитесь с админом.",
        "wd_cwallet_nofunds": f"{pe('cross')} В резерве CWallet сейчас недостаточно средств. Попробуйте позже или выберите xRocket.",
        "invalid_wd_amt": f"{pe('cross')} Неверная сумма! Минимальный вывод: <code>{MIN_WITHDRAW}</code> {XROCKET_CURRENCY}.",
        "wd_locked": f"{pe('lock')} <b>Вывод заблокирован на вашем аккаунте!</b> Свяжитесь с админом.",
        "wd_pending_admin": (
            f"{pe('clock')} <b>Вывод ожидает подтверждения админа</b>\n\n"
            f"<blockquote>{pe('wallet')} <b>Сумма:</b> <code>{{amount}}</code> {XROCKET_CURRENCY}\n"
            f"{pe('gear')} <b>Способ:</b> {{method}}\n"
            f"{pe('list')} <b>ID:</b> <code>{{wd_id}}</code></blockquote>\n\n"
            f"Выводы свыше <b>${ADMIN_APPROVE_WITHDRAW_LIMIT:g}</b> требуют подтверждения админа. Вы получите уведомление."
        ),
        "wd_rejected_user": (
            f"{pe('cross')} <b>Вывод отклонён</b>\n\n"
            f"Ваш вывод на сумму <code>{{amount}}</code> {XROCKET_CURRENCY} отклонён админом и возвращён на баланс."
        ),
        "wd_success": (
            f"{pe('check')} <b>Вывод отправлен через {{method}}!</b>\n\n"
            f"{pe('wallet')} <b>Сумма:</b> <code>{{amount}}</code> {XROCKET_CURRENCY}\n"
            f"{pe('stats')} <b>Остаток баланса:</b> <code>{{balance}}</code> {XROCKET_CURRENCY}"
        ),
        "wd_failed": f"{pe('cross')} <b>Ошибка вывода:</b> {{reason}}\nСредства возвращены на баланс.",
        # --- Cheques ---
        "chq_locked": f"{pe('lock')} <b>Создание чеков заблокировано на вашем аккаунте!</b> Свяжитесь с админом.",
        "cheque_panel": (
            f"{pe('wallet')} <b>Панель чеков</b>\n\n"
            f"<blockquote>Создавайте обычные или мульти-чеки и делитесь ими в любом чате!\n"
            f"Быстрый инлайн: <code>@{{bot_user}} сумма [@user] [текст]</code></blockquote>\n\n"
            f"{pe('stats')} <b>Ваш баланс:</b> <code>{{balance}}</code> {XROCKET_CURRENCY}"
        ),
        "btn_chq_create": "Создать чек",
        "btn_chq_active": "Активные чеки",
        "btn_chq_share": "Поделиться чеком",
        "btn_chq_delete": "Удалить и вернуть",
        "btn_chq_claim": "Забрать чек",
        "chq_ask_amt": (
            f"{pe('wallet')} <b>Создание чека — Шаг 1/2</b>\n\n"
            f"{pe('stats')} <b>Баланс:</b> <code>{{balance}}</code> {XROCKET_CURRENCY}\n"
            f"{pe('point')} Введите общую сумму чека (Мин: <code>{MIN_CHEQUE}</code> {XROCKET_CURRENCY}):"
        ),
        "chq_ask_users": (
            f"{pe('user')} <b>Создание чека — Шаг 2/2</b>\n\n"
            f"{pe('wallet')} <b>Сумма:</b> <code>{{amount}}</code> {XROCKET_CURRENCY}\n"
            f"{pe('point')} Сколько пользователей могут активировать чек? (Введите <code>1</code> или, например, <code>5</code>):"
        ),
        "chq_invalid_amt": f"{pe('cross')} Неверная сумма! Минимальный чек: <code>{MIN_CHEQUE}</code> {XROCKET_CURRENCY}.",
        "chq_invalid_users": f"{pe('cross')} Введите число пользователей (от 1 до 1000), чтобы на каждого выходило минимум 0.01.",
        "chq_created": (
            f"{pe('check')} <b>Чек создан!</b>\n\n"
            f"<blockquote>{pe('wallet')} <b>Сумма:</b> <code>{{amount}}</code> {XROCKET_CURRENCY}\n"
            f"{pe('user')} <b>Активации:</b> <code>0/{{max_claims}}</code> (по <code>{{per_claim}}</code>)\n"
            f"{pe('list')} <b>Код:</b> <code>{{code}}</code></blockquote>\n\n"
            "Нажмите <b>Поделиться чеком</b> или напишите <code>@{{bot_user}} {{code}}</code> в любом чате!"
        ),
        "chq_no_active": f"{pe('list')} У вас сейчас нет активных чеков.",
        "chq_active_list": f"{pe('list')} <b>Ваши активные чеки</b>\n\nНажмите на чек, чтобы поделиться или удалить:",
        "chq_detail": (
            f"{pe('wallet')} <b>Детали чека</b>\n\n"
            f"<blockquote>{pe('list')} <b>Код:</b> <code>{{code}}</code>\n"
            f"{pe('wallet')} <b>Осталось:</b> <code>{{remaining}}</code> / <code>{{amount}}</code> {XROCKET_CURRENCY}\n"
            f"{pe('user')} <b>Активировано:</b> <code>{{claimed}}</code> / <code>{{max_claims}}</code> (по <code>{{per_claim}}</code>)"
            "{{target_line}}</blockquote>"
        ),
        "chq_deleted": f"{pe('check')} Чек удалён, <code>{{refund}}</code> {XROCKET_CURRENCY} возвращено на баланс!",
        "chq_claimed_you": (
            f"{pe('check')} <b>Чек активирован!</b>\n\n"
            f"{pe('wallet')} <b>Получено:</b> <code>+{{amount}}</code> {XROCKET_CURRENCY}\n"
            f"{pe('stats')} <b>Новый баланс:</b> <code>{{balance}}</code> {XROCKET_CURRENCY}"
        ),
        "chq_activated_notify": (
            f"{pe('check')} <b>{{claimer}}</b> активировал(а) ваш чек на <code>{{amount}}</code> {XROCKET_CURRENCY}!"
        ),
        "chq_not_found": f"{pe('cross')} Чек не найден или уже полностью активирован.",
        "chq_already_claimed": f"{pe('cross')} Вы уже активировали этот чек!",
        "chq_wrong_user": f"{pe('lock')} Этот персональный чек только для <b>@{{target}}</b>!",
        # --- Games (Quoted & Compact) ---
        "cmd_usage": (
            f"{pe('dice')} <b>Использование:</b>\n"
            "<blockquote>• <code>/{cmd} 10</code> | <code>/{cmd} all</code> | <code>/{cmd} half</code>\n"
            "• <code>/{cmd} 10 1d1w</code> (Обычный)\n"
            "• <code>/{cmd} 10 3d3w c</code> (Crazy)</blockquote>"
        ),
        "btn_normal": "Обычный",
        "btn_crazy": "Crazy",
        "btn_1_roll": "1 Бросок",
        "btn_2_rolls": "2 Броска",
        "btn_3_rolls": "3 Броска",
        "btn_restart": "Реванш",
        "choose_mode": (
            "{emoji} <b>{game_name} — Выберите режим</b>\n"
            f"<blockquote>{pe('wallet')} <b>Ставка:</b> <code>{{bet}}</code>\n"
            f"{pe('fire')} <b>Обычный:</b> Больше = победа\n"
            f"{pe('dice')} <b>Crazy:</b> Меньше = победа</blockquote>"
        ),
        "choose_points": (
            "{emoji} <b>{game_name} — До скольки очков</b>\n"
            f"<blockquote>{pe('wallet')} <b>Ставка:</b> <code>{{bet}}</code> | <b>Режим:</b> {{mode_name}}</blockquote>"
        ),
        "choose_rolls": (
            "{emoji} <b>{game_name} — Бросков за раунд</b>\n"
            f"<blockquote>{pe('wallet')} <b>Ставка:</b> <code>{{bet}}</code> | <b>Режим:</b> {{mode_name}} | <b>Очки:</b> {{points}}</blockquote>"
        ),
        "mode_normal": "Обычный",
        "mode_crazy": "Crazy",
        "match_open": (
            f"{pe('fire')} <b>Новая PvP игра — {{game_name}}</b>\n"
            f"<blockquote>{pe('user')} <b>Создатель:</b> {{p1_name}}\n"
            f"{pe('wallet')} <b>Ставка:</b> <code>{{bet}}</code> | {pe('trophy')} <b>Выигрыш:</b> <code>{{win}}</code>\n"
            f"{pe('gear')} <b>Режим:</b> {{mode_name}} | <b>Формат:</b> {{rolls}}d{{wins}}w</blockquote>"
        ),
        "btn_accept": "Принять игру",
        "btn_cancel": "Отменить",
        "match_started": (
            f"{pe('fire')} <b>Игра началась — {{game_name}} ({{mode_name}})</b>\n"
            f"<blockquote>{pe('user')} <b>{{p1_name}}</b> vs <b>{{p2_name}}</b>\n"
            f"{pe('wallet')} <b>Ставка:</b> <code>{{bet}}</code> | {pe('trophy')} <b>Выигрыш:</b> <code>{{win}}</code>\n"
            f"{pe('dart')} <b>Цель:</b> {{wins}} очк. ({{rolls}} броск./раунд)</blockquote>\n"
            f"{pe('point')} Оба отправьте {{raw_emoji}} (<b>{{rolls}}x</b>) | {pe('clock')} авто-бросок 40c"
        ),
        "roll_remaining": f"{pe('point')} {{mention}}, осталось <b>{{rem}}</b> броск(а/ов)! Отправьте {{raw_emoji}}",
        "extra_roll_wait": f"{pe('clock')} {{mention}}, подождите бросок {{opp_mention}}.",
        "your_turn_roll": f"{pe('point')} {{mention}}, ваша очередь! Отправьте {{raw_emoji}} (<b>{{rem}}x</b>).",
        "round_draw": f"{pe('draw')} <b>Ничья! Бросайте снова.</b>",
        "round_win_line": f"{pe('fire')} <b>{{winner}}</b> выигрывает раунд!",
        "round_result": (
            "{emoji} <b>Результат Раунда {rnum}</b>\n"
            f"<blockquote>{pe('user')} <b>{{p1_name}}:</b> [{{r1_list}}] = <b>{{s1}}</b>\n"
            f"{pe('user')} <b>{{p2_name}}:</b> [{{r2_list}}] = <b>{{s2}}</b>\n"
            f"{pe('megaph')} {{round_outcome}}\n"
            f"{pe('stats')} <b>Счёт:</b> {{p1_name}} <b>{{w1}}</b> — <b>{{w2}}</b> {{p2_name}} (Цель: {{target}})</blockquote>\n"
            f"{pe('point')} Отправьте {{raw_emoji}} (<b>{{rolls}}x</b>) для Раунда {{next_rnum}}!"
        ),
        "match_finished": (
            f"{pe('trophy')} <b>ИГРА ЗАВЕРШЕНА — {{game_name}} ({{mode_name}})</b>\n"
            f"<blockquote>{pe('user')} <b>{{p1_name}}:</b> [{{r1_list}}] = <b>{{s1}}</b>\n"
            f"{pe('user')} <b>{{p2_name}}:</b> [{{r2_list}}] = <b>{{s2}}</b>\n"
            f"{pe('stats')} <b>Итоговый счёт:</b> {{p1_name}} <b>{{w1}}</b> — <b>{{w2}}</b> {{p2_name}}\n"
            f"{pe('trophy')} <b>Победитель:</b> {{winner_name}} | <code>+{{payout}}</code></blockquote>"
        ),
        "bal_msg": f"{pe('wallet')} <b>Ваш баланс:</b> <code>{{balance}}</code> {XROCKET_CURRENCY}",
        "low_balance": f"{pe('cross')} Недостаточно средств! Ваш баланс: <code>{{balance}}</code>",
        "max_games": f"{pe('cross')} Можно играть максимум в <b>{MAX_ACTIVE_GAMES} игру</b> одновременно! Сначала завершите текущую.",
        "group_max_games": f"{pe('clock')} В группе уже идут <b>{MAX_GROUP_GAMES} игры</b>! Пожалуйста, подождите, пока одна закончится.",
        "match_cancelled": f"{pe('check')} Игра отменена, <code>{{bet}}</code> возвращены.",
        "tip_usage": f"{pe('wallet')} Ответьте на сообщение игрока: <code>/tip сумма</code> или <code>tip сумма</code>.",
        "tip_locked": f"{pe('lock')} <b>Чаевые заблокированы на вашем аккаунте!</b> Свяжитесь с админом.",
        "tip_success": (
            f"{pe('check')} <b>Чаевые отправлены!</b>\n"
            f"{pe('user')} <b>От:</b> {{sender}}\n"
            f"{pe('user')} <b>Кому:</b> {{receiver}}\n"
            f"{pe('wallet')} <b>Сумма:</b> <code>{{amount}}</code>"
        ),
        # --- Race ---
        "race_title": f"{pe('trophy')} <b>Smug Games — Гонка на $10</b>",
        "race_no_active": (
            f"{pe('trophy')} <b>Smug Games — Гонка на $10</b>\n\n"
            "<blockquote>Сейчас нет активной гонки. Нажмите <b>История событий</b> ниже, чтобы увидеть прошлых победителей!</blockquote>"
        ),
        "race_body": (
            f"{pe('trophy')} <b>Smug Games — Гонка на $10</b>\n\n"
            "<blockquote>{board}</blockquote>\n\n"
            f"{pe('clock')} <b>До конца:</b> <code>{{time_left}}</code>\n"
            f"{pe('wallet')} <b>Призы:</b> 1-е <code>$5</code> • 2-е <code>$3</code> • 3-е <code>$2</code>"
        ),
        "race_empty_board": "Ставок пока нет. Играйте в PvP игры, чтобы попасть в Топ 5!",
        "btn_event_history": "История событий",
        "race_history_title": f"{pe('list')} <b>История гонок</b>\n\n",
        "race_no_history": f"{pe('list')} <b>История гонок</b>\n\n<blockquote>Завершённых гонок пока нет.</blockquote>",
    },
}


def t(lang: str, key: str, **kwargs) -> str:
    lang = lang if lang in TEXTS else "en"
    text = TEXTS[lang].get(key, TEXTS["en"].get(key, key))
    return text.format(**kwargs) if kwargs else text


# ==============================================================================
# 7. DATABASE SETUP (MONGODB)
# ==============================================================================

mongo_client = AsyncIOMotorClient(MONGO_URI)
db = mongo_client[DB_NAME]
users_col = db["users"]
games_col = db["games"]
invoices_col = db["invoices"]
settings_col = db["settings"]
cwallet_tx_col = db["cwallet_tx"]
cheques_col = db["cheques"]
pending_gifts_col = db["pending_gifts"]
races_col = db["races"]
pending_withdraws_col = db["pending_withdraws"]


async def get_or_create_user(user_id: int, username: str = "", full_name: str = "") -> dict:
    user = await users_col.find_one({"user_id": user_id})
    if not user:
        user = {
            "user_id": user_id,
            "username": username or "",
            "full_name": full_name or "Player",
            "lang": None,
            "balance": 0.0,
            "withdraw_locked": False,
            "joined_at": datetime.now(timezone.utc),
        }
        await users_col.insert_one(user)
    elif full_name and (user.get("full_name") != full_name or user.get("username") != (username or "")):
        await users_col.update_one(
            {"user_id": user_id},
            {"$set": {"username": username or "", "full_name": full_name}},
        )
        user["full_name"] = full_name
        user["username"] = username or ""

    # Auto-heal NaN / Inf corrupted balances
    bal = user.get("balance", 0.0)
    if not isinstance(bal, (int, float)) or not math.isfinite(bal):
        await users_col.update_one({"user_id": user_id}, {"$set": {"balance": 0.0}})
        user["balance"] = 0.0
    return user


async def count_active_games(user_id: int) -> int:
    return await games_col.count_documents(
        {
            "status": {"$in": ["waiting", "playing"]},
            "$or": [{"p1_id": user_id}, {"p2_id": user_id}],
        }
    )


async def count_group_active_games(chat_id: int) -> int:
    return await games_col.count_documents(
        {
            "chat_id": chat_id,
            "status": {"$in": ["waiting", "playing"]},
        }
    )


async def find_user_by_arg(arg: str) -> Optional[dict]:
    arg = arg.strip()
    if arg.isdigit():
        return await users_col.find_one({"user_id": int(arg)})
    uname = arg.lstrip("@")
    return await users_col.find_one({"username": {"$regex": f"^{re.escape(uname)}$", "$options": "i"}})


async def get_stats_template() -> Optional[bytes]:
    global STATS_TEMPLATE_CACHE
    if STATS_TEMPLATE_CACHE:
        return STATS_TEMPLATE_CACHE
    doc = await settings_col.find_one({"_id": "stats_photo"})
    if doc and doc.get("data"):
        STATS_TEMPLATE_CACHE = bytes(doc["data"])
        return STATS_TEMPLATE_CACHE
    return None


async def save_stats_template(photo_bytes: bytes):
    global STATS_TEMPLATE_CACHE
    STATS_TEMPLATE_CACHE = photo_bytes
    await settings_col.update_one(
        {"_id": "stats_photo"},
        {"$set": {"data": Binary(photo_bytes), "updated_at": datetime.now(timezone.utc)}},
        upsert=True,
    )


# ==============================================================================
# 8. CWALLET USERBOT (TELETHON — AUTO DEPOSIT & WITHDRAW)
# ==============================================================================

async def start_cwallet_userbot(session_str: str) -> tuple[bool, str]:
    global USERBOT_CLIENT, USERBOT_INFO
    try:
        if USERBOT_CLIENT and USERBOT_CLIENT.is_connected():
            await USERBOT_CLIENT.disconnect()

        client = TelegramClient(StringSession(session_str.strip()), API_ID, API_HASH)
        await client.connect()
        if not await client.is_user_authorized():
            await client.disconnect()
            return False, "Session is invalid or expired."

        me = await client.get_me()
        USERBOT_CLIENT = client
        USERBOT_INFO = {"id": me.id, "username": me.username or str(me.id)}

        await client.get_dialogs(limit=50)
        try:
            await client.get_input_entity(GROUP_ID)
        except Exception as e:
            logging.warning(f"Could not resolve GROUP_ID entity: {e}")

        await settings_col.update_one(
            {"_id": "cwallet_userbot"},
            {
                "$set": {
                    "session": session_str.strip(),
                    "user_id": me.id,
                    "username": me.username or "",
                    "updated_at": datetime.now(timezone.utc),
                }
            },
            upsert=True,
        )

        @client.on(events.NewMessage())
        @client.on(events.MessageEdited())
        async def on_group_cwallet_msg(event):
            try:
                if event.chat_id != GROUP_ID:
                    return

                sender = await event.get_sender()
                s_uname = (getattr(sender, "username", "") or "").lower()
                if (
                    s_uname != CWALLET_BOT_USERNAME.lower()
                    and "cwallet" not in s_uname
                    and "cctip" not in s_uname
                ):
                    return

                raw_text = (event.raw_text or "").strip()
                low = raw_text.lower()
                my_id = USERBOT_INFO.get("id")
                my_uname = (USERBOT_INFO.get("username") or "").lower()
                entities = event.message.entities or []

                if not any(w in low for w in ("tipped", "sent", "received", "tip", "transfer")):
                    return

                m_sender_line = re.search(r"^@?([A-Za-z0-9_]{3,32})\s+tip\s+details", raw_text, re.I)
                if m_sender_line and m_sender_line.group(1).lower() == my_uname:
                    return

                coin = None
                raw_amount = 0.0
                recipient_matched = False

                m_exact = re.search(
                    r"\b([A-Za-z]{2,10})\s*\+\s*(\d+(?:,\d{3})*(?:\.\d+)?)\s+@?([A-Za-z0-9_]{3,32})\b",
                    raw_text,
                )
                if m_exact:
                    coin = m_exact.group(1).upper()
                    raw_amount = float(m_exact.group(2).replace(",", ""))
                    rec_uname = m_exact.group(3).lower()
                    if rec_uname == my_uname:
                        recipient_matched = True
                    else:
                        return
                else:
                    m_rec_fb = re.search(r"(?:tipped|to)\s+@?([A-Za-z0-9_]{3,32})\b", raw_text, re.I)
                    if not m_rec_fb or m_rec_fb.group(1).lower() != my_uname:
                        return

                    text_clean = re.sub(r"@\w+", " ", raw_text)
                    m_amt_first = re.search(r"(?<!\w)(\d+(?:,\d{3})*(?:\.\d+)?)\s+([A-Za-z]{2,10})\b", text_clean)
                    if not m_amt_first:
                        return
                    raw_amount = float(m_amt_first.group(1).replace(",", ""))
                    coin = m_amt_first.group(2).upper()
                    recipient_matched = True

                if not recipient_matched or not coin or coin == "BLK":
                    return

                m_usd = re.search(
                    r"\(\s*[≈~$]?\s*(\d+(?:,\d{3})*(?:\.\d+)?)\s*(?:USD|USDT|\$)?\s*\)",
                    raw_text,
                    re.I,
                )
                credit_amt = round(float(m_usd.group(1).replace(",", "")), 2) if m_usd else round(raw_amount, 2)
                if not math.isfinite(credit_amt) or credit_amt <= 0:
                    return

                depositor_id = None
                if m_sender_line:
                    uname = m_sender_line.group(1).lower()
                    if uname != my_uname and uname != s_uname:
                        udoc = await find_user_by_arg(uname)
                        if udoc:
                            depositor_id = udoc["user_id"]
                        else:
                            try:
                                ent_obj = await client.get_entity(uname)
                                depositor_id = ent_obj.id
                            except Exception:
                                pass

                if not depositor_id and event.is_reply:
                    replied = await event.get_reply_message()
                    if replied and replied.sender_id and replied.sender_id not in (my_id, getattr(sender, "id", None)):
                        depositor_id = replied.sender_id

                if not depositor_id:
                    for ent in entities:
                        if isinstance(ent, MessageEntityMentionName) and ent.user_id != my_id:
                            depositor_id = ent.user_id
                            break
                        if isinstance(ent, MessageEntityTextUrl):
                            url = ent.url or ""
                            m_uid = re.search(r"tg://user\?id=(\d+)", url)
                            if m_uid and int(m_uid.group(1)) != my_id:
                                depositor_id = int(m_uid.group(1))
                                break
                            m_tme = re.search(r"t\.me/([A-Za-z0-9_]+)", url)
                            if m_tme:
                                uname = m_tme.group(1).lower()
                                if uname != my_uname and uname != s_uname:
                                    udoc = await find_user_by_arg(uname)
                                    if udoc:
                                        depositor_id = udoc["user_id"]
                                        break
                                    try:
                                        ent_obj = await client.get_entity(uname)
                                        depositor_id = ent_obj.id
                                        break
                                    except Exception:
                                        pass

                if not depositor_id or depositor_id == my_id:
                    logging.warning(f"[CWallet Skip] Valid depositor nahi mila: {raw_text!r}")
                    return

                tx_key = f"cw_dep_{event.chat_id}_{event.id}"
                try:
                    await cwallet_tx_col.insert_one(
                        {
                            "tx_key": tx_key,
                            "type": "deposit",
                            "user_id": depositor_id,
                            "coin": coin,
                            "amount": credit_amt,
                            "created_at": datetime.now(timezone.utc),
                        }
                    )
                except Exception:
                    return

                await get_or_create_user(depositor_id)
                res = await users_col.find_one_and_update(
                    {"user_id": depositor_id},
                    {"$inc": {"balance": credit_amt}},
                    return_document=True,
                )
                lang = (res.get("lang") if res else None) or "en"
                enqueue_log(
                    f"Deposit • CWallet ({coin})",
                    [
                        f"{pe('user')} <b>Player:</b> {safe_log_name(res.get('full_name', 'Player'))}",
                        f"{pe('wallet')} <b>Amount:</b> <code>+${credit_amt:,.2f}</code>",
                    ],
                    icon="wallet",
                )
                if MAIN_BOT:
                    try:
                        await smart_send_message(
                            MAIN_BOT,
                            depositor_id,
                            t(lang, "dep_success", amount=credit_amt, balance=round(res["balance"], 2)),
                        )
                    except Exception:
                        pass
            except Exception as e:
                logging.error(f"CWallet deposit listener error: {e}")

        return True, f"@{me.username}" if me.username else str(me.id)
    except Exception as e:
        return False, str(e)


async def check_cwallet_usdt_balance() -> Optional[float]:
    if not USERBOT_CLIENT or not USERBOT_CLIENT.is_connected():
        return None
    try:
        async with USERBOT_CLIENT.conversation(CWALLET_BOT_USERNAME, timeout=12) as conv:
            await conv.send_message("/balance")
            resp = await conv.get_response()
            txt = resp.raw_text or ""
            m1 = re.search(r"USDT\s*[:\-]?\s*(\d+(?:\.\d+)?)", txt, re.I)
            m2 = re.search(r"(\d+(?:\.\d+)?)\s*USDT", txt, re.I)
            if m1:
                return float(m1.group(1))
            if m2:
                return float(m2.group(1))
            return 0.0
    except Exception as e:
        logging.error(f"CWallet balance check error: {e}")
        return None


# ==============================================================================
# 9. SUBSCRIPTION & KEYBOARDS
# ==============================================================================

async def is_subscribed(bot, user_id: int) -> bool:
    for chat_id in (CHANNEL_ID, GROUP_ID):
        try:
            member = await bot.get_chat_member(chat_id=chat_id, user_id=user_id)
            if member.status not in ("member", "administrator", "creator"):
                return False
        except Exception:
            return False
    return True


def lang_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                styled_btn("English", callback_data="set_lang:en", emoji_key="en", color="primary"),
                styled_btn("Русский", callback_data="set_lang:ru", emoji_key="ru", color="success"),
            ]
        ]
    )


def force_join_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                styled_btn(t(lang, "btn_channel"), url=CHANNEL_URL, emoji_key="join", color="primary"),
                styled_btn(t(lang, "btn_group"), url=GROUP_URL, emoji_key="group"),
            ],
            [
                styled_btn(t(lang, "btn_check_sub"), callback_data="check_sub", emoji_key="check", color="success"),
            ],
        ]
    )


def bal_kb(uid: int, lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                styled_btn(t(lang, "btn_deposit"), callback_data=f"bal_dep:{uid}", emoji_key="plus", color="success"),
                styled_btn(t(lang, "btn_withdraw"), callback_data=f"bal_wd:{uid}", emoji_key="wallet", color="primary"),
            ]
        ]
    )


def cheque_panel_kb(uid: int, lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [styled_btn(t(lang, "btn_chq_create"), callback_data=f"chq_create:{uid}", emoji_key="plus", color="success")],
            [styled_btn(t(lang, "btn_chq_active"), callback_data=f"chq_active:{uid}", emoji_key="list", color="primary")],
            [styled_btn(t(lang, "btn_back"), callback_data=f"chq_close:{uid}", emoji_key="back")],
        ]
    )


def dep_options_kb(uid: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [styled_btn("xRocket", callback_data=f"dep_opt:{uid}:xrocket", emoji_key="wallet", color="primary")],
            [styled_btn("CWallet", callback_data=f"dep_opt:{uid}:cwallet", emoji_key="fire", color="success")],
        ]
    )


def dep_amounts_kb(uid: int, lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                styled_btn("1", callback_data=f"dep_amt:{uid}:1"),
                styled_btn("5", callback_data=f"dep_amt:{uid}:5", color="primary"),
                styled_btn("10", callback_data=f"dep_amt:{uid}:10"),
            ],
            [
                styled_btn("50", callback_data=f"dep_amt:{uid}:50", color="success"),
                styled_btn("100", callback_data=f"dep_amt:{uid}:100"),
            ],
            [
                styled_btn(t(lang, "btn_back"), callback_data=f"dep_back:{uid}"),
            ],
        ]
    )


def wd_options_kb(uid: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [styled_btn("xRocket", callback_data=f"wd_opt:{uid}:xrocket", emoji_key="wallet", color="primary")],
            [styled_btn("CWallet", callback_data=f"wd_opt:{uid}:cwallet", emoji_key="fire", color="success")],
        ]
    )


async def send_start_text(bot, chat_id: int, user_id: int):
    user = await users_col.find_one({"user_id": user_id})
    lang = user.get("lang") or "en"
    text = t(lang, "start_msg", balance=round(user.get("balance", 0.0), 2))
    await smart_send_message(bot, chat_id, text)


# ==============================================================================
# 10. CHEQUE SYSTEM (COMMAND, CLAIM & INLINE MODE)
# ==============================================================================

async def handle_cheque_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user or not is_allowed_chat(update.effective_chat):
        return
    u = update.effective_user
    user = await get_or_create_user(u.id, u.username, u.full_name)
    lang = user.get("lang") or "en"
    if context.user_data is not None:
        context.user_data.pop("state", None)

    if user.get("withdraw_locked"):
        await update.message.reply_text(t(lang, "chq_locked"))
        return

    await update.message.reply_text(
        t(lang, "cheque_panel", bot_user=BOT_USERNAME, balance=round(user.get("balance", 0.0), 2)),
        reply_markup=cheque_panel_kb(u.id, lang),
    )


async def claim_cheque_by_code(bot: Bot, chat_id: int, claimer, code: str):
    claimer_doc = await get_or_create_user(claimer.id, claimer.username or "", claimer.full_name or "Player")
    lang = claimer_doc.get("lang") or "en"

    chq = await cheques_col.find_one({"code": code, "status": "active"})
    if not chq:
        await smart_send_message(bot, chat_id, t(lang, "chq_not_found"))
        return

    target_uname = (chq.get("target_username") or "").lstrip("@").lower()
    if target_uname:
        my_uname = (claimer.username or "").lstrip("@").lower()
        if my_uname != target_uname:
            await smart_send_message(bot, chat_id, t(lang, "chq_wrong_user", target=target_uname))
            return

    if claimer.id in chq.get("claimed_by", []):
        await smart_send_message(bot, chat_id, t(lang, "chq_already_claimed"))
        return

    per_claim = float(chq["per_claim"])
    updated = await cheques_col.find_one_and_update(
        {
            "code": code,
            "status": "active",
            "claimed_by": {"$ne": claimer.id},
            "$expr": {"$lt": [{"$size": "$claimed_by"}, "$max_claims"]},
        },
        {
            "$push": {"claimed_by": claimer.id},
            "$inc": {"remaining_amount": -per_claim},
        },
        return_document=True,
    )
    if not updated:
        await smart_send_message(bot, chat_id, t(lang, "chq_not_found"))
        return

    if len(updated["claimed_by"]) >= updated["max_claims"] or round(updated["remaining_amount"], 2) <= 0:
        await cheques_col.update_one({"code": code}, {"$set": {"status": "completed", "remaining_amount": 0.0}})

    res = await users_col.find_one_and_update(
        {"user_id": claimer.id},
        {"$inc": {"balance": per_claim}},
        return_document=True,
    )
    await smart_send_message(
        bot,
        chat_id,
        t(lang, "chq_claimed_you", amount=per_claim, balance=round(res["balance"], 2)),
    )

    creator_id = chq["creator_id"]
    if creator_id != claimer.id:
        creator_doc = await users_col.find_one({"user_id": creator_id})
        c_lang = (creator_doc.get("lang") if creator_doc else None) or "en"
        claimer_disp = f"@{claimer.username}" if claimer.username else html.escape(claimer.full_name or "User")
        try:
            await smart_send_message(
                bot,
                creator_id,
                t(c_lang, "chq_activated_notify", claimer=claimer_disp, amount=per_claim),
            )
        except Exception:
            pass


def build_cheque_share_text(amount: float, max_claims: int, per_claim: float, target_username: str = "", message: str = "") -> str:
    lines = [f"{pe('wallet')} <b>Cheque for <code>{amount}</code> {XROCKET_CURRENCY}</b>"]
    if max_claims > 1:
        lines.append(f"{pe('user')} <b>Activations:</b> {max_claims} ({per_claim} {XROCKET_CURRENCY} each)")
    if target_username:
        lines.append(f"{pe('lock')} <b>For:</b> @{html.escape(target_username)}")
    if message:
        lines.append(f"💬 <i>{html.escape(message)}</i>")
    return "<blockquote>" + "\n".join(lines) + "</blockquote>"


async def handle_inline_query(update: Update, context: ContextTypes.DEFAULT_TYPE):
    iq = update.inline_query
    if not iq or not iq.from_user:
        return
    u = iq.from_user
    user = await get_or_create_user(u.id, u.username or "", u.full_name or "Player")
    lang = user.get("lang") or "en"

    if user.get("withdraw_locked"):
        await iq.answer(
            [
                InlineQueryResultArticle(
                    id="locked_chq",
                    title="🔒 Account Locked",
                    description="You cannot create or share cheques while locked.",
                    input_message_content=InputTextMessageContent(t(lang, "chq_locked"), parse_mode=ParseMode.HTML),
                )
            ],
            cache_time=1,
            is_personal=True,
        )
        return

    q = (iq.query or "").strip()
    results = []

    if q and " " not in q:
        existing = await cheques_col.find_one({"code": q, "creator_id": u.id, "status": "active"})
        if existing:
            code = existing["code"]
            txt = build_cheque_share_text(
                existing["amount"],
                existing["max_claims"],
                existing["per_claim"],
                existing.get("target_username", ""),
                existing.get("message", ""),
            )
            kb = InlineKeyboardMarkup(
                [[styled_btn(t(lang, "btn_chq_claim"), url=f"https://t.me/{BOT_USERNAME}?start=cheque_{code}", emoji_key="wallet", color="success")]]
            )
            results.append(
                InlineQueryResultArticle(
                    id=f"share_{code}",
                    title=f"Share Cheque • {existing['remaining_amount']} {XROCKET_CURRENCY} ({len(existing['claimed_by'])}/{existing['max_claims']})",
                    description=f"Code: {code} — Tap to send cheque",
                    input_message_content=InputTextMessageContent(txt, parse_mode=ParseMode.HTML),
                    reply_markup=kb,
                )
            )
            await iq.answer(results, cache_time=1, is_personal=True)
            return

    parts = q.split()
    if parts:
        amt = parse_amount(parts[0], min_val=MIN_CHEQUE)
        if amt is not None:
            bal = round(user.get("balance", 0.0), 2)
            if bal < amt:
                results.append(
                    InlineQueryResultArticle(
                        id="low_bal",
                        title=f"❌ Insufficient Balance ({bal} {XROCKET_CURRENCY})",
                        description=f"You need {amt} {XROCKET_CURRENCY} to create this cheque.",
                        input_message_content=InputTextMessageContent(
                            f"{pe('cross')} Insufficient balance to create cheque.", parse_mode=ParseMode.HTML
                        ),
                    )
                )
                await iq.answer(results, cache_time=1, is_personal=True)
                return

            target_username = ""
            msg_text = ""
            if len(parts) >= 2 and parts[1].startswith("@") and len(parts[1]) > 1:
                target_username = parts[1].lstrip("@")
                msg_text = " ".join(parts[2:]).strip()
            elif len(parts) >= 2:
                msg_text = " ".join(parts[1:]).strip()

            code = uuid.uuid4().hex[:10]
            draft_id = f"newchq_{code}"
            INLINE_CHEQUE_DRAFTS[draft_id] = {
                "code": code,
                "creator_id": u.id,
                "amount": amt,
                "target_username": target_username,
                "message": msg_text,
            }
            if len(INLINE_CHEQUE_DRAFTS) > 500:
                INLINE_CHEQUE_DRAFTS.pop(next(iter(INLINE_CHEQUE_DRAFTS)))

            txt = build_cheque_share_text(amt, 1, amt, target_username, msg_text)
            kb = InlineKeyboardMarkup(
                [[styled_btn(t(lang, "btn_chq_claim"), url=f"https://t.me/{BOT_USERNAME}?start=cheque_{code}", emoji_key="wallet", color="success")]]
            )
            title = f"💸 Send {amt} {XROCKET_CURRENCY} Cheque" + (f" to @{target_username}" if target_username else "")
            desc = msg_text if msg_text else ("Personal cheque — only @" + target_username + " can claim" if target_username else "Anyone can claim this cheque")
            results.append(
                InlineQueryResultArticle(
                    id=draft_id,
                    title=title,
                    description=desc,
                    input_message_content=InputTextMessageContent(txt, parse_mode=ParseMode.HTML),
                    reply_markup=kb,
                )
            )
            await iq.answer(results, cache_time=1, is_personal=True)
            return

    active_list = await cheques_col.find({"creator_id": u.id, "status": "active"}).to_list(length=10)
    for chq in active_list:
        code = chq["code"]
        txt = build_cheque_share_text(
            chq["amount"], chq["max_claims"], chq["per_claim"], chq.get("target_username", ""), chq.get("message", "")
        )
        kb = InlineKeyboardMarkup(
            [[styled_btn(t(lang, "btn_chq_claim"), url=f"https://t.me/{BOT_USERNAME}?start=cheque_{code}", emoji_key="wallet", color="success")]]
        )
        results.append(
            InlineQueryResultArticle(
                id=f"share_{code}",
                title=f"🎟 Share Active Cheque • {chq['remaining_amount']} {XROCKET_CURRENCY}",
                description=f"Claimed: {len(chq['claimed_by'])}/{chq['max_claims']} | Code: {code}",
                input_message_content=InputTextMessageContent(txt, parse_mode=ParseMode.HTML),
                reply_markup=kb,
            )
        )

    if not results:
        results.append(
            InlineQueryResultArticle(
                id="help_inline",
                title=f"💰 Balance: {round(user.get('balance', 0.0), 2)} {XROCKET_CURRENCY}",
                description=f"Type: @{BOT_USERNAME} 5 @user Hello  (to send a cheque)",
                input_message_content=InputTextMessageContent(
                    f"{pe('wallet')} Create cheques using <code>/cheque</code> or <code>@{BOT_USERNAME} amount @user message</code>!",
                    parse_mode=ParseMode.HTML,
                ),
            )
        )

    await iq.answer(results, cache_time=1, is_personal=True)


async def handle_chosen_inline_result(update: Update, context: ContextTypes.DEFAULT_TYPE):
    cir = update.chosen_inline_result
    if not cir or not cir.result_id.startswith("newchq_"):
        return
    draft = INLINE_CHEQUE_DRAFTS.pop(cir.result_id, None)
    if not draft or draft["creator_id"] != cir.from_user.id:
        return

    amt = draft["amount"]
    deducted = await users_col.find_one_and_update(
        {"user_id": cir.from_user.id, "balance": {"$gte": amt}, "withdraw_locked": {"$ne": True}},
        {"$inc": {"balance": -amt}},
        return_document=True,
    )
    if not deducted:
        return

    await cheques_col.insert_one(
        {
            "code": draft["code"],
            "creator_id": cir.from_user.id,
            "amount": amt,
            "remaining_amount": amt,
            "max_claims": 1,
            "per_claim": amt,
            "claimed_by": [],
            "target_username": draft["target_username"],
            "message": draft["message"],
            "status": "active",
            "created_at": datetime.now(timezone.utc),
        }
    )


# ==============================================================================
# 11. PROFILE / STATS HANDLER
# ==============================================================================

async def handle_profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user or not is_allowed_chat(update.effective_chat):
        return
    msg = update.message
    target = msg.reply_to_message.from_user if (msg.reply_to_message and msg.reply_to_message.from_user) else update.effective_user
    user = await get_or_create_user(target.id, target.username or "", target.full_name or "Player")

    finished = await games_col.find(
        {
            "status": "finished",
            "$or": [{"p1_id": target.id}, {"p2_id": target.id}],
        }
    ).to_list(length=None)

    total_games = len(finished)
    total_wins = 0
    total_wagered = 0.0
    biggest_win = 0.0
    game_counts: dict[str, int] = {}

    for gm in finished:
        bet = float(gm.get("bet", 0.0))
        total_wagered += bet
        gtype = gm.get("game_type", "dice")
        game_counts[gtype] = game_counts.get(gtype, 0) + 1
        if gm.get("winner_id") == target.id:
            total_wins += 1
            payout = float(gm.get("payout", 0.0))
            if payout > biggest_win:
                biggest_win = payout

    win_rate = (total_wins / total_games * 100.0) if total_games > 0 else 0.0
    if game_counts:
        fav_key = max(game_counts, key=game_counts.get)
        fav_game = GAMES.get(fav_key, {}).get("en", fav_key.capitalize())
    else:
        fav_game = "None"

    joined_dt = user.get("joined_at")
    member_since = joined_dt.strftime("%b %Y") if isinstance(joined_dt, datetime) else datetime.now(timezone.utc).strftime("%b %Y")

    template_bytes = await get_stats_template()
    if not template_bytes:
        await msg.reply_text(
            f"{pe('stats')} <b>Player Profile — {html.escape(target.full_name or 'Player')}</b>\n\n"
            f"<blockquote>{pe('trophy')} <b>Total Wins:</b> <code>{total_wins}</code>\n"
            f"{pe('wallet')} <b>Total Wagered:</b> <code>${total_wagered:,.2f}</code>\n"
            f"{pe('dice')} <b>Total Games Played:</b> <code>{total_games}</code>\n"
            f"{pe('fire')} <b>Win Rate:</b> <code>{win_rate:.2f}%</code>\n"
            f"{pe('trophy')} <b>Biggest Win:</b> <code>${biggest_win:,.2f}</code>\n"
            f"{pe('dart')} <b>Favorite Game:</b> <code>{fav_game}</code>\n"
            f"{pe('clock')} <b>Member Since:</b> <code>{member_since}</code></blockquote>"
        )
        return

    avatar_bytes = None
    try:
        photos = await context.bot.get_user_profile_photos(target.id, limit=1)
        if photos.total_count > 0:
            file_obj = await context.bot.get_file(photos.photos[0][-1].file_id)
            buf = io.BytesIO()
            await file_obj.download_to_memory(buf)
            avatar_bytes = buf.getvalue()
    except Exception:
        avatar_bytes = None

    card_io = await asyncio.to_thread(
        render_profile_card,
        template_bytes,
        avatar_bytes,
        target.full_name or user.get("full_name", "Player"),
        target.username or user.get("username", ""),
        member_since,
        total_wins,
        total_wagered,
        total_games,
        win_rate,
        biggest_win,
        fav_game,
    )

    caption = (
        f"{pe('user')} <b>{html.escape(target.full_name or 'Player')}</b>  |  "
        f"{pe('wallet')} <b>Balance:</b> <code>${round(user.get('balance', 0.0), 2):,.2f}</code>"
    )
    await msg.reply_photo(photo=card_io, caption=caption)


# ==============================================================================
# 12. START, GAMES LIST, CANCEL, BALANCE, TIP, DEPOSIT & WITHDRAW HANDLERS
# ==============================================================================

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user or not is_allowed_chat(update.effective_chat):
        return
    if context.user_data is not None:
        context.user_data.clear()
    u = update.effective_user
    user = await get_or_create_user(u.id, u.username, u.full_name)

    if context.args and context.args[0].startswith("cheque_"):
        code = context.args[0].split("cheque_", 1)[1].strip()
        if code:
            await claim_cheque_by_code(context.bot, update.effective_chat.id, u, code)
            return

    if context.args and context.args[0].startswith("gift_"):
        code = context.args[0].split("gift_", 1)[1].strip()
        if not code:
            return
        gdoc = await pending_gifts_col.find_one({"code": code, "status": "pending"})
        if not gdoc:
            return

        my_uname = (u.username or "").lstrip("@").lower()
        t_id = gdoc.get("target_id")
        t_uname = gdoc.get("target_username") or ""

        if t_id and u.id != t_id:
            return
        if not t_id and t_uname and my_uname != t_uname:
            return

        locked = await pending_gifts_col.find_one_and_update(
            {"code": code, "status": "pending"},
            {"$set": {"status": "processing", "claimed_by": u.id}},
        )
        if not locked:
            return

        lang = user.get("lang") or "en"
        ok, info = await send_new_50_star_teddy(u.id)
        if ok:
            await pending_gifts_col.update_one(
                {"code": code},
                {"$set": {"status": "claimed", "claimed_at": datetime.now(timezone.utc)}},
            )
            await update.message.reply_text(t(lang, "gift_claimed_ok"))
        else:
            await pending_gifts_col.update_one({"code": code}, {"$set": {"status": "pending"}})
            await update.message.reply_text(t(lang, "gift_claim_fail", reason=html.escape(info)))
        return

    if not user.get("lang"):
        text = (
            f"{pe('lang')} <b>Choose your language / Выберите язык:</b>\n\n"
            "Please select <b>English</b> or <b>Russian</b> to continue.\n"
            "Пожалуйста, выберите <b>English</b> или <b>Русский</b>, чтобы продолжить."
        )
        await update.message.reply_text(text, reply_markup=lang_keyboard())
        return

    lang = user["lang"]
    if not await is_subscribed(context.bot, u.id):
        await update.message.reply_text(t(lang, "force_join"), reply_markup=force_join_keyboard(lang))
        return

    await send_start_text(context.bot, update.effective_chat.id, u.id)


async def handle_games_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user or not is_allowed_chat(update.effective_chat):
        return
    u = update.effective_user
    user = await get_or_create_user(u.id, u.username, u.full_name)
    lang = user.get("lang") or "en"
    await update.message.reply_text(t(lang, "games_list"))


async def handle_cancel_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user or not is_allowed_chat(update.effective_chat):
        return
    u = update.effective_user
    user = await get_or_create_user(u.id, u.username, u.full_name)
    lang = user.get("lang") or "en"

    waiting_games = await games_col.find({"p1_id": u.id, "status": "waiting"}).to_list(length=10)
    if not waiting_games:
        await update.message.reply_text(t(lang, "no_waiting_match"))
        return

    total_refund = 0.0
    cancelled_count = 0
    for gm in waiting_games:
        res = await games_col.find_one_and_update(
            {"game_id": gm["game_id"], "status": "waiting"},
            {"$set": {"status": "cancelled"}},
        )
        if res:
            total_refund += float(gm["bet"])
            cancelled_count += 1

    if cancelled_count > 0:
        total_refund = round(total_refund, 2)
        await users_col.update_one({"user_id": u.id}, {"$inc": {"balance": total_refund}})
        await update.message.reply_text(t(lang, "cancelled_all", count=cancelled_count, refund=total_refund))
    else:
        await update.message.reply_text(t(lang, "no_waiting_match"))


async def handle_balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user or not is_allowed_chat(update.effective_chat):
        return
    u = update.effective_user
    user = await get_or_create_user(u.id, u.username, u.full_name)
    lang = user.get("lang") or "en"
    await update.message.reply_text(
        t(lang, "bal_msg", balance=round(user.get("balance", 0.0), 2)),
        reply_markup=bal_kb(u.id, lang),
    )


async def handle_deposit(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user or not is_allowed_chat(update.effective_chat):
        return
    msg = update.message
    u = update.effective_user
    user = await get_or_create_user(u.id, u.username, u.full_name)
    lang = user.get("lang") or "en"
    if context.user_data is not None:
        context.user_data.pop("state", None)

    parts = msg.text.strip().split()
    if len(parts) >= 2:
        amount = parse_amount(parts[1], min_val=MIN_DEPOSIT)
        if amount is None:
            await msg.reply_text(t(lang, "invalid_dep_amt"))
            return
        sent = await msg.reply_text(f"{pe('clock')} Creating invoice...")
        await create_deposit_and_edit(context.bot, msg.chat_id, sent.message_id, u.id, lang, amount)
        return

    await msg.reply_text(t(lang, "dep_choose_opt"), reply_markup=dep_options_kb(u.id))


async def create_deposit_and_edit(bot, chat_id: int, msg_id: int, uid: int, lang: str, amount: float):
    try:
        resp = await xrocket_create_invoice(amount, description=f"Pay for {APP_NAME}")
        if resp.get("_status") not in (200, 201):
            err = resp.get("detail") or resp.get("message") or str(resp)
            await bot.edit_message_text(
                chat_id=chat_id,
                message_id=msg_id,
                text=f"{pe('cross')} {html.escape(str(err))}",
                reply_markup=InlineKeyboardMarkup(
                    [[styled_btn(t(lang, "btn_back"), callback_data=f"dep_back:{uid}")]]
                ),
            )
            return

        inv_id = str(resp.get("id") or resp.get("data", {}).get("id") or "")
        links = resp.get("links") or {}
        inv_link = (
            links.get("telegramBotLink")
            or links.get("webLink")
            or resp.get("link")
            or resp.get("payUrl")
            or ""
        )
        if not inv_id or not inv_link:
            await bot.edit_message_text(
                chat_id=chat_id,
                message_id=msg_id,
                text=f"{pe('cross')} Unexpected xRocket response: <code>{html.escape(str(resp))}</code>",
            )
            return

        await invoices_col.insert_one(
            {
                "invoice_id": inv_id,
                "user_id": uid,
                "chat_id": chat_id,
                "msg_id": msg_id,
                "amount": amount,
                "status": "pending",
                "created_at": datetime.now(timezone.utc),
            }
        )

        kb = InlineKeyboardMarkup(
            [
                [styled_btn(t(lang, "btn_pay"), url=inv_link, emoji_key="check", color="success")],
                [styled_btn(t(lang, "btn_change_amt"), callback_data=f"dep_chg:{uid}", emoji_key="gear")],
                [styled_btn(t(lang, "btn_back"), callback_data=f"dep_back:{uid}")],
            ]
        )
        await bot.edit_message_text(
            chat_id=chat_id,
            message_id=msg_id,
            text=t(lang, "dep_created", amount=amount),
            reply_markup=kb,
        )
    except Exception as e:
        try:
            await bot.edit_message_text(
                chat_id=chat_id,
                message_id=msg_id,
                text=f"{pe('cross')} Deposit error: <code>{html.escape(str(e))}</code>",
            )
        except Exception:
            pass


async def credit_invoice_if_paid(bot, inv_id: str) -> tuple[bool, Optional[dict]]:
    inv = await invoices_col.find_one({"invoice_id": inv_id, "status": "pending"})
    if not inv:
        return False, None

    try:
        is_paid = False
        resp = await xrocket_get_invoice(inv_id)
        if resp.get("_status") == 200:
            if str(resp.get("status", "")).lower() in ("paid", "completed", "success", "succeeded"):
                is_paid = True

        if not is_paid:
            pay_resp = await xrocket_get_invoice_payments(inv_id)
            if pay_resp.get("_status") == 200:
                items = pay_resp.get("data") or pay_resp.get("items") or pay_resp.get("payments") or []
                if isinstance(items, list):
                    for p in items:
                        if isinstance(p, dict) and str(p.get("status", "")).lower() in ("paid", "completed", "success", "succeeded"):
                            is_paid = True
                            break

        if not is_paid:
            return False, None

        marked = await invoices_col.find_one_and_update(
            {"invoice_id": inv_id, "status": "pending"},
            {"$set": {"status": "paid", "paid_at": datetime.now(timezone.utc)}},
        )
        if not marked:
            return False, None

        res = await users_col.find_one_and_update(
            {"user_id": inv["user_id"]},
            {"$inc": {"balance": inv["amount"]}},
            return_document=True,
        )
        lang = (res.get("lang") if res else None) or "en"
        done_text = t(lang, "dep_success", amount=inv["amount"], balance=round(res["balance"], 2))
        enqueue_log(
            "Deposit • xRocket",
            [
                f"{pe('user')} <b>Player:</b> {safe_log_name(res.get('full_name', 'Player'))}",
                f"{pe('wallet')} <b>Amount:</b> <code>+${inv['amount']:,.2f}</code> {XROCKET_CURRENCY}",
            ],
            icon="wallet",
        )

        if inv.get("msg_id") and inv.get("chat_id"):
            try:
                await bot.edit_message_text(chat_id=inv["chat_id"], message_id=inv["msg_id"], text=done_text)
            except Exception:
                pass
        try:
            await smart_send_message(bot, inv["user_id"], done_text)
        except Exception:
            pass
        return True, res
    except Exception as e:
        logging.error(f"credit_invoice_if_paid error ({inv_id}): {e}")
        return False, None


async def auto_deposit_poller(bot):
    while True:
        try:
            async for inv in invoices_col.find({"status": "pending"}):
                age = (datetime.now(timezone.utc) - inv["created_at"].replace(tzinfo=timezone.utc)).total_seconds()
                if age > 2100:
                    await invoices_col.update_one({"invoice_id": inv["invoice_id"]}, {"$set": {"status": "expired"}})
                    continue
                await credit_invoice_if_paid(bot, inv["invoice_id"])
                await asyncio.sleep(0.15)
        except Exception as e:
            logging.error(f"Deposit poller error: {e}")
        await asyncio.sleep(2)


async def handle_withdraw(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user or not is_allowed_chat(update.effective_chat):
        return
    msg = update.message
    u = update.effective_user
    user = await get_or_create_user(u.id, u.username, u.full_name)
    lang = user.get("lang") or "en"
    if context.user_data is not None:
        context.user_data.pop("state", None)

    if user.get("withdraw_locked"):
        await msg.reply_text(t(lang, "wd_locked"))
        return

    await msg.reply_text(
        t(lang, "wd_choose_opt", balance=round(user.get("balance", 0.0), 2)),
        reply_markup=wd_options_kb(u.id),
    )


async def execute_payout(bot, uid: int, username: str, full_name: str, amount: float, method: str) -> tuple[bool, str]:
    """Executes actual payout via CWallet or xRocket (balance already deducted)."""
    if method == "cwallet":
        if not username:
            return False, "No Telegram @username set."
        if not USERBOT_CLIENT or not USERBOT_CLIENT.is_connected():
            return False, "CWallet userbot is offline."
        cw_bal = await check_cwallet_usdt_balance()
        if cw_bal is None or cw_bal < amount:
            return False, "CWallet reserve is low."
        try:
            await USERBOT_CLIENT.send_message(GROUP_ID, f"/tip {amount} usdt @{username}")
            await cwallet_tx_col.insert_one(
                {
                    "tx_key": f"cw_wd_{uid}_{uuid.uuid4().hex[:8]}",
                    "type": "withdraw",
                    "user_id": uid,
                    "username": username,
                    "amount": amount,
                    "created_at": datetime.now(timezone.utc),
                }
            )
            enqueue_log(
                "Withdraw • CWallet",
                [
                    f"{pe('user')} <b>Player:</b> {safe_log_name(full_name)}",
                    f"{pe('wallet')} <b>Amount:</b> <code>-${amount:,.2f}</code> {XROCKET_CURRENCY}",
                ],
                icon="wallet",
            )
            return True, "CWallet"
        except Exception as e:
            return False, str(e)

    transfer_id = f"wd_{uid}_{uuid.uuid4().hex[:10]}"
    try:
        resp = await xrocket_transfer(uid, amount, transfer_id)
        if resp.get("_status") in (200, 201):
            enqueue_log(
                "Withdraw • xRocket",
                [
                    f"{pe('user')} <b>Player:</b> {safe_log_name(full_name)}",
                    f"{pe('wallet')} <b>Amount:</b> <code>-${amount:,.2f}</code> {XROCKET_CURRENCY}",
                ],
                icon="wallet",
            )
            return True, "xRocket"
        err_type = resp.get("type", "")
        if "amount_more_than_app_balance" in err_type:
            return False, "Bot reserve is currently low. Please try again later."
        return False, resp.get("detail") or resp.get("message") or "Transfer failed."
    except Exception as e:
        return False, str(e)


async def process_withdraw_and_edit(bot, chat_id: int, msg_id: int, uid: int, username: str, lang: str, amount: float, method: str):
    user = await users_col.find_one({"user_id": uid})
    if user.get("withdraw_locked"):
        await bot.edit_message_text(chat_id=chat_id, message_id=msg_id, text=t(lang, "wd_locked"))
        return

    if method == "cwallet" and not username:
        await bot.edit_message_text(chat_id=chat_id, message_id=msg_id, text=t(lang, "wd_need_username"))
        return

    # Atomic deduct
    updated_user = await users_col.find_one_and_update(
        {"user_id": uid, "balance": {"$gte": amount}, "withdraw_locked": {"$ne": True}},
        {"$inc": {"balance": -amount}},
        return_document=True,
    )
    if not updated_user:
        await bot.edit_message_text(
            chat_id=chat_id,
            message_id=msg_id,
            text=t(lang, "low_balance", balance=round(user.get("balance", 0.0), 2)),
        )
        return

    full_name = updated_user.get("full_name", "Player")
    method_label = "CWallet" if method == "cwallet" else "xRocket"

    # > $50 requires Admin Approval
    if amount > ADMIN_APPROVE_WITHDRAW_LIMIT:
        wd_id = uuid.uuid4().hex[:8]
        await pending_withdraws_col.insert_one(
            {
                "wd_id": wd_id,
                "user_id": uid,
                "username": username or "",
                "full_name": full_name,
                "amount": amount,
                "method": method,
                "lang": lang,
                "status": "pending",
                "created_at": datetime.now(timezone.utc),
            }
        )
        await bot.edit_message_text(
            chat_id=chat_id,
            message_id=msg_id,
            text=t(lang, "wd_pending_admin", amount=amount, method=method_label, wd_id=wd_id),
        )
        uname_disp = f"@{username}" if username else f"ID: {uid}"
        admin_text = (
            f"{pe('wallet')} <b>Withdraw Approval Required (&gt;${ADMIN_APPROVE_WITHDRAW_LIMIT:g})</b>\n\n"
            f"<blockquote>{pe('user')} <b>User:</b> {html.escape(full_name)} ({html.escape(uname_disp)})\n"
            f"{pe('list')} <b>User ID:</b> <code>{uid}</code>\n"
            f"{pe('wallet')} <b>Amount:</b> <code>{amount}</code> {XROCKET_CURRENCY}\n"
            f"{pe('gear')} <b>Method:</b> {method_label}\n"
            f"{pe('list')} <b>Request ID:</b> <code>{wd_id}</code></blockquote>"
        )
        kb = InlineKeyboardMarkup(
            [
                [
                    styled_btn("Approve & Pay", callback_data=f"wd_adm_ok:{wd_id}", emoji_key="check", color="success"),
                    styled_btn("Reject & Refund", callback_data=f"wd_adm_no:{wd_id}", emoji_key="cross", color="danger"),
                ]
            ]
        )
        for oid in OWNER_IDS:
            try:
                await smart_send_message(bot, oid, admin_text, reply_markup=kb)
            except Exception as e:
                logging.warning(f"Failed to notify owner {oid} for withdraw {wd_id}: {e}")
        return

    # Auto payout for <= $50
    await bot.edit_message_text(chat_id=chat_id, message_id=msg_id, text=f"{pe('clock')} Processing {method_label} withdrawal...")
    ok, info = await execute_payout(bot, uid, username, full_name, amount, method)
    if ok:
        await bot.edit_message_text(
            chat_id=chat_id,
            message_id=msg_id,
            text=t(lang, "wd_success", method=info, amount=amount, balance=round(updated_user["balance"], 2)),
        )
    else:
        await users_col.update_one({"user_id": uid}, {"$inc": {"balance": amount}})
        await bot.edit_message_text(
            chat_id=chat_id,
            message_id=msg_id,
            text=t(lang, "wd_failed", reason=html.escape(str(info))),
        )


async def handle_tip(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user or not is_allowed_chat(update.effective_chat):
        return
    msg = update.message
    u = update.effective_user
    sender = await get_or_create_user(u.id, u.username, u.full_name)
    lang = sender.get("lang") or "en"

    if sender.get("withdraw_locked"):
        await msg.reply_text(t(lang, "tip_locked"))
        return

    parts = msg.text.strip().split()
    target_user = None
    target_id = None
    amount = None

    if msg.reply_to_message and len(parts) >= 2:
        target_user = msg.reply_to_message.from_user
        target_id = target_user.id
        amount = parse_amount(parts[1], min_val=0.01)
    elif len(parts) >= 3:
        amount = parse_amount(parts[1], min_val=0.01)
        if parts[2].isdigit():
            target_id = int(parts[2])
    else:
        await msg.reply_text(t(lang, "tip_usage"))
        return

    if amount is None:
        await msg.reply_text(t(lang, "invalid_amount"))
        return

    if not target_id:
        await msg.reply_text(t(lang, "tip_usage"))
        return

    if target_id == u.id:
        await msg.reply_text(f"{pe('cross')} You cannot tip yourself!")
        return

    deducted = await users_col.find_one_and_update(
        {"user_id": u.id, "balance": {"$gte": amount}, "withdraw_locked": {"$ne": True}},
        {"$inc": {"balance": -amount}},
        return_document=True,
    )
    if not deducted:
        await msg.reply_text(t(lang, "low_balance", balance=round(sender.get("balance", 0.0), 2)))
        return

    recv_name = target_user.full_name if target_user else str(target_id)
    await get_or_create_user(target_id, target_user.username if target_user else "", recv_name)
    await users_col.update_one({"user_id": target_id}, {"$inc": {"balance": amount}})

    await msg.reply_text(
        t(lang, "tip_success", sender=html.escape(u.full_name), receiver=html.escape(recv_name), amount=amount)
    )


# ==============================================================================
# 13. GAME COMMANDS (GROUP-ONLY, ALL/HALF, LIMITS & INTERACTIVE)
# ==============================================================================

async def post_open_match(bot, chat_id: int, user: dict, game_type: str, bet: float, mode: str, target_wins: int, rolls: int, edit_msg=None):
    lang = user.get("lang") or "en"
    uid = user["user_id"]

    if not math.isfinite(bet) or bet < MIN_BET:
        txt = t(lang, "min_bet_err")
        await (edit_msg.edit_text(txt) if edit_msg else smart_send_message(bot, chat_id, txt))
        return

    if await count_group_active_games(chat_id) >= MAX_GROUP_GAMES:
        txt = t(lang, "group_max_games")
        await (edit_msg.edit_text(txt) if edit_msg else smart_send_message(bot, chat_id, txt))
        return

    if await count_active_games(uid) >= MAX_ACTIVE_GAMES:
        txt = t(lang, "max_games")
        await (edit_msg.edit_text(txt) if edit_msg else smart_send_message(bot, chat_id, txt))
        return

    deducted = await users_col.find_one_and_update(
        {"user_id": uid, "balance": {"$gte": bet}},
        {"$inc": {"balance": -bet}},
        return_document=True,
    )
    if not deducted:
        fresh_user = await users_col.find_one({"user_id": uid})
        txt = t(lang, "low_balance", balance=round((fresh_user or {}).get("balance", 0.0), 2))
        await (edit_msg.edit_text(txt) if edit_msg else smart_send_message(bot, chat_id, txt))
        return

    game_id = uuid.uuid4().hex[:8]
    await games_col.insert_one(
        {
            "game_id": game_id,
            "chat_id": chat_id,
            "game_type": game_type,
            "bet": bet,
            "mode": mode,
            "target_wins": target_wins,
            "rolls_per_round": rolls,
            "status": "waiting",
            "p1_id": uid,
            "p1_name": deducted.get("full_name", "Player"),
            "p2_id": None,
            "p2_name": None,
            "p1_wins": 0,
            "p2_wins": 0,
            "p1_rolls": [],
            "p2_rolls": [],
            "round_num": 1,
            "last_roll_msg_id": None,
            "winner_id": None,
            "payout": 0.0,
            "created_at": datetime.now(timezone.utc),
        }
    )

    g = GAMES[game_type]
    mode_name = t(lang, "mode_crazy") if mode == "crazy" else t(lang, "mode_normal")
    win_amt = round(bet * PAYOUT_MULTIPLIER, 2)
    text = t(
        lang,
        "match_open",
        emoji=pe(g["key"]),
        game_name=g[lang],
        p1_name=html.escape(deducted.get("full_name", "Player")),
        bet=bet,
        win=win_amt,
        mode_name=mode_name,
        rolls=rolls,
        wins=target_wins,
    )
    kb = InlineKeyboardMarkup(
        [
            [
                styled_btn(t(lang, "btn_accept"), callback_data=f"accept:{game_id}", emoji_key="check", color="success"),
                styled_btn(t(lang, "btn_cancel"), callback_data=f"cancel:{game_id}", emoji_key="cross", color="danger"),
            ]
        ]
    )
    if edit_msg:
        await edit_msg.edit_text(text, reply_markup=kb)
    else:
        await smart_send_message(bot, chat_id, text, reply_markup=kb)


async def handle_game_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user or not is_allowed_chat(update.effective_chat):
        return
    msg = update.message
    u = update.effective_user
    user = await get_or_create_user(u.id, u.username, u.full_name)
    lang = user.get("lang") or "en"

    if update.effective_chat.type == "private":
        kb = InlineKeyboardMarkup([[styled_btn(t(lang, "btn_group"), url=GROUP_URL, emoji_key="group", color="primary")]])
        await msg.reply_text(t(lang, "play_in_group_only"), reply_markup=kb)
        return

    parts = msg.text.strip().split()
    cmd = parts[0].lstrip("/").split("@")[0].lower()
    if cmd not in GAMES:
        return

    if len(parts) < 2:
        await msg.reply_text(t(lang, "cmd_usage", cmd=cmd))
        return

    raw_bet = parts[1].strip().lower()
    bal = round(user.get("balance", 0.0), 2)

    if raw_bet == "all":
        bet = bal
    elif raw_bet == "half":
        bet = round(bal / 2.0, 2)
    else:
        bet = parse_amount(raw_bet, min_val=0.01)
        if bet is None:
            await msg.reply_text(t(lang, "invalid_amount"))
            return

    if bet < MIN_BET:
        await msg.reply_text(t(lang, "min_bet_err"))
        return

    if await count_group_active_games(msg.chat_id) >= MAX_GROUP_GAMES:
        await msg.reply_text(t(lang, "group_max_games"))
        return

    if await count_active_games(u.id) >= MAX_ACTIVE_GAMES:
        await msg.reply_text(t(lang, "max_games"))
        return

    if bal < bet:
        await msg.reply_text(t(lang, "low_balance", balance=bal))
        return

    if len(parts) >= 3:
        m = re.fullmatch(r"(\d+)d(\d+)w", parts[2].lower())
        if m:
            rolls = max(1, min(5, int(m.group(1))))
            wins = max(1, min(10, int(m.group(2))))
            mode = "crazy" if (len(parts) >= 4 and parts[3].lower() in ("c", "crazy")) else "normal"
            await post_open_match(context.bot, msg.chat_id, user, cmd, bet, mode, wins, rolls)
            return

    setup_id = uuid.uuid4().hex[:8]
    PENDING_SETUPS[setup_id] = {
        "uid": u.id,
        "chat_id": msg.chat_id,
        "game_type": cmd,
        "bet": bet,
        "lang": lang,
    }
    g = GAMES[cmd]
    kb = InlineKeyboardMarkup(
        [
            [
                styled_btn(t(lang, "btn_normal"), callback_data=f"setup_mode:{setup_id}:normal", emoji_key="fire", color="primary"),
                styled_btn(t(lang, "btn_crazy"), callback_data=f"setup_mode:{setup_id}:crazy", emoji_key="dice", color="danger"),
            ]
        ]
    )
    await msg.reply_text(
        t(lang, "choose_mode", emoji=pe(g["key"]), game_name=g[lang], bet=bet),
        reply_markup=kb,
    )


# ==============================================================================
# 14. ROLLING, REPLY-ON-RESULT, EXTRA ROLL GUARD & AUTO-ROLL
# ==============================================================================

async def delayed_resolve(bot, game_id: str, delay: float = 2.0):
    await asyncio.sleep(delay)
    await resolve_round_if_ready(bot, game_id)


async def resolve_round_if_ready(bot, game_id: str):
    game = await games_col.find_one({"game_id": game_id})
    if not game or game["status"] != "playing":
        return

    r_req = game["rolls_per_round"]
    if len(game["p1_rolls"]) < r_req or len(game["p2_rolls"]) < r_req:
        return

    cur_rnum = game["round_num"]
    locked = await games_col.find_one_and_update(
        {"game_id": game_id, "status": "playing", "round_num": cur_rnum},
        {"$set": {"round_num": cur_rnum + 1}},
    )
    if not locked:
        return

    g = GAMES[game["game_type"]]
    r1_list = game["p1_rolls"][:r_req]
    r2_list = game["p2_rolls"][:r_req]
    s1, s2 = sum(r1_list), sum(r2_list)

    r1_str = ", ".join(format_roll_display(game["game_type"], x) for x in r1_list)
    r2_str = ", ".join(format_roll_display(game["game_type"], x) for x in r2_list)

    p1_doc = await users_col.find_one({"user_id": game["p1_id"]})
    lang = (p1_doc.get("lang") if p1_doc else None) or "en"
    mode = game["mode"]
    mode_name = t(lang, "mode_crazy") if mode == "crazy" else t(lang, "mode_normal")
    reply_mid = game.get("last_roll_msg_id")

    p1_wins = game["p1_wins"]
    p2_wins = game["p2_wins"]

    if s1 == s2:
        round_outcome = t(lang, "round_draw")
    elif (mode == "normal" and s1 > s2) or (mode == "crazy" and s1 < s2):
        p1_wins += 1
        round_outcome = t(lang, "round_win_line", winner=html.escape(game["p1_name"]))
    else:
        p2_wins += 1
        round_outcome = t(lang, "round_win_line", winner=html.escape(game["p2_name"]))

    target = game["target_wins"]

    if p1_wins >= target or p2_wins >= target:
        winner_id = game["p1_id"] if p1_wins >= target else game["p2_id"]
        winner_name = game["p1_name"] if winner_id == game["p1_id"] else game["p2_name"]
        loser_name = game["p2_name"] if winner_id == game["p1_id"] else game["p1_name"]
        payout = round(game["bet"] * PAYOUT_MULTIPLIER, 2)

        await users_col.update_one({"user_id": winner_id}, {"$inc": {"balance": payout}})
        await games_col.update_one(
            {"game_id": game_id},
            {
                "$set": {
                    "status": "finished",
                    "p1_wins": p1_wins,
                    "p2_wins": p2_wins,
                    "winner_id": winner_id,
                    "payout": payout,
                    "finished_at": datetime.now(timezone.utc),
                }
            },
        )

        log_game_result(
            g["en"],
            g["key"],
            winner_name,
            loser_name,
            float(game["bet"]),
            payout,
            f"{p1_wins} - {p2_wins}",
        )

        msg_text = t(
            lang,
            "match_finished",
            emoji=pe(g["key"]),
            game_name=g[lang],
            mode_name=mode_name,
            p1_name=html.escape(game["p1_name"]),
            p2_name=html.escape(game["p2_name"]),
            r1_list=r1_str,
            r2_list=r2_str,
            s1=s1,
            s2=s2,
            w1=p1_wins,
            w2=p2_wins,
            winner_name=html.escape(winner_name),
            payout=payout,
        )
        kb = InlineKeyboardMarkup(
            [[styled_btn(t(lang, "btn_restart"), callback_data=f"restart:{game_id}", emoji_key="fire", color="primary")]]
        )
        await smart_send_message(bot, game["chat_id"], msg_text, reply_markup=kb, reply_to_message_id=reply_mid)
        return

    await games_col.update_one(
        {"game_id": game_id},
        {
            "$set": {
                "p1_wins": p1_wins,
                "p2_wins": p2_wins,
                "p1_rolls": [],
                "p2_rolls": [],
                "round_started_at": datetime.now(timezone.utc),
            }
        },
    )
    msg_text = t(
        lang,
        "round_result",
        emoji=pe(g["key"]),
        rnum=cur_rnum,
        p1_name=html.escape(game["p1_name"]),
        p2_name=html.escape(game["p2_name"]),
        r1_list=r1_str,
        r2_list=r2_str,
        s1=s1,
        s2=s2,
        round_outcome=round_outcome,
        w1=p1_wins,
        w2=p2_wins,
        target=target,
        raw_emoji=g["emoji"],
        rolls=r_req,
        next_rnum=cur_rnum + 1,
    )
    await smart_send_message(bot, game["chat_id"], msg_text, reply_to_message_id=reply_mid)
    asyncio.create_task(auto_roll_watcher(bot, game_id, cur_rnum + 1))


async def auto_roll_watcher(bot, game_id: str, expected_round: int):
    await asyncio.sleep(AUTO_ROLL_SECONDS)
    game = await games_col.find_one({"game_id": game_id})
    if not game or game["status"] != "playing" or game["round_num"] != expected_round:
        return

    g = GAMES[game["game_type"]]
    r_req = game["rolls_per_round"]
    p1_rolls = list(game["p1_rolls"])
    p2_rolls = list(game["p2_rolls"])
    last_mid = game.get("last_roll_msg_id")
    changed = False

    if len(p1_rolls) < r_req:
        await smart_send_message(bot, game["chat_id"], f"{pe('clock')} Auto-rolling for <b>{html.escape(game['p1_name'])}</b>...")
        while len(p1_rolls) < r_req:
            try:
                sent = await bot.send_dice(game["chat_id"], emoji=g["emoji"])
                p1_rolls.append(get_fair_score(game["game_type"], sent.dice.value))
                last_mid = sent.message_id
            except Exception:
                p1_rolls.append(get_fair_score(game["game_type"], random.randint(1, 5)))
        changed = True

    if len(p2_rolls) < r_req:
        await smart_send_message(bot, game["chat_id"], f"{pe('clock')} Auto-rolling for <b>{html.escape(game['p2_name'])}</b>...")
        while len(p2_rolls) < r_req:
            try:
                sent = await bot.send_dice(game["chat_id"], emoji=g["emoji"])
                p2_rolls.append(get_fair_score(game["game_type"], sent.dice.value))
                last_mid = sent.message_id
            except Exception:
                p2_rolls.append(get_fair_score(game["game_type"], random.randint(1, 5)))
        changed = True

    if changed:
        await games_col.update_one(
            {"game_id": game_id},
            {"$set": {"p1_rolls": p1_rolls, "p2_rolls": p2_rolls, "last_roll_msg_id": last_mid}},
        )
        asyncio.create_task(delayed_resolve(bot, game_id, 2.0))


async def handle_user_roll(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    if not msg or not msg.dice or msg.forward_origin or not msg.from_user:
        return
    if not update.effective_chat or update.effective_chat.id != GROUP_ID:
        return

    emoji = msg.dice.emoji
    game_type = EMOJI_TO_GAME.get(emoji)
    if not game_type:
        return

    uid = msg.from_user.id
    msg_dt = msg.date.replace(tzinfo=timezone.utc) if msg.date.tzinfo is None else msg.date.astimezone(timezone.utc)

    cursor = games_col.find(
        {
            "status": "playing",
            "game_type": game_type,
            "$or": [{"p1_id": uid}, {"p2_id": uid}],
        }
    ).sort("started_at", 1)

    active_games = await cursor.to_list(length=5)
    if not active_games:
        return

    target_game = None
    already_done_game = None

    for gm in active_games:
        round_start = gm.get("round_started_at") or gm.get("started_at")
        if isinstance(round_start, datetime):
            rs_utc = round_start.replace(tzinfo=timezone.utc) if round_start.tzinfo is None else round_start.astimezone(timezone.utc)
            if msg_dt < rs_utc:
                continue

        rolls_arr = gm["p1_rolls"] if gm["p1_id"] == uid else gm["p2_rolls"]
        if len(rolls_arr) < gm["rolls_per_round"]:
            target_game = gm
            break
        else:
            already_done_game = gm

    if not target_game:
        if already_done_game:
            is_p1 = already_done_game["p1_id"] == uid
            opp_id = already_done_game["p2_id"] if is_p1 else already_done_game["p1_id"]
            opp_name = already_done_game["p2_name"] if is_p1 else already_done_game["p1_name"]
            my_doc = await users_col.find_one({"user_id": uid})
            my_lang = (my_doc.get("lang") if my_doc else None) or "en"
            await smart_send_message(
                context.bot,
                msg.chat_id,
                t(
                    my_lang,
                    "extra_roll_wait",
                    mention=mention_html(uid, msg.from_user.full_name),
                    opp_mention=mention_html(opp_id, opp_name),
                ),
                reply_to_message_id=msg.message_id,
            )
        return

    is_p1 = target_game["p1_id"] == uid
    field = "p1_rolls" if is_p1 else "p2_rolls"
    fair_val = get_fair_score(game_type, msg.dice.value)

    updated = await games_col.find_one_and_update(
        {"game_id": target_game["game_id"], "status": "playing"},
        {"$push": {field: fair_val}, "$set": {"last_roll_msg_id": msg.message_id}},
        return_document=True,
    )
    if not updated:
        return

    r_req = updated["rolls_per_round"]
    my_rolls = updated["p1_rolls"] if is_p1 else updated["p2_rolls"]
    opp_rolls = updated["p2_rolls"] if is_p1 else updated["p1_rolls"]
    g = GAMES[game_type]

    if len(updated["p1_rolls"]) >= r_req and len(updated["p2_rolls"]) >= r_req:
        asyncio.create_task(delayed_resolve(context.bot, target_game["game_id"], 2.0))
    elif len(my_rolls) < r_req:
        my_doc = await users_col.find_one({"user_id": uid})
        my_lang = (my_doc.get("lang") if my_doc else None) or "en"
        rem = r_req - len(my_rolls)
        await smart_send_message(
            context.bot,
            msg.chat_id,
            t(
                my_lang,
                "roll_remaining",
                mention=mention_html(uid, msg.from_user.full_name),
                rem=rem,
                raw_emoji=g["emoji"],
            ),
            reply_to_message_id=msg.message_id,
        )
    elif len(my_rolls) == r_req and len(opp_rolls) < r_req:
        opp_id = updated["p2_id"] if is_p1 else updated["p1_id"]
        opp_name = updated["p2_name"] if is_p1 else updated["p1_name"]
        opp_doc = await users_col.find_one({"user_id": opp_id})
        opp_lang = (opp_doc.get("lang") if opp_doc else None) or "en"
        rem = r_req - len(opp_rolls)
        await smart_send_message(
            context.bot,
            msg.chat_id,
            t(opp_lang, "your_turn_roll", mention=mention_html(opp_id, opp_name), raw_emoji=g["emoji"], rem=rem),
            reply_to_message_id=msg.message_id,
        )


# ==============================================================================
# 15. CALLBACK QUERY HANDLER
# ==============================================================================

def broadcast_panel_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                styled_btn("Add Message", callback_data="bc:add_text", emoji_key="plus", color="primary"),
                styled_btn("Add Image", callback_data="bc:add_image", emoji_key="plus"),
            ],
            [
                styled_btn("Add Buttons", callback_data="bc:add_btns", emoji_key="plus"),
                styled_btn("Preview", callback_data="bc:preview", emoji_key="stats", color="primary"),
            ],
            [
                styled_btn("Start Broadcast", callback_data="bc:start", emoji_key="megaph", color="success"),
            ],
            [
                styled_btn("Cancel", callback_data="bc:cancel", emoji_key="cross", color="danger"),
            ],
        ]
    )


def build_bc_markup(buttons: list) -> Optional[InlineKeyboardMarkup]:
    if not buttons:
        return None
    return InlineKeyboardMarkup([[InlineKeyboardButton(text=b["text"], url=b["url"])] for b in buttons])


async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query or not query.from_user:
        return
    if query.message and not is_allowed_chat(query.message.chat):
        return
    data = query.data
    u = query.from_user
    bot = context.bot

    if data.startswith("set_lang:"):
        lang = data.split(":")[1]
        await users_col.update_one({"user_id": u.id}, {"$set": {"lang": lang}})
        await query.answer("✅ English" if lang == "en" else "✅ Русский")
        if not await is_subscribed(bot, u.id):
            await query.message.edit_text(t(lang, "force_join"), reply_markup=force_join_keyboard(lang))
            return
        try:
            await query.message.delete()
        except Exception:
            pass
        await send_start_text(bot, query.message.chat_id, u.id)
        return

    if data == "check_sub":
        user = await get_or_create_user(u.id, u.username, u.full_name)
        lang = user.get("lang") or "en"
        if not await is_subscribed(bot, u.id):
            await query.answer(t(lang, "not_joined_alert"), show_alert=True)
            return
        try:
            await query.message.delete()
        except Exception:
            pass
        await send_start_text(bot, query.message.chat_id, u.id)
        await query.answer()
        return

    # --- ADMIN WITHDRAW APPROVAL (>$50) ---
    if data.startswith("wd_adm_ok:"):
        if not is_admin(u.id):
            await query.answer("Admin only!", show_alert=True)
            return
        wd_id = data.split(":")[1]
        req = await pending_withdraws_col.find_one_and_update(
            {"wd_id": wd_id, "status": "pending"},
            {"$set": {"status": "processing", "approved_by": u.id}},
            return_document=True,
        )
        if not req:
            await query.answer("❌ Already processed!", show_alert=True)
            return

        await query.answer("⏳ Paying...")
        ok, info = await execute_payout(
            bot,
            req["user_id"],
            req.get("username", ""),
            req.get("full_name", "Player"),
            float(req["amount"]),
            req["method"],
        )
        if ok:
            await pending_withdraws_col.update_one(
                {"wd_id": wd_id},
                {"$set": {"status": "approved", "processed_at": datetime.now(timezone.utc)}},
            )
            udoc = await users_col.find_one({"user_id": req["user_id"]})
            new_bal = round((udoc or {}).get("balance", 0.0), 2)
            await query.message.edit_text(
                f"{pe('check')} <b>Withdraw Approved & Paid!</b>\n"
                f"<b>ID:</b> <code>{wd_id}</code> | <b>User:</b> <code>{req['user_id']}</code>\n"
                f"<b>Amount:</b> <code>{req['amount']}</code> {XROCKET_CURRENCY} via <b>{info}</b>"
            )
            try:
                await smart_send_message(
                    bot,
                    req["user_id"],
                    t(req.get("lang", "en"), "wd_success", method=info, amount=req["amount"], balance=new_bal),
                )
            except Exception:
                pass
        else:
            await pending_withdraws_col.update_one({"wd_id": wd_id}, {"$set": {"status": "failed", "reason": info}})
            await users_col.update_one({"user_id": req["user_id"]}, {"$inc": {"balance": float(req["amount"])}})
            await query.message.edit_text(
                f"{pe('cross')} <b>Payout Failed & Refunded!</b>\n"
                f"<b>ID:</b> <code>{wd_id}</code> | <b>Reason:</b> <code>{html.escape(str(info))}</code>"
            )
            try:
                await smart_send_message(
                    bot,
                    req["user_id"],
                    t(req.get("lang", "en"), "wd_failed", reason=html.escape(str(info))),
                )
            except Exception:
                pass
        return

    if data.startswith("wd_adm_no:"):
        if not is_admin(u.id):
            await query.answer("Admin only!", show_alert=True)
            return
        wd_id = data.split(":")[1]
        req = await pending_withdraws_col.find_one_and_update(
            {"wd_id": wd_id, "status": "pending"},
            {"$set": {"status": "rejected", "rejected_by": u.id, "processed_at": datetime.now(timezone.utc)}},
            return_document=True,
        )
        if not req:
            await query.answer("❌ Already processed!", show_alert=True)
            return

        await users_col.update_one({"user_id": req["user_id"]}, {"$inc": {"balance": float(req["amount"])}})
        await query.message.edit_text(
            f"{pe('cross')} <b>Withdraw Rejected & Refunded</b>\n"
            f"<b>ID:</b> <code>{wd_id}</code> | <b>User:</b> <code>{req['user_id']}</code> | <b>Amount:</b> <code>{req['amount']}</code> {XROCKET_CURRENCY}"
        )
        await query.answer("✅ Rejected & Refunded!")
        try:
            await smart_send_message(
                bot,
                req["user_id"],
                t(req.get("lang", "en"), "wd_rejected_user", amount=req["amount"]),
            )
        except Exception:
            pass
        return

    # --- BALANCE QUICK BUTTONS ---
    if data.startswith("bal_dep:"):
        owner_id = int(data.split(":")[1])
        if u.id != owner_id:
            await query.answer("❌ Not your menu!", show_alert=True)
            return
        user = await get_or_create_user(u.id)
        lang = user.get("lang") or "en"
        await query.message.edit_text(t(lang, "dep_choose_opt"), reply_markup=dep_options_kb(u.id))
        await query.answer()
        return

    if data.startswith("bal_wd:"):
        owner_id = int(data.split(":")[1])
        if u.id != owner_id:
            await query.answer("❌ Not your menu!", show_alert=True)
            return
        user = await get_or_create_user(u.id)
        lang = user.get("lang") or "en"
        if user.get("withdraw_locked"):
            await query.answer("🔒 Withdraw is locked!", show_alert=True)
            return
        await query.message.edit_text(
            t(lang, "wd_choose_opt", balance=round(user.get("balance", 0.0), 2)),
            reply_markup=wd_options_kb(u.id),
        )
        await query.answer()
        return

    # --- CHEQUE PANEL CALLBACKS ---
    if data.startswith("chq_close:"):
        owner_id = int(data.split(":")[1])
        if u.id != owner_id:
            await query.answer("❌ Not your menu!", show_alert=True)
            return
        context.user_data.pop("state", None)
        try:
            await query.message.delete()
        except Exception:
            pass
        await query.answer()
        return

    if data.startswith("chq_panel:"):
        owner_id = int(data.split(":")[1])
        if u.id != owner_id:
            await query.answer("❌ Not your menu!", show_alert=True)
            return
        context.user_data.pop("state", None)
        user = await get_or_create_user(u.id)
        lang = user.get("lang") or "en"
        if user.get("withdraw_locked"):
            await query.answer("🔒 Locked!", show_alert=True)
            return
        await query.message.edit_text(
            t(lang, "cheque_panel", bot_user=BOT_USERNAME, balance=round(user.get("balance", 0.0), 2)),
            reply_markup=cheque_panel_kb(u.id, lang),
        )
        await query.answer()
        return

    if data.startswith("chq_create:"):
        owner_id = int(data.split(":")[1])
        if u.id != owner_id:
            await query.answer("❌ Not your menu!", show_alert=True)
            return
        user = await get_or_create_user(u.id)
        lang = user.get("lang") or "en"
        if user.get("withdraw_locked"):
            await query.answer("🔒 Cheques are locked on your account!", show_alert=True)
            return
        context.user_data["state"] = "chq_amt"
        context.user_data["chq_chat_id"] = query.message.chat_id
        context.user_data["chq_msg_id"] = query.message.message_id
        kb = InlineKeyboardMarkup([[styled_btn(t(lang, "btn_back"), callback_data=f"chq_panel:{u.id}", emoji_key="back")]])
        await query.message.edit_text(
            t(lang, "chq_ask_amt", balance=round(user.get("balance", 0.0), 2)),
            reply_markup=kb,
        )
        await query.answer()
        return

    if data.startswith("chq_active:"):
        owner_id = int(data.split(":")[1])
        if u.id != owner_id:
            await query.answer("❌ Not your menu!", show_alert=True)
            return
        user = await get_or_create_user(u.id)
        lang = user.get("lang") or "en"
        active_chqs = await cheques_col.find({"creator_id": u.id, "status": "active"}).to_list(length=20)
        if not active_chqs:
            kb = InlineKeyboardMarkup([[styled_btn(t(lang, "btn_back"), callback_data=f"chq_panel:{u.id}", emoji_key="back")]])
            await query.message.edit_text(t(lang, "chq_no_active"), reply_markup=kb)
            await query.answer()
            return

        rows = []
        for c in active_chqs:
            label = f"{round(c['remaining_amount'], 2)} {XROCKET_CURRENCY} ({len(c['claimed_by'])}/{c['max_claims']}) • {c['code'][:6]}"
            rows.append([styled_btn(label, callback_data=f"chq_view:{u.id}:{c['code']}", emoji_key="wallet", color="primary")])
        rows.append([styled_btn(t(lang, "btn_back"), callback_data=f"chq_panel:{u.id}", emoji_key="back")])
        await query.message.edit_text(t(lang, "chq_active_list"), reply_markup=InlineKeyboardMarkup(rows))
        await query.answer()
        return

    if data.startswith("chq_view:"):
        _, owner_str, code = data.split(":")
        if u.id != int(owner_str):
            await query.answer("❌ Not your menu!", show_alert=True)
            return
        user = await get_or_create_user(u.id)
        lang = user.get("lang") or "en"
        c = await cheques_col.find_one({"code": code, "creator_id": u.id, "status": "active"})
        if not c:
            await query.answer("❌ Cheque no longer active!", show_alert=True)
            return

        target_line = f"\n{pe('lock')} <b>For:</b> @{html.escape(c['target_username'])}" if c.get("target_username") else ""
        kb = InlineKeyboardMarkup(
            [
                [styled_btn(t(lang, "btn_chq_share"), switch_inline_query=code, emoji_key="megaph", color="success")],
                [styled_btn(t(lang, "btn_chq_delete"), callback_data=f"chq_del:{u.id}:{code}", emoji_key="cross", color="danger")],
                [styled_btn(t(lang, "btn_back"), callback_data=f"chq_active:{u.id}", emoji_key="back")],
            ]
        )
        await query.message.edit_text(
            t(
                lang,
                "chq_detail",
                code=code,
                remaining=round(c["remaining_amount"], 2),
                amount=c["amount"],
                claimed=len(c["claimed_by"]),
                max_claims=c["max_claims"],
                per_claim=c["per_claim"],
                target_line=target_line,
            ),
            reply_markup=kb,
        )
        await query.answer()
        return

    if data.startswith("chq_del:"):
        _, owner_str, code = data.split(":")
        if u.id != int(owner_str):
            await query.answer("❌ Not your menu!", show_alert=True)
            return
        user = await get_or_create_user(u.id)
        lang = user.get("lang") or "en"
        deleted = await cheques_col.find_one_and_update(
            {"code": code, "creator_id": u.id, "status": "active"},
            {"$set": {"status": "deleted", "deleted_at": datetime.now(timezone.utc)}},
        )
        if not deleted:
            await query.answer("❌ Already deleted or claimed!", show_alert=True)
            return

        refund = round(max(0.0, float(deleted.get("remaining_amount", 0.0))), 2)
        if refund > 0:
            await users_col.update_one({"user_id": u.id}, {"$inc": {"balance": refund}})

        kb = InlineKeyboardMarkup([[styled_btn(t(lang, "btn_back"), callback_data=f"chq_panel:{u.id}", emoji_key="back")]])
        await query.message.edit_text(t(lang, "chq_deleted", refund=refund), reply_markup=kb)
        await query.answer("✅ Refunded!")
        return

    # --- INTERACTIVE DEPOSIT CALLBACKS ---
    if data.startswith("dep_opt:"):
        _, owner_str, method = data.split(":")
        if u.id != int(owner_str):
            await query.answer("❌ Not your menu!", show_alert=True)
            return
        user = await get_or_create_user(u.id)
        lang = user.get("lang") or "en"

        if method == "cwallet":
            rec = f"@{USERBOT_INFO['username']}" if USERBOT_INFO.get("username") else "Not Configured (Admin /logincwallet)"
            kb = InlineKeyboardMarkup([[styled_btn(t(lang, "btn_back"), callback_data=f"dep_back:{u.id}")]])
            await query.message.edit_text(t(lang, "dep_cwallet_info", recipient=rec), reply_markup=kb)
            await query.answer()
            return

        context.user_data["state"] = "dep_amount"
        context.user_data["dep_chat_id"] = query.message.chat_id
        context.user_data["dep_msg_id"] = query.message.message_id
        await query.message.edit_text(t(lang, "dep_choose_amt"), reply_markup=dep_amounts_kb(u.id, lang))
        await query.answer()
        return

    if data.startswith("dep_chg:"):
        owner_id = int(data.split(":")[1])
        if u.id != owner_id:
            await query.answer("❌ Not your menu!", show_alert=True)
            return
        user = await get_or_create_user(u.id)
        lang = user.get("lang") or "en"
        context.user_data["state"] = "dep_amount"
        context.user_data["dep_chat_id"] = query.message.chat_id
        context.user_data["dep_msg_id"] = query.message.message_id
        await query.message.edit_text(t(lang, "dep_choose_amt"), reply_markup=dep_amounts_kb(u.id, lang))
        await query.answer()
        return

    if data.startswith("dep_back:"):
        owner_id = int(data.split(":")[1])
        if u.id != owner_id:
            await query.answer("❌ Not your menu!", show_alert=True)
            return
        context.user_data.pop("state", None)
        user = await get_or_create_user(u.id)
        lang = user.get("lang") or "en"
        await query.message.edit_text(t(lang, "dep_choose_opt"), reply_markup=dep_options_kb(u.id))
        await query.answer()
        return

    if data.startswith("dep_amt:"):
        _, owner_str, amt_str = data.split(":")
        if u.id != int(owner_str):
            await query.answer("❌ Not your menu!", show_alert=True)
            return
        context.user_data.pop("state", None)
        user = await get_or_create_user(u.id)
        lang = user.get("lang") or "en"
        amt = parse_amount(amt_str, min_val=MIN_DEPOSIT)
        if amt is None:
            await query.answer("❌ Invalid amount!", show_alert=True)
            return
        await query.answer("⏳ Creating payment...")
        await create_deposit_and_edit(bot, query.message.chat_id, query.message.message_id, u.id, lang, amt)
        return

    # --- INTERACTIVE WITHDRAW CALLBACKS ---
    if data.startswith("wd_opt:"):
        _, owner_str, method = data.split(":")
        if u.id != int(owner_str):
            await query.answer("❌ Not your menu!", show_alert=True)
            return
        user = await get_or_create_user(u.id, u.username, u.full_name)
        lang = user.get("lang") or "en"
        if user.get("withdraw_locked"):
            await query.answer("🔒 Withdraw is locked!", show_alert=True)
            return

        if method == "cwallet" and not u.username:
            kb = InlineKeyboardMarkup([[styled_btn(t(lang, "btn_back"), callback_data=f"wd_back:{u.id}")]])
            await query.message.edit_text(t(lang, "wd_need_username"), reply_markup=kb)
            await query.answer()
            return

        context.user_data["state"] = "wd_amount"
        context.user_data["wd_method"] = method
        context.user_data["wd_chat_id"] = query.message.chat_id
        context.user_data["wd_msg_id"] = query.message.message_id
        kb = InlineKeyboardMarkup([[styled_btn(t(lang, "btn_back"), callback_data=f"wd_back:{u.id}")]])
        method_label = "CWallet" if method == "cwallet" else "xRocket"
        await query.message.edit_text(
            t(lang, "wd_enter_amt", method=method_label, balance=round(user.get("balance", 0.0), 2)),
            reply_markup=kb,
        )
        await query.answer()
        return

    if data.startswith("wd_back:"):
        owner_id = int(data.split(":")[1])
        if u.id != owner_id:
            await query.answer("❌ Not your menu!", show_alert=True)
            return
        context.user_data.pop("state", None)
        user = await get_or_create_user(u.id)
        lang = user.get("lang") or "en"
        await query.message.edit_text(
            t(lang, "wd_choose_opt", balance=round(user.get("balance", 0.0), 2)),
            reply_markup=wd_options_kb(u.id),
        )
        await query.answer()
        return

    # --- INTERACTIVE MATCH SETUP ---
    if data.startswith("setup_mode:"):
        _, sid, mode = data.split(":")
        st = PENDING_SETUPS.get(sid)
        if not st or st["uid"] != u.id:
            await query.answer("❌ Not your match setup!", show_alert=True)
            return
        st["mode"] = mode
        lang = st["lang"]
        g = GAMES[st["game_type"]]
        mode_name = t(lang, "mode_crazy") if mode == "crazy" else t(lang, "mode_normal")
        kb = InlineKeyboardMarkup(
            [
                [
                    styled_btn("1", callback_data=f"setup_pts:{sid}:1", color="primary"),
                    styled_btn("2", callback_data=f"setup_pts:{sid}:2"),
                    styled_btn("3", callback_data=f"setup_pts:{sid}:3", color="success"),
                    styled_btn("5", callback_data=f"setup_pts:{sid}:5"),
                ]
            ]
        )
        await query.message.edit_text(
            t(lang, "choose_points", emoji=pe(g["key"]), game_name=g[lang], bet=st["bet"], mode_name=mode_name),
            reply_markup=kb,
        )
        await query.answer()
        return

    if data.startswith("setup_pts:"):
        _, sid, pts = data.split(":")
        st = PENDING_SETUPS.get(sid)
        if not st or st["uid"] != u.id:
            await query.answer("❌ Not your match setup!", show_alert=True)
            return
        st["points"] = int(pts)
        lang = st["lang"]
        g = GAMES[st["game_type"]]
        mode_name = t(lang, "mode_crazy") if st["mode"] == "crazy" else t(lang, "mode_normal")
        kb = InlineKeyboardMarkup(
            [
                [
                    styled_btn(t(lang, "btn_1_roll"), callback_data=f"setup_rolls:{sid}:1", color="primary"),
                    styled_btn(t(lang, "btn_2_rolls"), callback_data=f"setup_rolls:{sid}:2"),
                    styled_btn(t(lang, "btn_3_rolls"), callback_data=f"setup_rolls:{sid}:3", color="success"),
                ]
            ]
        )
        await query.message.edit_text(
            t(lang, "choose_rolls", emoji=pe(g["key"]), game_name=g[lang], bet=st["bet"], mode_name=mode_name, points=pts),
            reply_markup=kb,
        )
        await query.answer()
        return

    if data.startswith("setup_rolls:"):
        _, sid, rolls = data.split(":")
        st = PENDING_SETUPS.pop(sid, None)
        if not st or st["uid"] != u.id:
            await query.answer("❌ Not your match setup!", show_alert=True)
            return
        user = await get_or_create_user(u.id, u.username, u.full_name)
        await post_open_match(
            bot,
            st["chat_id"],
            user,
            st["game_type"],
            st["bet"],
            st["mode"],
            st["points"],
            int(rolls),
            edit_msg=query.message,
        )
        await query.answer()
        return

    # --- RESTART MATCH ---
    if data.startswith("restart:"):
        old_game_id = data.split(":")[1]
        old_game = await games_col.find_one({"game_id": old_game_id})
        if not old_game:
            await query.answer("❌ Match data not found!", show_alert=True)
            return
        if u.id not in (old_game["p1_id"], old_game["p2_id"]):
            await query.answer("❌ Only match players can restart!", show_alert=True)
            return

        user = await get_or_create_user(u.id, u.username, u.full_name)
        await query.answer("🔥 Creating new match...")
        await post_open_match(
            bot,
            old_game["chat_id"],
            user,
            old_game["game_type"],
            float(old_game["bet"]),
            old_game["mode"],
            int(old_game["target_wins"]),
            int(old_game["rolls_per_round"]),
        )
        return

    # --- ACCEPT / CANCEL MATCH ---
    if data.startswith("cancel:"):
        game_id = data.split(":")[1]
        game = await games_col.find_one_and_update(
            {"game_id": game_id, "p1_id": u.id, "status": "waiting"},
            {"$set": {"status": "cancelled"}},
        )
        if not game:
            await query.answer("❌ Only the creator can cancel a waiting match!", show_alert=True)
            return
        await users_col.update_one({"user_id": u.id}, {"$inc": {"balance": game["bet"]}})
        user = await users_col.find_one({"user_id": u.id})
        lang = user.get("lang") or "en"
        await query.message.edit_text(t(lang, "match_cancelled", bet=game["bet"]))
        await query.answer()
        return

    if data.startswith("accept:"):
        game_id = data.split(":")[1]
        user = await get_or_create_user(u.id, u.username, u.full_name)
        lang = user.get("lang") or "en"

        game = await games_col.find_one({"game_id": game_id, "status": "waiting"})
        if not game:
            await query.answer("❌ Match no longer available!", show_alert=True)
            return
        if game["p1_id"] == u.id:
            await query.answer("❌ You cannot accept your own match!", show_alert=True)
            return
        if await count_active_games(u.id) >= MAX_ACTIVE_GAMES:
            await query.answer(f"❌ Max {MAX_ACTIVE_GAMES} active game at a time!", show_alert=True)
            return

        deducted = await users_col.find_one_and_update(
            {"user_id": u.id, "balance": {"$gte": game["bet"]}},
            {"$inc": {"balance": -game["bet"]}},
        )
        if not deducted:
            await query.answer(f"❌ Insufficient balance! Need {game['bet']}", show_alert=True)
            return

        now_utc = datetime.now(timezone.utc)
        updated = await games_col.find_one_and_update(
            {"game_id": game_id, "status": "waiting"},
            {
                "$set": {
                    "status": "playing",
                    "p2_id": u.id,
                    "p2_name": u.full_name,
                    "started_at": now_utc,
                    "round_started_at": now_utc,
                }
            },
        )
        if not updated:
            await users_col.update_one({"user_id": u.id}, {"$inc": {"balance": game["bet"]}})
            await query.answer("❌ Someone else accepted first!", show_alert=True)
            return

        await query.answer("🔥 Match started!")

        g = GAMES[game["game_type"]]
        mode_name = t(lang, "mode_crazy") if game["mode"] == "crazy" else t(lang, "mode_normal")
        win_amt = round(game["bet"] * PAYOUT_MULTIPLIER, 2)

        text = t(
            lang,
            "match_started",
            emoji=pe(g["key"]),
            game_name=g[lang],
            mode_name=mode_name,
            p1_name=html.escape(game["p1_name"]),
            p2_name=html.escape(u.full_name),
            bet=game["bet"],
            win=win_amt,
            wins=game["target_wins"],
            rolls=game["rolls_per_round"],
            raw_emoji=g["emoji"],
        )
        await query.message.edit_text(text)
        asyncio.create_task(auto_roll_watcher(bot, game_id, 1))
        return

    # --- RACE EVENT HISTORY & BACK ---
    if data.startswith("race_hist:"):
        owner_id = int(data.split(":")[1])
        if u.id != owner_id:
            await query.answer("❌ Not your menu!", show_alert=True)
            return
        user = await get_or_create_user(u.id)
        lang = user.get("lang") or "en"
        past_races = await races_col.find({"status": "ended"}).sort("ended_at", -1).to_list(length=5)
        kb = InlineKeyboardMarkup([[styled_btn(t(lang, "btn_back"), callback_data=f"race_back:{u.id}", emoji_key="back")]])

        if not past_races:
            await query.message.edit_text(t(lang, "race_no_history"), reply_markup=kb)
            await query.answer()
            return

        blocks = []
        medals = [pe("r1"), pe("r2"), pe("r3")]
        for r in past_races:
            dt = r.get("ended_at") or r.get("ends_at")
            dt_str = dt.strftime("%d %b %Y") if isinstance(dt, datetime) else ""
            if r.get("payout_status") == "credited":
                status_tag = f"{pe('check')} Credited"
            elif r.get("payout_status") == "not_credited":
                status_tag = f"{pe('cross')} Not Credited"
            else:
                status_tag = f"{pe('clock')} Pending"

            w_lines = []
            for w in r.get("winners", []):
                m = medals[w["rank"] - 1] if w["rank"] <= 3 else f"{w['rank']}."
                w_lines.append(f"{m} {html.escape(w['name'])} — <b>+${w['prize']:g}</b>")
            w_txt = "\n".join(w_lines) if w_lines else "No winners"
            blocks.append(f"<blockquote>{pe('trophy')} <b>$10 Race ({dt_str})</b> • {status_tag}\n{w_txt}</blockquote>")

        await query.message.edit_text(t(lang, "race_history_title") + "\n\n".join(blocks), reply_markup=kb)
        await query.answer()
        return

    if data.startswith("race_back:"):
        owner_id = int(data.split(":")[1])
        if u.id != owner_id:
            await query.answer("❌ Not your menu!", show_alert=True)
            return
        user = await get_or_create_user(u.id)
        lang = user.get("lang") or "en"
        kb = InlineKeyboardMarkup(
            [[styled_btn(t(lang, "btn_event_history"), callback_data=f"race_hist:{u.id}", emoji_key="list", color="primary")]]
        )
        active = await races_col.find_one({"status": "active"})
        if not active:
            await query.message.edit_text(t(lang, "race_no_active"), reply_markup=kb)
        else:
            top5 = await get_race_top5(active["started_at"], active["ends_at"])
            await query.message.edit_text(
                t(lang, "race_body", board=format_race_board(top5, lang), time_left=format_time_left(active["ends_at"])),
                reply_markup=kb,
            )
        await query.answer()
        return

    # --- ADMIN RACE PAYOUT: STEP 1 (Credit / Not Credited) ---
    if data.startswith("race_act:"):
        if not is_admin(u.id):
            await query.answer("Admin only!", show_alert=True)
            return
        _, race_id, action = data.split(":")
        race = await races_col.find_one({"race_id": race_id})
        if not race or race.get("payout_status") != "pending":
            await query.answer("❌ Already processed!", show_alert=True)
            return

        label = "Funds Credit" if action == "credit" else "Not Credited"
        kb = InlineKeyboardMarkup(
            [
                [
                    styled_btn("All Users", callback_data=f"race_notify:{race_id}:{action}:all", emoji_key="megaph", color="success"),
                    styled_btn("Not", callback_data=f"race_notify:{race_id}:{action}:no", emoji_key="cross", color="danger"),
                ]
            ]
        )
        await query.message.edit_text(
            f"{pe('gear')} <b>Selected: {label}</b> (<code>{race_id}</code>)\n\n"
            "Kya <b>All Users</b> ko notify / announce karna hai?",
            reply_markup=kb,
        )
        await query.answer()
        return

    # --- ADMIN RACE PAYOUT: STEP 2 (All Users / Not) ---
    if data.startswith("race_notify:"):
        if not is_admin(u.id):
            await query.answer("Admin only!", show_alert=True)
            return
        _, race_id, action, notify_mode = data.split(":")
        new_status = "credited" if action == "credit" else "not_credited"

        race = await races_col.find_one_and_update(
            {"race_id": race_id, "payout_status": "pending"},
            {"$set": {"payout_status": new_status, "processed_by": u.id, "processed_at": datetime.now(timezone.utc)}},
            return_document=True,
        )
        if not race:
            await query.answer("❌ Already processed!", show_alert=True)
            return

        winners = race.get("winners", [])
        if action == "credit":
            for w in winners:
                if w["prize"] > 0:
                    await users_col.update_one({"user_id": w["user_id"]}, {"$inc": {"balance": float(w["prize"])}})

        status_line = "✅ Funds Credited to Winners!" if action == "credit" else "❌ Marked as Not Credited."
        board_txt = format_race_board(race.get("top5", winners), "en")

        await query.message.edit_text(
            f"{pe('trophy')} <b>$10 Race Finalized</b> (<code>{race_id}</code>)\n"
            f"<b>Status:</b> {status_line}\n"
            f"<b>Notify All Users:</b> {'Yes' if notify_mode == 'all' else 'No'}\n\n"
            f"<blockquote>{board_txt}</blockquote>"
        )
        await query.answer("✅ Done!")

        if notify_mode == "all":
            announce_text = (
                f"{pe('trophy')} <b>Smug Games — $10 Race Ended!</b>\n\n"
                f"<blockquote>{board_txt}</blockquote>\n\n"
                f"{pe('check') if action == 'credit' else pe('megaph')} <b>{status_line}</b>"
            )
            try:
                await smart_send_message(bot, GROUP_ID, announce_text)
            except Exception:
                pass

            async def _broadcast_race_result():
                async for usr in users_col.find({}, {"user_id": 1}):
                    try:
                        await bot.send_message(usr["user_id"], text=announce_text, parse_mode=ParseMode.HTML)
                        await asyncio.sleep(0.05)
                    except RetryAfter as e:
                        await asyncio.sleep(e.retry_after)
                    except Exception:
                        pass

            asyncio.create_task(_broadcast_race_result())
        return

    # --- BROADCAST CALLBACKS ---
    if data.startswith("bc:"):
        if not is_admin(u.id):
            await query.answer("Admin only!", show_alert=True)
            return
        action = data.split(":")[1]

        if action == "add_text":
            context.user_data["state"] = "bc_text"
            await query.message.reply_text("✍️ Broadcast ka <b>message text</b> bhejo (HTML allowed):")
            await query.answer()
        elif action == "add_image":
            context.user_data["state"] = "bc_image"
            await query.message.reply_text("🖼 Broadcast ke liye <b>image (photo)</b> bhejo:")
            await query.answer()
        elif action == "add_btns":
            context.user_data["state"] = "bc_buttons"
            await query.message.reply_text("🔗 Buttons bhejo:\n<code>Play Now - https://t.me/yourbot</code>")
            await query.answer()
        elif action == "preview":
            bc_text = context.user_data.get("bc_text")
            bc_photo = context.user_data.get("bc_photo")
            bc_markup = build_bc_markup(context.user_data.get("bc_buttons", []))
            if not bc_text and not bc_photo:
                await query.answer("Pehle message ya image add karo!", show_alert=True)
                return
            if bc_photo:
                await bot.send_photo(query.message.chat_id, photo=bc_photo, caption=bc_text, reply_markup=bc_markup)
            else:
                await bot.send_message(query.message.chat_id, text=bc_text, reply_markup=bc_markup)
            await query.answer("Preview sent!")
        elif action == "start":
            bc_text = context.user_data.get("bc_text")
            bc_photo = context.user_data.get("bc_photo")
            bc_markup = build_bc_markup(context.user_data.get("bc_buttons", []))
            if not bc_text and not bc_photo:
                await query.answer("Pehle message ya image add karo!", show_alert=True)
                return
            await query.message.edit_text(f"{pe('megaph')} <b>Broadcast started...</b>")
            context.user_data.clear()

            sent, failed = 0, 0
            async for usr in users_col.find({}, {"user_id": 1}):
                uid = usr["user_id"]
                try:
                    if bc_photo:
                        await bot.send_photo(uid, photo=bc_photo, caption=bc_text, reply_markup=bc_markup)
                    else:
                        await bot.send_message(uid, text=bc_text, reply_markup=bc_markup)
                    sent += 1
                    await asyncio.sleep(0.05)
                except RetryAfter as e:
                    await asyncio.sleep(e.retry_after)
                    try:
                        if bc_photo:
                            await bot.send_photo(uid, photo=bc_photo, caption=bc_text, reply_markup=bc_markup)
                        else:
                            await bot.send_message(uid, text=bc_text, reply_markup=bc_markup)
                        sent += 1
                    except Exception:
                        failed += 1
                except (Forbidden, Exception):
                    failed += 1

            await bot.send_message(
                query.message.chat_id,
                f"{pe('check')} <b>Broadcast Completed!</b>\n\n{pe('check')} Sent: <code>{sent}</code>\n{pe('cross')} Failed: <code>{failed}</code>",
            )
        elif action == "cancel":
            context.user_data.clear()
            await query.message.edit_text(f"{pe('cross')} Broadcast cancelled.")
            await query.answer()


# ==============================================================================
# 16. TEXT & PHOTO INPUT HANDLER
# ==============================================================================

async def handle_user_inputs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user or not is_allowed_chat(update.effective_chat):
        return
    msg = update.message
    u = update.effective_user

    if msg.photo and msg.caption and msg.caption.strip().lower().startswith("/addphoto"):
        if is_admin(u.id):
            parts = msg.caption.strip().split()
            if len(parts) >= 2 and parts[1].lower() == "stats":
                file_obj = await context.bot.get_file(msg.photo[-1].file_id)
                buf = io.BytesIO()
                await file_obj.download_to_memory(buf)
                await save_stats_template(buf.getvalue())
                await msg.reply_text(f"{pe('check')} <b>Stats Profile Template</b> saved to database!")
                return

    if not context.user_data:
        return
    state = context.user_data.get("state")
    if not state:
        return

    # --- CHEQUE CREATION INPUTS ---
    if state == "chq_amt" and msg.text:
        user = await get_or_create_user(u.id)
        lang = user.get("lang") or "en"
        if user.get("withdraw_locked"):
            context.user_data.pop("state", None)
            await msg.reply_text(t(lang, "chq_locked"))
            return

        amount = parse_amount(msg.text, min_val=MIN_CHEQUE)
        if amount is None:
            await msg.reply_text(t(lang, "chq_invalid_amt"))
            return

        if user.get("balance", 0.0) < amount:
            await msg.reply_text(t(lang, "low_balance", balance=round(user.get("balance", 0.0), 2)))
            return

        context.user_data["chq_amount"] = amount
        context.user_data["state"] = "chq_users"
        chat_id = context.user_data.get("chq_chat_id", msg.chat_id)
        msg_id = context.user_data.get("chq_msg_id")
        try:
            await msg.delete()
        except Exception:
            pass
        kb = InlineKeyboardMarkup([[styled_btn(t(lang, "btn_back"), callback_data=f"chq_panel:{u.id}", emoji_key="back")]])
        if msg_id:
            await context.bot.edit_message_text(
                chat_id=chat_id,
                message_id=msg_id,
                text=t(lang, "chq_ask_users", amount=amount),
                reply_markup=kb,
            )
        return

    if state == "chq_users" and msg.text:
        user = await get_or_create_user(u.id)
        lang = user.get("lang") or "en"
        if user.get("withdraw_locked"):
            context.user_data.pop("state", None)
            await msg.reply_text(t(lang, "chq_locked"))
            return

        amount = float(context.user_data.get("chq_amount", 0.0))
        try:
            max_claims = int(msg.text.strip())
            if max_claims < 1 or max_claims > 1000:
                raise ValueError
            per_claim = round(amount / max_claims, 2)
            if per_claim < 0.01:
                raise ValueError
        except ValueError:
            await msg.reply_text(t(lang, "chq_invalid_users"))
            return

        deducted = await users_col.find_one_and_update(
            {"user_id": u.id, "balance": {"$gte": amount}, "withdraw_locked": {"$ne": True}},
            {"$inc": {"balance": -amount}},
            return_document=True,
        )
        chat_id = context.user_data.get("chq_chat_id", msg.chat_id)
        msg_id = context.user_data.get("chq_msg_id")
        context.user_data.pop("state", None)
        try:
            await msg.delete()
        except Exception:
            pass

        if not deducted:
            await smart_send_message(context.bot, chat_id, t(lang, "low_balance", balance=round(user.get("balance", 0.0), 2)))
            return

        code = uuid.uuid4().hex[:10]
        await cheques_col.insert_one(
            {
                "code": code,
                "creator_id": u.id,
                "amount": amount,
                "remaining_amount": amount,
                "max_claims": max_claims,
                "per_claim": per_claim,
                "claimed_by": [],
                "target_username": "",
                "message": "",
                "status": "active",
                "created_at": datetime.now(timezone.utc),
            }
        )

        kb = InlineKeyboardMarkup(
            [
                [styled_btn(t(lang, "btn_chq_share"), switch_inline_query=code, emoji_key="megaph", color="success")],
                [styled_btn(t(lang, "btn_back"), callback_data=f"chq_panel:{u.id}", emoji_key="back")],
            ]
        )
        txt = t(lang, "chq_created", amount=amount, max_claims=max_claims, per_claim=per_claim, code=code, bot_user=BOT_USERNAME)
        if msg_id:
            await context.bot.edit_message_text(chat_id=chat_id, message_id=msg_id, text=txt, reply_markup=kb)
        else:
            await smart_send_message(context.bot, chat_id, txt, reply_markup=kb)
        return

    if state == "dep_amount" and msg.text:
        user = await get_or_create_user(u.id)
        lang = user.get("lang") or "en"
        amount = parse_amount(msg.text, min_val=MIN_DEPOSIT)
        if amount is None:
            await msg.reply_text(t(lang, "invalid_dep_amt"))
            return

        chat_id = context.user_data.get("dep_chat_id", msg.chat_id)
        msg_id = context.user_data.get("dep_msg_id")
        context.user_data.pop("state", None)
        try:
            await msg.delete()
        except Exception:
            pass
        if msg_id:
            await create_deposit_and_edit(context.bot, chat_id, msg_id, u.id, lang, amount)
        return

    if state == "wd_amount" and msg.text:
        user = await get_or_create_user(u.id, u.username, u.full_name)
        lang = user.get("lang") or "en"
        amount = parse_amount(msg.text, min_val=MIN_WITHDRAW)
        if amount is None:
            await msg.reply_text(t(lang, "invalid_wd_amt"))
            return

        chat_id = context.user_data.get("wd_chat_id", msg.chat_id)
        msg_id = context.user_data.get("wd_msg_id")
        method = context.user_data.get("wd_method", "xrocket")
        context.user_data.pop("state", None)
        try:
            await msg.delete()
        except Exception:
            pass
        if msg_id:
            await process_withdraw_and_edit(context.bot, chat_id, msg_id, u.id, u.username or "", lang, amount, method)
        return

    if not is_admin(u.id):
        return

    if state == "addphoto_stats" and msg.photo:
        context.user_data.pop("state", None)
        file_obj = await context.bot.get_file(msg.photo[-1].file_id)
        buf = io.BytesIO()
        await file_obj.download_to_memory(buf)
        await save_stats_template(buf.getvalue())
        await msg.reply_text(f"{pe('check')} <b>Stats Profile Template</b> saved to database!")
        return

    if state == "cwallet_login" and msg.text:
        session_str = msg.text.strip()
        context.user_data.pop("state", None)
        try:
            await msg.delete()
        except Exception:
            pass
        ok, info = await start_cwallet_userbot(session_str)
        if ok:
            await context.bot.send_message(
                msg.chat_id,
                f"{pe('check')} <b>CWallet Userbot Logged In & Saved!</b>\n"
                f"{pe('user')} <b>Account:</b> <code>{html.escape(info)}</code>",
            )
        else:
            await context.bot.send_message(
                msg.chat_id,
                f"{pe('cross')} <b>Login Failed:</b> <code>{html.escape(info)}</code>",
            )
        return

    if state == "bc_text" and msg.text:
        context.user_data["bc_text"] = msg.text_html
        context.user_data.pop("state", None)
        await msg.reply_text(f"{pe('check')} Message saved!", reply_markup=broadcast_panel_kb())
    elif state == "bc_image" and msg.photo:
        context.user_data["bc_photo"] = msg.photo[-1].file_id
        context.user_data.pop("state", None)
        await msg.reply_text(f"{pe('check')} Image saved!", reply_markup=broadcast_panel_kb())
    elif state == "bc_buttons" and msg.text:
        btns = []
        for line in msg.text.splitlines():
            if "-" in line:
                label, url = line.split("-", 1)
                label, url = label.strip(), url.strip()
                if label and url.startswith(("http://", "https://")):
                    btns.append({"text": label, "url": url})
        context.user_data["bc_buttons"] = btns
        context.user_data.pop("state", None)
        await msg.reply_text(f"{pe('check')} {len(btns)} button(s) saved!", reply_markup=broadcast_panel_kb())


# ==============================================================================
# 17. ADMIN COMMANDS (INCLUDING /sendteddy)
# ==============================================================================
async def admin_cancel_all_games(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user or not is_admin(update.effective_user.id):
        return
    res = await games_col.update_many(
        {"status": {"$in": ["waiting", "playing"]}},
        {"$set": {"status": "cancelled", "cancelled_at": datetime.now(timezone.utc)}},
    )
    await update.message.reply_text(
        f"{pe('check')} <b>{res.modified_count}</b> active game(s) cancelled (no refund)."
    )

async def admin_send_teddy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user or not is_admin(update.effective_user.id):
        return
    msg = update.message
    admin_doc = await get_or_create_user(update.effective_user.id)
    lang = admin_doc.get("lang") or "en"

    target_id = None
    target_username = ""
    target_label = ""

    if msg.reply_to_message and msg.reply_to_message.from_user:
        tu = msg.reply_to_message.from_user
        target_id = tu.id
        target_username = (tu.username or "").lstrip("@").lower()
        target_label = f"@{tu.username}" if tu.username else html.escape(tu.full_name or str(tu.id))
    elif context.args:
        arg = context.args[0].strip()
        usr = await find_user_by_arg(arg)
        if usr:
            target_id = usr["user_id"]
            target_username = (usr.get("username") or "").lstrip("@").lower()
            target_label = f"@{usr['username']}" if usr.get("username") else str(target_id)
        elif arg.isdigit():
            target_id = int(arg)
            target_label = arg
        elif arg.startswith("@") and len(arg) > 1:
            target_username = arg.lstrip("@").lower()
            target_label = f"@{target_username}"

    if not target_id and not target_username:
        await msg.reply_text("Usage: <code>/sendteddy @username</code> ya <code>/sendteddy user_id</code> (ya reply karo).")
        return

    wait_msg = await msg.reply_text(f"{pe('clock')} Sending 50⭐ new Teddy gift to <b>{target_label}</b>...")

    if target_id:
        ok, info = await send_new_50_star_teddy(target_id)
        if ok:
            await wait_msg.edit_text(
                f"{pe('check')} <b>50⭐ New Teddy Gift Sent!</b>\n"
                f"{pe('user')} <b>To:</b> <b>{target_label}</b> (<code>{target_id}</code>)"
            )
            return

    code = uuid.uuid4().hex[:10]
    await pending_gifts_col.insert_one(
        {
            "code": code,
            "target_id": target_id,
            "target_username": target_username,
            "status": "pending",
            "created_at": datetime.now(timezone.utc),
        }
    )

    claim_url = f"https://t.me/{GIFT_BOT_USERNAME}?start=gift_{code}"
    kb = InlineKeyboardMarkup(
        [[styled_btn(t(lang, "btn_claim_gift"), url=claim_url, emoji_key="trophy", color="success")]]
    )
    await wait_msg.edit_text(t(lang, "gift_claim_prompt", target=target_label), reply_markup=kb)


async def admin_add_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user or not is_admin(update.effective_user.id):
        return
    msg = update.message
    args = context.args
    if not args or args[0].lower() != "stats":
        await msg.reply_text("Usage: Photo par reply karke <code>/addphoto stats</code> bhejo.")
        return

    if msg.reply_to_message and msg.reply_to_message.photo:
        file_obj = await context.bot.get_file(msg.reply_to_message.photo[-1].file_id)
        buf = io.BytesIO()
        await file_obj.download_to_memory(buf)
        await save_stats_template(buf.getvalue())
        await msg.reply_text(f"{pe('check')} <b>Stats Profile Template</b> saved to database!")
        return

    context.user_data["state"] = "addphoto_stats"
    await msg.reply_text(f"{pe('plus')} Ab <b>Profile / Stats Template</b> ki photo bhejo:")


async def admin_add_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user or not is_admin(update.effective_user.id):
        return
    msg = update.message
    target_id = None

    if msg.reply_to_message and msg.reply_to_message.from_user:
        target_id = msg.reply_to_message.from_user.id
    elif context.args:
        usr = await find_user_by_arg(context.args[0])
        if usr:
            target_id = usr["user_id"]
        elif context.args[0].isdigit():
            target_id = int(context.args[0])

    if not target_id:
        await msg.reply_text("Usage: <code>/addadmin user_id</code> ya <code>/addadmin @username</code> ya reply karo.")
        return

    DYNAMIC_ADMINS.add(target_id)
    await settings_col.update_one({"_id": "admins"}, {"$addToSet": {"ids": target_id}}, upsert=True)
    await msg.reply_text(f"{pe('check')} User <code>{target_id}</code> is now an <b>Admin</b>!")


async def admin_remove_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user or not is_admin(update.effective_user.id):
        return
    msg = update.message
    target_id = None

    if msg.reply_to_message and msg.reply_to_message.from_user:
        target_id = msg.reply_to_message.from_user.id
    elif context.args:
        usr = await find_user_by_arg(context.args[0])
        if usr:
            target_id = usr["user_id"]
        elif context.args[0].isdigit():
            target_id = int(context.args[0])

    if not target_id:
        await msg.reply_text("Usage: <code>/removeadmin user_id</code> ya <code>/removeadmin @username</code> ya reply karo.")
        return

    if target_id in OWNER_IDS:
        await msg.reply_text(f"{pe('cross')} Owner ko remove nahi kar sakte!")
        return

    DYNAMIC_ADMINS.discard(target_id)
    await settings_col.update_one({"_id": "admins"}, {"$pull": {"ids": target_id}})
    await msg.reply_text(f"{pe('check')} User <code>{target_id}</code> removed from <b>Admins</b>.")


async def admin_reset_bal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user or not is_admin(update.effective_user.id):
        return
    msg = update.message
    target_doc = None

    if msg.reply_to_message and msg.reply_to_message.from_user:
        target_doc = await users_col.find_one({"user_id": msg.reply_to_message.from_user.id})
    elif context.args:
        target_doc = await find_user_by_arg(context.args[0])

    if not target_doc:
        await msg.reply_text("Usage: <code>/resetbal @username</code> ya <code>/resetbal user_id</code> ya reply karo.")
        return

    old_bal = round(target_doc.get("balance", 0.0), 2) if math.isfinite(target_doc.get("balance", 0.0)) else 0.0
    await users_col.update_one({"user_id": target_doc["user_id"]}, {"$set": {"balance": 0.0}})
    uname = f"@{target_doc['username']}" if target_doc.get("username") else str(target_doc["user_id"])
    await msg.reply_text(
        f"{pe('check')} <b>Balance Reset!</b>\n"
        f"{pe('user')} <b>User:</b> <code>{html.escape(uname)}</code> (<code>{target_doc['user_id']}</code>)\n"
        f"{pe('wallet')} <b>Old Balance:</b> <code>{old_bal}</code> → <b>New:</b> <code>0.0</code>"
    )


async def admin_login_cwallet(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user or not is_admin(update.effective_user.id):
        return
    if context.args:
        session_str = " ".join(context.args).strip()
        try:
            await update.message.delete()
        except Exception:
            pass
        ok, info = await start_cwallet_userbot(session_str)
        if ok:
            await context.bot.send_message(
                update.effective_chat.id,
                f"{pe('check')} <b>CWallet Userbot Logged In & Saved!</b>\n"
                f"{pe('user')} <b>Account:</b> <code>{html.escape(info)}</code>",
            )
        else:
            await context.bot.send_message(
                update.effective_chat.id,
                f"{pe('cross')} <b>Login Failed:</b> <code>{html.escape(info)}</code>",
            )
        return

    context.user_data["state"] = "cwallet_login"
    await update.message.reply_text(
        f"{pe('gear')} <b>CWallet Userbot Login</b>\n\n"
        "Apna <b>Telethon String Session</b> bhejo (message automatically delete ho jayega aur database me safe save ho jayega):"
    )


async def admin_report(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user or not is_admin(update.effective_user.id):
        return
    total_users = await users_col.count_documents({})
    locked_users = await users_col.count_documents({"withdraw_locked": True})
    total_games = await games_col.count_documents({"status": "finished"})
    active_games = await games_col.count_documents({"status": {"$in": ["waiting", "playing"]}})
    active_cheques = await cheques_col.count_documents({"status": "active"})

    agg = await games_col.aggregate(
        [
            {"$match": {"status": "finished"}},
            {"$group": {"_id": None, "total_wagered": {"$sum": {"$multiply": ["$bet", 2]}}, "total_payout": {"$sum": "$payout"}}},
        ]
    ).to_list(length=1)
    wagered = round(agg[0]["total_wagered"], 2) if agg else 0.0
    payout = round(agg[0]["total_payout"], 2) if agg else 0.0
    profit = round(wagered - payout, 2)

    bal_agg = await users_col.aggregate([{"$group": {"_id": None, "total_bal": {"$sum": "$balance"}}}]).to_list(length=1)
    total_bal = round(bal_agg[0]["total_bal"], 2) if bal_agg else 0.0

    cw_status = f"@{USERBOT_INFO['username']}" if USERBOT_CLIENT and USERBOT_CLIENT.is_connected() else "Offline"

    report_text = (
        f"{pe('stats')} <b>Bot Full Report</b>\n\n"
        f"<blockquote>{pe('group')} <b>Total Users:</b> <code>{total_users}</code>\n"
        f"{pe('lock')} <b>Locked Withdraw Users:</b> <code>{locked_users}</code>\n"
        f"{pe('wallet')} <b>Total User Balances:</b> <code>{total_bal}</code>\n"
        f"{pe('list')} <b>Active Cheques:</b> <code>{active_cheques}</code>\n"
        f"{pe('gear')} <b>CWallet Userbot:</b> <code>{cw_status}</code></blockquote>\n\n"
        f"<blockquote>{pe('dice')} <b>Finished Games:</b> <code>{total_games}</code>\n"
        f"{pe('fire')} <b>Active Games:</b> <code>{active_games}</code>\n"
        f"{pe('wallet')} <b>Total Wagered:</b> <code>{wagered}</code>\n"
        f"{pe('trophy')} <b>Total Payouts:</b> <code>{payout}</code>\n"
        f"{pe('stats')} <b>Bot Net Profit:</b> <code>{profit}</code></blockquote>"
    )
    await update.message.reply_text(report_text)


async def admin_add_balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user or not is_admin(update.effective_user.id):
        return
    msg = update.message
    args = context.args
    target_id, amount = None, None

    if msg.reply_to_message and len(args) >= 1:
        target_id = msg.reply_to_message.from_user.id
        try:
            v = float(args[0])
            if math.isfinite(v):
                amount = round(v, 2)
        except ValueError:
            pass
    elif len(args) >= 2:
        try:
            v = float(args[0])
            if math.isfinite(v):
                amount = round(v, 2)
            usr = await find_user_by_arg(args[1])
            target_id = usr["user_id"] if usr else (int(args[1]) if args[1].isdigit() else None)
        except ValueError:
            pass

    if target_id is None or amount is None:
        await msg.reply_text("Usage: <code>/add amount user_id/@username</code> ya reply me <code>/add amount</code>")
        return

    await get_or_create_user(target_id)
    res = await users_col.find_one_and_update({"user_id": target_id}, {"$inc": {"balance": amount}}, return_document=True)
    await msg.reply_text(
        f"{pe('check')} Added <code>{amount}</code> to <code>{target_id}</code>.\n"
        f"{pe('wallet')} <b>New Balance:</b> <code>{round(res['balance'], 2)}</code>"
    )


async def set_withdraw_lock(update: Update, context: ContextTypes.DEFAULT_TYPE, lock: bool):
    if not update.message or not update.effective_user or not is_admin(update.effective_user.id):
        return
    msg = update.message
    args = context.args
    target_id = None
    if msg.reply_to_message and msg.reply_to_message.from_user:
        target_id = msg.reply_to_message.from_user.id
    elif args:
        usr = await find_user_by_arg(args[0])
        target_id = usr["user_id"] if usr else (int(args[0]) if args[0].isdigit() else None)

    if not target_id:
        cmd = "/lock" if lock else "/unlock"
        await msg.reply_text(f"Usage: <code>{cmd} user_id/@username</code> ya reply karo.")
        return

    await get_or_create_user(target_id)
    await users_col.update_one({"user_id": target_id}, {"$set": {"withdraw_locked": lock}})
    icon = pe("lock") if lock else pe("unlock")
    status = "LOCKED" if lock else "UNLOCKED"
    await msg.reply_text(f"{icon} User <code>{target_id}</code> withdraw/tip/cheque is now <b>{status}</b>.")


async def admin_lock(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await set_withdraw_lock(update, context, True)


async def admin_unlock(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await set_withdraw_lock(update, context, False)


async def admin_broadcast_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user or not is_admin(update.effective_user.id):
        return
    context.user_data.clear()
    context.user_data["bc_text"] = None
    context.user_data["bc_photo"] = None
    context.user_data["bc_buttons"] = []
    await update.message.reply_text(
        f"{pe('megaph')} <b>Broadcast Builder</b>\n\n"
        "Message, image aur buttons set karo, phir <b>Preview</b> karke <b>Start Broadcast</b> dabao.",
        reply_markup=broadcast_panel_kb(),
    )


# ==============================================================================
# 17B. $10 RACE SYSTEM (3 DAYS, AUTO-END, ADMIN CREDIT APPROVAL & HISTORY)
# ==============================================================================

RACE_PRIZES = [5.0, 3.0, 2.0]  # 1st: $5, 2nd: $3, 3rd: $2
RACE_DURATION_DAYS = 3


def format_time_left(ends_at: datetime) -> str:
    now = datetime.now(timezone.utc)
    if ends_at.tzinfo is None:
        ends_at = ends_at.replace(tzinfo=timezone.utc)
    diff = int((ends_at - now).total_seconds())
    if diff <= 0:
        return "0m"
    days, rem = divmod(diff, 86400)
    hours, rem = divmod(rem, 3600)
    mins, _ = divmod(rem, 60)
    parts = []
    if days:
        parts.append(f"{days}d")
    if hours:
        parts.append(f"{hours}h")
    parts.append(f"{mins}m")
    return " ".join(parts)


async def get_race_top5(started_at: datetime, ends_at: datetime) -> list[dict]:
    if started_at.tzinfo is None:
        started_at = started_at.replace(tzinfo=timezone.utc)
    if ends_at.tzinfo is None:
        ends_at = ends_at.replace(tzinfo=timezone.utc)

    cursor = games_col.find(
        {
            "status": "finished",
            "$or": [
                {"finished_at": {"$gte": started_at, "$lte": ends_at}},
                {"finished_at": {"$exists": False}, "created_at": {"$gte": started_at, "$lte": ends_at}},
            ],
        },
        {"p1_id": 1, "p2_id": 1, "p1_name": 1, "p2_name": 1, "bet": 1},
    )
    wagers: dict[int, float] = {}
    names: dict[int, str] = {}

    async for gm in cursor:
        bet = float(gm.get("bet", 0.0))
        if bet <= 0 or not math.isfinite(bet):
            continue
        p1, p2 = gm.get("p1_id"), gm.get("p2_id")
        if p1:
            wagers[p1] = wagers.get(p1, 0.0) + bet
            names[p1] = gm.get("p1_name") or names.get(p1, "Player")
        if p2:
            wagers[p2] = wagers.get(p2, 0.0) + bet
            names[p2] = gm.get("p2_name") or names.get(p2, "Player")

    sorted_players = sorted(wagers.items(), key=lambda x: x[1], reverse=True)[:5]
    top_list = []
    for idx, (uid, total_wager) in enumerate(sorted_players):
        prize = RACE_PRIZES[idx] if idx < len(RACE_PRIZES) else 0.0
        top_list.append(
            {
                "rank": idx + 1,
                "user_id": uid,
                "name": names.get(uid, "Player"),
                "wagered": round(total_wager, 2),
                "prize": prize,
            }
        )
    return top_list


def format_race_board(top5: list[dict], lang: str) -> str:
    if not top5:
        return t(lang, "race_empty_board")
    medals = [pe("r1"), pe("r2"), pe("r3"), pe("r4"), pe("r5")]
    lines = []
    for p in top5:
        medal = medals[p["rank"] - 1]
        name = html.escape(p["name"])
        prize_tag = f"  ➜  <b>+${p['prize']:g}</b>" if p["prize"] > 0 else ""
        lines.append(f"{medal} <b>{name}</b> — <code>${p['wagered']:,.2f}</code>{prize_tag}")
    return "\n".join(lines)


async def admin_start_race(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user or not is_admin(update.effective_user.id):
        return
    active = await races_col.find_one({"status": "active"})
    if active:
        await update.message.reply_text(
            f"{pe('cross')} Ek race already active hai (ID: <code>{active['race_id']}</code>).\n"
            f"Ends in: <code>{format_time_left(active['ends_at'])}</code>"
        )
        return

    now = datetime.now(timezone.utc)
    ends_at = now + timedelta(days=RACE_DURATION_DAYS)
    race_id = uuid.uuid4().hex[:8]

    await races_col.insert_one(
        {
            "race_id": race_id,
            "title": "Smug Games — $10 Race",
            "prize_pool": 10.0,
            "started_at": now,
            "ends_at": ends_at,
            "status": "active",
            "payout_status": "pending",
            "winners": [],
        }
    )
    await update.message.reply_text(
        f"{pe('check')} <b>$10 Race Started!</b>\n\n"
        f"<blockquote>{pe('clock')} <b>Duration:</b> 3 Days\n"
        f"{pe('trophy')} <b>Prizes:</b> 1st <code>$5</code> | 2nd <code>$3</code> | 3rd <code>$2</code>\n"
        f"{pe('list')} <b>Race ID:</b> <code>{race_id}</code></blockquote>"
    )


async def handle_race_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user or not is_allowed_chat(update.effective_chat):
        return
    u = update.effective_user
    user = await get_or_create_user(u.id, u.username, u.full_name)
    lang = user.get("lang") or "en"

    kb = InlineKeyboardMarkup(
        [[styled_btn(t(lang, "btn_event_history"), callback_data=f"race_hist:{u.id}", emoji_key="list", color="primary")]]
    )

    active = await races_col.find_one({"status": "active"})
    if not active:
        await update.message.reply_text(t(lang, "race_no_active"), reply_markup=kb)
        return

    top5 = await get_race_top5(active["started_at"], active["ends_at"])
    board = format_race_board(top5, lang)
    time_left = format_time_left(active["ends_at"])

    await update.message.reply_text(
        t(lang, "race_body", board=board, time_left=time_left),
        reply_markup=kb,
    )


async def race_watcher(bot: Bot):
    while True:
        try:
            now = datetime.now(timezone.utc)
            ended_race = await races_col.find_one_and_update(
                {"status": "active", "ends_at": {"$lte": now}},
                {"$set": {"status": "ended", "ended_at": now}},
                return_document=True,
            )
            if ended_race:
                race_id = ended_race["race_id"]
                top5 = await get_race_top5(ended_race["started_at"], ended_race["ends_at"])
                winners = [p for p in top5 if p["prize"] > 0]

                await races_col.update_one(
                    {"race_id": race_id},
                    {"$set": {"winners": winners, "top5": top5}},
                )

                board_txt = format_race_board(top5, "en")
                admin_text = (
                    f"{pe('trophy')} <b>Race Ended — $10 Race</b> (<code>{race_id}</code>)\n\n"
                    f"<blockquote>{board_txt}</blockquote>\n\n"
                    f"{pe('gear')} <b>Admin Action Required:</b>\n"
                    "Kya winners ko funds credit karne hain?"
                )
                kb = InlineKeyboardMarkup(
                    [
                        [
                            styled_btn("Credit Funds", callback_data=f"race_act:{race_id}:credit", emoji_key="check", color="success"),
                            styled_btn("Not Credited", callback_data=f"race_act:{race_id}:skip", emoji_key="cross", color="danger"),
                        ]
                    ]
                )
                for oid in OWNER_IDS:
                    try:
                        await smart_send_message(bot, oid, admin_text, reply_markup=kb)
                    except Exception as e:
                        logging.warning(f"Failed to notify owner {oid} for race end: {e}")
        except Exception as e:
            logging.error(f"race_watcher error: {e}")
        await asyncio.sleep(30)


# ==============================================================================
# 18. POST INIT & MAIN
# ==============================================================================

async def post_init(application: Application):
    global MAIN_BOT, BOT_USERNAME, LOAD_HELPER_BOT
    MAIN_BOT = application.bot
    me = await application.bot.get_me()
    BOT_USERNAME = me.username or ""

    if LOAD_HELPER_BOT_TOKEN and LOAD_HELPER_BOT_TOKEN != "YAHAN_LOAD_HELPER_BOT_TOKEN_DAALO":
        try:
            LOAD_HELPER_BOT = Bot(token=LOAD_HELPER_BOT_TOKEN)
            await LOAD_HELPER_BOT.initialize()
            logging.info("Load Helper Bot initialized.")
        except Exception as e:
            logging.warning(f"Load Helper Bot init failed: {e}")
            LOAD_HELPER_BOT = None

    await users_col.create_index("user_id", unique=True)
    await games_col.create_index("game_id", unique=True)
    await games_col.create_index([("status", 1), ("game_type", 1), ("p1_id", 1), ("p2_id", 1)])
    await invoices_col.create_index("invoice_id", unique=True)
    await cwallet_tx_col.create_index("tx_key", unique=True)
    await cheques_col.create_index("code", unique=True)
    await cheques_col.create_index([("creator_id", 1), ("status", 1)])
    await pending_withdraws_col.create_index("wd_id", unique=True)

    adm_doc = await settings_col.find_one({"_id": "admins"})
    if adm_doc and isinstance(adm_doc.get("ids"), list):
        for aid in adm_doc["ids"]:
            DYNAMIC_ADMINS.add(int(aid))

    await get_stats_template()

    saved = await settings_col.find_one({"_id": "cwallet_userbot"})
    if saved and saved.get("session"):
        ok, info = await start_cwallet_userbot(saved["session"])
        logging.info(f"CWallet Userbot auto-start: {ok} ({info})")

    await application.bot.set_my_commands(
        [
            BotCommand("start", "Start Smug Games Bot"),
            BotCommand("games", "List all available PvP games"),
            BotCommand("race", "View active $10 Race & Event History"),
            BotCommand("cheque", "Create & manage cheques"),
            BotCommand("cancel", "Cancel your waiting match & refund"),
            BotCommand("profile", "View your Player Profile Card"),
            BotCommand("stats", "View your Stats Card"),
            BotCommand("deposit", "Auto Deposit (xRocket / CWallet)"),
            BotCommand("withdraw", "Auto Withdraw (xRocket / CWallet)"),
            BotCommand("bal", "Check your balance"),
            BotCommand("tip", "Tip another player (reply /tip amount)"),
            BotCommand("dice", "Play Dice PvP (e.g. /dice 10, all, half)"),
            BotCommand("dart", "Play Darts PvP (e.g. /dart 10, all, half)"),
            BotCommand("bask", "Play Basketball PvP (e.g. /bask 10, all, half)"),
            BotCommand("football", "Play Football PvP (e.g. /football 10, all, half)"),
            BotCommand("bowl", "Play Bowling PvP (e.g. /bowl 10, all, half)"),
        ]
    )

    asyncio.create_task(auto_deposit_poller(application.bot))
    asyncio.create_task(log_worker(application.bot))
    asyncio.create_task(gift_bot_poller())
    asyncio.create_task(race_watcher(application.bot))

    app = web.Application()
    app.router.add_get("/", lambda request: web.Response(text="Smug Games Bot is running!"))
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()
    logging.info(f"Fake web server running on port {PORT}")


async def global_error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    if isinstance(context.error, Forbidden):
        return
    logging.error("Unhandled error:", exc_info=context.error)


def main():
    logging.basicConfig(level=logging.INFO)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("telethon").setLevel(logging.WARNING)

    app = (
        Application.builder()
        .token(BOT_TOKEN)
        .defaults(Defaults(parse_mode=ParseMode.HTML))
        .concurrent_updates(True)
        .post_init(post_init)
        .build()
    )

    # Admin & Core Commands
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("startrace", admin_start_race))
    app.add_handler(CommandHandler("sendteddy", admin_send_teddy))
    app.add_handler(CommandHandler("addphoto", admin_add_photo))
    app.add_handler(CommandHandler("addadmin", admin_add_admin))
    app.add_handler(CommandHandler("removeadmin", admin_remove_admin))
    app.add_handler(CommandHandler("resetbal", admin_reset_bal))
    app.add_handler(CommandHandler("logincwallet", admin_login_cwallet))
    app.add_handler(CommandHandler("report", admin_report))
    app.add_handler(CommandHandler("add", admin_add_balance))
    app.add_handler(CommandHandler("lock", admin_lock))
    app.add_handler(CommandHandler("unlock", admin_unlock))
    app.add_handler(CommandHandler("broadcast", admin_broadcast_start))
    app.add_handler(CommandHandler("cancelgames", admin_cancel_all_games))


    # User Commands (with or without /)
    app.add_handler(MessageHandler(filters.UpdateType.MESSAGE & filters.Regex(r"(?i)^/?(race|гонка)(@\w+)?$"), handle_race_cmd))
    app.add_handler(MessageHandler(filters.UpdateType.MESSAGE & filters.Regex(r"(?i)^/?(cheque|check|чек)(@\w+)?$"), handle_cheque_cmd))
    app.add_handler(MessageHandler(filters.UpdateType.MESSAGE & filters.Regex(r"(?i)^/?(games|игры)(@\w+)?$"), handle_games_list))
    app.add_handler(MessageHandler(filters.UpdateType.MESSAGE & filters.Regex(r"(?i)^/?(cancel|отмена)(@\w+)?$"), handle_cancel_cmd))
    app.add_handler(MessageHandler(filters.UpdateType.MESSAGE & filters.Regex(r"(?i)^/?(profile|stats|me|профиль|стата)(@\w+)?$"), handle_profile))
    app.add_handler(MessageHandler(filters.UpdateType.MESSAGE & filters.Regex(r"(?i)^/?(dice|dart|bask|football|bowl)(@\w+)?(\s+.*)?$"), handle_game_command))
    app.add_handler(MessageHandler(filters.UpdateType.MESSAGE & filters.Regex(r"(?i)^/?(bal|balance|баланс)(@\w+)?$"), handle_balance))
    app.add_handler(MessageHandler(filters.UpdateType.MESSAGE & filters.Regex(r"(?i)^/?(deposit|dep|депозит|пополнить)(@\w+)?(\s+.*)?$"), handle_deposit))
    app.add_handler(MessageHandler(filters.UpdateType.MESSAGE & filters.Regex(r"(?i)^/?(withdraw|вывод)(@\w+)?(\s+.*)?$"), handle_withdraw))
    app.add_handler(MessageHandler(filters.UpdateType.MESSAGE & filters.Regex(r"(?i)^/?(tip|чаевые)(@\w+)?(\s+.*)?$"), handle_tip))

    # Inline Cheques
    app.add_handler(InlineQueryHandler(handle_inline_query))
    app.add_handler(ChosenInlineResultHandler(handle_chosen_inline_result))

    app.add_handler(CallbackQueryHandler(callback_handler))
    app.add_handler(MessageHandler(filters.UpdateType.MESSAGE & filters.Dice.ALL, handle_user_roll))
    app.add_handler(MessageHandler(filters.UpdateType.MESSAGE & ((filters.TEXT & ~filters.COMMAND) | filters.PHOTO), handle_user_inputs))

    app.add_error_handler(global_error_handler)
    app.run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)


if __name__ == "__main__":
    main()
