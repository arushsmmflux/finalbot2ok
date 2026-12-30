import asyncio
import json
import logging
import os
import random
import string
from datetime import datetime
from io import BytesIO
from typing import Any, Dict, List, Optional
from urllib.parse import quote

import aiohttp
import aiosqlite
import pytz
import qrcode
from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError, TelegramRetryAfter
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    BufferedInputFile,
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InputMediaVideo,
    Message,
)
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("telegram_plans_bot")

# ==============================================================================
# SANS FONT HELPER
# ==============================================================================
_SANS_MAP: Dict[str, str] = {}
for _i, _ch in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ"):
    _SANS_MAP[_ch] = chr(0x1D5A0 + _i)
for _i, _ch in enumerate("abcdefghijklmnopqrstuvwxyz"):
    _SANS_MAP[_ch] = chr(0x1D5BA + _i)
for _i, _ch in enumerate("0123456789"):
    _SANS_MAP[_ch] = chr(0x1D7E2 + _i)


def sans(text: str) -> str:
    """Convert ASCII letters and digits to Unicode sans-serif font."""
    return "".join(_SANS_MAP.get(ch, ch) for ch in text)


# ==============================================================================
# CONFIGURATION
# ==============================================================================
BOT_TOKEN = os.getenv("BOT_TOKEN", "9138108966:AAEupKSjreOhczjvVpvkTAvFQJisRpV_OPg")
ADMIN_IDS: List[int] = [
    int(x.strip())
    for x in os.getenv("ADMIN_IDS", "9134631199").split(",")
    if x.strip().isdigit()
]
PROMO_CHANNEL_ID: Optional[int] = (
    int(os.getenv("PROMO_CHANNEL_ID", "0"))
    if os.getenv("PROMO_CHANNEL_ID", "0").lstrip("-").isdigit() and int(os.getenv("PROMO_CHANNEL_ID", "0")) != 0
    else None
)

START_IMAGE_URL = os.getenv("START_IMAGE_URL", "https://ibb.co/7JhY9C8y")
SUPPORT_LINK = os.getenv("SUPPORT_LINK", "https://t.me/aineeherex")
PROOF_LINK = os.getenv("PROOF_LINK", "https://t.me/proofbyainee")
REVIEWS_LINK = os.getenv("REVIEWS_LINK", "https://t.me/+YourReviewsChannelLink")
DEFAULT_MORE_DEMO_LINK = os.getenv("MORE_DEMO_LINK", "https://t.me/+YourMoreDemoChannelLink")
PLAN_12_DEMO_LINK = os.getenv("PLAN_12_DEMO_LINK", "https://t.me/+YourPlan12DemoChannelLink")

DEFAULT_UPI_ID = os.getenv("DEFAULT_UPI_ID", "xyler@ptyes")
DEFAULT_PAYEE_NAME = os.getenv("DEFAULT_PAYEE_NAME", "Premium Access")

DB_PATH = os.getenv("DB_PATH", "bot_data.db")
IST = pytz.timezone("Asia/Kolkata")

STYLE_RED = "danger"
STYLE_GREEN = "success"
STYLE_BLUE = "primary"


def btn(
    text: str,
    callback_data: Optional[str] = None,
    url: Optional[str] = None,
    style: Optional[str] = None,
) -> InlineKeyboardButton:
    kwargs: Dict[str, Any] = {"text": sans(text)}
    if url:
        kwargs["url"] = url
    elif callback_data is not None:
        kwargs["callback_data"] = callback_data
    if style:
        kwargs["style"] = style
    try:
        return InlineKeyboardButton(**kwargs)
    except TypeError:
        kwargs.pop("style", None)
        return InlineKeyboardButton(**kwargs)


