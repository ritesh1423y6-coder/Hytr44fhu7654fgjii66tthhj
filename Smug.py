import asyncio
import hashlib
import hmac
import html
import json
import os
import random
import re
import time
import urllib.parse
import uuid

# Android / Pydroid 3 DNS fix for MongoDB Atlas
try:
    import dns.resolver
    dns.resolver.default_resolver = dns.resolver.Resolver(configure=False)
    dns.resolver.default_resolver.nameservers = ["8.8.8.8", "8.8.4.4"]
except Exception:
    pass

loop = asyncio.new_event_loop()
asyncio.set_event_loop(loop)

import aiohttp
from aiohttp import web
import certifi
from pymongo import MongoClient

import pyrogram.utils
from pyrogram import Client, filters, idle
from pyrogram.handlers import MessageHandler, CallbackQueryHandler, InlineQueryHandler
from pyrogram.types import (
    Message,
    CallbackQuery,
    BotCommand,
    InlineQuery,
    InlineQueryResultArticle,
    InputTextMessageContent,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)

pyrogram.utils.MIN_CHANNEL_ID = -1009999999999
pyrogram.utils.MIN_CHAT_ID = -999999999999

# ==========================================
#              CONFIGURATION
# ==========================================
API_ID = 32598458
API_HASH = "80a50d56d73c6e2a6d3174c7d9edadc3"
BOT_TOKEN = os.getenv("BOT_TOKEN", "9079845194:AAEWLEMVhXCNT05LCGaawk8Vku-r-bs-zo4").strip()
HELPER_BOT_TOKEN = os.getenv("HELPER_BOT_TOKEN", "9187714371:AAE5i8Yo57SFi24txbbJr-qLq9qYZXrbvaU").strip()
OWNER_IDS = [8798465416, 8686340235]
LOG_CHANNEL_ID = -1005741862388
BOT_USERNAME = "Smugmarketapp"

MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb+srv://Cricket_231:Rohit1616%40@zolmdho.mongodb.net/?appName=Cluster0"
)

_RAILWAY_DOMAIN = os.getenv("RAILWAY_PUBLIC_DOMAIN", "").strip()
WEBAPP_URL = os.getenv(
    "WEBAPP_URL",
    f"https://{_RAILWAY_DOMAIN}" if _RAILWAY_DOMAIN else "https://example.com"
).strip().rstrip("/")

# --- GIFTS FARM / REVIVEAL v1 API CONFIG ---
REVIVEAL_BASE_URL = os.getenv("REVIVEAL_BASE_URL", "https://reviveal.fun/api/v1").strip().rstrip("/")
REVIVEAL_API_KEY = os.getenv("REVIVEAL_API_KEY", "rgk_JtX7iNh4Ypxmrij0mcqep67A5WZnNrhF3Ko5aSud").strip()

FRAG_CHECK_INTERVAL_SEC = int(os.getenv("FRAG_CHECK_INTERVAL_SEC", "600"))
FRAG_ALERT_COOLDOWN_SEC = int(os.getenv("FRAG_ALERT_COOLDOWN_SEC", "1800"))


def sanitize_frag_username(raw_user: str, fallback: str = "Cinex_rc") -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_]", "", (raw_user or "").strip().lstrip("@"))
    if cleaned:
        return cleaned
    return re.sub(r"[^A-Za-z0-9_]", "", (fallback or "Cinex_rc").strip().lstrip("@")) or "Cinex_rc"


FRAG_PROBE_USER = sanitize_frag_username(os.getenv("FRAG_PROBE_USER", "Cinex_rc"), "Cinex_rc")
FRAG_PROBE_QTY = int(os.getenv("FRAG_PROBE_QTY", "50"))

# --- PRICING (in USD / Bot Balance) ---
PRICE_PER_50_STARS = 0.81
PREMIUM_PRICES = {
    3: 12.54,
    6: 16.72,
    12: 30.31,
}
RENTAL_MARKUP_PERCENT = 20.0  # +20% direct on Gifts, Usernames, Numbers


def apply_rental_markup(val: float) -> float:
    return round(float(val) * (1.0 + RENTAL_MARKUP_PERCENT / 100.0), 2)


# --- WALLET / DEPOSIT CONFIG ---
TON_DEPOSIT_ADDRESS = os.getenv("TON_DEPOSIT_ADDRESS", "UQBFImzqowKCbIRMpLjs4IQ1n73lRl9xENMB3OnczSS_YcSf").strip()
TON_API_KEY = os.getenv(
    "TON_API_KEY",
    "AFCKLHEJ3Z2LSRIAAAAGMDK2UXIQZ53UXQ45ARODC5BD2RZBOYM3E3R5HPHCY33X36IZMJI",
).strip()
XROCKET_API_KEY = os.getenv(
    "XROCKET_API_KEY",
    "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhcHBJZCI6IjMxNTIwMCIsImp0aSI6ImFwcDozMTUyMDA6OGNjYWIwN2QtMmI2Yi00MjYwLWJjZDQtZGE3MzJlOTU2NzJhIiwiaWF0IjoxNzk4NzE3Nzg0fQ.vk7WY0BnqvFSQX9CCB1WYRsrqFQEvElaRQN56dhyvto",
).strip()
XROCKET_BASE_URL = "https://pay.api.xrocket.exchange/api/v1"
DEPOSIT_FEE_PERCENT = 5.0  # 5% fee on both Tonkeeper & xRocket
MIN_DEPOSIT_USD = 0.50
TON_USD_RATE = 3.50
GRAM_USD_RATE = 0.002

# ==========================================
#   PREMIUM EMOJI IDs (TEXT + BUTTONS)
# ==========================================
EMOJI_IDS = {
    "star": "5798819377088307477",
    "premium": "5778157827025540250",
    "wallet": "5798678875823153004",
    "ton": "5929328297748996713",
    "rocket": "5798534328698805312",
    "lang": "5798415229255687356",
    "en": "5395560546865013953",
    "ru": "5465212997871901991",
    "support": "5814662914442797254",
    "donate": "5893406892092297627",
    "settings": "5812216909092887942",
    "confirm": "5798517767304912593",
    "reject": "5929184545193598254",
    "cancel": "5210952531676504517",
    "deposit": "5798546285887758778",
    "rain": "5393512611968995988",
    "lb": "5854798142578368552",
    "anon": "5258476306152038031",
    "warn": "5809750481173487458",
    "back": "5411456195057724616",
    "next": "5416117059207572332",
    "self": "5944753741512052670",
    "clock": "5902050947567194830",
    "block": "5292032112541574459",
    "info": "6028435952299413210",
    "wave": "5990320664463019629",
}

FALLBACKS = {
    "star": "⭐", "premium": "💎", "wallet": "👛", "ton": "💎",
    "rocket": "🚀", "lang": "🌐", "en": "🇬🇧", "ru": "🇷🇺",
    "support": "🎧", "donate": "❤️", "settings": "⚙️", "confirm": "✅",
    "reject": "❌", "cancel": "🚫", "deposit": "➕", "rain": "🌧",
    "lb": "🏆", "anon": "🥷", "warn": "⚠️", "back": "⬅️", "next": "➡️",
    "self": "👤", "clock": "⏱", "block": "🚫", "info": "ℹ️",
    "wave": "✋",
}


def pe(key: str) -> str:
    eid = EMOJI_IDS.get(key, "").strip()
    fb = FALLBACKS.get(key, "•")
    return f'<tg-emoji emoji-id="{eid}">{fb}</tg-emoji>' if eid else fb


def btn(
    text: str,
    callback_data: str = None,
    url: str = None,
    web_app_url: str = None,
    style: str = None,
    emoji_key: str = None,
) -> dict:
    eid = EMOJI_IDS.get(emoji_key, "").strip() if emoji_key else ""
    if emoji_key:
        fb = FALLBACKS.get(emoji_key, "")
        label = text if eid else (f"{fb} {text}".strip() if fb else text)
    else:
        label = text
    b = {"text": label}
    if callback_data:
        b["callback_data"] = callback_data
    if url:
        b["url"] = url
    if web_app_url:
        b["web_app"] = {"url": web_app_url}
    if style:
        b["style"] = style
    if eid:
        b["icon_custom_emoji_id"] = eid
    return b


# ==========================================
#     PERSISTENT HTTP & BOT API HELPERS
# ==========================================
http_session: aiohttp.ClientSession = None
_cached_ton_rate = {"val": TON_USD_RATE, "ts": 0.0}
_api_semaphore = asyncio.Semaphore(80)
_api_cache: dict[str, tuple[float, dict]] = {}
_inflight_reqs: dict[str, asyncio.Task] = {}
_user_locks: dict[int, asyncio.Lock] = {}
_busy_inputs: set[int] = set()
_bad_log_chats: set[int] = set()
log_queue: asyncio.Queue = asyncio.Queue(maxsize=1000)
MAINTENANCE_MODE = False


def get_user_lock(uid: int) -> asyncio.Lock:
    lk = _user_locks.get(uid)
    if lk is None:
        lk = asyncio.Lock()
        _user_locks[uid] = lk
    return lk


async def get_http_session() -> aiohttp.ClientSession:
    global http_session
    if http_session is None or http_session.closed:
        connector = aiohttp.TCPConnector(limit=300, limit_per_host=100, keepalive_timeout=30)
        http_session = aiohttp.ClientSession(connector=connector)
    return http_session


async def bot_api(method: str, payload: dict, token: str = None) -> dict:
    session = await get_http_session()
    use_token = (token or BOT_TOKEN).strip()
    url = f"https://api.telegram.org/bot{use_token}/{method}"
    try:
        async with session.post(url, json=payload, timeout=aiohttp.ClientTimeout(total=15)) as resp:
            data = await resp.json()
            if not data.get("ok"):
                desc = str(data.get("description", ""))
                low = desc.lower()
                if "message is not modified" not in low and "query is too old" not in low and "message to delete not found" not in low:
                    if "chat not found" in low and payload.get("chat_id") in OWNER_IDS:
                        _bad_log_chats.add(payload["chat_id"])
                    print(f"[BOT_API] {method} error: {desc}")
            return data
    except Exception as e:
        print(f"[BOT_API] {method} exc: {e}")
        return {"ok": False, "description": str(e)}


async def send_ui(chat_id: int, text: str, keyboard: list = None, reply_to_message_id: int = None, token: str = None) -> dict:
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    if keyboard:
        payload["reply_markup"] = {"inline_keyboard": keyboard}
    if reply_to_message_id:
        payload["reply_to_message_id"] = reply_to_message_id
    return await bot_api("sendMessage", payload, token=token)


async def send_photo_ui(chat_id: int, photo_id: str, caption: str = None, keyboard: list = None) -> dict:
    payload = {"chat_id": chat_id, "photo": photo_id, "parse_mode": "HTML"}
    if caption:
        payload["caption"] = caption
    if keyboard:
        payload["reply_markup"] = {"inline_keyboard": keyboard}
    return await bot_api("sendPhoto", payload)


async def edit_ui(chat_id: int, message_id: int, text: str, keyboard: list = None) -> dict:
    payload = {
        "chat_id": chat_id,
        "message_id": message_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    if keyboard:
        payload["reply_markup"] = {"inline_keyboard": keyboard}
    res = await bot_api("editMessageText", payload)
    if not res.get("ok") and "no text in the message to edit" in str(res.get("description", "")).lower():
        return await send_ui(chat_id, text, keyboard)
    return res


async def edit_inline_ui(inline_message_id: str, text: str, keyboard: list = None) -> dict:
    payload = {
        "inline_message_id": inline_message_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    if keyboard is not None:
        payload["reply_markup"] = {"inline_keyboard": keyboard}
    return await bot_api("editMessageText", payload)


async def delete_ui(chat_id: int, message_id: int):
    await bot_api("deleteMessage", {"chat_id": chat_id, "message_id": message_id})


def answer_cb_fast(cb_id: str, text: str = None, show_alert: bool = False):
    payload = {"callback_query_id": cb_id}
    if text:
        payload["text"] = text
        payload["show_alert"] = show_alert
    asyncio.create_task(bot_api("answerCallbackQuery", payload))


# ==========================================
#       HELPER BOT LOG WORKER (LIGHTWEIGHT)
# ==========================================
def send_log(text: str, keyboard: list = None):
    if not LOG_CHANNEL_ID or LOG_CHANNEL_ID in _bad_log_chats:
        return
    try:
        log_queue.put_nowait((text, keyboard))
    except asyncio.QueueFull:
        pass


def send_rental_log(u_doc: dict, item_name: str, days: int, nft_link: str = None):
    buyer = display_name(u_doc)
    safe_item = html.escape(str(item_name or "Gift"))
    item_html = f'<a href="{html.escape(nft_link)}">{safe_item}</a>' if nft_link else f"<b>{safe_item}</b>"
    text = f"📈 <b>New rental made by</b>\n{buyer} rented {item_html} for {days} days"
    rent_url = f"https://t.me/{BOT_USERNAME}?start=rent" if BOT_USERNAME else WEBAPP_URL
    kb = [[btn("Rent Now", url=rent_url)]]
    send_log(text, kb)


def send_order_log(u_doc: dict, item_desc: str, cost: float):
    buyer = display_name(u_doc)
    text = f"{pe('star')} <b>New order</b>\n{buyer} bought {item_desc} · paid ${cost:.2f} from balance"
    send_log(text)


async def log_worker():
    log_token = HELPER_BOT_TOKEN or BOT_TOKEN
    while True:
        text, kb = await log_queue.get()
        try:
            res = await send_ui(LOG_CHANNEL_ID, text, kb, token=log_token)
            if not res.get("ok") and HELPER_BOT_TOKEN:
                await send_ui(LOG_CHANNEL_ID, text, kb, token=BOT_TOKEN)
            await asyncio.sleep(0.35)
        except Exception as e:
            print(f"[LOG_WORKER] {e}")
        finally:
            log_queue.task_done()


# ==========================================
#              MONGODB + FAST CACHE
# ==========================================
mongo_client = MongoClient(
    MONGO_URI,
    tls=True,
    tlsCAFile=certifi.where(),
    maxPoolSize=100,
    serverSelectionTimeoutMS=15000,
)
db = mongo_client["stars_store_bot"]
users_col = db["users"]
tx_col = db["processed_txs"]
xrocket_inv_col = db["xrocket_invoices"]
rain_lb_col = db["rain_leaderboard"]
activity_col = db["group_activity"]
media_col = db["media_files"]
orders_log_col = db["orders_log"]
stats_col = db["stats"]
sessions_col = db["user_sessions"]

user_cache = {}
user_states = {}
pending_orders = {}
rental_cache = {}
media_cache: dict[str, str] = {}
activity_throttle = {}
inline_processing: set[str] = set()
bc_drafts: dict[int, dict] = {}

bot = Client(
    "stars_store_bot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN,
    in_memory=True,
    workers=32,
)


def save_user_session_bg(uid: int):
    doc = {
        "_id": uid,
        "state": user_states.get(uid),
        "pending_order": pending_orders.get(uid),
        "updated_at": time.time(),
    }
    asyncio.create_task(asyncio.to_thread(sessions_col.update_one, {"_id": uid}, {"$set": doc}, True))


async def load_user_sessions_mongo():
    global MAINTENANCE_MODE
    try:
        st_doc = await asyncio.to_thread(stats_col.find_one, {"_id": "global"})
        if st_doc:
            MAINTENANCE_MODE = bool(st_doc.get("maintenance", False))
        docs = await asyncio.to_thread(lambda: list(sessions_col.find({})))
        for d in docs:
            uid = d.get("_id")
            if uid is None:
                continue
            if d.get("state"):
                user_states[uid] = d["state"]
            if d.get("pending_order"):
                po = d["pending_order"]
                po["processing"] = False
                pending_orders[uid] = po
    except Exception as e:
        print(f"[SESSIONS] Load warning: {e}")


def inc_stat_bg(field: str, amount: float = 1.0):
    asyncio.create_task(asyncio.to_thread(stats_col.update_one, {"_id": "global"}, {"$inc": {field: amount}}, True))


def record_order_event_bg(kind: str, status: str, uid: int, target: str, amount_usd: float, extra_id=None, error: str = ""):
    doc = {
        "kind": kind,
        "status": status,
        "uid": uid,
        "target": target,
        "amount_usd": round(float(amount_usd or 0.0), 4),
        "extra_id": extra_id,
        "error": error[:300],
        "ts": time.time(),
    }
    asyncio.create_task(asyncio.to_thread(orders_log_col.insert_one, doc))


async def send_media_slot(slot_name: str, chat_id: int, caption: str, keyboard: list = None, reply_to_message_id: int = None) -> dict:
    file_id = media_cache.get(slot_name)
    if not file_id:
        doc = await asyncio.to_thread(media_col.find_one, {"_id": slot_name})
        if doc and doc.get("file_id"):
            file_id = doc["file_id"]
            media_cache[slot_name] = file_id

    if file_id:
        payload = {"chat_id": chat_id, "video": file_id, "caption": caption, "parse_mode": "HTML"}
        if keyboard:
            payload["reply_markup"] = {"inline_keyboard": keyboard}
        if reply_to_message_id:
            payload["reply_to_message_id"] = reply_to_message_id
        res = await bot_api("sendVideo", payload)
        if res.get("ok"):
            return res
        media_cache.pop(slot_name, None)

    local_path = os.path.abspath(slot_name)
    if os.path.exists(local_path):
        def _read_bytes(p):
            with open(p, "rb") as f:
                return f.read()
        video_bytes = await asyncio.to_thread(_read_bytes, local_path)
        form = aiohttp.FormData()
        form.add_field("chat_id", str(chat_id))
        form.add_field("caption", caption)
        form.add_field("parse_mode", "HTML")
        if keyboard:
            form.add_field("reply_markup", json.dumps({"inline_keyboard": keyboard}))
        if reply_to_message_id:
            form.add_field("reply_to_message_id", str(reply_to_message_id))
        form.add_field("video", video_bytes, filename=slot_name, content_type="video/mp4")
        session = await get_http_session()
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendVideo"
        try:
            async with session.post(url, data=form, timeout=aiohttp.ClientTimeout(total=60)) as resp:
                res = await resp.json()
                if res.get("ok"):
                    fid = res.get("result", {}).get("video", {}).get("file_id")
                    if fid:
                        media_cache[slot_name] = fid
                        asyncio.create_task(
                            asyncio.to_thread(media_col.update_one, {"_id": slot_name}, {"$set": {"file_id": fid, "updated_at": time.time()}}, True)
                        )
                return res
        except Exception as e:
            return {"ok": False, "description": str(e)}

    return await send_ui(chat_id, caption, keyboard, reply_to_message_id=reply_to_message_id)


# ==========================================
#     GIFTS FARM / REVIVEAL v1 API CLIENT
# ==========================================
api_health_state = {
    "status": "unknown",
    "last_alert_ts": 0.0,
    "last_check_ts": 0.0,
}


def diagnose_api_hint(err_text: str, step: str = "") -> str:
    s = f"{step} {err_text}".lower()
    if "429" in s or "rate_limited" in s:
        return "Rate limit reached. Wait for Retry-After seconds and retry."
    if "401" in s or "missing_token" in s or "invalid_token" in s:
        return "Check Bearer API key (reviveal.fun/developers/#/dash/keys)."
    if "402" in s or "insufficient_balance" in s:
        return "Insufficient Gifts Farm balance. Top up via Wallet."
    if "409" in s or "price_changed" in s or "item_unavailable" in s:
        return "Price changed or item unavailable. Fetch a fresh quote."
    if "422" in s or "recipient_not_found" in s or "invalid_username" in s:
        return "Invalid username or Premium already active."
    return "Check API error details and retry."


def format_owner_error(title, buyer_label, buyer_id, recipient, item_plain, cost, res, refund_note="Yes (Balance refunded)") -> str:
    step = str(res.get("step") or "Unknown")
    err = str(res.get("error") or "Unknown error")
    http_status = res.get("http_status")
    raw_snippet = str(res.get("raw") or "")[:350]
    hint = diagnose_api_hint(f"{err} {raw_snippet}", step)
    lines = [
        f"{pe('reject')} <b>{html.escape(title)}</b>",
        f"• <b>User:</b> {buyer_label} (<code>{buyer_id}</code>)",
        f"• <b>Target:</b> <code>{html.escape(str(recipient))}</code>",
        f"• <b>Order:</b> {html.escape(item_plain)} (<code>${cost:.2f}</code>)",
        f"• <b>Refunded:</b> {html.escape(refund_note)}",
        f"• <b>Step:</b> <code>{html.escape(step)}</code>",
    ]
    if http_status is not None:
        lines.append(f"• <b>HTTP Status:</b> <code>{http_status}</code>")
    lines.append(f"• <b>Error:</b> <code>{html.escape(err)}</code>")
    if raw_snippet:
        lines.append(f"• <b>Raw:</b> <code>{html.escape(raw_snippet)}</code>")
    lines.append(f"\n{pe('info')} <b>Hint:</b> {html.escape(hint)}")
    return "\n".join(lines)


async def _raw_reviveal_request(method: str, path: str, params: dict = None, payload: dict = None, idempotency_key: str = None) -> dict:
    url = f"{REVIVEAL_BASE_URL}{path}"
    headers = {
        "Authorization": f"Bearer {REVIVEAL_API_KEY}",
        "Accept": "application/json",
        "Content-Type": "application/json",
    }
    if idempotency_key:
        headers["Idempotency-Key"] = idempotency_key

    session = await get_http_session()
    async with _api_semaphore:
        try:
            async with session.request(method, url, params=params, json=payload, headers=headers, timeout=aiohttp.ClientTimeout(total=35)) as resp:
                raw_text = await resp.text()
                if resp.status == 429:
                    retry_after = resp.headers.get("Retry-After", "1")
                    await asyncio.sleep(min(float(retry_after or 1), 5.0))
                    return {"ok": False, "step": f"HTTP_429 ({path})", "http_status": 429, "error": f"Rate limited. Retry after {retry_after}s", "raw": raw_text[:400]}
                try:
                    data = json.loads(raw_text)
                except Exception:
                    return {"ok": False, "step": f"NON_JSON ({path})", "http_status": resp.status, "error": f"Non-JSON response ({resp.status})", "raw": raw_text[:400]}
                if not data.get("ok"):
                    err = data.get("error") if isinstance(data.get("error"), dict) else {}
                    code = err.get("code") or resp.status
                    msg = err.get("message") or data.get("message") or f"HTTP {resp.status}"
                    return {"ok": False, "step": f"{code} ({path})", "http_status": resp.status, "error": str(msg), "raw": raw_text[:400]}
                return {"ok": True, "data": data.get("data", {}), "request_id": data.get("request_id")}
        except asyncio.TimeoutError:
            return {"ok": False, "step": f"TIMEOUT ({path})", "error": "Request timed out (35s)"}
        except Exception as e:
            return {"ok": False, "step": f"CONNECT ({path})", "error": f"{type(e).__name__}: {e}"}


async def reviveal_request(method: str, path: str, params: dict = None, payload: dict = None, idempotency_key: str = None, cache_ttl: float = 0.0) -> dict:
    if method.upper() == "GET" and cache_ttl > 0:
        key = f"{path}:{json.dumps(params or {}, sort_keys=True)}"
        now = time.monotonic()
        cached = _api_cache.get(key)
        if cached and (now - cached[0]) < cache_ttl:
            return cached[1]
        task = _inflight_reqs.get(key)
        if task is None:
            task = asyncio.create_task(_raw_reviveal_request(method, path, params=params, payload=payload))
            _inflight_reqs[key] = task
        try:
            res = await task
            if res.get("ok"):
                _api_cache[key] = (time.monotonic(), res)
            return res
        finally:
            if _inflight_reqs.get(key) is task:
                _inflight_reqs.pop(key, None)

    return await _raw_reviveal_request(method, path, params=params, payload=payload, idempotency_key=idempotency_key)


async def check_recipient(username: str, kind: str = "stars") -> dict:
    clean = sanitize_frag_username(username, FRAG_PROBE_USER)
    return await reviveal_request("GET", "/recipient", params={"username": f"@{clean}", "kind": kind}, cache_ttl=30.0)


async def get_stars_price(quantity: int) -> dict:
    return await reviveal_request("GET", "/stars/price", params={"quantity": int(quantity)}, cache_ttl=15.0)


async def get_premium_prices() -> dict:
    return await reviveal_request("GET", "/premium/price", cache_ttl=30.0)


async def _poll_shop_order(path_tmpl: str, order_id: int, max_attempts: int = 8, delay: float = 2.0) -> dict:
    last_order = {}
    for _ in range(max_attempts):
        await asyncio.sleep(delay)
        res = await reviveal_request("GET", path_tmpl.format(id=order_id))
        if not res.get("ok"):
            continue
        order = (res.get("data") or {}).get("order") or {}
        last_order = order
        if order.get("state") in ("completed", "failed", "rejected"):
            return order
    return last_order


async def buy_stars_api(username: str, quantity: int, reference: str = None) -> dict:
    clean = sanitize_frag_username(username, FRAG_PROBE_USER)
    qty = int(quantity)
    price_res = await get_stars_price(qty)
    max_price = None
    if price_res.get("ok"):
        p_data = price_res.get("data") or {}
        price_usd = (p_data.get("price") or {}).get("price_usd")
        if price_usd is not None:
            max_price = float(price_usd)
        if p_data.get("affordable") is False:
            return {"ok": False, "step": "GET /stars/price", "error": "Insufficient provider balance"}

    body = {"username": f"@{clean}", "quantity": qty}
    if max_price is not None:
        body["max_price_usd"] = max_price
    if reference:
        body["reference"] = reference[:80]

    idem = f"stars-{clean}-{qty}-{uuid.uuid4().hex[:16]}"
    res = await reviveal_request("POST", "/stars/orders", payload=body, idempotency_key=idem)
    if not res.get("ok"):
        return res
    data = res.get("data") or {}
    order = data.get("order") or {}
    oid = order.get("id")
    if oid and order.get("state") == "processing":
        order = await _poll_shop_order("/stars/orders/{id}", oid)
    state = order.get("state", "unknown")
    if state in ("failed", "rejected"):
        return {"ok": False, "step": f"ORDER_{state.upper()}", "error": order.get("error") or f"Order #{oid} {state}", "order_id": oid}
    return {"ok": True, "order": order, "balance_usd": data.get("balance_usd")}


async def buy_premium_api(username: str, months: int, reference: str = None) -> dict:
    clean = sanitize_frag_username(username, FRAG_PROBE_USER)
    m = int(months)
    price_res = await get_premium_prices()
    max_price = None
    if price_res.get("ok"):
        for plan in (price_res.get("data") or {}).get("plans") or []:
            if int(plan.get("months", 0)) == m:
                if plan.get("price_usd") is not None:
                    max_price = float(plan["price_usd"])
                if plan.get("affordable") is False:
                    return {"ok": False, "step": "GET /premium/price", "error": "Insufficient provider balance"}
                break

    body = {"username": f"@{clean}", "months": m}
    if max_price is not None:
        body["max_price_usd"] = max_price
    if reference:
        body["reference"] = reference[:80]

    idem = f"prem-{clean}-{m}-{uuid.uuid4().hex[:16]}"
    res = await reviveal_request("POST", "/premium/orders", payload=body, idempotency_key=idem)
    if not res.get("ok"):
        return res
    data = res.get("data") or {}
    order = data.get("order") or {}
    oid = order.get("id")
    if oid and order.get("state") == "processing":
        order = await _poll_shop_order("/premium/orders/{id}", oid)
    state = order.get("state", "unknown")
    if state in ("failed", "rejected"):
        return {"ok": False, "step": f"ORDER_{state.upper()}", "error": order.get("error") or f"Order #{oid} {state}", "order_id": oid}
    return {"ok": True, "order": order, "balance_usd": data.get("balance_usd")}


async def list_collections_api() -> dict:
    return await reviveal_request("GET", "/collections", cache_ttl=120.0)


async def list_rentals_api(category: str = "gifts", collection: str = None, limit: int = 6, cursor: str = None) -> dict:
    params = {"category": category, "limit": limit, "sort": "price_per_day"}
    if collection:
        params["collection"] = collection
    if cursor:
        params["cursor"] = cursor
    return await reviveal_request("GET", "/listings", params=params, cache_ttl=30.0)


async def list_user_rentals_api(state: str = None, limit: int = 6, cursor: str = None) -> dict:
    params = {"limit": limit}
    if state:
        params["state"] = state
    if cursor:
        params["cursor"] = cursor
    return await reviveal_request("GET", "/rentals", params=params, cache_ttl=10.0)


async def get_rental_api(rental_id: int) -> dict:
    return await reviveal_request("GET", f"/rentals/{int(rental_id)}")


def build_nft_link(item: dict) -> str | None:
    if str(item.get("category") or "gifts").strip().lower() != "gifts":
        return None
    name = str(item.get("name") or "").strip()
    if "#" in name:
        parts = name.rsplit("#", 1)
        slug = re.sub(r"[^A-Za-z0-9]+", "", parts[0].title())
        num = re.sub(r"[^0-9]", "", parts[1])
        if slug and num:
            return f"https://t.me/nft/{slug}-{num}"
    return None


def build_nft_link_from_name(name: str) -> str | None:
    return build_nft_link({"category": "gifts", "name": name})


async def get_rental_quote_api(address: str, days: int, kind: str = "rent") -> dict:
    return await reviveal_request("GET", "/quote", params={"address": address, "days": int(days), "kind": kind})


async def create_rental_api(address: str, days: int, max_price_usd: float = None, reference: str = None) -> dict:
    body = {"address": address, "days": int(days)}
    if max_price_usd is not None:
        body["max_price_usd"] = float(max_price_usd)
    if reference:
        body["reference"] = reference[:80]
    idem = f"rent-{address[:12]}-{days}-{uuid.uuid4().hex[:16]}"
    res = await reviveal_request("POST", "/rentals", payload=body, idempotency_key=idem)
    if not res.get("ok"):
        return res
    data = res.get("data") or {}
    rental = data.get("rental") or {}
    rid = rental.get("id")
    if rid and rental.get("state") == "processing":
        for _ in range(8):
            await asyncio.sleep(2)
            poll = await get_rental_api(rid)
            if poll.get("ok"):
                rental = (poll.get("data") or {}).get("rental") or rental
                if rental.get("state") in ("active", "expired", "refunded", "cancelled", "review"):
                    break
    return {"ok": True, "rental": rental, "charged_usd": data.get("charged_usd"), "balance_usd": data.get("balance_usd")}


async def extend_rental_api(rental_id: int, days: int, max_price_usd: float = None) -> dict:
    body = {"days": int(days)}
    if max_price_usd is not None:
        body["max_price_usd"] = float(max_price_usd)
    idem = f"ext-{rental_id}-{days}-{uuid.uuid4().hex[:16]}"
    return await reviveal_request("POST", f"/rentals/{int(rental_id)}/extend", payload=body, idempotency_key=idem)


async def extend_rental_with_billing(uid: int, u: dict, rid: int, days: int, source: str = "Bot") -> dict:
    """Strictly quote, check balance, deduct balance, then extend (refunds on API error)."""
    days = max(int(days), 1)
    r_info = await get_rental_api(rid)
    if not r_info.get("ok"):
        return {"ok": False, "error": r_info.get("error") or "Rental not found"}
    rental = (r_info.get("data") or {}).get("rental") or {}
    addr = str(rental.get("address") or "").strip()
    item_name = str(rental.get("name") or f"Rental #{rid}")
    if not addr:
        return {"ok": False, "error": "Rental address not found"}

    q_res = await get_rental_quote_api(addr, days, kind="extend")
    if not q_res.get("ok"):
        return {"ok": False, "error": q_res.get("error") or "Extend quote failed"}
    quote = (q_res.get("data") or {}).get("quote") or {}
    raw_usd = quote.get("total_usd") or quote.get("price_usd")
    if raw_usd is None and quote.get("total_ton") is not None:
        raw_usd = float(quote["total_ton"]) * (await fetch_ton_usd_rate())
    provider_cost = float(raw_usd or 0.0)
    if provider_cost <= 0:
        return {"ok": False, "error": "Invalid extend quote price"}
    cost = apply_rental_markup(provider_cost)

    async with get_user_lock(uid):
        if not await deduct_balance_async(uid, cost):
            bal = float((user_cache.get(uid) or u).get("balance", 0.0))
            return {"ok": False, "status_code": 402, "error": f"Insufficient balance! Need ${cost:.2f}, Balance: ${bal:.2f}"}
        res = await extend_rental_api(rid, days, max_price_usd=provider_cost)
        if res.get("ok"):
            rem_bal = float((user_cache.get(uid) or u).get("balance", 0.0))
            inc_stat_bg("rentals_ok", 1)
            record_order_event_bg("rental_extend", "completed", uid, item_name, cost, extra_id=rid)
            notify_owner_tx("Rental Extended", u, f"<code>#{rid} {html.escape(item_name)}</code> (+{days}d)", cost, rem_bal, source=source)
            return {"ok": True, "cost": cost, "balance": round(rem_bal, 2), "rental": (res.get("data") or {}).get("rental") or rental}

        await add_balance_async(uid, cost)
        inc_stat_bg("rentals_fail", 1)
        inc_stat_bg("refund_count", 1)
        record_order_event_bg("rental_extend", "refunded", uid, item_name, cost, extra_id=rid, error=str(res.get("error")))
        notify_owners(format_owner_error("Rental Extend Failed & Refunded", display_name(u), uid, item_name, f"Extend #{rid} (+{days}d)", cost, res))
        return {"ok": False, "error": res.get("error") or "Extend failed"}


async def tonconnect_rental_api(rental_id: int, tc_url: str) -> dict:
    res = await reviveal_request("POST", f"/rentals/{int(rental_id)}/tonconnect", payload={"tonconnect_url": tc_url.strip()})
    if not res.get("ok"):
        return {"ok": False, "error": res.get("error") or "Request failed", "step": res.get("step")}
    data = res.get("data") or {}
    if data.get("connected") is False:
        return {"ok": False, "error": data.get("detail") or "Not connected", "step": "TONCONNECT_FALSE"}
    return {"ok": True, "data": data, "request_id": res.get("request_id")}


async def login_code_rental_api(rental_id: int) -> dict:
    return await reviveal_request("POST", f"/rentals/{int(rental_id)}/login-code")


async def probe_provider_health() -> dict:
    ping = await reviveal_request("GET", "/ping")
    if not ping.get("ok"):
        return {"ok": False, "error": ping.get("error")}
    me = await reviveal_request("GET", "/me")
    bal = await reviveal_request("GET", "/balance")
    price = await get_stars_price(FRAG_PROBE_QTY)
    me_d = me.get("data") or {}
    bal_d = bal.get("data") or {}
    p_d = price.get("data") or {}
    return {
        "ok": True,
        "plan": me_d.get("plan", "unknown"),
        "rate_limit": me_d.get("rate_limit_per_second", "?"),
        "balance_usd": bal_d.get("balance_usd", me_d.get("balance_usd", 0.0)),
        "probe_price_usd": (p_d.get("price") or {}).get("price_usd"),
        "affordable": p_d.get("affordable"),
    }


# ==========================================
#            LANGUAGE STRINGS (EN / RU)
# ==========================================
TEXTS = {
    "en": {
        "welcome": "Hy <b>{name}</b> {wave}\n\n{star} <b>Welcome to Smug Market!</b>\n\n{wallet} <b>Balance:</b> <code>${bal:.2f}</code>\n{anon} <b>Anonymous Mode:</b> <code>{anon_st}</code>\n\nChoose an option below:",
        "maintenance_msg": "{warn} <b>Maintenance in Progress</b>\n\nSmug Market is currently under maintenance. Please wait <b>10 to 20 minutes</b> — the bot will restart shortly.",
        "maintenance_plain": "Under maintenance. Please wait 10–20 minutes, the bot will restart shortly.",
        "onboard_lang": "{lang} <b>Select your language / Выберите язык</b>\n\nChoose your preferred language to continue:",
        "onboard_tos": (
            "{info} <b>Terms &amp; Conditions</b>\n\n"
            "• Minimum deposit: <code>$0.50</code> (5% fee on Tonkeeper &amp; xRocket).\n"
            "• Deposits are non-refundable once credited.\n"
            "• Fragment deliveries may take 5–10 minutes; failed orders are refunded to your balance.\n"
            "• Keep your backup/login key private.\n\n"
            "Tap <b>Accept</b> to continue."
        ),
        "onboard_key": (
            "{confirm} <b>Your Backup / Login Key</b>\n\n"
            "<code>{key}</code>\n\n"
            "{warn} <b>Save &amp; keep this key safe!</b> If you lose this Telegram account, you can use this key to transfer your balance and history.\n\n"
            "Tap <b>Done</b> when saved."
        ),
        "btn_accept": "\u2003\u2003Accept\u2003\u2003",
        "btn_done": "\u2003\u2003Done\u2003\u2003",
        "rentals_home_title": "{ton} <b>Rentals — Choose Category</b>",
        "rentals_cats_title": "{ton} <b>Gift Rentals — Categories</b> (Page <code>{page}/{total}</code>)",
        "btn_all_gifts": "\u2003\u2003All Gifts\u2003\u2003",
        "btn_next": "\u2003Next\u2003",
        "btn_quote": "Quote",
        "my_rentals_title": "{clock} <b>My Gift Rentals ({state})</b>",
        "btn_extend": "Extend",
        "locked_msg": "{block} <b>You have been locked.</b>\nContact support.",
        "locked_plain": "You have been locked. Contact support.",
        "btn_stars": "\u2003\u2003Stars\u2003\u2003", "btn_premium": "\u2003Premium\u2003", "btn_rentals": "\u2003Gift Rentals\u2003",
        "btn_my_rentals": "\u2003My Rentals\u2003", "btn_wallet": "\u2003\u2003\u2003Wallet\u2003\u2003\u2003", "btn_lang": "\u2003Language\u2003",
        "btn_support": "\u2003Support\u2003", "btn_donate": "\u2003\u2003Donate\u2003\u2003", "btn_settings": "\u2003Settings\u2003",
        "btn_webapp": "\u2003\u2003\u2003Web App\u2003\u2003\u2003",
        "btn_back": "\u2003\u2003Back\u2003\u2003", "btn_myself": "\u2003Myself\u2003", "btn_confirm": "\u2003Confirm\u2003",
        "btn_reject": "\u2003Reject\u2003", "btn_cancel": "\u2003Cancel\u2003", "btn_deposit": "\u2003Deposit\u2003",
        "btn_tonkeeper": "\u2003Tonkeeper\u2003", "btn_xrocket": "\u2003xRocket\u2003", "btn_rain": "\u2003\u2003Rain\u2003\u2003",
        "btn_last_act": "\u2003Last Activity\u2003", "btn_block_users": "\u2003Block Users\u2003",
        "ask_stars_qty": "{star} <b>Buy Telegram Stars</b>\n\nEnter Stars quantity (<code>50</code>–<code>1000000</code>):",
        "invalid_stars": "{warn} Minimum <b>50 Stars</b> required. Enter a valid number:",
        "ask_recipient": "{star} <b>Recipient</b>\n\nEnter <b>@username</b> or tap <b>Myself</b>:",
        "no_username": "{warn} Username not found. Enter @username manually:",
        "ask_prem_plan": "{premium} <b>Buy Telegram Premium</b>\n\nSelect a plan:",
        "order_ok": "{confirm} <b>Order Summary</b>\n\n• <b>Item:</b> {item}\n• <b>Recipient:</b> <code>{recipient}</code>\n• <b>Total Cost:</b> <code>${cost:.2f}</code>\n• <b>Your Balance:</b> <code>${bal:.2f}</code>",
        "order_low": "{warn} <b>Insufficient Balance</b>\n\n• <b>Item:</b> {item}\n• <b>Recipient:</b> <code>{recipient}</code>\n• <b>Cost:</b> <code>${cost:.2f}</code>\n• <b>Balance:</b> <code>${bal:.2f}</code>\n• <b>Need:</b> <code>${need:.2f}</code>",
        "processing": "{star} <b>Processing your order...</b>\n\n<i>Please wait — delivery can sometimes be delayed by Fragment. Wait 5 to 10 minutes if needed.</i>",
        "order_success": "{confirm} <b>Order Delivered!</b>\n\n• <b>Item:</b> {item}\n• <b>Recipient:</b> <code>{recipient}</code>\n• <b>Paid:</b> <code>${cost:.2f}</code>",
        "order_failed": "{reject} <b>Failed:</b> <code>{err}</code>\nBalance refunded.",
        "order_rejected": "{cancel} Cancelled.",
        "wallet_menu": "{wallet} <b>Your Wallet</b>\n\n• <b>Balance:</b> <code>${bal:.2f}</code>\n• <b>Min Deposit:</b> <code>$0.50</code> | <b>Fee:</b> <code>5%</code>\n\nSelect a deposit method:",
        "ton_deposit": (
            "{ton} <b>Tonkeeper Deposit (TON / GRAM)</b>\n\n"
            "<b>1. Deposit Address:</b>\n<code>{addr}</code>\n\n"
            "<b>2. Comment / Memo (Required):</b>\n<code>{memo}</code>\n\n"
            "{info} <b>Instructions:</b>\n"
            "• Tap <b>Open in Tonkeeper</b> below or copy the Address &amp; Memo.\n"
            "• Send any amount (min <code>$0.50</code>) of <b>TON</b> or <b>GRAM</b> with the exact Memo.\n"
            "• <b>Fee:</b> <code>5%</code> | <b>Auto-credit:</b> ~15–30 seconds.\n"
            "{warn} <i>Transfers without Memo cannot be auto-credited!</i>"
        ),
        "xrocket_ask": "{rocket} <b>xRocket Deposit (USDT)</b>\n\n• <b>Min Deposit:</b> <code>$0.50</code> | <b>Fee:</b> <code>5%</code>\n\nEnter deposit amount in USD (e.g. <code>5</code>):",
        "xrocket_invalid_num": "{warn} Please enter a valid number only (e.g. <code>5</code> or <code>10.5</code>):",
        "lang_menu": "{lang} <b>Select Language</b>",
        "lang_saved": "{confirm} Language updated to <b>English</b>.",
        "support_ask": "{support} <b>Support Ticket</b>\n\nWrite your message:",
        "support_sent": "{confirm} Ticket sent!",
        "donate_ask": "{donate} <b>Donate</b>\n\nBalance: <code>${bal:.2f}</code>\nEnter amount ($):",
        "donate_confirm": "{donate} <b>Confirm Donation</b>\n\nAmount: <code>${amt:.2f}</code>",
        "donate_low": "{warn} <b>Insufficient Balance</b>",
        "donate_done": "{confirm} Thank you for donating <code>${amt:.2f}</code>!",
        "settings_menu": "{settings} <b>Settings</b>\n\n{anon} <b>Anonymous Mode:</b> <code>{anon_st}</code>",
        "rain_settings": "{rain} <b>Rain Settings</b>\n\n• <b>Window:</b> <code>{mins} min</code>\n• <b>Blocked:</b> <code>{blocked_cnt}</code>",
        "rain_act_pick": "{rain} <b>Last Activity Window</b>",
        "rain_block_ask": "{block} <b>Block User from Rain</b>\n\nSend @username:",
        "rain_blocked": "{confirm} <code>{u}</code> blocked.",
        "rain_low": "{warn} <b>Insufficient balance for rain!</b> Need <code>${need:.2f}</code>",
        "tonconnect_ask": "{ton} <b>Connect Rental #{rid} to Fragment</b>\n\nOpen Fragment, choose <b>Connect TON</b>, copy the <code>tc://?v=2&amp;id=...</code> link, and paste it here.",
        "tonconnect_invalid": "{warn} Invalid link. Send a TonConnect URL starting with <code>tc://</code>.",
        "tonconnect_ok": "{confirm} <b>Request Accepted — Rental #{rid} Connected!</b>\n• <b>Connected:</b> <code>{connected}</code>\n• <b>Detail:</b> <code>{detail}</code>",
        "tonconnect_fail": "{reject} <b>Request Failed — Not Confirmed</b>\n• <b>Error:</b> <code>{err}</code>",
    },
    "ru": {
        "welcome": "Привет <b>{name}</b> {wave}\n\n{star} <b>Добро пожаловать в Smug Market!</b>\n\n{wallet} <b>Баланс:</b> <code>${bal:.2f}</code>\n{anon} <b>Анонимный режим:</b> <code>{anon_st}</code>",
        "maintenance_msg": "{warn} <b>Идут технические работы</b>\n\nПожалуйста, подождите <b>10–20 минут</b> — бот скоро перезапустится.",
        "maintenance_plain": "Идут технические работы. Подождите 10–20 минут.",
        "onboard_lang": "{lang} <b>Выберите язык / Select your language</b>\n\nВыберите язык для продолжения:",
        "onboard_tos": (
            "{info} <b>Условия использования</b>\n\n"
            "• Минимальный депозит: <code>$0.50</code> (комиссия 5% для Tonkeeper и xRocket).\n"
            "• Зачисленные депозиты возврату не подлежат.\n"
            "• Доставка через Fragment может занимать 5–10 минут; при ошибке средства возвращаются на баланс.\n"
            "• Храните резервный ключ входа в секрете.\n\n"
            "Нажмите <b>Принять</b>, чтобы продолжить."
        ),
        "onboard_key": (
            "{confirm} <b>Ваш резервный ключ входа</b>\n\n"
            "<code>{key}</code>\n\n"
            "{warn} <b>Сохраните и храните этот ключ!</b> Если вы потеряете доступ к аккаунту Telegram, он поможет перенести баланс и историю.\n\n"
            "Нажмите <b>Готово</b> после сохранения."
        ),
        "btn_accept": "Принять",
        "btn_done": "Готово",
        "rentals_home_title": "{ton} <b>Аренда — Выберите категорию</b>",
        "rentals_cats_title": "{ton} <b>Аренда подарков — Коллекции</b> (Стр. <code>{page}/{total}</code>)",
        "btn_all_gifts": "Все подарки",
        "btn_next": "Далее",
        "btn_quote": "Расчёт",
        "my_rentals_title": "{clock} <b>Мои аренды ({state})</b>",
        "btn_extend": "Продлить",
        "locked_msg": "{block} <b>Ваш аккаунт заблокирован.</b>\nОбратитесь в поддержку.",
        "locked_plain": "Ваш аккаунт заблокирован. Обратитесь в поддержку.",
        "btn_stars": "Звёзды", "btn_premium": "Премиум", "btn_rentals": "Аренда подарков",
        "btn_my_rentals": "Мои аренды", "btn_wallet": "Кошелёк", "btn_lang": "Язык",
        "btn_support": "Поддержка", "btn_donate": "Донат", "btn_settings": "Настройки",
        "btn_webapp": "Web App",
        "btn_back": "Назад", "btn_myself": "Себе", "btn_confirm": "Подтвердить",
        "btn_reject": "Отменить", "btn_cancel": "Отмена", "btn_deposit": "Пополнить",
        "btn_tonkeeper": "Tonkeeper", "btn_xrocket": "xRocket", "btn_rain": "Rain",
        "btn_last_act": "Активность", "btn_block_users": "Чёрный список",
        "ask_stars_qty": "{star} <b>Купить Stars</b>\n\nВведите количество (<code>50</code>–<code>1000000</code>):",
        "invalid_stars": "{warn} Минимум <b>50 Stars</b>.",
        "ask_recipient": "{star} <b>Получатель</b>\n\nВведите <b>@username</b> или <b>Себе</b>:",
        "no_username": "{warn} Введите @username вручную:",
        "ask_prem_plan": "{premium} <b>Telegram Premium</b>\n\nВыберите тариф:",
        "order_ok": "{confirm} <b>Заказ</b>\n\n• {item}\n• <code>{recipient}</code>\n• <code>${cost:.2f}</code>",
        "order_low": "{warn} <b>Недостаточно средств</b>\n\n• <code>${need:.2f}</code>",
        "processing": "{star} <b>Обработка заказа...</b>\n\n<i>Подождите — доставка со стороны Fragment может задерживаться. При необходимости подождите 5–10 минут.</i>",
        "order_success": "{confirm} <b>Выполнено!</b>\n\n• {item}\n• <code>{recipient}</code>",
        "order_failed": "{reject} <b>Ошибка:</b> <code>{err}</code>",
        "order_rejected": "{cancel} Отменено.",
        "wallet_menu": "{wallet} <b>Кошелёк</b>\n\n• <b>Баланс:</b> <code>${bal:.2f}</code>\n• <b>Мин. депозит:</b> <code>$0.50</code> | <b>Комиссия:</b> <code>5%</code>\n\nВыберите способ пополнения:",
        "ton_deposit": (
            "{ton} <b>Пополнение Tonkeeper (TON / GRAM)</b>\n\n"
            "<b>1. Адрес для пополнения:</b>\n<code>{addr}</code>\n\n"
            "<b>2. Комментарий / Memo (Обязательно):</b>\n<code>{memo}</code>\n\n"
            "{info} <b>Инструкция:</b>\n"
            "• Нажмите <b>Открыть в Tonkeeper</b> или скопируйте Адрес и Memo.\n"
            "• Отправьте <b>TON</b> или <b>GRAM</b> (от <code>$0.50</code>) с точным Memo.\n"
            "• <b>Комиссия:</b> <code>5%</code> | <b>Зачисление:</b> ~15–30 сек.\n"
            "{warn} <i>Без Memo перевод не зачислится автоматически!</i>"
        ),
        "xrocket_ask": "{rocket} <b>Пополнение xRocket (USDT)</b>\n\n• <b>Мин. депозит:</b> <code>$0.50</code> | <b>Комиссия:</b> <code>5%</code>\n\nВведите сумму в USD:",
        "xrocket_invalid_num": "{warn} Введите только корректное число (например, <code>5</code> или <code>10.5</code>):",
        "lang_menu": "{lang} <b>Язык</b>",
        "lang_saved": "{confirm} Язык: <b>Русский</b>.",
        "support_ask": "{support} <b>Поддержка</b>",
        "support_sent": "{confirm} Отправлено!",
        "donate_ask": "{donate} <b>Донат</b>",
        "donate_confirm": "{donate} <b>Подтвердите:</b> <code>${amt:.2f}</code>",
        "donate_low": "{warn} <b>Недостаточно средств</b>",
        "donate_done": "{confirm} Спасибо за <code>${amt:.2f}</code>!",
        "settings_menu": "{settings} <b>Настройки</b>\n\nАнонимный режим: <code>{anon_st}</code>",
        "rain_settings": "{rain} <b>Rain</b>\n\nАктивность: <code>{mins} мин</code>",
        "rain_act_pick": "{rain} <b>Активность</b>",
        "rain_block_ask": "{block} <b>Введите @username</b>:",
        "rain_blocked": "{confirm} <code>{u}</code> заблокирован.",
        "rain_low": "{warn} <b>Недостаточно средств!</b>",
        "tonconnect_ask": "{ton} <b>Подключение аренды #{rid} к Fragment</b>\n\nОткройте Fragment, выберите <b>Connect TON</b>, скопируйте ссылку <code>tc://?v=2&amp;id=...</code> и отправьте её сюда.",
        "tonconnect_invalid": "{warn} Некорректная ссылка. Отправьте URL, начинающийся с <code>tc://</code>.",
        "tonconnect_ok": "{confirm} <b>Запрос принят — аренда #{rid} подключена!</b>\n• <b>Connected:</b> <code>{connected}</code>\n• <b>Detail:</b> <code>{detail}</code>",
        "tonconnect_fail": "{reject} <b>Запрос не выполнен — не подтверждено</b>\n• <b>Error:</b> <code>{err}</code>",
    },
}


def extract_username_from_obj(user_obj) -> str:
    if not user_obj:
        return ""
    uname = getattr(user_obj, "username", None)
    if uname:
        return uname.lstrip("@").strip()
    for item in getattr(user_obj, "usernames", None) or []:
        u_str = getattr(item, "username", None)
        if u_str:
            return u_str.lstrip("@").strip()
    return ""


async def resolve_self_username(client: Client, cb_user, u_doc: dict) -> str:
    uname = extract_username_from_obj(cb_user)
    if uname:
        return uname
    try:
        fresh = await client.get_users(cb_user.id)
        uname = extract_username_from_obj(fresh)
        if uname:
            return uname
    except Exception:
        pass
    return (u_doc.get("username") or "").lstrip("@").strip()


def plain_name(name: str) -> str:
    return html.escape((name or "User").replace("@", "").strip() or "User")


def display_name(u_doc: dict) -> str:
    return "Anonymous" if u_doc.get("anonymous") else plain_name(u_doc.get("name") or "User")


def _get_or_create_user_sync(uid: int, name: str = "", username: str = "") -> dict:
    doc = users_col.find_one({"_id": uid})
    clean_u = (username or "").lstrip("@").strip().lower()
    if not doc:
        raw = uuid.uuid4().hex[:16].upper()
        doc = {
            "_id": uid, "name": name or "User", "username": clean_u,
            "balance": 0.0, "lang": "en", "anonymous": False, "locked": False,
            "onboarded": False,
            "login_key": f"{raw[0:4]}-{raw[4:8]}-{raw[8:12]}-{raw[12:16]}",
            "rain_activity_min": 10, "rain_blocked": [],
        }
        users_col.insert_one(doc)
    return doc


async def get_user_async(uid: int, name: str = "", username: str = "") -> dict:
    cached = user_cache.get(uid)
    if cached is not None:
        return cached
    doc = await asyncio.to_thread(_get_or_create_user_sync, uid, name, username)
    user_cache[uid] = doc
    return doc


async def find_user_doc(arg: str) -> dict | None:
    arg = (arg or "").strip()
    if not arg:
        return None
    if arg.isdigit():
        return await asyncio.to_thread(users_col.find_one, {"_id": int(arg)})
    uname = arg.lstrip("@").lower()
    return await asyncio.to_thread(users_col.find_one, {"username": {"$regex": f"^{re.escape(uname)}$", "$options": "i"}})


async def set_user_fields_async(uid: int, updates: dict):
    if uid in user_cache:
        user_cache[uid].update(updates)
    asyncio.create_task(asyncio.to_thread(users_col.update_one, {"_id": uid}, {"$set": updates}, True))


def _add_balance_sync(uid: int, amount: float) -> float:
    res = users_col.find_one_and_update(
        {"_id": uid}, {"$inc": {"balance": round(amount, 4)}}, upsert=True, return_document=True
    )
    return float(res.get("balance", 0.0)) if res else round(amount, 4)


async def add_balance_async(uid: int, amount: float) -> float:
    new_bal = await asyncio.to_thread(_add_balance_sync, uid, amount)
    if uid in user_cache:
        user_cache[uid]["balance"] = new_bal
    return new_bal


def _deduct_balance_sync(uid: int, amount: float):
    res = users_col.find_one_and_update(
        {"_id": uid, "balance": {"$gte": round(amount, 4) - 1e-6}},
        {"$inc": {"balance": -round(amount, 4)}},
        return_document=True,
    )
    return (False, None) if res is None else (True, float(res.get("balance", 0.0)))


async def deduct_balance_async(uid: int, amount: float) -> bool:
    ok, new_bal = await asyncio.to_thread(_deduct_balance_sync, uid, amount)
    if ok and uid in user_cache:
        user_cache[uid]["balance"] = new_bal
    return ok


def t_u(u_doc: dict, _key: str, **kwargs) -> str:
    raw = TEXTS.get(u_doc.get("lang", "en"), TEXTS["en"]).get(_key, _key)
    fmt_args = {k: pe(k) for k in EMOJI_IDS}
    fmt_args.update(kwargs)
    return raw.format(**fmt_args)


def notify_owners(text: str, keyboard: list = None):
    for oid in OWNER_IDS:
        if oid not in _bad_log_chats:
            asyncio.create_task(send_ui(oid, text, keyboard))


def notify_owner_tx(
    title: str,
    u_doc: dict,
    item_desc: str,
    amount_usd: float,
    remaining_bal: float,
    is_credit: bool = False,
    source: str = "Bot",
):
    uid = int(u_doc.get("_id", 0))
    uname = (u_doc.get("username") or "").lstrip("@").strip()
    uname_str = f"@{html.escape(uname)}" if uname else "no username"
    name_str = plain_name(u_doc.get("name"))
    amt_label = "Balance Credited" if is_credit else "Balance Deducted"
    sign = "+" if is_credit else "-"
    icon = pe("deposit") if is_credit else pe("confirm")
    text = (
        f"{icon} <b>{html.escape(title)}</b> ({html.escape(source)})\n\n"
        f"• <b>User:</b> {name_str} ({uname_str} | <code>{uid}</code>)\n"
        f"• <b>Item:</b> {item_desc}\n"
        f"• <b>{amt_label}:</b> <code>{sign}${float(amount_usd):.2f}</code>\n"
        f"• <b>Remaining Balance:</b> <code>${float(remaining_bal):.2f}</code>"
    )
    notify_owners(text)


# ==========================================
#        KEYBOARDS & ORDER SUMMARY
# ==========================================
def main_kb(u_doc: dict) -> list:
    return [
        [btn(t_u(u_doc, "btn_stars"), callback_data="menu_stars", style="primary", emoji_key="star"),
         btn(t_u(u_doc, "btn_premium"), callback_data="menu_premium", style="primary", emoji_key="premium")],
        [btn(t_u(u_doc, "btn_rentals"), callback_data="menu_rentals:home", style="primary", emoji_key="ton"),
         btn(t_u(u_doc, "btn_my_rentals"), callback_data="my_rentals", style="primary", emoji_key="clock")],
        [btn(t_u(u_doc, "btn_wallet"), callback_data="menu_wallet", style="success", emoji_key="wallet")],
        [btn(t_u(u_doc, "btn_lang"), callback_data="menu_lang", style="primary", emoji_key="lang"),
         btn(t_u(u_doc, "btn_support"), callback_data="menu_support", style="primary", emoji_key="support")],
        [btn(t_u(u_doc, "btn_donate"), callback_data="menu_donate", style="danger", emoji_key="donate"),
         btn(t_u(u_doc, "btn_settings"), callback_data="menu_settings", style="primary", emoji_key="settings")],
        [btn(t_u(u_doc, "btn_webapp"), web_app_url=WEBAPP_URL, style="success", emoji_key="rocket")],
    ]


def back_kb(u_doc: dict, target: str = "back_main") -> list:
    return [[btn(t_u(u_doc, "btn_back"), callback_data=target, emoji_key="back")]]


def cancel_tc_kb(u_doc: dict) -> list:
    return [[btn(t_u(u_doc, "btn_cancel"), callback_data="tc_cancel", style="danger", emoji_key="cancel")]]


def bc_panel_kb() -> list:
    return [
        [btn("Add Message", callback_data="bc:add_text", style="primary", emoji_key="deposit"),
         btn("Add Image", callback_data="bc:add_image", emoji_key="deposit")],
        [btn("Add Buttons", callback_data="bc:add_btns", emoji_key="deposit"),
         btn("Preview", callback_data="bc:preview", style="primary", emoji_key="info")],
        [btn("Start Broadcast", callback_data="bc:start", style="success", emoji_key="rocket")],
        [btn("Cancel", callback_data="bc:cancel", style="danger", emoji_key="reject")],
    ]


def build_bc_kb(buttons: list) -> list | None:
    if not buttons:
        return None
    return [[btn(b["text"], url=b["url"])] for b in buttons]


def order_kb(u_doc: dict, sufficient: bool) -> list:
    if sufficient:
        return [[btn(t_u(u_doc, "btn_confirm"), callback_data="order_confirm", style="success", emoji_key="confirm"),
                 btn(t_u(u_doc, "btn_reject"), callback_data="order_reject", style="danger", emoji_key="reject")]]
    return [[btn(t_u(u_doc, "btn_deposit"), callback_data="menu_wallet", style="success", emoji_key="deposit"),
             btn(t_u(u_doc, "btn_reject"), callback_data="order_reject", style="danger", emoji_key="reject")]]


def settings_kb(u_doc: dict) -> list:
    anon_on = bool(u_doc.get("anonymous"))
    return [
        [btn(f"Anonymous: {'ON' if anon_on else 'OFF'}", callback_data="toggle_anon", style="success" if anon_on else "danger", emoji_key="anon")],
        [btn(t_u(u_doc, "btn_rain"), callback_data="set_rain", style="primary", emoji_key="rain")],
        [btn(t_u(u_doc, "btn_back"), callback_data="back_main", emoji_key="back")],
    ]


def rain_settings_kb(u_doc: dict) -> list:
    return [
        [btn(t_u(u_doc, "btn_last_act"), callback_data="rain_act", style="primary", emoji_key="clock")],
        [btn(t_u(u_doc, "btn_block_users"), callback_data="rain_block", style="danger", emoji_key="block")],
        [btn(t_u(u_doc, "btn_back"), callback_data="menu_settings", emoji_key="back")],
    ]


def rain_act_kb(u_doc: dict) -> list:
    curr = int(u_doc.get("rain_activity_min", 10))
    def _act_btn(m):
        return btn(f"{m} min", callback_data=f"set_act:{m}", style="success" if curr == m else "primary", emoji_key="clock")
    return [[_act_btn(5), _act_btn(10), _act_btn(20)], [_act_btn(45), _act_btn(60)],
            [btn(t_u(u_doc, "btn_back"), callback_data="set_rain", emoji_key="back")]]


async def render_order_summary(uid: int, chat_id: int, edit_msg_id: int = None):
    order = pending_orders.get(uid)
    if not order:
        return
    u = await get_user_async(uid)
    bal = float(u.get("balance", 0.0))
    cost = float(order["cost"])
    if order["type"] == "stars":
        item = f"<code>{order['qty_or_months']} Stars</code>"
    elif order["type"] == "premium":
        item = f"<code>Telegram Premium ({order['qty_or_months']} Months)</code>"
    else:
        item = f"<code>Rental: {html.escape(order.get('name', order['address']))} ({order['days']}d)</code>"
    target = order.get("recipient") or order.get("name") or order.get("address", "")
    sufficient = bal + 1e-6 >= cost
    text = (
        t_u(u, "order_ok", item=item, recipient=target, cost=cost, bal=bal)
        if sufficient
        else t_u(u, "order_low", item=item, recipient=target, cost=cost, bal=bal, need=max(0.0, cost - bal))
    )
    kb = order_kb(u, sufficient)
    if edit_msg_id:
        res = await edit_ui(chat_id, edit_msg_id, text, kb)
        if res.get("ok") or "not modified" in str(res.get("description", "")).lower():
            order["chat_id"] = chat_id
            order["msg_id"] = edit_msg_id
            save_user_session_bg(uid)
            return
    res = await send_ui(chat_id, text, kb)
    if res.get("ok"):
        order["chat_id"] = chat_id
        order["msg_id"] = res["result"]["message_id"]
        save_user_session_bg(uid)


# ==========================================
#   AUTO-DEPOSIT WATCHERS (TON/GRAM + XROCKET v1)
# ==========================================
async def fetch_ton_usd_rate() -> float:
    now = time.monotonic()
    if now - _cached_ton_rate["ts"] < 60:
        return _cached_ton_rate["val"]
    try:
        session = await get_http_session()
        async with session.get("https://tonapi.io/v2/rates?tokens=ton&currencies=usd", timeout=aiohttp.ClientTimeout(total=10)) as r:
            d = await r.json()
            rate = float(d["rates"]["TON"]["prices"]["USD"])
            _cached_ton_rate["val"] = rate
            _cached_ton_rate["ts"] = now
            return rate
    except Exception:
        return _cached_ton_rate["val"]


async def ton_deposit_watcher():
    while True:
        try:
            if TON_DEPOSIT_ADDRESS:
                headers = {"Authorization": f"Bearer {TON_API_KEY}"} if TON_API_KEY else {}
                url = f"https://tonapi.io/v2/accounts/{TON_DEPOSIT_ADDRESS}/events?limit=20"
                session = await get_http_session()
                async with session.get(url, headers=headers, timeout=aiohttp.ClientTimeout(total=15)) as resp:
                    if resp.status == 200:
                        payload = await resp.json()
                        ton_rate = await fetch_ton_usd_rate()
                        for ev in payload.get("events", []):
                            ev_id = ev.get("event_id")
                            if not ev_id or await asyncio.to_thread(tx_col.find_one, {"_id": ev_id}):
                                continue
                            credited_uid, gross_usd, asset_label = None, 0.0, ""
                            for act in ev.get("actions", []):
                                atype = act.get("type")
                                if atype == "TonTransfer":
                                    tt = act.get("TonTransfer", {})
                                    m = re.match(r"^DEP(\d+)$", (tt.get("comment") or "").strip(), re.IGNORECASE)
                                    if m and tt.get("amount"):
                                        credited_uid = int(m.group(1))
                                        amt_ton = int(tt["amount"]) / 1e9
                                        gross_usd = amt_ton * ton_rate
                                        asset_label = f"{amt_ton:.4f} TON"
                                elif atype == "JettonTransfer":
                                    jt = act.get("JettonTransfer", {})
                                    m = re.match(r"^DEP(\d+)$", (jt.get("comment") or "").strip(), re.IGNORECASE)
                                    if m and jt.get("amount"):
                                        credited_uid = int(m.group(1))
                                        decimals = int(jt.get("jetton", {}).get("decimals", 9))
                                        amt_gram = int(jt["amount"]) / (10 ** decimals)
                                        gross_usd = amt_gram * GRAM_USD_RATE
                                        asset_label = f"{amt_gram:.2f} GRAM"
                            if credited_uid and gross_usd > 0:
                                await asyncio.to_thread(tx_col.insert_one, {"_id": ev_id, "uid": credited_uid, "ts": time.time()})
                                net_usd = round(gross_usd * (1.0 - DEPOSIT_FEE_PERCENT / 100.0), 4)
                                new_bal = await add_balance_async(credited_uid, net_usd)
                                inc_stat_bg("total_deposits_usd", net_usd)
                                inc_stat_bg("deposit_count", 1)
                                u_doc = await get_user_async(credited_uid)
                                await send_ui(
                                    credited_uid,
                                    f"{pe('confirm')} <b>Tonkeeper Deposit Credited!</b>\n"
                                    f"• <b>Received:</b> <code>{asset_label}</code>\n"
                                    f"• <b>Fee ({int(DEPOSIT_FEE_PERCENT)}%):</b> Deducted\n"
                                    f"• <b>Credited:</b> <code>${net_usd:.2f}</code>",
                                )
                                send_log(f"{pe('deposit')} <b>Tonkeeper Deposit</b>\n{display_name(u_doc)} deposited <code>${net_usd:.2f}</code> ({asset_label})")
                                notify_owner_tx("Deposit Credited", u_doc, f"<code>{html.escape(asset_label)}</code>", net_usd, new_bal, is_credit=True, source="Tonkeeper")
                                p_ord = pending_orders.get(credited_uid)
                                if p_ord:
                                    await render_order_summary(credited_uid, p_ord.get("chat_id", credited_uid), p_ord.get("msg_id"))
        except Exception as e:
            print(f"TON Deposit Watcher Error: {e}")
        await asyncio.sleep(15)


async def xrocket_deposit_watcher():
    while True:
        try:
            if XROCKET_API_KEY and not XROCKET_API_KEY.startswith("YAHAN_"):
                pending = await asyncio.to_thread(lambda: list(xrocket_inv_col.find({"status": "active"})))
                if pending:
                    session = await get_http_session()
                    headers = {"Authorization": f"Bearer {XROCKET_API_KEY}", "Accept": "application/json"}
                    for inv in pending:
                        inv_id = str(inv["_id"])
                        is_paid = False
                        async with session.get(f"{XROCKET_BASE_URL}/invoice", headers=headers, params={"invoiceId": inv_id}, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                            if resp.status == 200:
                                d = await resp.json()
                                st = str(d.get("status", "")).lower()
                                if st in ("paid", "completed", "success", "succeeded"):
                                    is_paid = True
                                elif st in ("expired", "cancelled"):
                                    await asyncio.to_thread(xrocket_inv_col.update_one, {"_id": inv_id}, {"$set": {"status": st}})
                                    continue
                        if not is_paid:
                            async with session.get(f"{XROCKET_BASE_URL}/invoice/payments", headers=headers, params={"invoiceId": inv_id}, timeout=aiohttp.ClientTimeout(total=10)) as p_resp:
                                if p_resp.status == 200:
                                    pd = await p_resp.json()
                                    items = pd.get("data") or pd.get("items") or pd.get("payments") or []
                                    if isinstance(items, list) and any(isinstance(p, dict) and str(p.get("status", "")).lower() in ("paid", "completed", "success", "succeeded") for p in items):
                                        is_paid = True
                        if is_paid:
                            await asyncio.to_thread(xrocket_inv_col.update_one, {"_id": inv_id}, {"$set": {"status": "paid"}})
                            uid, amt = int(inv["uid"]), float(inv["amount"])
                            net_usd = round(amt * (1.0 - DEPOSIT_FEE_PERCENT / 100.0), 4)
                            new_bal = await add_balance_async(uid, net_usd)
                            inc_stat_bg("total_deposits_usd", net_usd)
                            inc_stat_bg("deposit_count", 1)
                            u_doc = await get_user_async(uid)
                            await send_ui(
                                uid,
                                f"{pe('confirm')} <b>xRocket Deposit Credited!</b>\n"
                                f"• <b>Paid:</b> <code>${amt:.2f}</code>\n"
                                f"• <b>Fee ({int(DEPOSIT_FEE_PERCENT)}%):</b> Deducted\n"
                                f"• <b>Credited:</b> <code>${net_usd:.2f}</code>",
                            )
                            send_log(f"{pe('deposit')} <b>xRocket Deposit</b>\n{display_name(u_doc)} deposited <code>${net_usd:.2f}</code>")
                            notify_owner_tx("Deposit Credited", u_doc, f"<code>${amt:.2f} USDT</code> (5% fee)", net_usd, new_bal, is_credit=True, source="xRocket")
        except Exception as e:
            print(f"xRocket Watcher Error: {e}")
        await asyncio.sleep(5)


async def provider_health_watcher():
    await asyncio.sleep(20)
    while True:
        try:
            res = await probe_provider_health()
            now = time.time()
            api_health_state["last_check_ts"] = now
            if res["ok"]:
                if api_health_state["status"] == "degraded":
                    notify_owners(f"{pe('confirm')} <b>Gifts Farm v1 Recovered</b> • Bal: <code>${float(res['balance_usd']):.2f}</code>")
                api_health_state["status"] = "healthy"
            else:
                if api_health_state["status"] != "degraded" or (now - api_health_state["last_alert_ts"]) >= FRAG_ALERT_COOLDOWN_SEC:
                    api_health_state["status"] = "degraded"
                    api_health_state["last_alert_ts"] = now
                    notify_owners(f"{pe('warn')} <b>Gifts Farm v1 Alert</b> • <code>{html.escape(str(res['error']))}</code>")
        except Exception as e:
            print(f"[WATCHER] {e}")
        await asyncio.sleep(max(60, FRAG_CHECK_INTERVAL_SEC))


# ==========================================
#     TELEGRAM MINI APP (RAILWAY AIOHTTP)
# ==========================================
MAINTENANCE_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Smug Market — Maintenance</title>
<style>
  body { margin:0; min-height:100vh; display:flex; align-items:center; justify-content:center;
         background:#070b14; color:#e6f1ff; font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif; padding:24px; text-align:center; }
  .card { max-width:380px; width:100%; background:#0f172a; border:1px solid rgba(56,189,248,0.28);
          border-radius:18px; padding:28px 22px; box-shadow:0 12px 35px rgba(0,0,0,0.45); }
  .icon { font-size:44px; margin-bottom:12px; }
  h1 { margin:0 0 10px; font-size:22px; color:#38bdf8; }
  p { margin:0; font-size:15px; line-height:1.55; color:#cbd5e1; }
</style>
</head>
<body>
  <div class="card">
    <div class="icon">🛠️</div>
    <h1>Under Maintenance</h1>
    <p>Smug Market is currently under maintenance.<br>Please wait <b>10 to 20 minutes</b> — the app will restart shortly.</p>
  </div>
</body>
</html>"""


@web.middleware
async def maintenance_middleware(request: web.Request, handler):
    if MAINTENANCE_MODE and request.path != "/health":
        if request.path.startswith("/api/"):
            return web.json_response(
                {"ok": False, "maintenance": True, "error": "Under maintenance. Please wait 10–20 minutes, the bot will restart shortly."},
                status=503,
            )
        return web.Response(text=MAINTENANCE_HTML, content_type="text/html", status=503)
    return await handler(request)


def verify_tg_init_data(init_data: str) -> dict | None:
    if not init_data:
        return None
    try:
        parsed = dict(urllib.parse.parse_qsl(init_data, keep_blank_values=True))
        received_hash = parsed.pop("hash", None)
        if not received_hash:
            return None
        data_check = "\n".join(f"{k}={v}" for k, v in sorted(parsed.items()))
        secret_key = hmac.new(b"WebAppData", BOT_TOKEN.encode(), hashlib.sha256).digest()
        calc_hash = hmac.new(secret_key, data_check.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(calc_hash, received_hash):
            return None
        return json.loads(parsed.get("user", "{}"))
    except Exception:
        return None


async def _web_auth(request: web.Request) -> dict | None:
    init_data = request.headers.get("X-Telegram-Init-Data", "")
    tg_user = verify_tg_init_data(init_data)
    if not tg_user or not tg_user.get("id"):
        return None
    uid = int(tg_user["id"])
    return await get_user_async(uid, tg_user.get("first_name", "User"), tg_user.get("username", ""))


async def web_index(request: web.Request):
    index_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html")
    if os.path.exists(index_path):
        return web.FileResponse(index_path)
    return web.Response(text="Smug Market Running.", content_type="text/plain")


async def web_me(request: web.Request):
    u = await _web_auth(request)
    if not u:
        return web.json_response({"ok": False, "error": "Unauthorized"}, status=401)
    uid = int(u["_id"])
    login_key = u.get("login_key")
    if not login_key:
        raw = uuid.uuid4().hex[:16].upper()
        login_key = f"{raw[0:4]}-{raw[4:8]}-{raw[8:12]}-{raw[12:16]}"
        await set_user_fields_async(uid, {"login_key": login_key})
    orders = await asyncio.to_thread(lambda: list(orders_log_col.find({"uid": uid}).sort("ts", -1).limit(20)))
    for o in orders:
        o["_id"] = str(o["_id"])
    dep_cnt = await asyncio.to_thread(lambda: tx_col.count_documents({"uid": uid}) + xrocket_inv_col.count_documents({"uid": uid, "status": "paid"}))
    ton_rate = await fetch_ton_usd_rate()
    return web.json_response({
        "ok": True,
        "user": {
            "id": uid,
            "name": u.get("name", "User"),
            "username": u.get("username", ""),
            "balance": round(float(u.get("balance", 0.0)), 2),
            "lang": u.get("lang", "en"),
            "anonymous": bool(u.get("anonymous", False)),
            "locked": bool(u.get("locked", False)),
            "login_key": login_key,
            "deposits_count": dep_cnt,
            "deposit_address": TON_DEPOSIT_ADDRESS,
            "deposit_memo": f"DEP{uid}",
            "deposit_fee": DEPOSIT_FEE_PERCENT,
            "ton_usd_rate": ton_rate,
        },
        "pricing": {"stars_per_50": PRICE_PER_50_STARS, "premium": PREMIUM_PRICES},
        "orders": orders,
    })


async def web_collections(request: web.Request):
    res = await list_collections_api()
    return web.json_response(res)


async def web_listings(request: web.Request):
    cat = request.query.get("category", "gifts")
    col = request.query.get("collection") or None
    cursor = request.query.get("cursor") or None
    limit = min(int(request.query.get("limit", "12")), 24)
    res = await list_rentals_api(category=cat, collection=col, limit=limit, cursor=cursor)
    if res.get("ok"):
        ton_rate = await fetch_ton_usd_rate()
        for it in (res.get("data") or {}).get("items") or []:
            it["nft_link"] = build_nft_link(it)
            raw_usd = it.get("price_per_day_usd")
            raw_ton = it.get("price_per_day_ton") or it.get("price_per_day")
            if raw_usd is not None:
                it["price_per_day_usd"] = apply_rental_markup(float(raw_usd))
            elif raw_ton is not None:
                it["price_per_day_usd"] = apply_rental_markup(float(raw_ton) * ton_rate)
            if raw_ton is not None:
                it["price_per_day_ton"] = apply_rental_markup(float(raw_ton))
    return web.json_response(res)


async def web_quote(request: web.Request):
    addr = request.query.get("address", "").strip()
    days = max(int(request.query.get("days", "2")), 1)
    if not addr:
        return web.json_response({"ok": False, "error": "Missing address"}, status=400)
    q_res = await get_rental_quote_api(addr, days, kind="rent")
    if not q_res.get("ok"):
        return web.json_response({"ok": False, "error": q_res.get("error", "Quote failed")}, status=400)
    quote = (q_res.get("data") or {}).get("quote") or {}
    raw_usd = quote.get("total_usd") or quote.get("price_usd")
    if raw_usd is None and quote.get("total_ton") is not None:
        raw_usd = float(quote["total_ton"]) * (await fetch_ton_usd_rate())
    final_usd = apply_rental_markup(float(raw_usd or 0.0))
    return web.json_response({"ok": True, "total_usd": final_usd, "per_day_usd": round(final_usd / days, 2), "days": days})


async def web_my_rentals(request: web.Request):
    u = await _web_auth(request)
    if not u:
        return web.json_response({"ok": False, "error": "Unauthorized"}, status=401)
    res = await list_user_rentals_api(state="active", limit=15)
    return web.json_response(res)


async def web_order_stars(request: web.Request):
    u = await _web_auth(request)
    if not u:
        return web.json_response({"ok": False, "error": "Unauthorized"}, status=401)
    if u.get("locked"):
        return web.json_response({"ok": False, "error": t_u(u, "locked_plain")}, status=403)
    body = await request.json()
    qty = int(body.get("quantity", 0))
    target = sanitize_frag_username(body.get("username", ""), u.get("username", ""))
    if qty < 50 or not target:
        return web.json_response({"ok": False, "error": "Invalid quantity or username"}, status=400)
    cost = round((qty / 50.0) * PRICE_PER_50_STARS, 2)
    uid = int(u["_id"])
    async with get_user_lock(uid):
        if not await deduct_balance_async(uid, cost):
            return web.json_response({"ok": False, "error": "Insufficient balance"}, status=402)
        res = await buy_stars_api(target, qty, reference=f"web-{uid}")
        if res.get("ok"):
            rem_bal = float((user_cache.get(uid) or u).get("balance", 0.0))
            inc_stat_bg("stars_ok", qty)
            record_order_event_bg("stars", "completed", uid, target, cost)
            send_order_log(u, f"{qty} {pe('star')} Stars", cost)
            notify_owner_tx("Stars Purchased", u, f"<code>{qty} Stars</code> → <code>@{html.escape(target)}</code>", cost, rem_bal, source="Web App")
            return web.json_response({"ok": True, "cost": cost, "balance": round(rem_bal, 2)})
        await add_balance_async(uid, cost)
        inc_stat_bg("stars_fail", 1)
        inc_stat_bg("refund_count", 1)
        record_order_event_bg("stars", "refunded", uid, target, cost, error=str(res.get("error")))
        return web.json_response({"ok": False, "error": res.get("error", "Order failed")}, status=400)


async def web_order_premium(request: web.Request):
    u = await _web_auth(request)
    if not u:
        return web.json_response({"ok": False, "error": "Unauthorized"}, status=401)
    if u.get("locked"):
        return web.json_response({"ok": False, "error": t_u(u, "locked_plain")}, status=403)
    body = await request.json()
    months = int(body.get("months", 0))
    target = sanitize_frag_username(body.get("username", ""), u.get("username", ""))
    if months not in PREMIUM_PRICES or not target:
        return web.json_response({"ok": False, "error": "Invalid plan or username"}, status=400)
    cost = float(PREMIUM_PRICES[months])
    uid = int(u["_id"])
    async with get_user_lock(uid):
        if not await deduct_balance_async(uid, cost):
            return web.json_response({"ok": False, "error": "Insufficient balance"}, status=402)
        res = await buy_premium_api(target, months, reference=f"web-{uid}")
        if res.get("ok"):
            rem_bal = float((user_cache.get(uid) or u).get("balance", 0.0))
            inc_stat_bg("premium_ok", 1)
            record_order_event_bg("premium", "completed", uid, target, cost)
            send_order_log(u, f"Premium ({months}m)", cost)
            notify_owner_tx("Premium Purchased", u, f"<code>Premium {months} Months</code> → <code>@{html.escape(target)}</code>", cost, rem_bal, source="Web App")
            return web.json_response({"ok": True, "cost": cost, "balance": round(rem_bal, 2)})
        await add_balance_async(uid, cost)
        inc_stat_bg("premium_fail", 1)
        inc_stat_bg("refund_count", 1)
        record_order_event_bg("premium", "refunded", uid, target, cost, error=str(res.get("error")))
        return web.json_response({"ok": False, "error": res.get("error", "Order failed")}, status=400)


async def web_order_rental(request: web.Request):
    u = await _web_auth(request)
    if not u:
        return web.json_response({"ok": False, "error": "Unauthorized"}, status=401)
    if u.get("locked"):
        return web.json_response({"ok": False, "error": t_u(u, "locked_plain")}, status=403)
    body = await request.json()
    addr = str(body.get("address", "")).strip()
    days = max(int(body.get("days", 1)), 1)
    if not addr:
        return web.json_response({"ok": False, "error": "Missing address"}, status=400)
    q_res = await get_rental_quote_api(addr, days, kind="rent")
    if not q_res.get("ok"):
        return web.json_response({"ok": False, "error": q_res.get("error", "Quote failed")}, status=400)
    quote = (q_res.get("data") or {}).get("quote") or {}
    raw_usd = quote.get("total_usd") or quote.get("price_usd")
    if raw_usd is None and quote.get("total_ton") is not None:
        raw_usd = float(quote["total_ton"]) * (await fetch_ton_usd_rate())
    provider_cost = float(raw_usd or 0.0)
    if provider_cost <= 0:
        return web.json_response({"ok": False, "error": "Invalid quote price"}, status=400)
    cost = apply_rental_markup(provider_cost)
    gift_name = quote.get("name") or "Gift Rental"
    uid = int(u["_id"])
    async with get_user_lock(uid):
        if not await deduct_balance_async(uid, cost):
            return web.json_response({"ok": False, "error": "Insufficient balance"}, status=402)
        res = await create_rental_api(addr, days, max_price_usd=provider_cost, reference=f"web-{uid}")
        if res.get("ok"):
            rem_bal = float((user_cache.get(uid) or u).get("balance", 0.0))
            inc_stat_bg("rentals_ok", 1)
            rental_obj = res.get("rental") or {}
            rid = rental_obj.get("id")
            log_name = rental_obj.get("name") or gift_name
            record_order_event_bg("rental", "completed", uid, log_name, cost, extra_id=rid)
            kb = [[btn(f"Connect TON #{rid}", callback_data=f"rent_tc:{rid}", style="success", emoji_key="ton")]] if rid else None
            asyncio.create_task(send_ui(
                uid,
                f"{pe('confirm')} <b>NFT Rental Confirmed!</b>\n\n"
                f"• <b>Item:</b> <code>{html.escape(str(log_name))}</code>\n"
                f"• <b>Duration:</b> <code>{days}d</code>\n"
                f"• <b>Paid:</b> <code>${cost:.2f}</code>",
                kb,
            ))
            send_rental_log(u, log_name, days, build_nft_link_from_name(log_name))
            notify_owner_tx("Rental Purchased", u, f"<code>{html.escape(str(log_name))}</code> ({days}d)", cost, rem_bal, source="Web App")
            return web.json_response({"ok": True, "rental": rental_obj, "balance": round(rem_bal, 2)})
        await add_balance_async(uid, cost)
        inc_stat_bg("rentals_fail", 1)
        inc_stat_bg("refund_count", 1)
        record_order_event_bg("rental", "refunded", uid, gift_name, cost, error=str(res.get("error")))
        return web.json_response({"ok": False, "error": res.get("error", "Rental failed")}, status=400)


async def web_rental_extend(request: web.Request):
    u = await _web_auth(request)
    if not u:
        return web.json_response({"ok": False, "error": "Unauthorized"}, status=401)
    if u.get("locked"):
        return web.json_response({"ok": False, "error": t_u(u, "locked_plain")}, status=403)
    rid = int(request.match_info["id"])
    body = await request.json()
    days = max(int(body.get("days", 2)), 1)
    res = await extend_rental_with_billing(int(u["_id"]), u, rid, days, source="Web App")
    status_code = res.pop("status_code", 200 if res.get("ok") else 400)
    return web.json_response(res, status=status_code)


async def web_rental_tonconnect(request: web.Request):
    u = await _web_auth(request)
    if not u:
        return web.json_response({"ok": False, "error": "Unauthorized"}, status=401)
    rid = int(request.match_info["id"])
    body = await request.json()
    tc_url = str(body.get("tonconnect_url", "")).strip()
    if not tc_url.startswith("tc://"):
        return web.json_response({"ok": False, "error": "Invalid tc:// link"}, status=400)
    res = await tonconnect_rental_api(rid, tc_url)
    return web.json_response(res)


async def web_settings(request: web.Request):
    u = await _web_auth(request)
    if not u:
        return web.json_response({"ok": False, "error": "Unauthorized"}, status=401)
    body = await request.json()
    updates = {}
    if body.get("lang") in ("en", "ru"):
        updates["lang"] = body["lang"]
    if "anonymous" in body:
        updates["anonymous"] = bool(body["anonymous"])
    if updates:
        await set_user_fields_async(int(u["_id"]), updates)
    return web.json_response({"ok": True})


async def web_deposit_xrocket(request: web.Request):
    u = await _web_auth(request)
    if not u:
        return web.json_response({"ok": False, "error": "Unauthorized"}, status=401)
    if not XROCKET_API_KEY or XROCKET_API_KEY.startswith("YAHAN_"):
        return web.json_response({"ok": False, "error": "xRocket not configured"}, status=400)
    body = await request.json()
    try:
        amt = round(float(body.get("amount", 0)), 2)
    except Exception:
        return web.json_response({"ok": False, "error": "Invalid amount"}, status=400)
    if amt < MIN_DEPOSIT_USD or amt > 5000:
        return web.json_response({"ok": False, "error": f"Amount must be between ${MIN_DEPOSIT_USD:.2f} and $5,000.00"}, status=400)
    uid = int(u["_id"])
    session = await get_http_session()
    headers = {
        "Authorization": f"Bearer {XROCKET_API_KEY}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    payload = {
        "priceAmount": str(amt),
        "priceCurrency": "USDT",
        "payCurrencies": ["USDT"],
        "description": f"Deposit for Smug Market ({uid})",
    }
    try:
        async with session.post(f"{XROCKET_BASE_URL}/invoices", headers=headers, json=payload, timeout=aiohttp.ClientTimeout(total=15)) as r:
            res = await r.json()
            inv_id = str(res.get("id") or res.get("data", {}).get("id") or "")
            links = res.get("links") or {}
            inv_link = links.get("telegramBotLink") or links.get("webLink") or res.get("link") or res.get("payUrl") or ""
            if r.status in (200, 201) and inv_id and inv_link:
                await asyncio.to_thread(xrocket_inv_col.insert_one, {"_id": inv_id, "uid": uid, "amount": amt, "status": "active", "ts": time.time()})
                return web.json_response({"ok": True, "invoice_id": inv_id, "pay_url": inv_link, "amount": amt})
            return web.json_response({"ok": False, "error": str(res.get("message") or res)}, status=400)
    except Exception as e:
        return web.json_response({"ok": False, "error": str(e)}, status=500)


async def web_use_login_key(request: web.Request):
    u = await _web_auth(request)
    if not u:
        return web.json_response({"ok": False, "error": "Unauthorized"}, status=401)
    body = await request.json()
    key = str(body.get("login_key", "")).strip().upper()
    uid = int(u["_id"])
    if not key or len(key) < 12:
        return web.json_response({"ok": False, "error": "Invalid login key"}, status=400)
    old_doc = await asyncio.to_thread(users_col.find_one, {"login_key": key})
    if not old_doc:
        return web.json_response({"ok": False, "error": "Login key not found"}, status=404)
    old_uid = int(old_doc["_id"])
    if old_uid == uid:
        return web.json_response({"ok": False, "error": "This is already your current key"}, status=400)
    old_bal = float(old_doc.get("balance", 0.0))
    new_old_key = f"{uuid.uuid4().hex[:4]}-{uuid.uuid4().hex[:4]}-{uuid.uuid4().hex[:4]}-{uuid.uuid4().hex[:4]}".upper()
    await set_user_fields_async(old_uid, {"balance": 0.0, "login_key": new_old_key})
    if old_bal > 0:
        await add_balance_async(uid, old_bal)
    await asyncio.to_thread(orders_log_col.update_many, {"uid": old_uid}, {"$set": {"uid": uid}})
    return web.json_response({"ok": True, "transferred_usd": round(old_bal, 2), "balance": round(float(user_cache[uid]["balance"]), 2)})


async def start_web_server():
    app = web.Application(middlewares=[maintenance_middleware])
    app.router.add_get("/", web_index)
    app.router.add_get("/health", lambda r: web.Response(text="OK"))
    app.router.add_get("/api/me", web_me)
    app.router.add_get("/api/collections", web_collections)
    app.router.add_get("/api/listings", web_listings)
    app.router.add_get("/api/quote", web_quote)
    app.router.add_get("/api/my-rentals", web_my_rentals)
    app.router.add_post("/api/order/stars", web_order_stars)
    app.router.add_post("/api/order/premium", web_order_premium)
    app.router.add_post("/api/order/rental", web_order_rental)
    app.router.add_post("/api/rentals/{id}/extend", web_rental_extend)
    app.router.add_post("/api/rentals/{id}/tonconnect", web_rental_tonconnect)
    app.router.add_post("/api/settings", web_settings)
    app.router.add_post("/api/deposit/xrocket", web_deposit_xrocket)
    app.router.add_post("/api/account/transfer-key", web_use_login_key)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.getenv("PORT", 8080))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()
    print(f"Web App Server Running on port {port} ({WEBAPP_URL})")


# ==========================================
#                HANDLERS
# ==========================================
async def maintenance_cmd(client, message: Message):
    global MAINTENANCE_MODE
    MAINTENANCE_MODE = not MAINTENANCE_MODE
    await asyncio.to_thread(stats_col.update_one, {"_id": "global"}, {"$set": {"maintenance": MAINTENANCE_MODE}}, True)
    status = "ON" if MAINTENANCE_MODE else "OFF"
    await send_ui(message.chat.id, f"{pe('confirm')} <b>Maintenance Mode is now {status}.</b>")


async def start_cmd(client, message: Message):
    fu = message.from_user
    u = await get_user_async(fu.id, fu.first_name, extract_username_from_obj(fu))
    if MAINTENANCE_MODE and fu.id not in OWNER_IDS:
        return await send_ui(message.chat.id, t_u(u, "maintenance_msg"))
    user_states.pop(fu.id, None)
    save_user_session_bg(fu.id)

    if u.get("onboarded"):
        text = t_u(
            u, "welcome",
            name=plain_name(u.get("name")),
            bal=float(u.get("balance", 0.0)),
            anon_st="ON" if u.get("anonymous") else "OFF",
        )
        return await send_media_slot("start.mp4", message.chat.id, text, main_kb(u))

    kb = [[
        btn("English", callback_data="onboard_lang:en", style="primary", emoji_key="en"),
        btn("Русский", callback_data="onboard_lang:ru", style="primary", emoji_key="ru"),
    ]]
    await send_ui(message.chat.id, t_u(u, "onboard_lang"), kb)


async def inline_query_handler(client, iq: InlineQuery):
    fu = iq.from_user
    uid = fu.id
    if MAINTENANCE_MODE and uid not in OWNER_IDS:
        u = await get_user_async(uid, fu.first_name, extract_username_from_obj(fu))
        return await iq.answer(
            [InlineQueryResultArticle(title="Under Maintenance", description="Please wait 10–20 minutes", input_message_content=InputTextMessageContent(t_u(u, "maintenance_msg")))],
            cache_time=1, is_personal=True,
        )
    q = (iq.query or "").strip()
    parts = q.split()
    if len(parts) < 2 or not parts[0].isdigit():
        return await iq.answer(
            [InlineQueryResultArticle(title="Send Telegram Stars", description="Usage: <stars_qty> <@username>", input_message_content=InputTextMessageContent("Usage: <code>@botusername 50 @username</code>"))],
            cache_time=1, is_personal=True,
        )

    qty = int(parts[0])
    target = sanitize_frag_username(parts[1], "")
    if qty < 50 or qty > 1000000 or not target:
        return await iq.answer(
            [InlineQueryResultArticle(title="Invalid Stars or Username", description="Minimum 50 Stars and a valid @username required.", input_message_content=InputTextMessageContent("Minimum 50 Stars and a valid @username required."))],
            cache_time=1, is_personal=True,
        )

    u = await get_user_async(uid, fu.first_name, extract_username_from_obj(fu))
    if u.get("locked"):
        return await iq.answer(
            [InlineQueryResultArticle(title=t_u(u, "locked_plain"), description="Contact support", input_message_content=InputTextMessageContent(t_u(u, "locked_msg")))],
            cache_time=1, is_personal=True,
        )

    bal = float(u.get("balance", 0.0))
    cost = round((qty / 50.0) * PRICE_PER_50_STARS, 2)
    if bal + 1e-6 < cost:
        need = max(0.0, cost - bal)
        return await iq.answer(
            [InlineQueryResultArticle(title=f"Insufficient Balance — Need ${cost:.2f}", description=f"Your balance: ${bal:.2f} (Need ${need:.2f} more)", input_message_content=InputTextMessageContent(f"⚠️ <b>Insufficient Balance</b>\n• <b>Item:</b> <code>{qty} Stars</code> → <code>@{html.escape(target)}</code>\n• <b>Cost:</b> <code>${cost:.2f}</code> | <b>Balance:</b> <code>${bal:.2f}</code>"))],
            cache_time=1, is_personal=True,
        )

    cb_payload = f"inl_stars:{uid}:{qty}:{target}"
    await iq.answer(
        [InlineQueryResultArticle(
            title=f"Send {qty} Stars to @{target} (${cost:.2f})",
            description=f"Balance: ${bal:.2f} • Tap to create order",
            input_message_content=InputTextMessageContent(f"⭐ <b>Stars Order</b>\n\n• <b>Recipient:</b> <code>@{html.escape(target)}</code>\n• <b>Quantity:</b> <code>{qty} Stars</code>\n• <b>Cost:</b> <code>${cost:.2f}</code>\n\nTap <b>Confirm</b> to send."),
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton(f"✅ Confirm (${cost:.2f})", callback_data=cb_payload)]]),
        )],
        cache_time=1, is_personal=True,
    )


async def stats_cmd(client, message: Message):
    parts = (message.text or "").split(maxsplit=1)
    target_doc = None
    if message.reply_to_message and message.reply_to_message.from_user:
        target_doc = await get_user_async(message.reply_to_message.from_user.id)
    elif len(parts) > 1:
        target_doc = await find_user_doc(parts[1])
        if not target_doc:
            return await send_ui(message.chat.id, f"{pe('reject')} User not found in database.")

    if target_doc:
        t_uid = int(target_doc["_id"])
        u_orders = await asyncio.to_thread(lambda: list(orders_log_col.find({"uid": t_uid})))
        comp = [o for o in u_orders if o.get("status") == "completed"]
        stars_cnt = sum(1 for o in comp if o.get("kind") == "stars")
        prem_cnt = sum(1 for o in comp if o.get("kind") == "premium")
        rent_cnt = sum(1 for o in comp if o.get("kind") == "rental")
        spent = sum(float(o.get("amount_usd", 0.0)) for o in comp)
        lines = [
            f"{pe('info')} <b>User Stats — {plain_name(target_doc.get('name'))}</b>",
            f"• <b>ID:</b> <code>{t_uid}</code> | <b>User:</b> @{target_doc.get('username') or 'none'}",
            f"• <b>Balance:</b> <code>${float(target_doc.get('balance', 0.0)):.2f}</code>",
            f"• <b>Status:</b> <code>{'LOCKED' if target_doc.get('locked') else 'ACTIVE'}</code>",
            f"• <b>Completed Orders:</b> <code>{len(comp)}</code> (Total: <code>{len(u_orders)}</code>)",
            f"• <b>Stars:</b> <code>{stars_cnt}</code> | <b>Premium:</b> <code>{prem_cnt}</code> | <b>Rentals:</b> <code>{rent_cnt}</code>",
            f"• <b>Total Spent:</b> <code>${spent:.2f}</code>",
        ]
        return await send_ui(message.chat.id, "\n".join(lines))

    st = await asyncio.to_thread(stats_col.find_one, {"_id": "global"}) or {}
    total_users = await asyncio.to_thread(users_col.count_documents, {})
    locked_users = await asyncio.to_thread(users_col.count_documents, {"locked": True})
    bal_api = await reviveal_request("GET", "/balance")
    api_bal = (bal_api.get("data") or {}).get("balance_usd", "N/A") if bal_api.get("ok") else "N/A"
    lines = [
        f"{pe('info')} <b>Owner Stats</b>\n",
        f"• <b>Total Users:</b> <code>{total_users}</code> | <b>Locked:</b> <code>{locked_users}</code>",
        f"• <b>Total Deposits:</b> <code>${float(st.get('total_deposits_usd', 0.0)):.2f}</code> ({int(st.get('deposit_count', 0))})",
        f"• <b>Stars Delivered:</b> <code>{int(st.get('stars_ok', 0))}</code> | <b>Failed:</b> <code>{int(st.get('stars_fail', 0))}</code>",
        f"• <b>Premium Delivered:</b> <code>{int(st.get('premium_ok', 0))}</code> | <b>Failed:</b> <code>{int(st.get('premium_fail', 0))}</code>",
        f"• <b>Gift Rentals Created:</b> <code>{int(st.get('rentals_ok', 0))}</code> | <b>Failed:</b> <code>{int(st.get('rentals_fail', 0))}</code>",
        f"• <b>Refunds:</b> <code>{int(st.get('refund_count', 0))}</code> | <b>Cancels:</b> <code>{int(st.get('cancel_count', 0))}</code>",
        f"• <b>API Balance:</b> <code>${api_bal}</code>" if isinstance(api_bal, (int, float)) else f"• <b>API Balance:</b> <code>{api_bal}</code>",
    ]
    await send_ui(message.chat.id, "\n".join(lines))


async def _set_lock_cmd(message: Message, lock_state: bool):
    parts = (message.text or "").split(maxsplit=1)
    target_uid = None
    if message.reply_to_message and message.reply_to_message.from_user:
        target_uid = message.reply_to_message.from_user.id
    elif len(parts) > 1:
        doc = await find_user_doc(parts[1])
        target_uid = int(doc["_id"]) if doc else (int(parts[1]) if parts[1].strip().isdigit() else None)
    if not target_uid:
        return await send_ui(message.chat.id, f"Usage: <code>/{'lock' if lock_state else 'unlock'} &lt;user_id/@username&gt;</code>")
    await set_user_fields_async(target_uid, {"locked": lock_state})
    status_txt = "LOCKED" if lock_state else "UNLOCKED"
    await send_ui(message.chat.id, f"{pe('confirm')} User <code>{target_uid}</code> is now <b>{status_txt}</b>.")


async def lock_cmd(client, message: Message):
    await _set_lock_cmd(message, True)


async def unlock_cmd(client, message: Message):
    await _set_lock_cmd(message, False)


async def broadcast_cmd(client, message: Message):
    uid = message.from_user.id
    bc_drafts[uid] = {"text": None, "photo": None, "buttons": []}
    user_states.pop(uid, None)
    await send_ui(
        message.chat.id,
        f"{pe('rocket')} <b>Broadcast Builder</b>\n\nMessage, image aur buttons set karo, phir <b>Preview</b> karke <b>Start Broadcast</b> dabao.",
        bc_panel_kb(),
    )


async def checkorder_cmd(client, message: Message):
    parts = (message.text or "").split()
    if len(parts) < 3 or not parts[2].isdigit():
        return await send_ui(message.chat.id, "Usage: <code>/checkorder &lt;stars|premium|rental&gt; &lt;id&gt;</code>")
    kind, oid = parts[1].lower(), int(parts[2])
    path_map = {"stars": f"/stars/orders/{oid}", "premium": f"/premium/orders/{oid}", "rental": f"/rentals/{oid}"}
    if kind not in path_map:
        return await send_ui(message.chat.id, "Kind must be <code>stars</code>, <code>premium</code>, or <code>rental</code>.")
    res = await reviveal_request("GET", path_map[kind])
    if not res.get("ok"):
        return await send_ui(message.chat.id, f"{pe('reject')} <code>{html.escape(str(res.get('error')))}</code>")
    obj = (res.get("data") or {}).get("order") or (res.get("data") or {}).get("rental") or res.get("data")
    await send_ui(message.chat.id, f"{pe('info')} <b>Order #{oid}</b>\n<code>{html.escape(json.dumps(obj)[:900])}</code>")


async def refunds_cmd(client, message: Message):
    docs = await asyncio.to_thread(lambda: list(orders_log_col.find({"status": {"$in": ["refunded", "cancelled"]}}).sort("ts", -1).limit(10)))
    if not docs:
        return await send_ui(message.chat.id, f"{pe('info')} No recent refunds or cancellations.")
    lines = [f"{pe('warn')} <b>Recent Refunds &amp; Cancels</b>\n"]
    for d in docs:
        lines.append(f"• <code>{d.get('status')}</code> {d.get('kind')} → <code>{html.escape(str(d.get('target')))}</code> (${d.get('amount_usd', 0)})")
    await send_ui(message.chat.id, "\n".join(lines))


async def setbal_cmd(client, message: Message):
    parts = (message.text or "").split()
    if len(parts) < 3:
        return await send_ui(message.chat.id, "Usage: <code>/setbal &lt;user_id&gt; &lt;amount_usd&gt;</code>")
    try:
        uid, amt = int(parts[1]), float(parts[2])
    except Exception:
        return await send_ui(message.chat.id, "Invalid arguments.")
    await asyncio.to_thread(users_col.update_one, {"_id": uid}, {"$set": {"balance": round(amt, 4)}}, True)
    if uid in user_cache:
        user_cache[uid]["balance"] = round(amt, 4)
    await send_ui(message.chat.id, f"{pe('confirm')} Balance for <code>{uid}</code> set to <code>${amt:.2f}</code>.")


async def apicheck_cmd(client, message: Message):
    res = await probe_provider_health()
    if not res["ok"]:
        return await send_ui(message.chat.id, f"{pe('reject')} <b>API Check Failed:</b> <code>{html.escape(str(res['error']))}</code>")
    await send_ui(
        message.chat.id,
        f"{pe('info')} <b>Gifts Farm v1 Check</b>\n"
        f"• <b>Plan:</b> <code>{html.escape(str(res['plan']))}</code> ({res['rate_limit']} req/s)\n"
        f"• <b>Balance:</b> <code>${float(res['balance_usd']):.2f}</code>\n"
        f"• <b>{FRAG_PROBE_QTY} Stars Price:</b> <code>{html.escape(str(res['probe_price_usd']))}</code> (affordable={res['affordable']})",
    )


async def rentals_cmd(client, message: Message):
    res = await list_user_rentals_api(state="active", limit=10)
    if not res.get("ok"):
        return await send_ui(message.chat.id, f"{pe('reject')} <code>{html.escape(str(res['error']))}</code>")
    items = (res.get("data") or {}).get("items") or []
    if not items:
        return await send_ui(message.chat.id, f"{pe('info')} No active gift rentals found.")
    lines = [f"{pe('ton')} <b>Active Gift Rentals</b>\n"]
    for it in items:
        lines.append(f"• <code>#{it.get('id')}</code> <b>{html.escape(str(it.get('name') or it.get('category')))}</b> — <code>{it.get('state')}</code> ({it.get('days')}d)")
    await send_ui(message.chat.id, "\n".join(lines))


async def download_media_cmd(client, message: Message):
    if not message.reply_to_message or not (message.reply_to_message.video or message.reply_to_message.animation):
        return await send_ui(message.chat.id, "Reply to a video with <code>/download start.mp4</code>, <code>connect.mp4</code>, <code>connectapr.mp4</code>, or <code>rain.mp4</code>")
    parts = (message.text or "").split(maxsplit=1)
    fname = os.path.basename(parts[1].strip()) if len(parts) > 1 else "rain.mp4"
    if fname not in {"start.mp4", "connect.mp4", "connectapr.mp4", "rain.mp4"}:
        fname = "rain.mp4"
    await message.reply_to_message.download(file_name=os.path.abspath(fname))
    vid = message.reply_to_message.video or message.reply_to_message.animation
    fid = getattr(vid, "file_id", None)
    if fid:
        media_cache[fname] = fid
        await asyncio.to_thread(media_col.update_one, {"_id": fname}, {"$set": {"file_id": fid, "updated_at": time.time()}}, True)
    await send_ui(message.chat.id, f"{pe('confirm')} Saved <code>{fname}</code> in MongoDB!")


async def on_group_add(client, message: Message):
    me = await client.get_me()
    if any(m.id == me.id for m in message.new_chat_members):
        await send_ui(message.chat.id, f"{pe('warn')} Promote me to <b>Admin</b> for Rain &amp; Leaderboard!")


async def track_group_activity(client, message: Message):
    fu = message.from_user
    if not fu or fu.is_bot:
        return
    uname = extract_username_from_obj(fu)
    if not uname:
        return
    now = time.time()
    key = (message.chat.id, fu.id)
    if now - activity_throttle.get(key, 0.0) < 30.0:
        return
    activity_throttle[key] = now
    asyncio.create_task(asyncio.to_thread(activity_col.update_one, {"chat_id": message.chat.id, "user_id": fu.id}, {"$set": {"username": uname.lower(), "name": fu.first_name or "User", "last_seen": now}}, True))


async def rain_cmd(client, message: Message):
    fu = message.from_user
    if not fu:
        return
    uid = fu.id
    u = await get_user_async(uid, fu.first_name, extract_username_from_obj(fu))
    if MAINTENANCE_MODE and uid not in OWNER_IDS:
        return await send_ui(message.chat.id, t_u(u, "maintenance_msg"))
    if u.get("locked"):
        return await send_ui(message.chat.id, t_u(u, "locked_msg"))
    parts = message.text.split()
    if len(parts) < 3 or not parts[1].isdigit() or not parts[2].isdigit():
        return await send_ui(message.chat.id, f"{pe('rain')} <b>Usage:</b> <code>/rain &lt;stars_each&gt; &lt;winners&gt;</code>")
    stars_each, winners_count = int(parts[1]), int(parts[2])
    if stars_each < 50 or not (1 <= winners_count <= 20):
        return await send_ui(message.chat.id, f"{pe('warn')} Min <b>50 Stars</b> per winner (1–20 winners).")
    async with get_user_lock(uid):
        total_cost = round((stars_each * winners_count / 50.0) * PRICE_PER_50_STARS, 2)
        if float(u.get("balance", 0.0)) + 1e-6 < total_cost:
            return await send_ui(message.chat.id, t_u(u, "rain_low", need=total_cost, bal=float(u.get("balance", 0.0))))
        cutoff = time.time() - (int(u.get("rain_activity_min", 10)) * 60)
        blocked = set(u.get("rain_blocked", []))
        candidates = await asyncio.to_thread(lambda: list(activity_col.find({"chat_id": message.chat.id, "last_seen": {"$gte": cutoff}, "user_id": {"$ne": uid}})))
        eligible = [c for c in candidates if c.get("username") and c["username"] not in blocked]
        if len(eligible) < winners_count:
            return await send_ui(message.chat.id, f"{pe('warn')} Only <code>{len(eligible)}</code> active users found.")
        if not await deduct_balance_async(uid, total_cost):
            return await send_ui(message.chat.id, t_u(u, "rain_low", need=total_cost, bal=float(u.get("balance", 0.0))))
        winners = random.sample(eligible, winners_count)
        per_winner_cost = round((stars_each / 50.0) * PRICE_PER_50_STARS, 2)
        winner_lines, fail_details, delivered_stars = [], [], 0
        for w in winners:
            res = await buy_stars_api(w["username"], stars_each, reference=f"rain-{message.chat.id}-{w['user_id']}")
            w_doc = await get_user_async(w["user_id"], w.get("name", "User"), w["username"])
            if res.get("ok"):
                delivered_stars += stars_each
                inc_stat_bg("stars_ok", stars_each)
                winner_lines.append(f"• <b>{display_name(w_doc)}</b> — <code>{stars_each} Stars</code> {pe('confirm')}")
            else:
                await add_balance_async(uid, per_winner_cost)
                inc_stat_bg("stars_fail", 1)
                inc_stat_bg("refund_count", 1)
                record_order_event_bg("rain_stars", "refunded", uid, w["username"], per_winner_cost, error=str(res.get("error")))
                winner_lines.append(f"• <b>{display_name(w_doc)}</b> — <i>Refunded</i> {pe('reject')}")
                fail_details.append(f"@{w['username']}: {res.get('error')}")
        if delivered_stars > 0:
            asyncio.create_task(asyncio.to_thread(rain_lb_col.update_one, {"chat_id": message.chat.id, "user_id": uid}, {"$inc": {"total_stars": delivered_stars}}, True))
            actual_spent = round((delivered_stars / 50.0) * PRICE_PER_50_STARS, 2)
            rem_bal = float((user_cache.get(uid) or u).get("balance", 0.0))
            notify_owner_tx("Stars Rain Purchased", u, f"<code>{delivered_stars} Stars</code> ({winners_count} winners)", actual_spent, rem_bal, source="Group Rain")
        caption = f"{pe('rain')} <b>STARS RAIN!</b>\n<b>Rainer:</b> {display_name(u)}\n\n" + "\n".join(winner_lines)
        await send_media_slot("rain.mp4", message.chat.id, caption, reply_to_message_id=message.id)
        if fail_details:
            notify_owners(f"{pe('warn')} <b>Rain Refund Report</b>\n" + "\n".join(fail_details[:10]))


async def chatlb_cmd(client, message: Message):
    if MAINTENANCE_MODE and message.from_user and message.from_user.id not in OWNER_IDS:
        u = await get_user_async(message.from_user.id, message.from_user.first_name, extract_username_from_obj(message.from_user))
        return await send_ui(message.chat.id, t_u(u, "maintenance_msg"))
    top = await asyncio.to_thread(lambda: list(rain_lb_col.find({"chat_id": message.chat.id}).sort("total_stars", -1).limit(15)))
    if not top:
        return await send_ui(message.chat.id, f"{pe('lb')} <b>No rains in this chat yet!</b>")
    lines = [f"{pe('lb')} <b>CHAT RAIN LEADERBOARD</b>\n"]
    for idx, row in enumerate(top, start=1):
        u_doc = await get_user_async(row["user_id"])
        lines.append(f"<b>{idx}.</b> {display_name(u_doc)} — <code>{row['total_stars']} Stars</code>")
    await send_ui(message.chat.id, "\n".join(lines))


async def _show_gift_collections(chat_id: int, msg_id: int, u: dict, page: int = 0):
    cache = rental_cache.get(chat_id) or {}
    cols = cache.get("collections")
    if cols is None:
        res = await list_collections_api()
        if not res.get("ok"):
            return await edit_ui(chat_id, msg_id, f"{pe('reject')} <code>{html.escape(str(res.get('error')))}</code>", back_kb(u))
        cols = (res.get("data") or {}).get("collections") or []
    per_page = 6
    total_pages = max(1, (len(cols) + per_page - 1) // per_page)
    page = max(0, min(page, total_pages - 1))
    chunk = cols[page * per_page:(page + 1) * per_page]

    rental_cache[chat_id] = {
        "category": "gifts", "collections": cols, "col_page": page,
        "collection_addr": None, "items": [], "cursor": None, "next_cursor": None, "prev_cursors": [],
    }

    lines = [t_u(u, "rentals_cats_title", page=page + 1, total=total_pages) + "\n"]
    kb = [[btn(t_u(u, "btn_all_gifts"), callback_data="rent_cat_all:gifts", style="success")]]
    for idx, c in enumerate(chunk):
        global_idx = page * per_page + idx
        cname = str(c.get("name") or "Collection")
        lines.append(f"• <b>{html.escape(cname)}</b>")
        kb.append([btn(f"{cname[:24]}", callback_data=f"gift_col:{global_idx}")])

    nav = []
    if page > 0:
        nav.append(btn(t_u(u, "btn_back"), callback_data=f"gift_col_pg:{page - 1}", emoji_key="back"))
    if page + 1 < total_pages:
        nav.append(btn(t_u(u, "btn_next"), callback_data=f"gift_col_pg:{page + 1}", emoji_key="next"))
    if nav:
        kb.append(nav)
    kb.append([btn(t_u(u, "btn_back"), callback_data="menu_rentals:home", emoji_key="back")])
    return await edit_ui(chat_id, msg_id, "\n".join(lines), kb)


async def _show_rental_listings(
    chat_id: int, msg_id: int, u: dict, category: str = "gifts",
    collection_addr: str = None, collection_name: str = None, cursor: str = None, prev_cursors: list = None,
):
    res = await list_rentals_api(category=category, collection=collection_addr, limit=6, cursor=cursor)
    if not res.get("ok"):
        return await edit_ui(chat_id, msg_id, f"{pe('reject')} <code>{html.escape(str(res.get('error')))}</code>", back_kb(u))
    data = res.get("data") or {}
    items = [it for it in (data.get("items") or []) if it.get("address")][:6]
    next_cursor = data.get("next_cursor")
    prev_stack = list(prev_cursors or [])
    ton_rate = await fetch_ton_usd_rate()

    existing = rental_cache.get(chat_id) or {}
    rental_cache[chat_id] = {
        "category": category, "collections": existing.get("collections"), "col_page": existing.get("col_page", 0),
        "collection_addr": collection_addr, "collection_name": collection_name,
        "items": items, "cursor": cursor, "next_cursor": next_cursor, "prev_cursors": prev_stack,
    }

    is_ru = u.get("lang") == "ru"
    cat_ru = {"gifts": "Подарки", "usernames": "Юзернеймы", "numbers": "Номера"}.get(category, category.title())
    title = html.escape(collection_name or (f"{cat_ru} — Аренда" if is_ru else f"{category.title()} Rentals"))
    lines = [f"{pe('ton')} <b>{title}</b>\n"]
    for it in items:
        addr = it.get("address", "")
        name = str(it.get("name") or addr[:12])
        min_d = it.get("min_days", 1)
        raw_usd = it.get("price_per_day_usd")
        raw_ton = it.get("price_per_day_ton") or it.get("price_per_day")
        price_str = ""
        if raw_usd is not None:
            price_str = f" — <code>${apply_rental_markup(float(raw_usd)):.2f}/d</code>"
        elif raw_ton is not None:
            price_str = f" — <code>${apply_rental_markup(float(raw_ton) * ton_rate):.2f}/d</code>"
        nft_url = build_nft_link(it)
        link_html = f' <a href="{html.escape(nft_url)}">NFT</a>' if nft_url else ""
        d_lbl = "мин" if is_ru else "min"
        lines.append(f"• <b>{html.escape(name)}</b>{price_str} ({d_lbl} {min_d}d){link_html}")

    q_lbl = t_u(u, "btn_quote")
    kb = [[btn(f"{q_lbl} {str(it.get('name') or it.get('address', '')[:12])[:20]}", callback_data=f"rent_pick:{idx}")] for idx, it in enumerate(items)]
    nav = []
    if prev_stack:
        nav.append(btn(t_u(u, "btn_back"), callback_data="rent_prev", emoji_key="back"))
    if next_cursor:
        nav.append(btn(t_u(u, "btn_next"), callback_data="rent_next", emoji_key="next"))
    if nav:
        kb.append(nav)
    back_target = "menu_rentals:gifts" if category == "gifts" else "menu_rentals:home"
    kb.append([btn(t_u(u, "btn_back"), callback_data=back_target, emoji_key="back")])
    return await edit_ui(chat_id, msg_id, "\n".join(lines), kb)


async def _show_my_rentals(chat_id: int, msg_id: int, u: dict, state: str = "active", cursor: str = None):
    res = await list_user_rentals_api(state=state, limit=6, cursor=cursor)
    if not res.get("ok"):
        return await edit_ui(chat_id, msg_id, f"{pe('reject')} <code>{html.escape(str(res.get('error')))}</code>", back_kb(u))
    data = res.get("data") or {}
    items = (data.get("items") or [])[:6]
    rental_cache[chat_id] = {**(rental_cache.get(chat_id) or {}), "my_state": state, "my_next_cursor": data.get("next_cursor")}
    st_lbl = ("активные" if u.get("lang") == "ru" else state)
    lines = [t_u(u, "my_rentals_title", state=html.escape(st_lbl)) + "\n"]
    kb = []
    ext_lbl = t_u(u, "btn_extend")
    for it in items:
        rid = it.get("id")
        lines.append(f"• <code>#{rid}</code> {html.escape(str(it.get('name') or 'Gift'))} — <code>{it.get('state')}</code> ({it.get('days')}d)")
        kb.append([btn(f"{ext_lbl} #{rid}", callback_data=f"rent_ext:{rid}:2"), btn(f"TON #{rid}", callback_data=f"rent_tc:{rid}", style="success")])
    nav = []
    if data.get("next_cursor"):
        nav.append(btn(t_u(u, "btn_next"), callback_data="my_rentals_next", emoji_key="next"))
    nav.append(btn(t_u(u, "btn_back"), callback_data="back_main", emoji_key="back"))
    kb.append(nav)
    return await edit_ui(chat_id, msg_id, "\n".join(lines), kb)


async def cb_handler(client, cb: CallbackQuery):
    fu = cb.from_user
    uid = fu.id
    data = cb.data or ""

    if MAINTENANCE_MODE and uid not in OWNER_IDS:
        u = await get_user_async(uid, fu.first_name, extract_username_from_obj(fu))
        return answer_cb_fast(cb.id, t_u(u, "maintenance_plain"), show_alert=True)

    # --- INLINE STARS ORDER CONFIRMATION ---
    if data.startswith("inl_stars:"):
        parts = data.split(":")
        if len(parts) != 4:
            return answer_cb_fast(cb.id, "Invalid order.", show_alert=True)
        owner_uid, qty, target = int(parts[1]), int(parts[2]), parts[3]
        if uid != owner_uid:
            return answer_cb_fast(cb.id, "Only the sender can confirm this order.", show_alert=True)
        imid = cb.inline_message_id
        if not imid or imid in inline_processing:
            return answer_cb_fast(cb.id, "Already processing...")
        inline_processing.add(imid)
        cost = round((qty / 50.0) * PRICE_PER_50_STARS, 2)
        try:
            async with get_user_lock(uid):
                u = await get_user_async(uid, fu.first_name, extract_username_from_obj(fu))
                if u.get("locked"):
                    return answer_cb_fast(cb.id, t_u(u, "locked_plain"), show_alert=True)
                if not await deduct_balance_async(uid, cost):
                    bal = float(u.get("balance", 0.0))
                    answer_cb_fast(cb.id, f"Insufficient balance! Need ${cost:.2f}, have ${bal:.2f}", show_alert=True)
                    await edit_inline_ui(imid, f"⚠️ <b>Insufficient Balance</b>\n• <b>Order:</b> <code>{qty} Stars</code> → <code>@{html.escape(target)}</code>\n• <b>Cost:</b> <code>${cost:.2f}</code> | <b>Balance:</b> <code>${bal:.2f}</code>", [])
                    return
                answer_cb_fast(cb.id, "Processing order...")
                await edit_inline_ui(imid, f"⭐ <b>Processing {qty} Stars → @{html.escape(target)}...</b>\n<i>Please wait — Fragment delivery may take 5–10 minutes.</i>", [])
                res = await buy_stars_api(target, qty, reference=f"inl-{uid}")
                if res.get("ok"):
                    rem_bal = float((user_cache.get(uid) or u).get("balance", 0.0))
                    inc_stat_bg("stars_ok", qty)
                    record_order_event_bg("stars", "completed", uid, target, cost)
                    await edit_inline_ui(imid, f"✅ <b>Stars Delivered!</b>\n• <b>Recipient:</b> <code>@{html.escape(target)}</code>\n• <b>Amount:</b> <code>{qty} Stars</code>\n• <b>Paid:</b> <code>${cost:.2f}</code>", [])
                    send_order_log(u, f"{qty} {pe('star')} Stars", cost)
                    notify_owner_tx("Inline Stars Purchased", u, f"<code>{qty} Stars</code> → <code>@{html.escape(target)}</code>", cost, rem_bal, source="Inline")
                else:
                    await add_balance_async(uid, cost)
                    inc_stat_bg("stars_fail", 1)
                    inc_stat_bg("refund_count", 1)
                    record_order_event_bg("stars", "refunded", uid, target, cost, error=str(res.get("error")))
                    await edit_inline_ui(imid, f"❌ <b>Order Failed (Refunded)</b>\n• <b>Error:</b> <code>{html.escape(str(res.get('error')))}</code>", [])
                    notify_owners(format_owner_error("Inline Stars Failed & Refunded", display_name(u), uid, target, f"{qty} Stars", cost, res))
        finally:
            inline_processing.discard(imid)
        return

    answer_cb_fast(cb.id)
    if not cb.message:
        return
    chat_id, msg_id = cb.message.chat.id, cb.message.id
    u = await get_user_async(uid, fu.first_name, extract_username_from_obj(fu))

    # --- ONBOARDING FLOW (1ST TIME ONLY) ---
    if data.startswith("onboard_lang:"):
        lang = data.split(":")[1]
        if lang not in ("en", "ru"):
            lang = "en"
        await delete_ui(chat_id, msg_id)
        await set_user_fields_async(uid, {"lang": lang})
        u["lang"] = lang
        kb = [[btn(t_u(u, "btn_accept"), callback_data="onboard_accept", style="success", emoji_key="confirm")]]
        await send_ui(chat_id, t_u(u, "onboard_tos"), kb)
        return

    if data == "onboard_accept":
        await delete_ui(chat_id, msg_id)
        key = u.get("login_key")
        if not key:
            raw = uuid.uuid4().hex[:16].upper()
            key = f"{raw[0:4]}-{raw[4:8]}-{raw[8:12]}-{raw[12:16]}"
            await set_user_fields_async(uid, {"login_key": key})
            u["login_key"] = key
        kb = [[btn(t_u(u, "btn_done"), callback_data="onboard_done", style="success", emoji_key="confirm")]]
        await send_ui(chat_id, t_u(u, "onboard_key", key=html.escape(key)), kb)
        return

    if data == "onboard_done":
        await set_user_fields_async(uid, {"onboarded": True})
        u["onboarded"] = True
        await bot_api("editMessageReplyMarkup", {"chat_id": chat_id, "message_id": msg_id, "reply_markup": {"inline_keyboard": []}})
        text = t_u(
            u, "welcome",
            name=plain_name(u.get("name")),
            bal=float(u.get("balance", 0.0)),
            anon_st="ON" if u.get("anonymous") else "OFF",
        )
        await send_media_slot("start.mp4", chat_id, text, main_kb(u))
        return

    # --- BROADCAST BUILDER CALLBACKS ---
    if data.startswith("bc:") and uid in OWNER_IDS:
        action = data.split(":")[1]
        draft = bc_drafts.setdefault(uid, {"text": None, "photo": None, "buttons": []})
        if action == "add_text":
            user_states[uid] = {"step": "BC_TEXT"}
            return await send_ui(chat_id, "✍️ Broadcast ka <b>message text</b> bhejo:")
        if action == "add_image":
            user_states[uid] = {"step": "BC_IMAGE"}
            return await send_ui(chat_id, "🖼 Broadcast ke liye <b>image</b> bhejo:")
        if action == "add_btns":
            user_states[uid] = {"step": "BC_BUTTONS"}
            return await send_ui(chat_id, "🔗 Buttons bhejo:\n<code>Play Now - https://t.me/yourbot</code>")
        if action == "preview":
            if not draft["text"] and not draft["photo"]:
                return await send_ui(chat_id, f"{pe('warn')} Pehle message ya image add karo!")
            kb = build_bc_kb(draft["buttons"])
            if draft["photo"]:
                return await send_photo_ui(chat_id, draft["photo"], draft["text"], kb)
            return await send_ui(chat_id, draft["text"], kb)
        if action == "start":
            if not draft["text"] and not draft["photo"]:
                return await send_ui(chat_id, f"{pe('warn')} Pehle message ya image add karo!")
            bc_drafts.pop(uid, None)
            user_states.pop(uid, None)
            await edit_ui(chat_id, msg_id, f"{pe('rocket')} <b>Broadcast started...</b>")
            kb = build_bc_kb(draft["buttons"])
            all_ids = await asyncio.to_thread(lambda: [d["_id"] for d in users_col.find({}, {"_id": 1})])
            sent, failed = 0, 0
            for target_id in all_ids:
                res = await (send_photo_ui(target_id, draft["photo"], draft["text"], kb) if draft["photo"] else send_ui(target_id, draft["text"], kb))
                if res.get("ok"):
                    sent += 1
                else:
                    failed += 1
                await asyncio.sleep(0.05)
            return await send_ui(chat_id, f"{pe('confirm')} <b>Broadcast Done!</b>\n• <b>Sent:</b> <code>{sent}</code>\n• <b>Failed:</b> <code>{failed}</code>")
        if action == "cancel":
            bc_drafts.pop(uid, None)
            user_states.pop(uid, None)
            return await edit_ui(chat_id, msg_id, f"{pe('cancel')} Broadcast cancelled.")

    if data == "tc_cancel":
        user_states.pop(uid, None)
        save_user_session_bg(uid)
        await delete_ui(chat_id, msg_id)
        text = t_u(
            u, "welcome",
            name=plain_name(u.get("name")),
            bal=float(u.get("balance", 0.0)),
            anon_st="ON" if u.get("anonymous") else "OFF",
        )
        await send_media_slot("start.mp4", chat_id, text, main_kb(u))
        return

    if data == "back_main":
        user_states.pop(uid, None)
        save_user_session_bg(uid)
        return await edit_ui(
            chat_id, msg_id,
            t_u(
                u, "welcome",
                name=plain_name(u.get("name")),
                bal=float(u.get("balance", 0.0)),
                anon_st="ON" if u.get("anonymous") else "OFF",
            ),
            main_kb(u),
        )

    if data in ("menu_stars", "menu_premium") or data.startswith("menu_rentals:"):
        if u.get("locked"):
            return await edit_ui(chat_id, msg_id, t_u(u, "locked_msg"), back_kb(u))

    if data == "menu_stars":
        user_states[uid] = {"step": "STARS_QTY"}
        save_user_session_bg(uid)
        return await edit_ui(chat_id, msg_id, t_u(u, "ask_stars_qty"), back_kb(u))

    if data == "menu_premium":
        m_lbl = "мес." if u.get("lang") == "ru" else "months"
        kb = [[btn(f"{m} {m_lbl} - ${PREMIUM_PRICES[m]:.2f}", callback_data=f"prem_plan:{m}:{PREMIUM_PRICES[m]}", style="primary", emoji_key="premium")] for m in (3, 6, 12)]
        kb.append([btn(t_u(u, "btn_back"), callback_data="back_main", emoji_key="back")])
        return await edit_ui(chat_id, msg_id, t_u(u, "ask_prem_plan"), kb)

    if data.startswith("prem_plan:"):
        _, m_str, p_str = data.split(":")
        months, cost = int(m_str), float(p_str)
        user_states[uid] = {"step": "RECIPIENT", "type": "premium", "qty_or_months": months, "cost": cost}
        save_user_session_bg(uid)
        return await edit_ui(chat_id, msg_id, t_u(u, "ask_recipient"), [[btn(t_u(u, "btn_myself"), callback_data="recipient_self", style="success", emoji_key="self")], [btn(t_u(u, "btn_back"), callback_data="menu_premium", emoji_key="back")]])

    if data.startswith("menu_rentals:"):
        cat = data.split(":")[1]
        is_ru = u.get("lang") == "ru"
        if cat == "home":
            kb = [
                [btn("Подарки" if is_ru else "\u2003\u2003Gifts\u2003\u2003", callback_data="menu_rentals:gifts", style="primary", emoji_key="ton")],
                [btn("Юзернеймы" if is_ru else "\u2003Usernames\u2003", callback_data="menu_rentals:usernames", style="primary", emoji_key="self"),
                 btn("Номера" if is_ru else "\u2003Numbers\u2003", callback_data="menu_rentals:numbers", style="primary", emoji_key="info")],
                [btn(t_u(u, "btn_back"), callback_data="back_main", emoji_key="back")],
            ]
            return await edit_ui(chat_id, msg_id, t_u(u, "rentals_home_title"), kb)
        if cat == "gifts":
            return await _show_gift_collections(chat_id, msg_id, u, page=0)
        cat_name = {"usernames": "Юзернеймы", "numbers": "Номера"}.get(cat, cat.title()) if is_ru else cat.title()
        return await _show_rental_listings(chat_id, msg_id, u, category=cat, collection_name=cat_name)

    if data.startswith("gift_col_pg:"):
        return await _show_gift_collections(chat_id, msg_id, u, page=int(data.split(":")[1]))

    if data.startswith("gift_col:"):
        idx = int(data.split(":")[1])
        cols = (rental_cache.get(chat_id) or {}).get("collections") or []
        if idx < 0 or idx >= len(cols):
            return await _show_gift_collections(chat_id, msg_id, u, page=0)
        col = cols[idx]
        return await _show_rental_listings(chat_id, msg_id, u, category="gifts", collection_addr=col.get("address"), collection_name=col.get("name"))

    if data.startswith("rent_cat_all:"):
        return await _show_rental_listings(chat_id, msg_id, u, category="gifts", collection_name=t_u(u, "btn_all_gifts"))

    if data == "rent_next":
        cache = rental_cache.get(chat_id) or {}
        next_cur = cache.get("next_cursor")
        if not next_cur:
            return
        prev_stack = list(cache.get("prev_cursors") or [])
        prev_stack.append(cache.get("cursor"))
        return await _show_rental_listings(chat_id, msg_id, u, category=cache.get("category", "gifts"), collection_addr=cache.get("collection_addr"), collection_name=cache.get("collection_name"), cursor=next_cur, prev_cursors=prev_stack)

    if data == "rent_prev":
        cache = rental_cache.get(chat_id) or {}
        prev_stack = list(cache.get("prev_cursors") or [])
        if not prev_stack:
            return
        prev_cur = prev_stack.pop()
        return await _show_rental_listings(chat_id, msg_id, u, category=cache.get("category", "gifts"), collection_addr=cache.get("collection_addr"), collection_name=cache.get("collection_name"), cursor=prev_cur, prev_cursors=prev_stack)

    if data.startswith("rent_pick:"):
        if u.get("locked"):
            return await edit_ui(chat_id, msg_id, t_u(u, "locked_msg"), back_kb(u))
        idx = int(data.split(":")[1])
        cache = rental_cache.get(chat_id) or {}
        items = cache.get("items") or []
        if idx < 0 or idx >= len(items):
            return await edit_ui(chat_id, msg_id, f"{pe('warn')} Listing expired.", back_kb(u, "menu_rentals:home"))
        item = items[idx]
        addr = item["address"]
        name = str(item.get("name") or addr[:12])
        min_d = max(int(item.get("min_days") or 1), 1)
        max_d = max(int(item.get("max_days") or 30), min_d)
        user_states[uid] = {
            "step": "RENT_DAYS",
            "address": addr,
            "name": name,
            "min_days": min_d,
            "max_days": max_d,
        }
        save_user_session_bg(uid)
        prompt = (
            f"{pe('clock')} <b>{html.escape(name)}</b>\n\n"
            f"Сколько дней арендовать? Введите число (<code>{min_d}</code>–<code>{max_d}</code>):"
            if u.get("lang") == "ru"
            else f"{pe('clock')} <b>{html.escape(name)}</b>\n\n"
                 f"How many days do you want to rent? Enter a number (<code>{min_d}</code>–<code>{max_d}</code>):"
        )
        return await edit_ui(chat_id, msg_id, prompt, back_kb(u, "menu_rentals:home"))

    if data == "my_rentals":
        return await _show_my_rentals(chat_id, msg_id, u, state="active")

    if data == "my_rentals_next":
        cache = rental_cache.get(chat_id) or {}
        return await _show_my_rentals(chat_id, msg_id, u, state=cache.get("my_state", "active"), cursor=cache.get("my_next_cursor"))

    if data.startswith("rent_tc:"):
        rid = int(data.split(":")[1])
        user_states[uid] = {"step": "TONCONNECT_URL", "rental_id": rid}
        save_user_session_bg(uid)
        await send_media_slot("connect.mp4", chat_id, t_u(u, "tonconnect_ask", rid=rid), cancel_tc_kb(u))
        return

    if data.startswith("rent_ext:"):
        if u.get("locked"):
            return await edit_ui(chat_id, msg_id, t_u(u, "locked_msg"), back_kb(u))
        _, rid_s, days_s = data.split(":")
        res = await extend_rental_with_billing(uid, u, int(rid_s), int(days_s), source="Bot")
        if res.get("ok"):
            msg = (
                f"{pe('confirm')} Продлено #{rid_s} (+{days_s}д)! Списано: <code>${res['cost']:.2f}</code>"
                if u.get("lang") == "ru"
                else f"{pe('confirm')} Extended #{rid_s} (+{days_s}d)! Paid: <code>${res['cost']:.2f}</code>"
            )
        else:
            msg = f"{pe('reject')} {html.escape(str(res.get('error')))}"
        return await edit_ui(chat_id, msg_id, msg, back_kb(u, "my_rentals"))

    if data == "recipient_self":
        st = user_states.get(uid)
        if not st or st.get("step") != "RECIPIENT":
            return
        uname = await resolve_self_username(client, fu, u)
        if not uname:
            return await edit_ui(chat_id, msg_id, t_u(u, "no_username"), back_kb(u, "menu_stars" if st.get("type") == "stars" else "menu_premium"))
        pending_orders[uid] = {"type": st["type"], "qty_or_months": st["qty_or_months"], "recipient": uname, "cost": st["cost"], "chat_id": chat_id, "msg_id": msg_id, "processing": False}
        user_states.pop(uid, None)
        save_user_session_bg(uid)
        return await render_order_summary(uid, chat_id, msg_id)

    if data == "order_reject":
        order = pending_orders.pop(uid, None)
        save_user_session_bg(uid)
        inc_stat_bg("cancel_count", 1)
        if order:
            log_target = order.get("recipient") or order.get("name") or order.get("address", "")
            record_order_event_bg(order["type"], "cancelled", uid, log_target, float(order.get("cost", 0.0)))
            notify_owners(f"{pe('cancel')} <b>Order Cancelled</b> • {display_name(u)} (<code>{uid}</code>) • <code>${float(order.get('cost', 0.0)):.2f}</code>")
        return await edit_ui(chat_id, msg_id, t_u(u, "order_rejected"), back_kb(u))

    if data == "order_confirm":
        if u.get("locked"):
            return await edit_ui(chat_id, msg_id, t_u(u, "locked_msg"), back_kb(u))
        async with get_user_lock(uid):
            order = pending_orders.get(uid)
            if not order or order.get("processing"):
                return
            order["processing"] = True
            save_user_session_bg(uid)
            cost = float(order["cost"])
            if cost <= 0 or not await deduct_balance_async(uid, cost):
                order["processing"] = False
                save_user_session_bg(uid)
                return await render_order_summary(uid, chat_id, msg_id)
            await edit_ui(chat_id, msg_id, t_u(u, "processing"))

            if order["type"] == "stars":
                item_plain = f"{order['qty_or_months']} Stars"
                target = order["recipient"]
                log_target = target
                res = await buy_stars_api(target, order["qty_or_months"], reference=f"uid-{uid}")
                stat_ok, stat_fail = "stars_ok", "stars_fail"
            elif order["type"] == "premium":
                item_plain = f"Premium {order['qty_or_months']} Months"
                target = order["recipient"]
                log_target = target
                res = await buy_premium_api(target, order["qty_or_months"], reference=f"uid-{uid}")
                stat_ok, stat_fail = "premium_ok", "premium_fail"
            else:
                item_plain = f"Rental {order['name']} ({order['days']}d)"
                target = order["address"]
                log_target = order.get("name") or target
                provider_cost = float(order.get("provider_cost") or cost)
                res = await create_rental_api(target, order["days"], max_price_usd=provider_cost, reference=f"uid-{uid}")
                stat_ok, stat_fail = "rentals_ok", "rentals_fail"

            pending_orders.pop(uid, None)
            save_user_session_bg(uid)

            if res.get("ok"):
                rem_bal = float((user_cache.get(uid) or u).get("balance", 0.0))
                inc_stat_bg(stat_ok, int(order["qty_or_months"]) if order["type"] == "stars" else 1)
                rid = ((res.get("rental") or {}).get("id"))
                kb = (
                    [[btn(f"Connect TON #{rid}", callback_data=f"rent_tc:{rid}", style="success", emoji_key="ton")],
                     [btn(t_u(u, "btn_back"), callback_data="back_main", emoji_key="back")]]
                    if order["type"] == "rental" and rid
                    else back_kb(u)
                )
                await edit_ui(chat_id, msg_id, t_u(u, "order_success", item=f"<code>{item_plain}</code>", recipient=log_target, cost=cost), kb)
                record_order_event_bg(order["type"], "completed", uid, log_target, cost, extra_id=rid)
                if order["type"] == "rental":
                    send_rental_log(u, log_target, order["days"], build_nft_link_from_name(log_target))
                    notify_owner_tx("Rental Purchased", u, f"<code>{html.escape(str(log_target))}</code> ({order['days']}d)", cost, rem_bal, source="Bot")
                elif order["type"] == "stars":
                    send_order_log(u, f"{order['qty_or_months']} {pe('star')} Stars", cost)
                    notify_owner_tx("Stars Purchased", u, f"<code>{order['qty_or_months']} Stars</code> → <code>@{html.escape(str(log_target))}</code>", cost, rem_bal, source="Bot")
                else:
                    send_order_log(u, f"Premium ({order['qty_or_months']}m)", cost)
                    notify_owner_tx("Premium Purchased", u, f"<code>Premium {order['qty_or_months']} Months</code> → <code>@{html.escape(str(log_target))}</code>", cost, rem_bal, source="Bot")
            else:
                await add_balance_async(uid, cost)
                inc_stat_bg(stat_fail, 1)
                inc_stat_bg("refund_count", 1)
                record_order_event_bg(order["type"], "refunded", uid, log_target, cost, error=str(res.get("error")))
                await edit_ui(chat_id, msg_id, t_u(u, "order_failed", err=html.escape(str(res.get("error", "Unknown error")))), back_kb(u))
                notify_owners(format_owner_error("Order Failed & Refunded", display_name(u), uid, log_target, item_plain, cost, res))
        return

    if data == "menu_wallet":
        return await edit_ui(chat_id, msg_id, t_u(u, "wallet_menu", bal=float(u.get("balance", 0.0))), [[btn(t_u(u, "btn_tonkeeper"), callback_data="dep_ton", style="primary", emoji_key="ton"), btn(t_u(u, "btn_xrocket"), callback_data="dep_xrocket", style="primary", emoji_key="rocket")], [btn(t_u(u, "btn_back"), callback_data="back_main", emoji_key="back")]])
    if data == "dep_ton":
        memo = f"DEP{uid}"
        tk_url = f"https://app.tonkeeper.com/transfer/{urllib.parse.quote(TON_DEPOSIT_ADDRESS)}?text={urllib.parse.quote(memo)}"
        tk_lbl = "Открыть в Tonkeeper" if u.get("lang") == "ru" else "\u2003Open in Tonkeeper\u2003"
        kb = [[btn(tk_lbl, url=tk_url, style="success", emoji_key="ton")], [btn(t_u(u, "btn_back"), callback_data="menu_wallet", emoji_key="back")]]
        return await edit_ui(chat_id, msg_id, t_u(u, "ton_deposit", addr=TON_DEPOSIT_ADDRESS, memo=memo), kb)
    if data == "dep_xrocket":
        user_states[uid] = {"step": "XROCKET_AMT"}
        save_user_session_bg(uid)
        return await edit_ui(chat_id, msg_id, t_u(u, "xrocket_ask"), back_kb(u, "menu_wallet"))
    if data == "menu_lang":
        curr = u.get("lang", "en")
        return await edit_ui(chat_id, msg_id, t_u(u, "lang_menu"), [[btn("English", callback_data="set_lang:en", style="success" if curr == "en" else "primary", emoji_key="en"), btn("Русский", callback_data="set_lang:ru", style="success" if curr == "ru" else "primary", emoji_key="ru")], [btn(t_u(u, "btn_back"), callback_data="back_main", emoji_key="back")]])
    if data.startswith("set_lang:"):
        lang = data.split(":")[1]
        await set_user_fields_async(uid, {"lang": lang})
        u["lang"] = lang
        return await edit_ui(chat_id, msg_id, t_u(u, "lang_saved"), back_kb(u))
    if data == "menu_support":
        user_states[uid] = {"step": "SUPPORT_MSG"}
        save_user_session_bg(uid)
        return await edit_ui(chat_id, msg_id, t_u(u, "support_ask"), back_kb(u))
    if data.startswith("reply_ticket:") and uid in OWNER_IDS:
        user_states[uid] = {"step": "OWNER_REPLY_TICKET", "target_uid": int(data.split(":")[1])}
        save_user_session_bg(uid)
        return await send_ui(chat_id, f"{pe('support')} Send reply:")
    if data == "menu_donate":
        user_states[uid] = {"step": "DONATE_AMT"}
        save_user_session_bg(uid)
        return await edit_ui(chat_id, msg_id, t_u(u, "donate_ask", bal=float(u.get("balance", 0.0))), back_kb(u))
    if data.startswith("donate_go:"):
        amt = float(data.split(":")[1])
        if not await deduct_balance_async(uid, amt):
            return await edit_ui(chat_id, msg_id, t_u(u, "donate_low", bal=float(u.get("balance", 0.0))), back_kb(u))
        rem_bal = float((user_cache.get(uid) or u).get("balance", 0.0))
        notify_owner_tx("Donation Received", u, "Bot Donation", amt, rem_bal, source="Bot")
        return await edit_ui(chat_id, msg_id, t_u(u, "donate_done", amt=amt), back_kb(u))
    if data == "menu_settings":
        return await edit_ui(chat_id, msg_id, t_u(u, "settings_menu", anon_st="ON" if u.get("anonymous") else "OFF"), settings_kb(u))
    if data == "toggle_anon":
        new_val = not bool(u.get("anonymous"))
        await set_user_fields_async(uid, {"anonymous": new_val})
        u["anonymous"] = new_val
        return await edit_ui(chat_id, msg_id, t_u(u, "settings_menu", anon_st="ON" if new_val else "OFF"), settings_kb(u))
    if data == "set_rain":
        return await edit_ui(chat_id, msg_id, t_u(u, "rain_settings", mins=u.get("rain_activity_min", 10), blocked_cnt=len(u.get("rain_blocked", []))), rain_settings_kb(u))
    if data == "rain_act":
        return await edit_ui(chat_id, msg_id, t_u(u, "rain_act_pick"), rain_act_kb(u))
    if data.startswith("set_act:"):
        mins = int(data.split(":")[1])
        await set_user_fields_async(uid, {"rain_activity_min": mins})
        u["rain_activity_min"] = mins
        return await edit_ui(chat_id, msg_id, t_u(u, "rain_settings", mins=mins, blocked_cnt=len(u.get("rain_blocked", []))), rain_settings_kb(u))
    if data == "rain_block":
        user_states[uid] = {"step": "RAIN_BLOCK_USER"}
        save_user_session_bg(uid)
        return await edit_ui(chat_id, msg_id, t_u(u, "rain_block_ask"), back_kb(u, "set_rain"))


async def text_handler(client, message: Message):
    fu = message.from_user
    if not fu:
        return
    uid = fu.id

    # Ignore rapid-fire duplicate messages while the first one is being processed
    if uid in _busy_inputs:
        return

    if MAINTENANCE_MODE and uid not in OWNER_IDS:
        u = await get_user_async(uid, fu.first_name, extract_username_from_obj(fu))
        return await send_ui(message.chat.id, t_u(u, "maintenance_msg"))

    st = user_states.get(uid)
    if not st:
        return

    _busy_inputs.add(uid)
    try:
        step = st["step"]

        # --- BROADCAST INPUTS ---
        if uid in OWNER_IDS and step in ("BC_TEXT", "BC_IMAGE", "BC_BUTTONS"):
            draft = bc_drafts.setdefault(uid, {"text": None, "photo": None, "buttons": []})
            if step == "BC_IMAGE" and message.photo:
                draft["photo"] = message.photo.file_id
                user_states.pop(uid, None)
                return await send_ui(message.chat.id, f"{pe('confirm')} Image saved!", bc_panel_kb())
            if step == "BC_TEXT" and message.text:
                draft["text"] = message.text.html
                user_states.pop(uid, None)
                return await send_ui(message.chat.id, f"{pe('confirm')} Message saved!", bc_panel_kb())
            if step == "BC_BUTTONS" and message.text:
                btns = []
                for line in message.text.splitlines():
                    if "-" in line:
                        label, url = [x.strip() for x in line.split("-", 1)]
                        if label and url.startswith(("http://", "https://")):
                            btns.append({"text": label, "url": url})
                draft["buttons"] = btns
                user_states.pop(uid, None)
                return await send_ui(message.chat.id, f"{pe('confirm')} {len(btns)} button(s) saved!", bc_panel_kb())
            return

        if not message.text:
            return
        u = await get_user_async(uid, fu.first_name, extract_username_from_obj(fu))
        txt = message.text.strip()

        if step == "TONCONNECT_URL":
            rid = int(st["rental_id"])
            user_states.pop(uid, None)
            save_user_session_bg(uid)
            if not txt.startswith("tc://"):
                return await send_ui(message.chat.id, t_u(u, "tonconnect_invalid"), cancel_tc_kb(u))
            res = await tonconnect_rental_api(rid, txt)
            if res.get("ok"):
                d = res.get("data") or {}
                detail = html.escape(str(d.get("detail") or "OK"))
                caption = t_u(u, "tonconnect_ok", rid=rid, connected=d.get("connected", True), detail=detail)
                await send_media_slot("connectapr.mp4", message.chat.id, caption, back_kb(u, "my_rentals"))
                return
            await send_ui(message.chat.id, t_u(u, "tonconnect_fail", err=html.escape(str(res.get("error") or "Request failed"))), cancel_tc_kb(u))
            return

        if step == "RENT_DAYS":
            min_d = int(st.get("min_days", 1))
            max_d = int(st.get("max_days", 30))
            if not txt.isdigit() or not (min_d <= int(txt) <= max_d):
                err_txt = (
                    f"{pe('warn')} Введите число от <code>{min_d}</code> до <code>{max_d}</code>:"
                    if u.get("lang") == "ru"
                    else f"{pe('warn')} Enter a valid number of days between <code>{min_d}</code> and <code>{max_d}</code>:"
                )
                return await send_ui(message.chat.id, err_txt, back_kb(u, "menu_rentals:home"))
            days = int(txt)
            addr = st["address"]
            name = st["name"]
            # Pop immediately before any network await so extra messages are never picked up
            user_states.pop(uid, None)
            save_user_session_bg(uid)
            q_res = await get_rental_quote_api(addr, days, kind="rent")
            if not q_res.get("ok"):
                return await send_ui(message.chat.id, f"{pe('reject')} Quote error: <code>{html.escape(str(q_res.get('error')))}</code>", back_kb(u, "menu_rentals:home"))
            quote = (q_res.get("data") or {}).get("quote") or {}
            raw_usd = quote.get("total_usd") or quote.get("price_usd")
            if raw_usd is None and quote.get("total_ton") is not None:
                raw_usd = float(quote["total_ton"]) * (await fetch_ton_usd_rate())
            provider_cost = float(raw_usd or 0.0)
            if provider_cost <= 0:
                return await send_ui(message.chat.id, f"{pe('reject')} Invalid quote price. Try again.", back_kb(u, "menu_rentals:home"))
            cost = apply_rental_markup(provider_cost)
            pending_orders[uid] = {
                "type": "rental",
                "address": addr,
                "name": quote.get("name") or name,
                "days": days,
                "cost": cost,
                "provider_cost": provider_cost,
                "chat_id": message.chat.id,
                "msg_id": None,
                "processing": False,
            }
            save_user_session_bg(uid)
            return await render_order_summary(uid, message.chat.id)

        if step == "STARS_QTY":
            if not txt.isdigit() or not (50 <= int(txt) <= 1000000):
                return await send_ui(message.chat.id, t_u(u, "invalid_stars"), back_kb(u))
            qty = int(txt)
            cost = round((qty / 50.0) * PRICE_PER_50_STARS, 2)
            user_states[uid] = {"step": "RECIPIENT", "type": "stars", "qty_or_months": qty, "cost": cost}
            save_user_session_bg(uid)
            return await send_ui(message.chat.id, t_u(u, "ask_recipient"), [[btn(t_u(u, "btn_myself"), callback_data="recipient_self", style="success", emoji_key="self")], [btn(t_u(u, "btn_back"), callback_data="menu_stars", emoji_key="back")]])

        if step == "RECIPIENT":
            uname = txt.lstrip("@").split("/")[-1].strip()
            if not uname or " " in uname:
                return await send_ui(message.chat.id, t_u(u, "no_username"), back_kb(u))
            rec_res = await check_recipient(uname, kind=st["type"])
            if not rec_res.get("ok"):
                return await send_ui(message.chat.id, f"{pe('warn')} <code>{html.escape(str(rec_res.get('error')))}</code>", back_kb(u))
            pending_orders[uid] = {"type": st["type"], "qty_or_months": st["qty_or_months"], "recipient": uname, "cost": st["cost"], "chat_id": message.chat.id, "msg_id": None, "processing": False}
            user_states.pop(uid, None)
            save_user_session_bg(uid)
            return await render_order_summary(uid, message.chat.id)

        if step == "DONATE_AMT":
            try:
                amt = round(float(txt), 2)
                assert amt > 0
            except Exception:
                return await send_ui(message.chat.id, t_u(u, "donate_ask", bal=float(u.get("balance", 0.0))), back_kb(u))
            user_states.pop(uid, None)
            save_user_session_bg(uid)
            bal = float(u.get("balance", 0.0))
            if bal + 1e-6 < amt:
                return await send_ui(message.chat.id, t_u(u, "donate_low", bal=bal), back_kb(u))
            return await send_ui(message.chat.id, t_u(u, "donate_confirm", amt=amt, bal=bal), [[btn(t_u(u, "btn_donate"), callback_data=f"donate_go:{amt}", style="success", emoji_key="donate"), btn(t_u(u, "btn_back"), callback_data="back_main", emoji_key="back")]])

        if step == "SUPPORT_MSG":
            user_states.pop(uid, None)
            save_user_session_bg(uid)
            notify_owners(f"{pe('support')} <b>Ticket</b> from {plain_name(u.get('name'))} (<code>{uid}</code>):\n{html.escape(txt)}", [[btn("Reply", callback_data=f"reply_ticket:{uid}", style="primary", emoji_key="support")]])
            return await send_ui(message.chat.id, t_u(u, "support_sent"), back_kb(u))

        if step == "OWNER_REPLY_TICKET" and uid in OWNER_IDS:
            user_states.pop(uid, None)
            save_user_session_bg(uid)
            await send_ui(st["target_uid"], f"{pe('support')} <b>Support Reply:</b>\n\n{html.escape(txt)}")
            return await send_ui(message.chat.id, f"{pe('confirm')} Sent.")

        if step == "RAIN_BLOCK_USER":
            uname = txt.lstrip("@").strip().lower()
            asyncio.create_task(asyncio.to_thread(users_col.update_one, {"_id": uid}, {"$addToSet": {"rain_blocked": uname}}))
            user_states.pop(uid, None)
            save_user_session_bg(uid)
            return await send_ui(message.chat.id, t_u(u, "rain_blocked", u=uname), back_kb(u, "set_rain"))

        if step == "XROCKET_AMT":
            if not XROCKET_API_KEY or XROCKET_API_KEY.startswith("YAHAN_"):
                user_states.pop(uid, None)
                save_user_session_bg(uid)
                return await send_ui(message.chat.id, f"{pe('warn')} xRocket API key not configured.", back_kb(u, "menu_wallet"))
            if not re.fullmatch(r"\d+(?:[.,]\d{1,2})?", txt):
                return await send_ui(message.chat.id, t_u(u, "xrocket_invalid_num"), back_kb(u, "menu_wallet"))
            amt = round(float(txt.replace(",", ".")), 2)
            if amt < MIN_DEPOSIT_USD or amt > 5000:
                return await send_ui(message.chat.id, f"{pe('warn')} Minimum deposit is <code>${MIN_DEPOSIT_USD:.2f}</code> (max <code>$5,000</code>).", back_kb(u, "menu_wallet"))
            user_states.pop(uid, None)
            save_user_session_bg(uid)
            try:
                net_usd = round(amt * (1.0 - DEPOSIT_FEE_PERCENT / 100.0), 2)
                session = await get_http_session()
                headers = {
                    "Authorization": f"Bearer {XROCKET_API_KEY}",
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                }
                payload = {
                    "priceAmount": str(amt),
                    "priceCurrency": "USDT",
                    "payCurrencies": ["USDT"],
                    "description": f"Deposit for Smug Market ({uid})",
                }
                async with session.post(f"{XROCKET_BASE_URL}/invoices", headers=headers, json=payload, timeout=aiohttp.ClientTimeout(total=15)) as r:
                    res = await r.json()
                    inv_id = str(res.get("id") or res.get("data", {}).get("id") or "")
                    links = res.get("links") or {}
                    inv_link = links.get("telegramBotLink") or links.get("webLink") or res.get("link") or res.get("payUrl") or ""
                    if r.status in (200, 201) and inv_id and inv_link:
                        await asyncio.to_thread(xrocket_inv_col.insert_one, {"_id": inv_id, "uid": uid, "amount": amt, "status": "active", "ts": time.time()})
                        return await send_ui(
                            message.chat.id,
                            f"{pe('rocket')} <b>xRocket Deposit Invoice</b>\n\n"
                            f"• <b>Pay Amount:</b> <code>${amt:.2f} USDT</code>\n"
                            f"• <b>Fee ({int(DEPOSIT_FEE_PERCENT)}%):</b> <code>${amt - net_usd:.2f}</code>\n"
                            f"• <b>You Receive:</b> <code>${net_usd:.2f}</code>\n\n"
                            f"Tap <b>Pay</b> below to complete your deposit:",
                            [[btn(f"Pay ${amt:.2f}", url=inv_link, style="success", emoji_key="rocket")],
                             [btn(t_u(u, "btn_back"), callback_data="menu_wallet", emoji_key="back")]],
                        )
                    return await send_ui(message.chat.id, f"{pe('reject')} xRocket Error: <code>{html.escape(str(res))}</code>", back_kb(u, "menu_wallet"))
            except Exception as e:
                return await send_ui(message.chat.id, f"{pe('reject')} xRocket Error: <code>{html.escape(str(e))}</code>", back_kb(u, "menu_wallet"))
    finally:
        _busy_inputs.discard(uid)


bot.add_handler(MessageHandler(maintenance_cmd, filters.command("maintenance") & filters.user(OWNER_IDS)))
bot.add_handler(MessageHandler(start_cmd, filters.command("start") & filters.private))
bot.add_handler(MessageHandler(stats_cmd, filters.command("stats") & filters.user(OWNER_IDS)))
bot.add_handler(MessageHandler(lock_cmd, filters.command("lock") & filters.user(OWNER_IDS)))
bot.add_handler(MessageHandler(unlock_cmd, filters.command("unlock") & filters.user(OWNER_IDS)))
bot.add_handler(MessageHandler(broadcast_cmd, filters.command("broadcast") & filters.user(OWNER_IDS)))
bot.add_handler(MessageHandler(checkorder_cmd, filters.command("checkorder") & filters.user(OWNER_IDS)))
bot.add_handler(MessageHandler(refunds_cmd, filters.command("refunds") & filters.user(OWNER_IDS)))
bot.add_handler(MessageHandler(setbal_cmd, filters.command("setbal") & filters.user(OWNER_IDS)))
bot.add_handler(MessageHandler(apicheck_cmd, filters.command("apicheck") & filters.user(OWNER_IDS)))
bot.add_handler(MessageHandler(rentals_cmd, filters.command("rentals") & filters.user(OWNER_IDS)))
bot.add_handler(MessageHandler(download_media_cmd, filters.command("download") & filters.user(OWNER_IDS)))
bot.add_handler(MessageHandler(on_group_add, filters.new_chat_members))
bot.add_handler(MessageHandler(track_group_activity, filters.group), group=1)
bot.add_handler(MessageHandler(rain_cmd, filters.command("rain") & filters.group))
bot.add_handler(MessageHandler(chatlb_cmd, filters.command("chatlb") & filters.group))
bot.add_handler(InlineQueryHandler(inline_query_handler))
bot.add_handler(CallbackQueryHandler(cb_handler))
bot.add_handler(MessageHandler(
    text_handler,
    filters.private & (filters.text | filters.photo) & ~filters.command(["start", "maintenance", "stats", "lock", "unlock", "broadcast", "checkorder", "refunds", "setbal", "apicheck", "rentals", "download"]),
))


async def main():
    global BOT_USERNAME
    try:
        await asyncio.to_thread(mongo_client.admin.command, "ping")
        print("MongoDB Connected OK!")
    except Exception as e:
        print(f"MongoDB ERROR: {e}")

    await load_user_sessions_mongo()
    await get_http_session()
    await start_web_server()
    await bot.start()
    try:
        await bot.set_bot_commands([
            BotCommand("start", "Open Smug Market"),
            BotCommand("rain", "Start Stars Rain (Group)"),
            BotCommand("chatlb", "Chat Rain Leaderboard (Group)")
        ])
    except Exception:
        pass

    me = await bot.get_me()
    BOT_USERNAME = me.username or BOT_USERNAME
    asyncio.create_task(log_worker())
    asyncio.create_task(provider_health_watcher())
    asyncio.create_task(ton_deposit_watcher())
    asyncio.create_task(xrocket_deposit_watcher())
    print(f"Bot Started: @{BOT_USERNAME}")
    await idle()
    if http_session and not http_session.closed:
        await http_session.close()
    await bot.stop()


if __name__ == "__main__":
    loop.run_until_complete(main())