# ==============================================================================
# 12 PLANS DICTIONARY (EXACT STRUCTURE)
# ==============================================================================
PLANS: Dict[int, Dict[str, Any]] = {
    1: {
        "name": "𝙞𝙣𝙨𝙩𝙖𝙜𝙧𝙖𝙢 𝙫𝙞𝙧𝙖𝙡 🥵",
        "price": 50,
        "video_count": "50,000+",
        "image": "https://i.ibb.co/Fb6S1mYg/course1.jpg",
        "videos": [
            "https://videotourl.com/videos/1791607740001-dfef0130-88bb-4ca0-948d-b857ba8fc867.mp4",
            "https://videotourl.com/videos/1791607674607-203922d8-e261-4085-90fc-4be2fd62a6fb.mp4",
            "https://videotourl.com/videos/1797073375527-df676a48-e54b-409c-a2be-2f14ee57f9c4.mp4",
            "https://videotourl.com/videos/1797073823177-bbcfce7f-23ac-44a2-82d4-25fa2088c4b0.mp4",
            "https://videotourl.com/videos/1797079253672-26ca6d93-b667-4b88-815b-250572a2a605.mp4",
            "https://videotourl.com/videos/1791607553470-a87b7709-29e5-449b-89d2-49ce97c8e367.mp4",
            "https://videotourl.com/videos/1797073658336-0cb7b437-a060-4f85-9425-7e5b7ef8e47c.mp4",
            "https://videotourl.com/videos/1791607607288-b1cc3341-7d49-473e-8544-840992806dab.mp4",
            "https://videotourl.com/videos/1791607617748-9c8da0dd-313e-4a4d-862b-7ccf034383b7.mp4",
        ],
        "channel_link": "https://t.me/+YourChannelLink1",
    },
    2: {
        "name": "𝙢𝙤𝙢 𝙖𝙣𝙙 𝙨𝙤𝙣 ❤️😘",
        "price": 60,
        "video_count": "45,000+",
        "image": "https://ibb.co/ZRqKVvRQ",
        "videos": [
            "https://videotourl.com/videos/1797065780157-a6edb91d-3bb8-4455-8138-eb7bb36b1849.mp4",
             "https://videotourl.com/videos/1791609530271-d1845e11-78bd-4465-a0e3-3e0dd57fb424.mp4",
            "https://videotourl.com/videos/1791610410648-c50ab2d2-b1b2-4998-8f5f-43a5f719b603.mp4",
            "https://videotourl.com/videos/1797069657321-7dacd4a7-de17-45d6-b023-f48cb568c318.mp4",
            "https://videotourl.com/videos/1797073443450-0989ec51-f4ee-4b08-94eb-38d80c74abf7.mp4",
            "https://videotourl.com/videos/1791609652325-1646ca32-e73f-4a5a-9874-a0f4e401c6bb.mp4",
            "https://videotourl.com/videos/1791609624603-358124e2-dbc4-43b2-9772-e18c1df57397.mp4",
            "https://videotourl.com/videos/1791609569957-a7ce2e8a-e185-4dc6-893c-298a2d9c1b4c.mp4",
        ],
        "channel_link": "https://t.me/+YourChannelLink2",
    },
    3: {
        "name": "𝙘𝙝𝙞𝙡𝙙 𝙥𝙖𝙘𝙠 ( 𝙣𝙚𝙬 ) 💗🔥",
        "price": 70,
        "video_count": "70,000+",
        "image": "https://ibb.co/21H7BGM2",
        "videos": [
            "https://videotourl.com/videos/1797072886056-655fc9ad-3888-47b7-a51f-ed20bc7910cd.mp4",
            "https://videotourl.com/videos/1791598226633-9d219b40-bf0b-4774-b493-6449c47d5ef1.mp4",
            "https://videotourl.com/videos/1797073770132-96636ff1-5ca4-4a8d-8662-4d2b39fa96a8.mp4",
            "https://videotourl.com/videos/1791598035486-79178a34-a631-49d2-870e-ff3425f1c058.mp4",
            "https://videotourl.com/videos/1791611314862-1e0e5b81-0a04-436a-9749-4f5e9115404f.mp4",
            "https://videotourl.com/videos/1791598059935-f6722923-e315-4b97-aaeb-e7b0af379f2b.mp4",
            "https://videotourl.com/videos/1797074119418-57b72a68-2fc6-4b4d-8389-3a81618d3dde.mp4",
            "https://videotourl.com/videos/1791598126801-a117ace0-e399-46e6-b697-0d3da6efeedd.mp4",
            "https://videotourl.com/videos/1791598104865-7bca6c3f-db24-465d-9688-d153131af1e5.mp4",
            "https://videotourl.com/videos/1791598207010-15f8101c-d87e-4e83-bd6a-43a333204662.mp4",
        ],
        "channel_link": "https://t.me/+YourChannelLink3",
    },
    4: {
        "name": "𝙝𝙤𝙩 𝙗𝙝𝙖𝙗𝙝𝙞 🥵💦",
        "price": 60,
        "video_count": "40,000+",
        "image": "https://ibb.co/N6wzXDHw",
        "videos": [
             "https://videotourl.com/videos/1791611037316-4db456f2-f82c-4468-9f48-381341ed6e55.mp4",
            "https://videotourl.com/videos/1797065278369-22f84b2b-88fa-4003-b65d-43f44c0f2619.mp4",
            "https://videotourl.com/videos/1791611085614-c863517b-d989-4d6f-b6ef-d23db0b73f5a.mp4",
            "https://videotourl.com/videos/1797079230347-02753ad4-d5f6-424b-9a8f-264e80025c7f.mp4",
            "https://videotourl.com/videos/1797079431027-528252c0-efce-4ced-86b5-dce58a441b80.mp4",
            "https://videotourl.com/videos/1791611220352-ba6538bc-4db1-401e-81f7-88c53824e27f.mp4",
            "https://videotourl.com/videos/1797065934680-91002cc5-9e58-4348-bb97-e00906273a18.mp4",
            "https://videotourl.com/videos/1791609479203-02acf86c-6132-4bc2-8041-9f43ab529748.mp4",
            "https://videotourl.com/videos/1791611168222-86d679dd-8a24-46fb-8b06-d59cc97e84c2.mp4",
            "https://videotourl.com/videos/1791611005214-c25159ac-d514-4eff-8061-a25465ff6eba.mp4",
        ],
        "channel_link": "https://t.me/+YourChannelLink4",
    },
    5: {
        "name": "𝙗𝙖𝙖𝙥 𝙖𝙪𝙧 𝙗𝙚𝙩𝙞 🔥👀",
        "price": 45,
        "video_count": "30,000+",
        "image": "https://ibb.co/5X0hc5dd",
        "videos": [
            "https://videotourl.com/videos/1797073095312-bd67ecae-afe8-4d37-81e0-7c1630476751.mp4",
            "https://videotourl.com/videos/1797074021752-494bb199-6cd6-4066-8655-7f1904db63ec.mp4",
            "https://videotourl.com/videos/1797079130195-c98fb2b1-8cda-4b39-ac62-31b2063df41e.mp4",
           "https://videotourl.com/videos/1791609855846-9b6bac98-1fcf-4d60-b612-3e5abaf6be7e.mp4",
            "https://videotourl.com/videos/1791614058029-1220e2df-44c4-467d-bbd7-755af32ada0c.mp4",
        ],
        "channel_link": "https://t.me/+YourChannelLink5",
    },
    6: {
        "name": "𝙗𝙝𝙖𝙞 𝙗𝙚𝙝𝙖𝙣🥵❤️",
        "price": 50,
        "video_count": "56,000+",
        "image": "https://ibb.co/9kKCd6ZF",
        "videos": [
             "https://videotourl.com/videos/1791611423923-36dbbbf3-84c1-4754-a7e4-dc05798eaa03.mp4",
            "https://videotourl.com/videos/1791611350514-052fe889-5ac7-4446-91ef-2f928070e131.mp4",
            "https://videotourl.com/videos/1791609591492-b5b0f616-27c5-436f-9aa9-e70720337677.mp4",
            "https://videotourl.com/videos/1797079576257-f27f5119-a1e0-43f0-b64d-31f670da4d4d.mp4",
            "https://videotourl.com/videos/1791609952353-7ee9382f-6db6-4c43-86ed-c8f418a3282c.mp4",
            "https://videotourl.com/videos/1791609450717-98fd3d4d-533c-46fc-a290-9f9f937b6721.mp4",
        ],
        "channel_link": "https://t.me/+YourChannelLink6",
    },
    7: {
        "name": "𝙜𝙞𝙧𝙡𝙨 𝙬𝙞𝙩𝙝 𝙖𝙣𝙞𝙢𝙖𝙡𝙨 🔥❤️",
        "price": 50,
        "video_count": "67,000+",
        "image": "https://ibb.co/WNP6gCzD",
        "videos": [
             "https://videotourl.com/videos/1791611713436-2f106a4b-9ee1-4d9b-8e06-c30a0fe309e7.mp4",
            "https://videotourl.com/videos/1791611779829-f05b75a9-65c7-441d-ad89-5d5f15301b01.mp4",
        ],
        "channel_link": "https://t.me/+YourChannelLink7",
    },
    8: {
        "name": "𝙧@𝙥𝙚 𝙫𝙞𝙙𝙚𝙤𝙨 ( 𝙣𝙚𝙬 ) 💗💦",
        "price": 75,
        "video_count": "18,000+",
        "image": "https://ibb.co/QF2v05qK",
        "videos": [
            "https://videotourl.com/videos/1791598317965-12b2368c-6035-4e43-b708-df28bcd246b6.mp4",
            "https://videotourl.com/videos/1791609986226-0b727823-bf05-42b7-80e8-c949f04b95ab.mp4",
            "https://videotourl.com/videos/1791598333066-6d6fc74f-945c-4641-99d1-d862e59790d4.mp4",
            "https://videotourl.com/videos/1797079642038-3b33a3c9-5e27-43c9-a15c-0e935057a700.mp4",
            "https://videotourl.com/videos/1797080447856-b51ae3cc-26b2-4e54-a761-6de29f6f95d9.mp4",
            "https://videotourl.com/videos/1791598348006-882fbe39-db59-4bb7-8636-1c2645fb93c0.mp4",
            "https://videotourl.com/videos/1791611260635-789f7a13-25cd-4204-8ffc-455168319040.mp4",
            "https://videotourl.com/videos/1791598360862-d0ddd962-c4e7-4c98-a860-d360bf6779f8.mp4",
            "https://videotourl.com/videos/1797080513202-f54a6064-4094-475f-a093-d589c2b6fd3d.mp4",
            "https://videotourl.com/videos/1791598382840-4245fa8e-38f8-4737-8bb9-a2b8641a3d0f.mp4",
            "https://videotourl.com/videos/1797080728602-322077a1-5bb0-4136-9a19-f80ecda34024.mp4"
        ],
        "channel_link": "https://t.me/+YourChannelLink8",
    },
    9: {
        "name": "2 𝙡𝙖𝙠𝙝 𝙢𝙞𝙭 𝙘𝙤𝙣𝙩𝙚𝙣𝙩 ❤️🥵",
        "price": 90,
        "video_count": "70,000+",
        "image": "https://ibb.co/zVvdkf09",
        "videos": [
           "https://videotourl.com/videos/1791611593469-187437c5-8f84-41c6-afa1-3d61feb9ff72.mp4",
            "https://videotourl.com/videos/1791611552865-c2cf6f7d-1544-4c34-9bdb-5e5fb2092584.mp4",
        ],
        "channel_link": "https://t.me/+YourChannelLink9",
    },
    10: {
        "name": "𝘼𝙉𝙔 4 𝙋𝘼𝘾𝙆 𝙄𝙉 120 ❤️🔥",
        "price": 120,
        "video_count": "4 Packs Included",
        "image": "https://ibb.co/placeholder_plan_10",
        "videos": [],
        "channel_link": "https://t.me/+YourChannelLink10",
    },
    11: {
        "name": "𝙙𝙚𝙨𝙞 𝙢𝙢𝙨 𝙞𝙣𝙙𝙞𝙖𝙣 💗🔥",
        "price": 70,
        "video_count": "68,000+",
        "image": "https://ibb.co/xZSmNhw",
        "videos": [
            "https://videotourl.com/videos/1796974526154-77e8cbc2-3701-4aee-bcb2-a5d888b445a0.mp4",
            "https://videotourl.com/videos/1796975247581-6e34a579-dd8d-4f16-8640-4fe4fe0bba39.mp4",
            "https://videotourl.com/videos/1796975338083-d5f50770-23d4-4a40-9321-be0ddc3d4ee5.mp4",
            "https://videotourl.com/videos/1797073697260-da8b9b44-616c-4f7d-84e6-dc7d9145b01b.mp4",
            "https://videotourl.com/videos/1796975508535-00446156-5c6a-4169-9a44-abc67bff37dc.mp4",
            "https://www.image2url.com/r2/default/videos/1796975576372-986a6bbe-9afb-44f8-988b-6792cc02bc55.mp4",
            "https://videotourl.com/videos/1796975615145-bf4dc012-99dc-4678-832e-1ef9e05dd9c3.mp4",
        ],
        "channel_link": "https://t.me/+YourChannelLink13",
    },
    12: {
        "name": "𝙇𝙄𝙁𝙀𝙏𝙄𝙈𝙀 𝘼𝙇𝙇 𝙈𝙀𝙂𝘼 𝙋𝘼𝘾𝙆🔥",
        "price": 299,
        "video_count": "1,00,000+",
        "image": START_IMAGE_URL,
        "videos": [],
        "channel_link": "https://t.me/+YourChannelLink12",
    },
}


# ==============================================================================
# FSM STATES
# ==============================================================================
class UserStates(StatesGroup):
    waiting_payment_screenshot = State()


class AdminStates(StatesGroup):
    waiting_upi_id = State()
    waiting_broadcast = State()
    waiting_run_message = State()
    waiting_more_demo_link = State()


# ==============================================================================
# AUTO-DELETE OLD BOT MESSAGES TRACKER (CAPPED FOR 1GB RAM)
# ==============================================================================
CHAT_MSG_HISTORY: Dict[int, List[int]] = {}
MAX_TRACKED_MSGS = 20
MAX_TRACKED_CHATS = 1000


async def track_and_replace(bot: Bot, chat_id: int, new_msg_ids: List[int], keep_last: int = 0) -> None:
    history = CHAT_MSG_HISTORY.get(chat_id, [])
    to_delete = history[:-keep_last] if keep_last > 0 else history
    for mid in to_delete:
        try:
            await bot.delete_message(chat_id=chat_id, message_id=mid)
        except Exception:
            pass
    remaining = history[-keep_last:] if keep_last > 0 else []
    CHAT_MSG_HISTORY[chat_id] = (remaining + new_msg_ids)[-MAX_TRACKED_MSGS:]
    while len(CHAT_MSG_HISTORY) > MAX_TRACKED_CHATS:
        CHAT_MSG_HISTORY.pop(next(iter(CHAT_MSG_HISTORY)))


async def send_clean_message(
    bot: Bot,
    chat_id: int,
    text: str,
    reply_markup: Optional[InlineKeyboardMarkup] = None,
    protect_content: bool = True,
) -> Message:
    msg = await bot.send_message(
        chat_id=chat_id,
        text=text,
        reply_markup=reply_markup,
        protect_content=protect_content,
    )
    asyncio.create_task(track_and_replace(bot, chat_id, [msg.message_id], keep_last=1))
    return msg


async def send_clean_photo(
    bot: Bot,
    chat_id: int,
    photo: Any,
    caption: str,
    reply_markup: Optional[InlineKeyboardMarkup] = None,
    protect_content: bool = True,
) -> Message:
    try:
        msg = await bot.send_photo(
            chat_id=chat_id,
            photo=photo,
            caption=caption,
            reply_markup=reply_markup,
            protect_content=protect_content,
        )
    except Exception:
        msg = await bot.send_message(
            chat_id=chat_id,
            text=caption,
            reply_markup=reply_markup,
            protect_content=protect_content,
        )
    asyncio.create_task(track_and_replace(bot, chat_id, [msg.message_id], keep_last=1))
    return msg


# ==============================================================================
# DATABASE LAYER (ASYNC SQLITE + WAL + RAM/DISK CAPS)
# ==============================================================================
class Database:
    def __init__(self, path: str) -> None:
        self.path = path
        self._lock = asyncio.Lock()

    async def init(self) -> None:
        async with aiosqlite.connect(self.path) as db:
            await db.execute("PRAGMA journal_mode=WAL;")
            await db.execute("PRAGMA synchronous=NORMAL;")
            await db.execute("PRAGMA busy_timeout=5000;")
            await db.execute("PRAGMA cache_size=-4000;")
            await db.execute("PRAGMA auto_vacuum=FULL;")

            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    full_name TEXT,
                    total_spent INTEGER DEFAULT 0,
                    purchased_plans TEXT DEFAULT '[]',
                    created_at TEXT
                )
                """
            )
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT
                )
                """
            )
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS payments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    plan_key TEXT,
                    plan_name TEXT,
                    amount INTEGER,
                    txn_id TEXT,
                    status TEXT DEFAULT 'pending',
                    photo_file_id TEXT,
                    created_at TEXT
                )
                """
            )
            try:
                await db.execute("ALTER TABLE payments ADD COLUMN photo_file_id TEXT;")
            except Exception:
                pass

            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS bundle_selections (
                    user_id INTEGER PRIMARY KEY,
                    selected_plans TEXT DEFAULT '[]'
                )
                """
            )
            await db.execute(
                """
                INSERT OR IGNORE INTO settings (key, value) VALUES
                    ('upi_id', ?),
                    ('payee_name', ?),
                    ('more_demo_link', ?),
                    ('run_message', ?),
                    ('run_message_enabled', '0')
                """,
                (
                    DEFAULT_UPI_ID,
                    DEFAULT_PAYEE_NAME,
                    DEFAULT_MORE_DEMO_LINK,
                    sans("Check out our latest plans with /start — instant access!"),
                ),
            )
            await db.commit()

    async def upsert_user(self, user_id: int, username: Optional[str], full_name: str) -> None:
        now = datetime.now(IST).isoformat()
        async with self._lock:
            async with aiosqlite.connect(self.path) as db:
                await db.execute(
                    """
                    INSERT INTO users (user_id, username, full_name, created_at)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(user_id) DO UPDATE SET
                        username = excluded.username,
                        full_name = excluded.full_name
                    """,
                    (user_id, username, full_name, now),
                )
                await db.commit()

    async def bulk_register_users(self, users: List[tuple]) -> int:
        if not users:
            return 0
        now = datetime.now(IST).isoformat()
        async with self._lock:
            async with aiosqlite.connect(self.path) as db:
                await db.executemany(
                    """
                    INSERT OR IGNORE INTO users (user_id, username, full_name, created_at)
                    VALUES (?, ?, ?, ?)
                    """,
                    [(uid, uname, fname, now) for uid, uname, fname in users],
                )
                await db.commit()
        return len(users)

    async def get_user(self, user_id: int) -> Optional[Dict[str, Any]]:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)) as cur:
                row = await cur.fetchone()
                return dict(row) if row else None

    async def get_all_user_ids(self) -> List[int]:
        async with aiosqlite.connect(self.path) as db:
            async with db.execute("SELECT user_id FROM users") as cur:
                rows = await cur.fetchall()
                return [int(r[0]) for r in rows]

    async def get_setting(self, key: str, default: str = "") -> str:
        async with aiosqlite.connect(self.path) as db:
            async with db.execute("SELECT value FROM settings WHERE key = ?", (key,)) as cur:
                row = await cur.fetchone()
                return str(row[0]) if row else default

    async def set_setting(self, key: str, value: str) -> None:
        async with self._lock:
            async with aiosqlite.connect(self.path) as db:
                await db.execute(
                    """
                    INSERT INTO settings (key, value) VALUES (?, ?)
                    ON CONFLICT(key) DO UPDATE SET value = excluded.value
                    """,
                    (key, value),
                )
                await db.commit()

    async def create_payment(
        self,
        user_id: int,
        plan_key: str,
        plan_name: str,
        amount: int,
        txn_id: str,
    ) -> int:
        now = datetime.now(IST).isoformat()
        async with self._lock:
            async with aiosqlite.connect(self.path) as db:
                cur = await db.execute(
                    """
                    INSERT INTO payments (user_id, plan_key, plan_name, amount, txn_id, status, created_at)
                    VALUES (?, ?, ?, ?, ?, 'pending', ?)
                    """,
                    (user_id, plan_key, plan_name, amount, txn_id, now),
                )
                await db.commit()
                return int(cur.lastrowid)

    async def set_payment_photo(self, payment_id: int, photo_file_id: str) -> None:
        async with self._lock:
            async with aiosqlite.connect(self.path) as db:
                await db.execute(
                    "UPDATE payments SET photo_file_id = ? WHERE id = ?",
                    (photo_file_id, payment_id),
                )
                await db.commit()

    async def get_payment(self, payment_id: int) -> Optional[Dict[str, Any]]:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM payments WHERE id = ?", (payment_id,)) as cur:
                row = await cur.fetchone()
                return dict(row) if row else None

    async def update_payment_status(self, payment_id: int, status: str) -> None:
        async with self._lock:
            async with aiosqlite.connect(self.path) as db:
                await db.execute("UPDATE payments SET status = ? WHERE id = ?", (status, payment_id))
                await db.commit()

    async def record_purchase(self, user_id: int, plan_name: str, amount: int) -> None:
        async with self._lock:
            async with aiosqlite.connect(self.path) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute(
                    "SELECT total_spent, purchased_plans FROM users WHERE user_id = ?", (user_id,)
                ) as cur:
                    row = await cur.fetchone()
                spent = int(row["total_spent"]) if row else 0
                plans_list: List[str] = json.loads(row["purchased_plans"]) if row and row["purchased_plans"] else []
                plans_list.append(plan_name)
                await db.execute(
                    """
                    UPDATE users
                    SET total_spent = ?, purchased_plans = ?
                    WHERE user_id = ?
                    """,
                    (spent + amount, json.dumps(plans_list), user_id),
                )
                await db.commit()

    async def get_bundle_selection(self, user_id: int) -> List[int]:
        async with aiosqlite.connect(self.path) as db:
            async with db.execute("SELECT selected_plans FROM bundle_selections WHERE user_id = ?", (user_id,)) as cur:
                row = await cur.fetchone()
                if not row or not row[0]:
                    return []
                return [int(x) for x in json.loads(row[0])]

    async def set_bundle_selection(self, user_id: int, selected: List[int]) -> None:
        async with self._lock:
            async with aiosqlite.connect(self.path) as db:
                await db.execute(
                    """
                    INSERT INTO bundle_selections (user_id, selected_plans) VALUES (?, ?)
                    ON CONFLICT(user_id) DO UPDATE SET selected_plans = excluded.selected_plans
                    """,
                    (user_id, json.dumps(selected)),
                )
                await db.commit()


db = Database(DB_PATH)


# ==============================================================================
# OLD USER FETCHER
# ==============================================================================
async def fetch_old_users_from_telegram() -> int:
    collected: List[tuple] = []
    seen = set()

    if os.path.exists("old_users.txt"):
        with open("old_users.txt", "r", encoding="utf-8") as f:
            for line in f:
                s = line.strip()
                if s.isdigit():
                    uid = int(s)
                    if uid not in seen:
                        seen.add(uid)
                        collected.append((uid, None, "User"))

    if os.path.exists("old_users.json"):
        with open("old_users.json", "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                for item in data:
                    if isinstance(item, int) and item not in seen:
                        seen.add(item)
                        collected.append((item, None, "User"))
                    elif isinstance(item, dict) and "user_id" in item:
                        uid = int(item["user_id"])
                        if uid not in seen:
                            seen.add(uid)
                            collected.append((uid, item.get("username"), item.get("full_name") or "User"))

    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates?limit=100"
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as session:
            async with session.get(url) as resp:
                payload = await resp.json()
                for upd in payload.get("result", []):
                    sender = (upd.get("message") or upd.get("callback_query") or {}).get("from")
                    if sender and sender.get("id"):
                        uid = int(sender["id"])
                        if uid not in seen:
                            seen.add(uid)
                            name = " ".join(
                                x for x in [sender.get("first_name"), sender.get("last_name")] if x
                            ) or "User"
                            collected.append((uid, sender.get("username"), name))
    except Exception as e:
        logger.warning("getUpdates old-user fetch skipped: %s", e)

    await db.bulk_register_users(collected)
    return len(collected)


# ==============================================================================
# HELPERS & CACHED QR
# ==============================================================================
QR_CACHE: Dict[str, bytes] = {}


def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS


def generate_txn_id() -> str:
    chars = string.ascii_uppercase + string.digits
    return "".join(random.choices(chars, k=9))


def generate_upi_qr(upi_id: str, payee_name: str, amount: int, txn_id: str) -> bytes:
    cache_key = f"{upi_id}:{amount}"
    if cache_key in QR_CACHE:
        return QR_CACHE[cache_key]
    upi_uri = (
        f"upi://pay?pa={quote(upi_id)}"
        f"&pn={quote(payee_name)}"
        f"&am={amount}"
        f"&cu=INR"
        f"&tr={quote(txn_id)}"
    )
    qr = qrcode.QRCode(version=1, box_size=8, border=3)
    qr.add_data(upi_uri)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0f172a", back_color="#ffffff")
    buf = BytesIO()
    img.save(buf, format="PNG", optimize=True)
    data = buf.getvalue()
    if len(QR_CACHE) > 50:
        QR_CACHE.clear()
    QR_CACHE[cache_key] = data
    return data


async def safe_send_with_retry(coro_factory, max_retries: int = 3) -> Optional[Any]:
    for attempt in range(max_retries):
        try:
            return await coro_factory()
        except TelegramRetryAfter as e:
            await asyncio.sleep(float(e.retry_after) + 0.5)
        except (TelegramForbiddenError, TelegramBadRequest):
            return None
        except Exception as e:
            logger.warning("Retry %d failed: %s", attempt + 1, e)
            await asyncio.sleep(0.35 * (attempt + 1))
    return None


def eligible_plan_10_ids() -> List[int]:
    return [pid for pid, p in PLANS.items() if pid not in (10, 12) and int(p["price"]) <= 70]


# ==============================================================================
# KEYBOARDS
# ==============================================================================
def start_menu_keyboard() -> InlineKeyboardMarkup:
    rows: List[List[InlineKeyboardButton]] = []
    for pid in range(1, 13):
        p = PLANS[pid]
        rows.append(
            [btn(f"✦ {pid}. {p['name']}  •  ₹{p['price']}", callback_data=f"plan:{pid}", style=STYLE_RED)]
        )
    rows.append([btn("🎬 Free Demo", callback_data="free_demo", style=STYLE_BLUE)])
    rows.append(
        [
            btn("✓ Proof", url=PROOF_LINK, style=STYLE_GREEN),
            btn("💬 Support", url=SUPPORT_LINK, style=STYLE_BLUE),
        ]
    )
    rows.append(
        [
            btn("★ Customer Reviews", url=REVIEWS_LINK, style=STYLE_BLUE),
            btn("👤 My Profile", callback_data="my_profile", style=STYLE_RED),
        ]
    )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def plan_detail_keyboard(pid: int) -> InlineKeyboardMarkup:
    price = PLANS[pid]["price"]
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [btn(f"💳 Buy Now (₹{price})", callback_data=f"buy:plan:{pid}", style=STYLE_GREEN)],
            [btn("🎬 View Demo", callback_data=f"demo:{pid}", style=STYLE_BLUE)],
            [btn("← Back", callback_data="home", style=STYLE_BLUE)],
        ]
    )


def plan_12_keyboard() -> InlineKeyboardMarkup:
    price = PLANS[12]["price"]
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [btn("▶ Watch Demo", url=PLAN_12_DEMO_LINK, style=STYLE_BLUE)],
            [btn(f"💳 Buy Now (₹{price})", callback_data="buy:plan:12", style=STYLE_GREEN)],
            [btn("← Back", callback_data="home", style=STYLE_BLUE)],
        ]
    )


def demo_end_keyboard(pid: int, more_demo_link: str) -> InlineKeyboardMarkup:
    price = PLANS[pid]["price"]
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [btn("🔗 More Demo", url=more_demo_link, style=STYLE_BLUE)],
            [btn(f"💳 Buy Now (₹{price})", callback_data=f"buy:plan:{pid}", style=STYLE_GREEN)],
            [btn("← Back", callback_data="home", style=STYLE_BLUE)],
        ]
    )


def single_demo_nav_keyboard(pid: int, idx: int, total: int) -> InlineKeyboardMarkup:
    nav: List[InlineKeyboardButton] = []
    if idx > 0:
        nav.append(btn("← Previous Demo", callback_data=f"demo_step:{pid}:{idx - 1}", style=STYLE_BLUE))
    if idx + 1 < total:
        nav.append(btn("Next Demo →", callback_data=f"demo_step:{pid}:{idx + 1}", style=STYLE_BLUE))
    else:
        nav.append(btn("Finish Demo →", callback_data=f"demo_end:{pid}", style=STYLE_BLUE))
    return InlineKeyboardMarkup(inline_keyboard=[nav, [btn("← Back", callback_data=f"plan:{pid}", style=STYLE_BLUE)]])


def free_demo_keyboard() -> InlineKeyboardMarkup:
    rows: List[List[InlineKeyboardButton]] = []
    for pid in range(1, 13):
        rows.append([btn(f"▶ Demo – {PLANS[pid]['name']}", callback_data=f"free_demo_run:{pid}", style=STYLE_BLUE)])
    rows.append([btn("← Back", callback_data="home", style=STYLE_BLUE)])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def payment_keyboard(payment_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [btn("✓ Verify My Payment", callback_data=f"verify_pay:{payment_id}", style=STYLE_GREEN)],
            [btn("✕ Cancel Purchase", callback_data=f"cancel_pay:{payment_id}", style=STYLE_RED)],
        ]
    )


def admin_approve_keyboard(payment_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                btn("✓ Approve", callback_data=f"admin_approve:{payment_id}", style=STYLE_GREEN),
                btn("✕ Reject", callback_data=f"admin_reject:{payment_id}", style=STYLE_RED),
            ]
        ]
    )


def plan_10_selector_keyboard(selected: List[int]) -> InlineKeyboardMarkup:
    rows: List[List[InlineKeyboardButton]] = []
    for pid in eligible_plan_10_ids():
        p = PLANS[pid]
        is_sel = pid in selected
        symbol = "✅" if is_sel else "➕"
        rows.append(
            [
                btn(
                    f"{symbol} {p['name']} (₹{p['price']})",
                    callback_data=f"p10_toggle:{pid}",
                    style=STYLE_GREEN if is_sel else STYLE_BLUE,
                )
            ]
        )
    count = len(selected)
    if count == 4:
        rows.append([btn(f"Continue to Payment ({count}/4)", callback_data="p10_confirm", style=STYLE_GREEN)])
    else:
        rows.append([btn(f"🔒 Continue to Payment ({count}/4)", callback_data="p10_locked")])
    rows.append([btn("← Back", callback_data="home", style=STYLE_BLUE)])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def plan_10_confirm_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [btn("💳 Continue to Payment", callback_data="buy:bundle10", style=STYLE_GREEN)],
            [btn("← Back / Change Plans", callback_data="plan:10", style=STYLE_BLUE)],
        ]
    )


def admin_panel_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [btn("🏦 Change UPI", callback_data="adm_upi", style=STYLE_BLUE)],
            [btn("📢 Broadcast", callback_data="adm_broadcast", style=STYLE_BLUE)],
            [
                btn("🔁 Run Message", callback_data="adm_run_toggle", style=STYLE_BLUE),
                btn("✎ Set Run Message", callback_data="adm_set_run_msg", style=STYLE_BLUE),
            ],
            [btn("🔗 Change More Demo Link", callback_data="adm_more_demo", style=STYLE_BLUE)],
        ]
    )


# ==============================================================================
# ROUTER & HANDLERS
# ==============================================================================
router = Router()


async def send_start_menu(bot: Bot, chat_id: int, user_id: int, username: Optional[str], full_name: str) -> None:
    await db.upsert_user(user_id, username, full_name)
    caption = sans(f"❖ Welcome, {full_name} ❖\nChoose a plan below to get instant access:")
    await send_clean_photo(
        bot=bot,
        chat_id=chat_id,
        photo=START_IMAGE_URL,
        caption=caption,
        reply_markup=start_menu_keyboard(),
        protect_content=True,
    )


@router.message(CommandStart())
async def cmd_start(message: Message, bot: Bot) -> None:
    user = message.from_user
    if not user:
        return
    asyncio.create_task(
        send_start_menu(bot, message.chat.id, user.id, user.username, user.full_name or "User")
    )


@router.callback_query(F.data == "home")
async def cb_home(callback: CallbackQuery, bot: Bot) -> None:
    await callback.answer()
    user = callback.from_user
    asyncio.create_task(
        send_start_menu(bot, callback.message.chat.id, user.id, user.username, user.full_name or "User")
    )


@router.callback_query(F.data == "my_profile")
async def cb_my_profile(callback: CallbackQuery, bot: Bot) -> None:
    await callback.answer()
    user = callback.from_user
    await db.upsert_user(user.id, user.username, user.full_name or "User")
    record = await db.get_user(user.id)

    purchased = json.loads(record["purchased_plans"]) if record and record["purchased_plans"] else []
    total_spent = int(record["total_spent"]) if record else 0
    identity = f"@{user.username}" if user.username else f"ID: {user.id}"
    purchased_text = ", ".join(purchased) if purchased else "None yet"

    text = sans(
        "❖ My Profile ❖\n"
        f"• User: {identity}\n"
        f"• Display Name: {user.full_name}\n"
        f"• Purchased Plans: {purchased_text}\n"
        f"• Total Amount Spent: ₹{total_spent}"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[[btn("← Back", callback_data="home", style=STYLE_BLUE)]])
    await send_clean_message(bot, callback.message.chat.id, text, reply_markup=kb, protect_content=True)


@router.callback_query(F.data.startswith("plan:"))
async def cb_plan_detail(callback: CallbackQuery, bot: Bot) -> None:
    await callback.answer()
    pid = int(callback.data.split(":")[1])
    plan = PLANS.get(pid)
    if not plan:
        return

    if pid == 10:
        selected = await db.get_bundle_selection(callback.from_user.id)
        text = sans(
            "Get Any 4 Plans for Just ₹120! ❤️\n"
            "Best New Year Offer!\n"
            "Select any 4 plans and click Continue to Payment."
        )
        await send_clean_message(
            bot,
            callback.message.chat.id,
            text,
            reply_markup=plan_10_selector_keyboard(selected),
            protect_content=True,
        )
        return

    if pid == 12:
        caption = sans(f"❖ {plan['name']} ❖\n₹{plan['price']}  •  {plan['video_count']}")
        await send_clean_photo(
            bot,
            callback.message.chat.id,
            START_IMAGE_URL,
            caption,
            reply_markup=plan_12_keyboard(),
            protect_content=True,
        )
        return

    caption = sans(f"❖ {plan['name']} ❖\n• Price: ₹{plan['price']}\n• Videos: {plan['video_count']}")
    await send_clean_photo(
        bot,
        callback.message.chat.id,
        plan["image"],
        caption,
        reply_markup=plan_detail_keyboard(pid),
        protect_content=True,
    )


# ==============================================================================
# PLAN 10 BUNDLE
# ==============================================================================
@router.callback_query(F.data == "p10_locked")
async def cb_p10_locked(callback: CallbackQuery) -> None:
    await callback.answer(sans("Select 4 plans first!"), show_alert=True)


@router.callback_query(F.data.startswith("p10_toggle:"))
async def cb_p10_toggle(callback: CallbackQuery) -> None:
    pid = int(callback.data.split(":")[1])
    uid = callback.from_user.id
    selected = await db.get_bundle_selection(uid)
    if pid in selected:
        selected.remove(pid)
    else:
        if len(selected) >= 4:
            selected.pop(0)
        selected.append(pid)
    await db.set_bundle_selection(uid, selected)
    await callback.answer(sans(f"Selected: {len(selected)}/4"))
    try:
        await callback.message.edit_reply_markup(reply_markup=plan_10_selector_keyboard(selected))
    except TelegramBadRequest:
        pass


@router.callback_query(F.data == "p10_confirm")
async def cb_p10_confirm(callback: CallbackQuery, bot: Bot) -> None:
    uid = callback.from_user.id
    selected = await db.get_bundle_selection(uid)
    if len(selected) != 4:
        await callback.answer(sans("Select 4 plans first!"), show_alert=True)
        return
    await callback.answer()
    names = "\n".join(f"• {PLANS[p]['name']} (₹{PLANS[p]['price']})" for p in selected)
    text = sans(f"❖ Selected 4 Plans ❖\n{names}\n\nTotal Payment Amount: ₹120")
    await send_clean_message(bot, callback.message.chat.id, text, reply_markup=plan_10_confirm_keyboard(), protect_content=True)


# ==============================================================================
# DEMO SYSTEM (PROTECTED)
# ==============================================================================
async def run_demo_flow(bot: Bot, chat_id: int, pid: int) -> None:
    plan = PLANS.get(pid)
    if not plan:
        return
    videos: List[str] = list(plan.get("videos") or [])
    more_demo_link = await db.get_setting("more_demo_link", DEFAULT_MORE_DEMO_LINK)
    end_text = sans(
        f"All demos for this pack are over. Please purchase this pack for ₹{plan['price']} "
        "and get access to all the videos in this pack."
    )

    if videos:
        media_group = [InputMediaVideo(media=url) for url in videos[:10]]
        try:
            msgs = await bot.send_media_group(chat_id=chat_id, media=media_group, protect_content=True)
            end_msg = await bot.send_message(
                chat_id=chat_id,
                text=end_text,
                reply_markup=demo_end_keyboard(pid, more_demo_link),
                protect_content=True,
            )
            asyncio.create_task(
                track_and_replace(bot, chat_id, [m.message_id for m in msgs] + [end_msg.message_id], keep_last=1)
            )
            return
        except Exception:
            pass

    for idx, url in enumerate(videos):
        try:
            v_msg = await bot.send_video(
                chat_id=chat_id,
                video=url,
                reply_markup=single_demo_nav_keyboard(pid, idx, len(videos)),
                protect_content=True,
            )
            asyncio.create_task(track_and_replace(bot, chat_id, [v_msg.message_id], keep_last=1))
            return
        except Exception:
            continue

    await send_clean_message(
        bot,
        chat_id,
        end_text,
        reply_markup=demo_end_keyboard(pid, more_demo_link),
        protect_content=True,
    )


@router.callback_query(F.data.startswith("demo:"))
async def cb_demo(callback: CallbackQuery, bot: Bot) -> None:
    await callback.answer()
    pid = int(callback.data.split(":")[1])
    asyncio.create_task(run_demo_flow(bot, callback.message.chat.id, pid))


@router.callback_query(F.data.startswith("demo_step:"))
async def cb_demo_step(callback: CallbackQuery, bot: Bot) -> None:
    await callback.answer()
    _, pid_s, idx_s = callback.data.split(":")
    pid, idx = int(pid_s), int(idx_s)
    videos = PLANS[pid]["videos"]
    for i in range(idx, len(videos)):
        try:
            v_msg = await bot.send_video(
                chat_id=callback.message.chat.id,
                video=videos[i],
                reply_markup=single_demo_nav_keyboard(pid, i, len(videos)),
                protect_content=True,
            )
            asyncio.create_task(track_and_replace(bot, callback.message.chat.id, [v_msg.message_id], keep_last=1))
            return
        except Exception:
            continue
    more_demo_link = await db.get_setting("more_demo_link", DEFAULT_MORE_DEMO_LINK)
    await send_clean_message(
        bot,
        callback.message.chat.id,
        sans(
            f"All demos for this pack are over. Please purchase this pack for ₹{PLANS[pid]['price']} "
            "and get access to all the videos in this pack."
        ),
        reply_markup=demo_end_keyboard(pid, more_demo_link),
        protect_content=True,
    )


@router.callback_query(F.data.startswith("demo_end:"))
async def cb_demo_end(callback: CallbackQuery, bot: Bot) -> None:
    await callback.answer()
    pid = int(callback.data.split(":")[1])
    more_demo_link = await db.get_setting("more_demo_link", DEFAULT_MORE_DEMO_LINK)
    await send_clean_message(
        bot,
        callback.message.chat.id,
        sans(
            f"All demos for this pack are over. Please purchase this pack for ₹{PLANS[pid]['price']} "
            "and get access to all the videos in this pack."
        ),
        reply_markup=demo_end_keyboard(pid, more_demo_link),
        protect_content=True,
    )


@router.callback_query(F.data == "free_demo")
async def cb_free_demo(callback: CallbackQuery, bot: Bot) -> None:
    await callback.answer()
    await send_clean_message(
        bot,
        callback.message.chat.id,
        sans("❖ Free Demo ❖\nSelect a pack below:"),
        reply_markup=free_demo_keyboard(),
        protect_content=True,
    )


@router.callback_query(F.data.startswith("free_demo_run:"))
async def cb_free_demo_run(callback: CallbackQuery, bot: Bot) -> None:
    await callback.answer()
    pid = int(callback.data.split(":")[1])
    asyncio.create_task(run_demo_flow(bot, callback.message.chat.id, pid))


# ==============================================================================
# PAYMENT (QR SAVEABLE; NO DUPLICATE LOCK)
# ==============================================================================
@router.callback_query(F.data.startswith("buy:"))
async def cb_buy(callback: CallbackQuery, bot: Bot) -> None:
    await callback.answer()
    user = callback.from_user
    parts = callback.data.split(":")

    if parts[1] == "bundle10":
        selected = await db.get_bundle_selection(user.id)
        if len(selected) != 4:
            await send_clean_message(bot, callback.message.chat.id, sans("Please select 4 plans first in Plan 10."))
            return
        plan_key = "bundle10:" + ",".join(map(str, sorted(selected)))
        plan_name = "Combo 4 Plans (" + ", ".join(PLANS[p]["name"] for p in selected) + ")"
        amount = 120
    else:
        pid = int(parts[2])
        plan_key = f"plan_{pid}"
        plan_name = PLANS[pid]["name"]
        amount = int(PLANS[pid]["price"])

    loading_msg = await send_clean_message(
        bot,
        callback.message.chat.id,
        sans(f"⏳ Generating payment page for {user.full_name} – ₹{amount}"),
        protect_content=False,
    )
    await asyncio.sleep(0.35)

    upi_id = await db.get_setting("upi_id", DEFAULT_UPI_ID)
    payee_name = await db.get_setting("payee_name", DEFAULT_PAYEE_NAME)
    txn_id = generate_txn_id()
    payment_id = await db.create_payment(user.id, plan_key, plan_name, amount, txn_id)

    qr_bytes = generate_upi_qr(upi_id, payee_name, amount, txn_id)
    instructions = (
        f"❖ {sans('Payment QR')} ❖\n"
        f"• {sans('UPI ID')}: <code>{upi_id}</code>\n"
        f"• {sans('Name of Payee')}: {sans(payee_name)}\n"
        f"• {sans('Amount to Be Paid')}: ₹{amount}\n"
        f"• {sans('Transaction ID')}: <code>{txn_id}</code>\n\n"
        f"{sans('1. Scan the QR code.')}\n"
        f"{sans('2. Complete the payment.')}\n"
        f"{sans('3. Click Verify My Payment.')}\n"
        f"{sans('4. Submit your payment screenshot.')}"
    )

    try:
        await loading_msg.delete()
    except Exception:
        pass

    await send_clean_photo(
        bot=bot,
        chat_id=callback.message.chat.id,
        photo=BufferedInputFile(qr_bytes, filename=f"qr_{txn_id}.png"),
        caption=instructions,
        reply_markup=payment_keyboard(payment_id),
        protect_content=False,
    )


@router.callback_query(F.data.startswith("verify_pay:"))
async def cb_verify_pay(callback: CallbackQuery, state: FSMContext, bot: Bot) -> None:
    await callback.answer()
    payment_id = int(callback.data.split(":")[1])
    payment = await db.get_payment(payment_id)
    if not payment or payment["status"] != "pending":
        await send_clean_message(bot, callback.message.chat.id, sans("This payment request is no longer active."))
        return

    await state.set_state(UserStates.waiting_payment_screenshot)
    await state.update_data(payment_id=payment_id)
    await send_clean_message(
        bot,
        callback.message.chat.id,
        sans("Please apna payment screenshot yahan bhej dijiye taaki admin verify kar sake."),
        protect_content=False,
    )


@router.callback_query(F.data.startswith("cancel_pay:"))
async def cb_cancel_pay(callback: CallbackQuery, state: FSMContext, bot: Bot) -> None:
    await callback.answer(sans("Purchase cancelled."))
    payment_id = int(callback.data.split(":")[1])
    payment = await db.get_payment(payment_id)
    if payment and payment["status"] == "pending":
        await db.update_payment_status(payment_id, "cancelled")
    await state.clear()
    await send_start_menu(
        bot,
        callback.message.chat.id,
        callback.from_user.id,
        callback.from_user.username,
        callback.from_user.full_name or "User",
    )


@router.message(UserStates.waiting_payment_screenshot, F.photo)
async def handle_payment_screenshot(message: Message, state: FSMContext, bot: Bot) -> None:
    data = await state.get_data()
    payment_id = data.get("payment_id")
    await state.clear()

    if not payment_id:
        return
    payment = await db.get_payment(int(payment_id))
    if not payment or payment["status"] != "pending":
        await send_clean_message(bot, message.chat.id, sans("Payment already processed or expired."))
        return

    user = message.from_user
    now_ist = datetime.now(IST).strftime("%d-%m-%Y %I:%M:%S %p IST")
    user_line = f"@{user.username}" if user.username else f"User ID: {user.id}"

    admin_caption = sans(
        "❖ New Payment Received ❖\n"
        f"• Amount: ₹{payment['amount']}\n"
        f"• Plan: {payment['plan_name']}\n"
        f"• User: {user_line}\n"
        f"• Telegram Display Name: {user.full_name}\n"
        f"• Submission Time: {now_ist}"
    )

    photo_file_id = message.photo[-1].file_id
    await db.set_payment_photo(int(payment_id), photo_file_id)

    for admin_id in ADMIN_IDS:
        asyncio.create_task(
            safe_send_with_retry(
                lambda aid=admin_id: bot.send_photo(
                    chat_id=aid,
                    photo=photo_file_id,
                    caption=admin_caption,
                    reply_markup=admin_approve_keyboard(int(payment_id)),
                )
            )
        )

    await send_clean_message(
        bot,
        message.chat.id,
        sans("Screenshot received! Your payment is currently being processed. Please wait until the administrator approves or rejects it."),
        protect_content=False,
    )


# ==============================================================================
# ADMIN APPROVE / REJECT (SENDS PAYMENT SCREENSHOT TO ALL USERS)
# ==============================================================================
@router.callback_query(F.data.startswith("admin_approve:"))
async def cb_admin_approve(callback: CallbackQuery, bot: Bot) -> None:
    if not is_admin(callback.from_user.id):
        await callback.answer(sans("Unauthorized"), show_alert=True)
        return
    await callback.answer(sans("Approved!"))
    payment_id = int(callback.data.split(":")[1])
    payment = await db.get_payment(payment_id)
    if not payment or payment["status"] != "pending":
        return

    await db.update_payment_status(payment_id, "approved")
    user_id = int(payment["user_id"])
    amount = int(payment["amount"])
    plan_name = str(payment["plan_name"])
    plan_key = str(payment["plan_key"])
    photo_file_id = payment.get("photo_file_id")

    await db.record_purchase(user_id, plan_name, amount)

    buttons: List[List[InlineKeyboardButton]] = []
    if plan_key.startswith("bundle10:"):
        pids = [int(x) for x in plan_key.split(":")[1].split(",") if x.isdigit()]
        for p in pids:
            buttons.append([btn(f"Join {PLANS[p]['name']}", url=PLANS[p]["channel_link"], style=STYLE_GREEN)])
    elif plan_key.startswith("plan_"):
        pid = int(plan_key.split("_")[1])
        buttons.append([btn("Join Channel", url=PLANS[pid]["channel_link"], style=STYLE_GREEN)])

    user_record = await db.get_user(user_id)
    display_name = user_record["full_name"] if user_record else "Customer"

    await safe_send_with_retry(
        lambda: bot.send_message(
            chat_id=user_id,
            text=sans("Congratulations! Your payment has been approved. Click the button below to join the channel."),
            reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons) if buttons else None,
        )
    )

    promo_caption = sans(
        f"❖ Instant Access ❖\n"
        f"{display_name} Just purchased {plan_name} and got instant access for only ₹{amount}! Get your access now."
    )[:1024]
    promo_kb = InlineKeyboardMarkup(
        inline_keyboard=[[btn("Check Plans and Demo", callback_data="home", style=STYLE_BLUE)]]
    )

    if PROMO_CHANNEL_ID:
        if photo_file_id:
            await safe_send_with_retry(
                lambda: bot.send_photo(
                    chat_id=PROMO_CHANNEL_ID,
                    photo=photo_file_id,
                    caption=promo_caption,
                    reply_markup=promo_kb,
                )
            )
        else:
            await safe_send_with_retry(
                lambda: bot.send_message(chat_id=PROMO_CHANNEL_ID, text=promo_caption, reply_markup=promo_kb)
            )

    all_users = await db.get_all_user_ids()
    sem = asyncio.Semaphore(20)

    async def send_ss_to_user(target_id: int) -> None:
        async with sem:
            if photo_file_id:
                await safe_send_with_retry(
                    lambda tid=target_id: bot.send_photo(
                        chat_id=tid,
                        photo=photo_file_id,
                        caption=promo_caption,
                        reply_markup=promo_kb,
                    )
                )
            else:
                await safe_send_with_retry(
                    lambda tid=target_id: bot.send_message(
                        chat_id=tid,
                        text=promo_caption,
                        reply_markup=promo_kb,
                    )
                )
            await asyncio.sleep(0.025)

    asyncio.create_task(
        asyncio.gather(*(send_ss_to_user(uid) for uid in all_users), return_exceptions=True)
    )

    try:
        await callback.message.edit_caption(caption=(callback.message.caption or "") + "\n\n" + sans("APPROVED"))
    except Exception:
        pass


@router.callback_query(F.data.startswith("admin_reject:"))
async def cb_admin_reject(callback: CallbackQuery, bot: Bot) -> None:
    if not is_admin(callback.from_user.id):
        await callback.answer(sans("Unauthorized"), show_alert=True)
        return
    await callback.answer(sans("Rejected."))
    payment_id = int(callback.data.split(":")[1])
    payment = await db.get_payment(payment_id)
    if not payment or payment["status"] != "pending":
        return

    await db.update_payment_status(payment_id, "rejected")
    await safe_send_with_retry(
        lambda: bot.send_message(
            chat_id=int(payment["user_id"]),
            text=sans("Your payment was rejected. Please contact support or try again."),
        )
    )
    try:
        await callback.message.edit_caption(caption=(callback.message.caption or "") + "\n\n" + sans("REJECTED"))
    except Exception:
        pass


# ==============================================================================
# ADMIN PANEL
# ==============================================================================
@router.message(Command("admin"))
async def cmd_admin(message: Message, bot: Bot) -> None:
    if not message.from_user or not is_admin(message.from_user.id):
        return
    upi = await db.get_setting("upi_id", DEFAULT_UPI_ID)
    enabled = await db.get_setting("run_message_enabled", "0") == "1"
    run_msg = await db.get_setting("run_message", "")
    more_demo = await db.get_setting("more_demo_link", DEFAULT_MORE_DEMO_LINK)

    text = sans(
        "❖ Admin Panel ❖\n"
        f"• UPI ID: {upi}\n"
        f"• Run Message (30m): {'ON' if enabled else 'OFF'}\n"
        f"• Message: {run_msg}\n"
        f"• More Demo Link: {more_demo}"
    )
    await send_clean_message(bot, message.chat.id, text, reply_markup=admin_panel_keyboard(), protect_content=False)


@router.callback_query(F.data == "adm_upi")
async def cb_adm_upi(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(callback.from_user.id):
        return
    await callback.answer()
    await state.set_state(AdminStates.waiting_upi_id)
    await callback.message.answer(sans("Send the new UPI ID:"))


@router.message(AdminStates.waiting_upi_id)
async def handle_new_upi(message: Message, state: FSMContext) -> None:
    if not is_admin(message.from_user.id):
        return
    upi = (message.text or "").strip()
    await db.set_setting("upi_id", upi)
    QR_CACHE.clear()
    await state.clear()
    await message.answer(sans(f"UPI ID updated to {upi}"))


@router.callback_query(F.data == "adm_set_run_msg")
async def cb_adm_set_run_msg(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(callback.from_user.id):
        return
    await callback.answer()
    await state.set_state(AdminStates.waiting_run_message)
    await callback.message.answer(sans("Send the recurring message text (sent every 30 minutes):"))


@router.message(AdminStates.waiting_run_message)
async def handle_set_run_msg(message: Message, state: FSMContext) -> None:
    if not is_admin(message.from_user.id):
        return
    await db.set_setting("run_message", sans(message.text or ""))
    await state.clear()
    await message.answer(sans("Recurring Run Message updated."))


@router.callback_query(F.data == "adm_run_toggle")
async def cb_adm_run_toggle(callback: CallbackQuery) -> None:
    if not is_admin(callback.from_user.id):
        return
    cur = await db.get_setting("run_message_enabled", "0")
    new_val = "0" if cur == "1" else "1"
    await db.set_setting("run_message_enabled", new_val)
    await callback.answer(sans(f"Run Message {'ON' if new_val == '1' else 'OFF'}"), show_alert=True)


@router.callback_query(F.data == "adm_more_demo")
async def cb_adm_more_demo(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(callback.from_user.id):
        return
    await callback.answer()
    await state.set_state(AdminStates.waiting_more_demo_link)
    await callback.message.answer(sans("Send the new More Demo Telegram channel link for all 12 plans:"))


@router.message(AdminStates.waiting_more_demo_link)
async def handle_more_demo_link(message: Message, state: FSMContext) -> None:
    if not is_admin(message.from_user.id):
        return
    link = (message.text or "").strip()
    await db.set_setting("more_demo_link", link)
    await state.clear()
    await message.answer(sans(f"More Demo link updated for all 12 plans: {link}"))


@router.callback_query(F.data == "adm_broadcast")
async def cb_adm_broadcast(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(callback.from_user.id):
        return
    await callback.answer()
    await state.set_state(AdminStates.waiting_broadcast)
    await callback.message.answer(sans("Send the message (text, media, or forward) to broadcast to all users:"))


@router.message(AdminStates.waiting_broadcast)
async def handle_broadcast(message: Message, state: FSMContext, bot: Bot) -> None:
    if not is_admin(message.from_user.id):
        return
    await state.clear()
    user_ids = await db.get_all_user_ids()
    await message.answer(sans(f"Broadcasting to {len(user_ids)} users..."))
    asyncio.create_task(broadcast_message(bot, message, user_ids))


async def broadcast_message(bot: Bot, source_msg: Message, user_ids: List[int]) -> None:
    sem = asyncio.Semaphore(20)
    sent = 0

    async def send_one(target_id: int) -> None:
        nonlocal sent
        async with sem:
            res = await safe_send_with_retry(
                lambda tid=target_id: bot.copy_message(
                    chat_id=tid,
                    from_chat_id=source_msg.chat.id,
                    message_id=source_msg.message_id,
                )
            )
            if res:
                sent += 1
            await asyncio.sleep(0.025)

    await asyncio.gather(*(send_one(uid) for uid in user_ids), return_exceptions=True)
    logger.info("Broadcast finished: %d/%d delivered", sent, len(user_ids))


# ==============================================================================
# KEYWORD "DEMO" TRIGGER
# ==============================================================================
@router.message(F.text)
async def handle_text_keywords(message: Message, state: FSMContext, bot: Bot) -> None:
    if await state.get_state() is not None:
        return
    if message.text and "demo" in message.text.lower():
        await send_clean_message(
            bot,
            message.chat.id,
            sans("❖ Free Demo ❖\nSelect a pack below:"),
            reply_markup=free_demo_keyboard(),
            protect_content=True,
        )


# ==============================================================================
# BACKGROUND RECURRING RUN MESSAGE (EVERY 30 MINUTES)
# ==============================================================================
async def recurring_run_message_worker(bot: Bot) -> None:
    while True:
        await asyncio.sleep(1800)
        try:
            if await db.get_setting("run_message_enabled", "0") != "1":
                continue
            text = await db.get_setting("run_message", "")
            if not text:
                continue
            user_ids = await db.get_all_user_ids()
            sem = asyncio.Semaphore(20)

            async def send_rec(target_id: int) -> None:
                async with sem:
                    await safe_send_with_retry(lambda tid=target_id: bot.send_message(chat_id=tid, text=text))
                    await asyncio.sleep(0.025)

            await asyncio.gather(*(send_rec(uid) for uid in user_ids), return_exceptions=True)
        except asyncio.CancelledError:
            break
        except Exception as e:
            logger.error("Recurring message error: %s", e)


# ==============================================================================
# ENTRYPOINT
# ==============================================================================
async def main() -> None:
    await db.init()
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    fetched = await fetch_old_users_from_telegram()
    logger.info("Loaded/fetched %d old users into SQLite.", fetched)

    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)

    bg_task = asyncio.create_task(recurring_run_message_worker(bot))
    try:
        logger.info("Starting polling...")
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        bg_task.cancel()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
