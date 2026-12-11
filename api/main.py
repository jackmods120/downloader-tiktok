import hmac
import json
import os
import re
import secrets
import time
from collections.abc import Awaitable, Callable
from typing import Any

import redis.asyncio as redis_asyncio
from aiogram import BaseMiddleware, Bot, Dispatcher, F, Router
from aiogram.enums import ChatType
from aiogram.exceptions import TelegramAPIError, TelegramBadRequest
from aiogram.filters import Command, CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.redis import RedisStorage
from aiogram.types import (
    CallbackQuery,
    Chat,
    ChatMemberUpdated,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    BufferedInputFile,
    InputMediaPhoto,
    InputMediaSticker,
    InputPollOption,
    InputSticker,
    Message,
    PollAnswer,
    TelegramObject,
    Update,
)
from fastapi import FastAPI, Header, HTTPException, Query, Request
from fastapi.responses import JSONResponse

app = FastAPI(
    title="Telegram Quiz Bot",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)
LETTERS = "ABCDEFGHIJKL"
PRIMARY = "primary"
SUCCESS = "success"
DANGER = "danger"


def setting(name: str) -> str:
    return os.getenv(name, "").strip()


def require_settings() -> tuple[str, int, str, str]:
    token = setting("BOT_TOKEN")
    owner = setting("OWNER_ID")
    secret = setting("WEBHOOK_SECRET")
    redis_url = setting("REDIS_URL")
    if not token or not owner.isdigit() or not secret or not redis_url:
        raise HTTPException(
            status_code=503,
            detail="BOT_TOKEN, OWNER_ID, WEBHOOK_SECRET and REDIS_URL must be set.",
        )
    return token, int(owner), secret, redis_url


def owner_id() -> int:
    return int(setting("OWNER_ID") or "0")


def redis_client():
    return redis_asyncio.from_url(setting("REDIS_URL"), decode_responses=True)


def chats_key() -> str:
    return f"quizbot:chats:{owner_id()}"


class OwnerOnly(BaseMiddleware):
    """Owner check that reads OWNER_ID from the environment on every update.

    poll_answer / channel_post / my_chat_member updates are intentionally NOT
    filtered by this middleware: poll_answer only reads a Redis record and
    notifies the owner (it never acts for the voter), and channel_post /
    my_chat_member only register a chat after get_chat_member proves BOTH the
    bot and the owner are admins there, so a stranger cannot register a chat.
    """

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        user = getattr(event, "from_user", None)
        if user is not None and user.id != owner_id():
            if isinstance(event, CallbackQuery):
                await event.answer("ئەم بۆتە تایبەتە بە خاوەنەکەی.", show_alert=True)
            elif isinstance(event, Message) and event.chat.type == ChatType.PRIVATE:
                await event.answer("ئەم بۆتە تایبەتە بە خاوەنەکەی.")
            return None
        return await handler(event, data)


class Form(StatesGroup):
    question = State()
    options = State()
    correct = State()
    option_media_choice = State()
    option_media_wait = State()
    explanation_choice = State()
    explanation = State()
    explanation_media_choice = State()
    explanation_photo = State()
    description_choice = State()
    description = State()
    media_choice = State()
    photo = State()
    sticker = State()
    voice_video = State()
    settings = State()
    country_codes = State()
    target_choice = State()
    target = State()
    confirm = State()


class StickerTools(StatesGroup):
    clone_wait = State()
    to_emoji_collect = State()
    to_sticker_wait = State()


router = Router()

# Middleware is registered exactly once, at import time. Never append it in
# get_dispatcher(): on a warm Vercel instance that would stack one more
# OwnerOnly copy on every dispatcher rebuild.
router.message.middleware(OwnerOnly())
router.callback_query.middleware(OwnerOnly())


def keyboard(rows: list[list[tuple]]) -> InlineKeyboardMarkup:
    """Rows contain (text, callback_data) or (text, callback_data, style)."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=item[0],
                    callback_data=item[1],
                    style=item[2] if len(item) > 2 else None,
                )
                for item in row
            ]
            for row in rows
        ]
    )


def cancel_row() -> list[tuple]:
    return [("🗑 هەڵوەشێنەرەوە", "cancel", DANGER)]


def main_keyboard() -> InlineKeyboardMarkup:
    return keyboard(
        [
            [("🚀 کویزی نوێ دروست بکە", "new", SUCCESS)],
            [("📢 کەناڵ/گروپەکانم", "chats:list", PRIMARY)],
            [("🎭 ستیکەر و ئیمۆجی", "stickers:menu", PRIMARY)],
        ]
    )


def cancel_keyboard() -> InlineKeyboardMarkup:
    return keyboard([cancel_row()])


def clean_option(line: str) -> str:
    return re.sub(
        r"^\s*(?:[-•*]\s+|\d{1,2}[.)]\s+|[A-Za-z][.)]\s+)",
        "",
        line.strip(),
    ).strip()


def default_settings() -> dict[str, Any]:
    return {
        "show_usernames": True,
        "shuffle": False,
        "revoting": False,
        "multiple_answers": False,
        "hide_results": False,
        "members_only": False,
        "notify_answers": False,
        "silent": False,
        "protect": False,
        "open_period": 0,
        "country_codes": [],
    }


def media_name(choice: str | None) -> str:
    return {
        "image": "تەنها وێنە",
        "sticker": "تەنها ستیکەر",
        "both": "وێنە و ستیکەر",
        "none": "بێ وێنە و ستیکەر",
    }.get(choice or "none", "بێ وێنە و ستیکەر")


def received_kind(message: Message) -> str:
    """Kurdish name of what the user actually sent (for wrong-type replies)."""
    if message.voice:
        return "دەنگ (voice)"
    if message.video_note:
        return "ڤیدیۆی بازنەیی"
    if message.video:
        return "ڤیدیۆ"
    if message.audio:
        return "دەنگ (audio)"
    if message.animation:
        return "GIF/ئەنیمەیشن"
    if message.photo:
        return "وێنە"
    if message.sticker:
        return "ستیکەر"
    if message.document:
        mime = message.document.mime_type or ""
        return f"فایل ({mime})" if mime else "فایل"
    if message.text:
        return "دەق"
    return "پەیامێکی تر"


def build_poll_options(
    options: list[str],
    option_media: list[Any],
    strip_media: bool = False,
) -> list[InputPollOption]:
    """Poll options with the 'A. ' prefix (so option text is capped at 97
    chars -> 100 with the prefix, Telegram's limit). With strip_media=True
    every option is plain text: the last-resort publish fallback."""
    result: list[InputPollOption] = []
    for index, option in enumerate(options):
        poll_media = None
        if not strip_media:
            media = option_media[index] if index < len(option_media) else None
            if media and media.get("type") == "photo":
                poll_media = InputMediaPhoto(media=media["file_id"])
            elif media and media.get("type") == "sticker":
                poll_media = InputMediaSticker(media=media["file_id"])
        result.append(InputPollOption(text=f"{LETTERS[index]}. {option}", media=poll_media))
    return result


def parse_sticker_pack_link(text: str | None) -> str | None:
    """Pack name from a t.me/addstickers|addemoji link or a plain name."""
    text = (text or "").strip()
    if not text:
        return None
    match = re.search(
        r"(?:t\.me|telegram\.me)/add(?:stickers|emoji)/([A-Za-z0-9_]{1,64})(?:[/?#]|$)",
        text,
    )
    if match:
        return match.group(1)
    match = re.fullmatch(r"@?([A-Za-z0-9_]{1,64})", text)
    if match:
        return match.group(1)
    return None


def sanitize_set_name(base: str, bot_username: str, tag: str = "") -> str:
    """Build a valid set name: lowercase, only a-z/0-9/_, starts with a letter,
    no consecutive underscores, <=64 chars, ends with _by_<bot username>.
    The tag (e.g. part2) is kept even when a long base must be truncated."""
    base = (base or "").lower()
    if "_by_" in base:
        base = base.split("_by_")[0]
    base = re.sub(r"[^a-z0-9_]", "_", base)
    base = re.sub(r"_+", "_", base).strip("_")
    tag = re.sub(r"[^a-z0-9_]", "_", (tag or "").lower()).strip("_")
    if not base or not base[0].isalpha():
        base = f"pack_{base}" if base else "pack"
    suffix = f"_by_{(bot_username or 'bot').lower()}"
    tag_part = f"_{tag}" if tag else ""
    base = base[: max(1, 64 - len(suffix) - len(tag_part))].rstrip("_") or "pack"
    return f"{base}{tag_part}{suffix}"




def sticker_format_of(sticker: Any) -> str:
    if getattr(sticker, "is_video", False):
        return "video"
    if getattr(sticker, "is_animated", False):
        return "animated"
    return "static"


def chunk_list(items: list[Any], limit: int) -> list[list[Any]]:
    return [items[i : i + limit] for i in range(0, len(items), limit)]


async def remove_chat(chat_id: int) -> None:
    client = redis_client()
    try:
        await client.hdel(chats_key(), str(chat_id))
    finally:
        await client.aclose()


async def maybe_register_chat(bot: Bot, chat: Chat, bot_id: int | None = None) -> bool:
    """Remember a channel/group only when both the bot and owner are admins."""
    if chat.type not in {ChatType.GROUP, ChatType.SUPERGROUP, ChatType.CHANNEL}:
        return False
    try:
        if bot_id is None:
            bot_id = (await bot.get_me()).id
        bot_member = await bot.get_chat_member(chat.id, bot_id)
        owner_member = await bot.get_chat_member(chat.id, owner_id())
    except TelegramAPIError:
        # Transient API error: do NOT remove anything, just report failure.
        return False

    if bot_member.status not in {"administrator", "creator"}:
        await remove_chat(chat.id)
        return False
    if owner_member.status not in {"administrator", "creator"}:
        await remove_chat(chat.id)
        return False

    can_post = True
    if chat.type == ChatType.CHANNEL:
        can_post = bool(getattr(bot_member, "can_post_messages", False))
    if not can_post:
        await remove_chat(chat.id)
        return False

    title = chat.title or (f"@{chat.username}" if chat.username else str(chat.id))
    record = {
        "id": chat.id,
        "title": title,
        "username": chat.username,
        "type": chat.type.value if hasattr(chat.type, "value") else str(chat.type),
        "updated": int(time.time()),
    }
    client = redis_client()
    try:
        await client.hset(chats_key(), str(chat.id), json.dumps(record, ensure_ascii=False))
    finally:
        await client.aclose()
    return True


async def list_registered_chats(bot: Bot) -> list[dict[str, Any]]:
    """Re-validate cached chats, but never delete one for a transient error.

    Only a clear 'not found / kicked / deactivated / blocked' removes a chat.
    get_me is called once for the whole list (v2 called it per chat).
    """
    client = redis_client()
    try:
        raw = await client.hgetall(chats_key())
    finally:
        await client.aclose()

    try:
        bot_id: int | None = (await bot.get_me()).id
    except TelegramAPIError:
        bot_id = None

    chats: list[dict[str, Any]] = []
    for raw_id, raw_record in raw.items():
        try:
            record = json.loads(raw_record)
            chat_id = int(raw_id)
        except (ValueError, json.JSONDecodeError):
            continue
        try:
            chat = await bot.get_chat(chat_id)
        except TelegramAPIError as exc:
            text = str(exc).lower()
            if any(
                word in text
                for word in (
                    "not found",
                    "chat not found",
                    "kicked",
                    "deactivated",
                    "bot was blocked",
                    "blocked",
                )
            ):
                await remove_chat(chat_id)
            else:
                # Transient failure: keep the cached record as-is.
                record["id"] = chat_id
                chats.append(record)
            continue
        if await maybe_register_chat(bot, chat, bot_id=bot_id):
            record["title"] = chat.title or record.get("title") or str(chat.id)
            record["username"] = chat.username
            record["type"] = chat.type.value if hasattr(chat.type, "value") else str(chat.type)
            record["id"] = chat.id
            chats.append(record)
    return sorted(chats, key=lambda item: str(item.get("title", "")).lower())


def chat_button_label(chat: dict[str, Any]) -> str:
    icon = "📢" if chat.get("type") == "channel" else "👥"
    title = str(chat.get("title") or chat.get("id"))
    username = chat.get("username")
    label = f"{icon} {title}"
    if username:
        label += f" (@{username})"
    return label[:64]


async def ask_option_media_start(message: Message, state: FSMContext) -> None:
    await state.set_state(Form.option_media_choice)
    await message.answer(
        "✨ بۆ هەر هەڵبژاردنێک بە جیا وێنە یان ستیکەر زیاد دەکەیت؟\n"
        "دەتوانیت بۆ هەندێکیان دابنێیت و هەندێکیش بەبێ میدیا بهێڵیتەوە.",
        reply_markup=keyboard(
            [
                [("🖼🏷 بەڵێ، دانە دانە", "optionmedia:start", SUCCESS)],
                [("➡️ نا، بەردەوام بە", "optionmedia:skip", PRIMARY)],
                cancel_row(),
            ]
        ),
    )


async def ask_option_media_item(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    options = data.get("options", [])
    index = int(data.get("option_media_index", 0))
    if index >= len(options):
        await ask_explanation(message, state)
        return
    await state.set_state(Form.option_media_choice)
    await message.answer(
        f"🎨 هەڵبژاردنی {LETTERS[index]}:\n{options[index]}\n\n"
        "بۆ ئەم هەڵبژاردنە چی دادەنێیت؟",
        reply_markup=keyboard(
            [
                [
                    ("🖼 وێنە", "optionmedia:photo", PRIMARY),
                    ("🏷 ستیکەر", "optionmedia:sticker", SUCCESS),
                ],
                [
                    ("➡️ بێ میدیا", "optionmedia:next", PRIMARY),
                    ("✅ هەمووی تەواوە", "optionmedia:finish", SUCCESS),
                ],
                cancel_row(),
            ]
        ),
    )


async def ask_explanation(message: Message, state: FSMContext) -> None:
    await state.set_state(Form.explanation_choice)
    await message.answer(
        "💡 ڕوونکردنەوە زیاد دەکەیت؟\n"
        "ڕوونکردنەوەکە دوای وەڵامدانی هەڵە یان داگرتنی نیشانەی گڵۆپەکە پیشان دەدرێت.",
        reply_markup=keyboard(
            [
                [("📝 ڕوونکردنەوە زیاد بکە", "explanation:add", SUCCESS)],
                [("➡️ بێ ڕوونکردنەوە", "explanation:skip", PRIMARY)],
                cancel_row(),
            ]
        ),
    )


async def ask_description(message: Message, state: FSMContext) -> None:
    await state.set_state(Form.description_choice)
    await message.answer(
        "✍️ دەقی سەرەوەی کویزەکە زیاد دەکەیت؟\n"
        "ئەم دەقە لە سەرەوەی کویزەکەدا دەردەکەوێت و دەتوانێت تا 1024 پیت بێت.",
        reply_markup=keyboard(
            [
                [("✨ دەق زیاد بکە", "description:add", SUCCESS)],
                [("➡️ بێ دەق", "description:skip", PRIMARY)],
                cancel_row(),
            ]
        ),
    )


async def ask_media(message: Message, state: FSMContext) -> None:
    await state.set_state(Form.media_choice)
    await message.answer(
        "ستیکەر و وێنە لە کویزەکەت دادەنێیت یاخود نا؟",
        reply_markup=keyboard(
            [
                [
                    ("🖼 تەنها وێنە", "media:image", PRIMARY),
                    ("🏷 تەنها ستیکەر", "media:sticker", SUCCESS),
                ],
                [
                    ("🖼🏷 وێنە و ستیکەر", "media:both", SUCCESS),
                    ("➡️ هیچیان", "media:none", PRIMARY),
                ],
                cancel_row(),
            ]
        ),
    )


async def ask_voice_video(message: Message, state: FSMContext) -> None:
    """Optional voice/video step.

    Telegram quiz polls have no voice-note slot, so a voice/video is stored
    and sent as a separate message AFTER the poll succeeds (see publish()).
    """
    await state.set_state(Form.voice_video)
    await message.answer(
        "🎙 دەنگ یان ڤیدیۆ لەگەڵ کویزەکەدا دەنێریت؟\n"
        "دەنگ (voice)، ڤیدیۆ، ڤیدیۆی بازنەیی، دەنگ (audio) یان GIF — "
        "دوای ناردنی کویزەکە بە جیا دەنێردرێن.",
        reply_markup=keyboard(
            [
                [("🎙 دەنگ/ڤیدیۆ زیاد بکە", "voicevideo:add", SUCCESS)],
                [("➡️ بێ دەنگ/ڤیدیۆ", "voicevideo:skip", PRIMARY)],
                cancel_row(),
            ]
        ),
    )


@router.callback_query(StateFilter(Form.voice_video), F.data == "voicevideo:add")
async def voice_video_add(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message:
        return
    await callback.answer()
    await callback.message.answer(
        "🎙 دەنگ/ڤیدیۆکە بنێرە:\n"
        "دەنگ (voice)، ڤیدیۆ، ڤیدیۆی بازنەیی، دەنگ (audio) یان GIF.\n"
        "دەتوانیت چەند دانەیەک بنێریت (تا 5 دانە)، پاشان «تەواوە» دابگرە.",
        reply_markup=keyboard(
            [[("✅ تەواوە", "voicevideo:done", SUCCESS)], cancel_row()]
        ),
    )


@router.callback_query(StateFilter(Form.voice_video), F.data == "voicevideo:skip")
async def voice_video_skip(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message:
        return
    await state.update_data(extra_media=[])
    await callback.answer()
    await show_settings(callback.message, state)


@router.callback_query(StateFilter(Form.voice_video), F.data == "voicevideo:done")
async def voice_video_done(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message:
        return
    await callback.answer()
    await show_settings(callback.message, state)


@router.message(
    StateFilter(Form.voice_video),
    F.voice | F.video | F.video_note | F.audio | F.animation,
)
async def receive_voice_video(message: Message, state: FSMContext) -> None:
    kind: str | None = None
    file_id: str | None = None
    if message.voice:
        kind, file_id = "voice", message.voice.file_id
    elif message.video_note:
        kind, file_id = "video_note", message.video_note.file_id
    elif message.video:
        kind, file_id = "video", message.video.file_id
    elif message.audio:
        kind, file_id = "audio", message.audio.file_id
    elif message.animation:
        kind, file_id = "animation", message.animation.file_id
    if not kind or not file_id:
        return
    data = await state.get_data()
    extra = list(data.get("extra_media", []))
    if len(extra) >= 5:
        await message.answer("گەیشتیتە سنووری 5 دانە دەنگ/ڤیدیۆ. «تەواوە» دابگرە.")
        return
    extra.append({"type": kind, "file_id": file_id})
    await state.update_data(extra_media=extra)
    await message.answer(
        f"وەرگیرا ✅ ({len(extra)} دانە)\n"
        "یەکێکی تر بنێرە یان «تەواوە» دابگرە.",
        reply_markup=keyboard(
            [[("✅ تەواوە", "voicevideo:done", SUCCESS)], cancel_row()]
        ),
    )


@router.message(StateFilter(Form.voice_video))
async def voice_video_wrong_type(message: Message) -> None:
    await message.answer(
        f"ئەمە {received_kind(message)}ە، لەم هەنگاوەدا تەنها دەنگ (voice)، ڤیدیۆ، "
        "ڤیدیۆی بازنەیی، دەنگ (audio) یان GIF قبوڵ دەکرێت:",
        reply_markup=keyboard(
            [[("✅ تەواوە", "voicevideo:done", SUCCESS)], cancel_row()]
        ),
    )


def timer_label(seconds: int) -> str:
    return {
        0: "بێ کات",
        60: "1 خولەک",
        300: "5 خولەک",
        900: "15 خولەک",
        3600: "1 کاتژمێر",
        86400: "1 ڕۆژ",
        604800: "1 هەفتە",
    }.get(seconds, f"{seconds} چرکە")


def settings_keyboard(settings: dict[str, Any]) -> InlineKeyboardMarkup:
    def mark(key: str) -> str:
        return "✅" if settings.get(key) else "⬜"

    return keyboard(
        [
            [
                (f"{mark('show_usernames')} 👤 ناوی بەکارهێنەرەکان", "settings:toggle:show_usernames", PRIMARY),
                (f"{mark('shuffle')} 🔀 تێکەڵکردنی هەڵبژاردنەکان", "settings:toggle:shuffle", SUCCESS),
            ],
            [
                (f"{mark('revoting')} 🔁 گۆڕینی وەڵام", "settings:toggle:revoting", SUCCESS),
                (f"{mark('multiple_answers')} ☑️ چەند وەڵامێک", "settings:toggle:multiple_answers", PRIMARY),
            ],
            [
                (f"{mark('hide_results')} 🙈 شاردنەوەی ئەنجام", "settings:toggle:hide_results", PRIMARY),
                (f"{mark('members_only')} 👑 تەنها ئەندامە کۆنەکان", "settings:toggle:members_only", SUCCESS),
            ],
            [
                (f"{mark('notify_answers')} 🔔 ئاگادارم بکەرەوە", "settings:toggle:notify_answers", SUCCESS),
                (f"{mark('silent')} 🔕 بێ دەنگ", "settings:toggle:silent", PRIMARY),
            ],
            [
                (f"{mark('protect')} 🛡 پاراستنی ناوەڕۆک", "settings:toggle:protect", PRIMARY),
                (f"⏱ کات: {timer_label(int(settings.get('open_period', 0)))}", "settings:timer", SUCCESS),
            ],
            [("🌍 سنووردارکردن بە وڵات", "settings:country", PRIMARY)],
            [("🚀 بەردەوام بە", "settings:continue", SUCCESS)],
            cancel_row(),
        ]
    )


async def show_settings(message: Message, state: FSMContext, edit: bool = False) -> None:
    data = await state.get_data()
    settings = {**default_settings(), **data.get("settings", {})}
    await state.update_data(settings=settings)
    await state.set_state(Form.settings)
    text = (
        "⚙️ ڕێکخستنەکانی کویزەکە\n\n"
        "دوگمەکان دابگرە بۆ چالاککردن یان ناچالاککردن.\n"
        "👤 ناوی بەکارهێنەرەکان لە گروپدا دەردەکەون؛ کەناڵ لەوانەیە هەر بە نهێنی بیهێڵێتەوە."
    )
    if edit:
        try:
            await message.edit_text(text, reply_markup=settings_keyboard(settings))
            return
        except TelegramBadRequest:
            pass
    await message.answer(text, reply_markup=settings_keyboard(settings))


async def ask_target(message: Message, state: FSMContext, bot: Bot) -> None:
    await state.set_state(Form.target_choice)
    chats = await list_registered_chats(bot)
    rows: list[list[tuple]] = [[("💬 هەر لێرە بینێرە", "target:here", PRIMARY)]]
    for index, chat in enumerate(chats):
        style = SUCCESS if index % 2 == 0 else PRIMARY
        rows.append([(chat_button_label(chat), f"target:chat:{chat['id']}", style)])
    rows.append([("🔄 نوێکردنەوەی لیستەکە", "target:refresh", SUCCESS)])
    rows.append([("✍️ بە دەستی @username یان ID بنووسە", "target:other", PRIMARY)])
    rows.append(cancel_row())

    if chats:
        text = "🚀 کویزەکە بۆ کوێ بنێرم؟\nکەناڵ/گروپەکەت هەڵبژێرە:"
    else:
        text = (
            "🚀 کویزەکە بۆ کوێ بنێرم؟\n\n"
            "هێشتا هیچ کەناڵ/گروپێک لە لیستەکەدا نییە.\n"
            "بۆتەکە بکە بە ئەدمین و دەسەڵاتی پۆستکردنی پێ بدە؛ پاشان لە کەناڵەکە پۆستێک بکە "
            "یان لە گروپەکەدا /register بنێرە و لیستەکە نوێ بکەرەوە."
        )
    await message.answer(text, reply_markup=keyboard(rows))


def settings_summary(settings: dict[str, Any]) -> str:
    enabled = []
    labels = {
        "show_usernames": "ناوی بەکارهێنەرەکان",
        "shuffle": "تێکەڵکردن",
        "revoting": "گۆڕینی وەڵام",
        "multiple_answers": "چەند وەڵامێک",
        "hide_results": "شاردنەوەی ئەنجام",
        "members_only": "تەنها ئەندامە کۆنەکان",
        "notify_answers": "ئاگادارکردنەوە",
        "silent": "بێ دەنگ",
        "protect": "پاراستنی ناوەڕۆک",
    }
    for key, label in labels.items():
        if settings.get(key):
            enabled.append(label)
    if settings.get("open_period"):
        enabled.append(f"کات: {timer_label(int(settings['open_period']))}")
    if settings.get("country_codes"):
        enabled.append("وڵات: " + ", ".join(settings["country_codes"]))
    return "، ".join(enabled) if enabled else "ئاسایی"


async def show_preview(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    await state.set_state(Form.confirm)
    correct_ids = set(data.get("correct_ids", []))
    option_media = data.get("option_media", [])
    lines = []
    for index, option in enumerate(data.get("options", [])):
        mark = " ✅" if index in correct_ids else ""
        media = option_media[index] if index < len(option_media) else None
        media_mark = ""
        if media:
            media_mark = " 🖼" if media.get("type") == "photo" else " 🏷"
        lines.append(f"{LETTERS[index]}. {option}{media_mark}{mark}")

    description = data.get("description")
    text = "👑 پێش ناردن سەیری بکە:\n\n"
    if description:
        text += f"دەقی سەرەوە:\n{description}\n\n"
    text += (
        f"پرسیار:\n{data.get('question', '')}\n\n"
        "هەڵبژاردنەکان:\n"
        + "\n".join(lines)
        + f"\n\nڕوونکردنەوە: {data.get('explanation') or 'نییە'}"
        + f"\nوێنەی ڕوونکردنەوە: {'هەیە 🖼' if data.get('explanation_photo_file_id') else 'نییە'}"
        + f"\nوێنە/ستیکەری گشتی: {media_name(data.get('media_choice'))}"
        + f"\nدەنگ/ڤیدیۆ: {len(data.get('extra_media') or [])} دانە"
        + f"\nڕێکخستنەکان: {settings_summary(data.get('settings', {}))}"
        + f"\nشوێنی ناردن: {data.get('target_label', 'هەر لێرە')}"
    )
    await message.answer(
        text,
        reply_markup=keyboard(
            [
                [("🚀 کویزەکە بنێرە", "confirm:send", SUCCESS)],
                [("🔄 لە سەرەتاوە", "confirm:restart", PRIMARY)],
                cancel_row(),
            ]
        ),
    )


async def begin(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.update_data(
        correct_ids=[],
        option_media=[],
        option_media_index=0,
        explanation=None,
        explanation_photo_file_id=None,
        description=None,
        media_choice="none",
        photo_file_id=None,
        sticker_file_id=None,
        target_chat_id=None,
        target_label=None,
        extra_media=[],
        settings=default_settings(),
    )
    await state.set_state(Form.question)
    await message.answer(
        "✨ پرسیارەکەت بنووسە:\nدەتوانێت تا 300 پیت بێت.",
        reply_markup=cancel_keyboard(),
    )


@router.my_chat_member()
async def bot_membership_changed(event: ChatMemberUpdated, bot: Bot) -> None:
    if event.new_chat_member.status in {"administrator", "creator"}:
        await maybe_register_chat(bot, event.chat)
    else:
        await remove_chat(event.chat.id)


@router.channel_post()
async def channel_post_seen(message: Message, bot: Bot) -> None:
    await maybe_register_chat(bot, message.chat)


@router.message(Command("register"))
async def register_chat_command(message: Message, bot: Bot) -> None:
    if message.chat.type == ChatType.PRIVATE:
        await message.answer("ئەم فەرمانە لە گروپەکەدا بنێرە.", reply_markup=main_keyboard())
        return
    if await maybe_register_chat(bot, message.chat):
        await message.answer("✅ ئەم گروپە زیاد کرا بۆ لیستی کەناڵ/گروپەکانت.")
    else:
        await message.answer(
            "❌ زیاد نەکرا. دڵنیابە تۆ و بۆتەکە هەردووکتان ئەدمینن."
        )


@router.poll_answer()
async def poll_answer_received(answer: PollAnswer, bot: Bot) -> None:
    client = redis_client()
    try:
        raw = await client.get(f"quizbot:poll:{answer.poll_id}")
    finally:
        await client.aclose()
    if not raw:
        return
    try:
        meta = json.loads(raw)
    except json.JSONDecodeError:
        return

    if answer.user:
        name = answer.user.full_name
        if answer.user.username:
            name += f" (@{answer.user.username})"
    elif answer.voter_chat:
        name = answer.voter_chat.title or str(answer.voter_chat.id)
        if answer.voter_chat.username:
            name += f" (@{answer.voter_chat.username})"
    else:
        name = "بەکارهێنەرێکی نهێنی"

    options = meta.get("options", [])
    correct_ids = set(meta.get("correct_ids", []))
    chosen = []
    for index in answer.option_ids:
        if 0 <= index < len(options):
            mark = " ✅" if index in correct_ids else " ❌"
            chosen.append(f"{LETTERS[index]}. {options[index]}{mark}")
    if not chosen:
        chosen = ["وەڵامەکەی سڕییەوە"]
    try:
        await bot.send_message(
            owner_id(),
            f"🔔 وەڵامێکی نوێ\n\n👤 {name}\n❓ {meta.get('question', '')}\n"
            + "\n".join(chosen),
        )
    except TelegramAPIError:
        pass


@router.message(CommandStart())
@router.message(Command("newquiz"))
async def start(message: Message, state: FSMContext) -> None:
    if message.chat.type != ChatType.PRIVATE:
        await message.answer("بۆ دروستکردنی کویز، لە چاتی تایبەتی بۆتەکەدا /start بنێرە.")
        return
    await state.clear()
    await message.answer(
        "👑 سڵاو کاک یوسف!\n"
        "من کویزی تیلیگرامت بۆ دروست دەکەم بە وێنە، ستیکەر و ڕێکخستنی تایبەتەوە. ✨\n"
        "دوگمەکە دابگرە و هەنگاو بە هەنگاو بەردەوام بە.",
        reply_markup=main_keyboard(),
    )


@router.message(Command("cancel"))
async def cancel_command(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("هەڵوەشێنرایەوە.", reply_markup=main_keyboard())


@router.callback_query(F.data == "cancel")
async def cancel_callback(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.answer("هەڵوەشێنرایەوە")
    if callback.message:
        await callback.message.answer("هەڵوەشێنرایەوە.", reply_markup=main_keyboard())


@router.callback_query(F.data == "new")
async def new_quiz(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message or callback.message.chat.type != ChatType.PRIVATE:
        await callback.answer("لە چاتی تایبەتی بۆتەکەدا دروستی بکە.", show_alert=True)
        return
    await callback.answer()
    await begin(callback.message, state)


@router.callback_query(F.data == "chats:list")
async def chats_list(callback: CallbackQuery, bot: Bot) -> None:
    if not callback.message:
        return
    chats = await list_registered_chats(bot)
    await callback.answer()
    if chats:
        lines = ["📢 کەناڵ/گروپەکانت:\n"]
        lines.extend(chat_button_label(chat) for chat in chats)
        text = "\n".join(lines)
    else:
        text = (
            "هێشتا هیچ کەناڵ/گروپێک لە لیستەکەدا نییە.\n\n"
            "بۆتەکە بکە بە ئەدمین و دەسەڵاتی پۆستکردنی پێ بدە.\n"
            "پاشان لە کەناڵەکە پۆستێک بکە یان لە گروپەکەدا /register بنێرە."
        )
    await callback.message.answer(text, reply_markup=main_keyboard())


@router.message(StateFilter(Form.question), F.text)
async def receive_question(message: Message, state: FSMContext) -> None:
    question = (message.text or "").strip()
    if not question or len(question) > 300:
        await message.answer("پرسیارەکە دەبێت لە 1 تا 300 پیت بێت. دووبارە بینووسە:")
        return
    await state.update_data(question=question)
    await state.set_state(Form.options)
    await message.answer(
        "✨ تەنها هەڵبژاردنەکان بنێرە، هەر هەڵبژاردنێک لە دێڕێکدا.\n"
        "خۆم A و B و C و D و هتدت بۆ زیاد دەکەم. 👑\n\n"
        "دەتوانیت 2 تا 12 هەڵبژاردن بنووسیت.",
        reply_markup=cancel_keyboard(),
    )


@router.message(StateFilter(Form.question))
async def question_not_text(message: Message) -> None:
    await message.answer(f"ئەمە {received_kind(message)}ە، پرسیارەکە بە دەق بنووسە:")


async def show_correct_choices(
    message: Message, state: FSMContext, edit: bool = False
) -> None:
    data = await state.get_data()
    options = data.get("options", [])
    correct_ids = {
        int(item) for item in data.get("correct_ids", []) if 0 <= int(item) < len(options)
    }
    rows = []
    for index, option in enumerate(options):
        mark = "✅ " if index in correct_ids else ""
        style = SUCCESS if index % 2 == 0 else PRIMARY
        text = f"{mark}{LETTERS[index]}. {option}"
        if len(text) > 58:
            text = text[:55] + "..."
        rows.append([(text, f"correct:toggle:{index}", style)])
    rows.append([("🚀 تەواوە، بەردەوام بە", "correct:done", SUCCESS)])
    rows.append(cancel_row())
    text = (
        "🎯 وەڵامە ڕاستەکان هەڵبژێرە.\n"
        "دەتوانیت یەک وەڵام یان چەند وەڵامێکی ڕاست دیاری بکەیت، پاشان «تەواوە» دابگرە."
    )
    if edit:
        try:
            await message.edit_text(text, reply_markup=keyboard(rows))
            return
        except TelegramBadRequest:
            pass
    await message.answer(text, reply_markup=keyboard(rows))


@router.message(StateFilter(Form.options), F.text)
async def receive_options(message: Message, state: FSMContext) -> None:
    options = [clean_option(line) for line in (message.text or "").splitlines()]
    options = [option for option in options if option]
    if not 2 <= len(options) <= 12:
        await message.answer("دەبێت 2 تا 12 هەڵبژاردن بنووسیت، هەر یەکێک لە دێڕێکدا:")
        return
    if any(len(option) > 97 for option in options):
        await message.answer(
            "هەر هەڵبژاردنێک دەبێت لە 97 پیت زیاتر نەبێت، چونکە خۆم A. و B.ی بۆ زیاد دەکەم."
        )
        return
    await state.update_data(
        options=options,
        correct_ids=[],
        option_media=[None] * len(options),
        option_media_index=0,
    )
    await state.set_state(Form.correct)
    await show_correct_choices(message, state)


@router.message(StateFilter(Form.options))
async def options_not_text(message: Message) -> None:
    await message.answer(
        f"ئەمە {received_kind(message)}ە، هەڵبژاردنەکان بە دەق بنووسە، هەر یەکێک لە دێڕێکدا:"
    )


@router.callback_query(StateFilter(Form.correct), F.data.startswith("correct:toggle:"))
async def toggle_correct(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message or not callback.data:
        return
    try:
        index = int(callback.data.rsplit(":", 1)[1])
    except ValueError:
        await callback.answer("هەڵبژاردنەکە هەڵەیە.", show_alert=True)
        return
    data = await state.get_data()
    options = data.get("options", [])
    if not 0 <= index < len(options):
        await callback.answer("هەڵبژاردنەکە هەڵەیە.", show_alert=True)
        return
    correct_ids = set(data.get("correct_ids", []))
    if index in correct_ids:
        correct_ids.remove(index)
    else:
        correct_ids.add(index)
    await state.update_data(correct_ids=sorted(correct_ids))
    await callback.answer()
    await show_correct_choices(callback.message, state, edit=True)


@router.callback_query(StateFilter(Form.correct), F.data == "correct:done")
async def correct_done(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message:
        return
    data = await state.get_data()
    if not data.get("correct_ids"):
        await callback.answer("لانیکەم یەک وەڵامی ڕاست هەڵبژێرە.", show_alert=True)
        return
    settings = {**default_settings(), **data.get("settings", {})}
    if len(data["correct_ids"]) > 1:
        settings["multiple_answers"] = True
        await state.update_data(settings=settings)
    await callback.answer("وەڵامە ڕاستەکان دیاری کران ✅")
    await ask_option_media_start(callback.message, state)


@router.callback_query(StateFilter(Form.option_media_choice), F.data == "optionmedia:start")
async def option_media_start(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message:
        return
    await callback.answer()
    await ask_option_media_item(callback.message, state)


@router.callback_query(StateFilter(Form.option_media_choice), F.data == "optionmedia:skip")
async def option_media_skip_all(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message:
        return
    await callback.answer()
    await ask_explanation(callback.message, state)


@router.callback_query(
    StateFilter(Form.option_media_choice),
    F.data.in_({"optionmedia:photo", "optionmedia:sticker"}),
)
async def option_media_choose_type(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message or not callback.data:
        return
    media_type = callback.data.rsplit(":", 1)[1]
    data = await state.get_data()
    index = int(data.get("option_media_index", 0))
    options = data.get("options", [])
    await state.update_data(option_media_pending_type=media_type)
    await state.set_state(Form.option_media_wait)
    await callback.answer()
    await callback.message.answer(
        f"{'🖼 وێنەکە' if media_type == 'photo' else '🏷 ستیکەرەکە'} "
        f"بۆ هەڵبژاردنی {LETTERS[index]} بنێرە:\n{options[index]}",
        reply_markup=cancel_keyboard(),
    )


@router.callback_query(StateFilter(Form.option_media_choice), F.data == "optionmedia:next")
async def option_media_next(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message:
        return
    data = await state.get_data()
    await state.update_data(option_media_index=int(data.get("option_media_index", 0)) + 1)
    await callback.answer()
    await ask_option_media_item(callback.message, state)


@router.callback_query(StateFilter(Form.option_media_choice), F.data == "optionmedia:finish")
async def option_media_finish(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message:
        return
    await callback.answer()
    await ask_explanation(callback.message, state)


@router.message(StateFilter(Form.option_media_wait), F.photo | F.sticker | F.document)
async def receive_option_media(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    pending = data.get("option_media_pending_type")
    index = int(data.get("option_media_index", 0))
    options = data.get("options", [])
    if index < 0 or index >= len(options):
        # Stale index (e.g. options were re-entered): do not crash, move on.
        await state.update_data(option_media_index=0)
        await ask_explanation(message, state)
        return
    option_media = list(data.get("option_media", []))
    while len(option_media) < len(options):
        option_media.append(None)

    if pending == "photo" and message.photo:
        option_media[index] = {"type": "photo", "file_id": message.photo[-1].file_id}
    elif (
        pending == "photo"
        and message.document
        and (message.document.mime_type or "").startswith("image/")
    ):
        # Photo sent as a file/document: accept it by its file_id.
        option_media[index] = {"type": "photo", "file_id": message.document.file_id}
    elif pending == "sticker" and message.sticker:
        option_media[index] = {"type": "sticker", "file_id": message.sticker.file_id}
    else:
        expected = "وێنە" if pending == "photo" else "ستیکەر"
        await message.answer(
            f"ئەمە {received_kind(message)}ە، بەڵام لەم هەنگاوەدا {expected} داوا کراوە. "
            "تکایە هەمان جۆرە میدیایە بنێرە:"
        )
        return

    await state.update_data(
        option_media=option_media,
        option_media_index=index + 1,
        option_media_pending_type=None,
    )
    await message.answer("وەرگیرا ✅")
    await ask_option_media_item(message, state)


@router.message(StateFilter(Form.option_media_wait))
async def option_media_missing(message: Message) -> None:
    await message.answer(
        f"ئەمە {received_kind(message)}ە، تکایە وێنە یان ستیکەرەکە بنێرە:"
    )


@router.callback_query(StateFilter(Form.explanation_choice), F.data == "explanation:add")
async def explanation_add(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message:
        return
    await state.set_state(Form.explanation)
    await callback.answer()
    await callback.message.answer(
        "ڕوونکردنەوەکە بنووسە. دەبێت لە 200 پیت زیاتر نەبێت:",
        reply_markup=cancel_keyboard(),
    )


@router.callback_query(StateFilter(Form.explanation_choice), F.data == "explanation:skip")
async def explanation_skip(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message:
        return
    await state.update_data(explanation=None, explanation_photo_file_id=None)
    await callback.answer()
    await ask_description(callback.message, state)


@router.message(StateFilter(Form.explanation), F.text)
async def receive_explanation(message: Message, state: FSMContext) -> None:
    explanation = (message.text or "").strip()
    if len(explanation) > 200 or explanation.count("\n") > 2:
        await message.answer(
            "ڕوونکردنەوەکە دەبێت لە 200 پیت زیاتر نەبێت و لە 2 دێڕی نوێ زیاتر نەبێت. دووبارە بینووسە:"
        )
        return
    await state.update_data(explanation=explanation or None)
    await state.set_state(Form.explanation_media_choice)
    await message.answer(
        "🖼 وێنە بۆ ڕوونکردنەوەکە زیاد دەکەیت؟",
        reply_markup=keyboard(
            [
                [("🖼 وێنە زیاد بکە", "explanationmedia:add", SUCCESS)],
                [("➡️ بێ وێنە", "explanationmedia:skip", PRIMARY)],
                cancel_row(),
            ]
        ),
    )


@router.message(StateFilter(Form.explanation))
async def explanation_not_text(message: Message) -> None:
    await message.answer(f"ئەمە {received_kind(message)}ە، ڕوونکردنەوەکە بە دەق بنووسە:")


@router.callback_query(
    StateFilter(Form.explanation_media_choice), F.data == "explanationmedia:add"
)
async def explanation_media_add(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message:
        return
    await state.set_state(Form.explanation_photo)
    await callback.answer()
    await callback.message.answer(
        "وێنەی ڕوونکردنەوەکە بنێرە. وەک وێنە بینێرە، نەک وەک فایل:",
        reply_markup=cancel_keyboard(),
    )


@router.callback_query(
    StateFilter(Form.explanation_media_choice), F.data == "explanationmedia:skip"
)
async def explanation_media_skip(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message:
        return
    await state.update_data(explanation_photo_file_id=None)
    await callback.answer()
    await ask_description(callback.message, state)


@router.message(StateFilter(Form.explanation_photo), F.photo | F.document)
async def receive_explanation_photo(message: Message, state: FSMContext) -> None:
    file_id = None
    if message.photo:
        file_id = message.photo[-1].file_id
    elif message.document and (message.document.mime_type or "").startswith("image/"):
        file_id = message.document.file_id
    if not file_id:
        await message.answer(
            f"ئەمە {received_kind(message)}ە، وێنەی ڕوونکردنەوەکە تەنها وەک وێنە "
            "(یان وێنە وەک فایل) قبوڵ دەکرێت:"
        )
        return
    await state.update_data(explanation_photo_file_id=file_id)
    await message.answer("وێنەی ڕوونکردنەوەکە وەرگیرا ✅")
    await ask_description(message, state)


@router.message(StateFilter(Form.explanation_photo))
async def explanation_photo_missing(message: Message) -> None:
    await message.answer(
        f"ئەمە {received_kind(message)}ە، وێنەی ڕوونکردنەوەکە تەنها وەک وێنە "
        "(یان وێنە وەک فایل) قبوڵ دەکرێت:"
    )


@router.callback_query(StateFilter(Form.description_choice), F.data == "description:add")
async def description_add(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message:
        return
    await state.set_state(Form.description)
    await callback.answer()
    await callback.message.answer(
        "دەقی سەرەوەی کویزەکە بنووسە. دەتوانێت تا 1024 پیت بێت:",
        reply_markup=cancel_keyboard(),
    )


@router.callback_query(StateFilter(Form.description_choice), F.data == "description:skip")
async def description_skip(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message:
        return
    await state.update_data(description=None)
    await callback.answer()
    await ask_media(callback.message, state)


@router.message(StateFilter(Form.description), F.text)
async def receive_description(message: Message, state: FSMContext) -> None:
    description = (message.text or "").strip()
    if len(description) > 1024:
        await message.answer("دەقەکە دەبێت لە 1024 پیت زیاتر نەبێت. دووبارە بینووسە:")
        return
    await state.update_data(description=description or None)
    await ask_media(message, state)


@router.message(StateFilter(Form.description))
async def description_not_text(message: Message) -> None:
    await message.answer(f"ئەمە {received_kind(message)}ە، دەقەکە بە دەق بنووسە:")


@router.callback_query(StateFilter(Form.media_choice), F.data.startswith("media:"))
async def receive_media_choice(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message or not callback.data:
        return
    choice = callback.data.split(":", 1)[1]
    if choice not in {"image", "sticker", "both", "none"}:
        await callback.answer("هەڵبژاردنەکە هەڵەیە.", show_alert=True)
        return
    await state.update_data(media_choice=choice, photo_file_id=None, sticker_file_id=None)
    await callback.answer()
    if choice in {"image", "both"}:
        await state.set_state(Form.photo)
        await callback.message.answer(
            "وێنەکە بنێرە. وەک وێنە بینێرە، نەک وەک فایل:",
            reply_markup=cancel_keyboard(),
        )
    elif choice == "sticker":
        await state.set_state(Form.sticker)
        await callback.message.answer("ستیکەرەکە بنێرە:", reply_markup=cancel_keyboard())
    else:
        await ask_voice_video(callback.message, state)


@router.message(StateFilter(Form.photo), F.photo | F.document)
async def receive_photo(message: Message, state: FSMContext) -> None:
    file_id = None
    if message.photo:
        file_id = message.photo[-1].file_id
    elif message.document and (message.document.mime_type or "").startswith("image/"):
        file_id = message.document.file_id
    if not file_id:
        await message.answer(
            f"ئەمە {received_kind(message)}ە، لەم هەنگاوەدا تەنها وێنە قبوڵ دەکرێت "
            "(دەتوانیت وێنەکە وەک فایل/دۆکیومێنتیش بنێریت):"
        )
        return
    await state.update_data(photo_file_id=file_id)
    if (await state.get_data()).get("media_choice") == "both":
        await state.set_state(Form.sticker)
        await message.answer(
            "وێنەکە وەرگیرا ✅\nئێستا ستیکەرەکە بنێرە:",
            reply_markup=cancel_keyboard(),
        )
    else:
        await message.answer("وێنەکە وەرگیرا ✅")
        await ask_voice_video(message, state)


@router.message(StateFilter(Form.photo))
async def photo_missing(message: Message) -> None:
    await message.answer(
        f"ئەمە {received_kind(message)}ە، لەم هەنگاوەدا تەنها وێنە قبوڵ دەکرێت "
        "(دەتوانیت وێنەکە وەک فایل/دۆکیومێنتیش بنێریت):"
    )


@router.message(StateFilter(Form.sticker), F.sticker)
async def receive_sticker(message: Message, state: FSMContext) -> None:
    if not message.sticker:
        return
    await state.update_data(sticker_file_id=message.sticker.file_id)
    await message.answer("ستیکەرەکە وەرگیرا ✅")
    await ask_voice_video(message, state)


@router.message(StateFilter(Form.sticker))
async def sticker_missing(message: Message) -> None:
    await message.answer(f"ئەمە {received_kind(message)}ە، تکایە ستیکەرێک بنێرە:")


@router.callback_query(StateFilter(Form.settings), F.data.startswith("settings:toggle:"))
async def toggle_setting(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message or not callback.data:
        return
    key = callback.data.rsplit(":", 1)[1]
    data = await state.get_data()
    settings = {**default_settings(), **data.get("settings", {})}
    if key not in settings or not isinstance(settings[key], bool):
        await callback.answer("ڕێکخستنەکە هەڵەیە.", show_alert=True)
        return
    settings[key] = not settings[key]
    if key == "multiple_answers" and not settings[key] and len(data.get("correct_ids", [])) > 1:
        settings[key] = True
        await callback.answer(
            "چەند وەڵامێکی ڕاستت هەڵبژاردووە، بۆیە ئەمە دەبێت چالاک بێت.",
            show_alert=True,
        )
        return
    await state.update_data(settings=settings)
    await callback.answer()
    await show_settings(callback.message, state, edit=True)


@router.callback_query(StateFilter(Form.settings), F.data == "settings:timer")
async def cycle_timer(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message:
        return
    choices = [0, 60, 300, 900, 3600, 86400, 604800]
    data = await state.get_data()
    settings = {**default_settings(), **data.get("settings", {})}
    current = int(settings.get("open_period", 0))
    settings["open_period"] = choices[(choices.index(current) + 1) % len(choices)] if current in choices else 0
    await state.update_data(settings=settings)
    await callback.answer(timer_label(settings["open_period"]))
    await show_settings(callback.message, state, edit=True)


@router.callback_query(StateFilter(Form.settings), F.data == "settings:country")
async def country_codes_start(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message:
        return
    await state.set_state(Form.country_codes)
    await callback.answer()
    await callback.message.answer(
        "🌍 کۆدی وڵاتەکان بنووسە، وەک:\nIQ, TR, IR\n\n"
        "ئەمە تەنها بۆ کەناڵ کاردەکات. بۆ هەڵوەشاندنەوەی سنوورەکە «هەموو وڵاتەکان» دابگرە.",
        reply_markup=keyboard(
            [
                [("🌍 هەموو وڵاتەکان", "settings:country:all", SUCCESS)],
                cancel_row(),
            ]
        ),
    )


@router.callback_query(StateFilter(Form.country_codes), F.data == "settings:country:all")
async def country_codes_all(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message:
        return
    data = await state.get_data()
    settings = {**default_settings(), **data.get("settings", {}), "country_codes": []}
    await state.update_data(settings=settings)
    await callback.answer()
    await show_settings(callback.message, state)


@router.message(StateFilter(Form.country_codes), F.text)
async def receive_country_codes(message: Message, state: FSMContext) -> None:
    codes = [code.upper() for code in re.split(r"[\s,]+", (message.text or "").strip()) if code]
    if not codes or len(codes) > 12 or any(not re.fullmatch(r"[A-Z]{2}", code) for code in codes):
        await message.answer("کۆدەکان دەبێت دوو پیت بن، وەک IQ, TR. دووبارە بینووسە:")
        return
    data = await state.get_data()
    settings = {**default_settings(), **data.get("settings", {}), "country_codes": codes}
    await state.update_data(settings=settings)
    await show_settings(message, state)


@router.callback_query(StateFilter(Form.settings), F.data == "settings:continue")
async def settings_continue(callback: CallbackQuery, state: FSMContext, bot: Bot) -> None:
    if not callback.message:
        return
    await callback.answer()
    await ask_target(callback.message, state, bot)


@router.callback_query(StateFilter(Form.target_choice), F.data == "target:here")
async def target_here(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message:
        return
    await state.update_data(target_chat_id=callback.message.chat.id, target_label="هەر لێرە")
    await callback.answer()
    await show_preview(callback.message, state)


@router.callback_query(StateFilter(Form.target_choice), F.data == "target:refresh")
async def target_refresh(callback: CallbackQuery, state: FSMContext, bot: Bot) -> None:
    if not callback.message:
        return
    await callback.answer("لیستەکە نوێ کرایەوە 🔄")
    await ask_target(callback.message, state, bot)


@router.callback_query(StateFilter(Form.target_choice), F.data.startswith("target:chat:"))
async def target_registered_chat(callback: CallbackQuery, state: FSMContext, bot: Bot) -> None:
    if not callback.message or not callback.data:
        return
    try:
        chat_id = int(callback.data.rsplit(":", 1)[1])
        chat = await bot.get_chat(chat_id)
    except (ValueError, TelegramAPIError):
        await callback.answer("ئەم کەناڵ/گروپە نەدۆزرایەوە.", show_alert=True)
        return
    if not await maybe_register_chat(bot, chat):
        await callback.answer(
            "بۆتەکە یان تۆ لەوێ ئەدمین نین، یان بۆتەکە دەسەڵاتی پۆستکردنی نییە.",
            show_alert=True,
        )
        return
    label = chat.title or (f"@{chat.username}" if chat.username else str(chat.id))
    if chat.username:
        label += f" (@{chat.username})"
    await state.update_data(target_chat_id=chat.id, target_label=label)
    await callback.answer()
    await show_preview(callback.message, state)


@router.callback_query(StateFilter(Form.target_choice), F.data == "target:other")
async def target_other(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message:
        return
    await state.set_state(Form.target)
    await callback.answer()
    await callback.message.answer(
        "ناوی بەکارهێنەری کەناڵ/گروپەکە یان IDیەکەی بنووسە.\n\n"
        "نموونە: @channelname\nیان: -1001234567890\n\n"
        "بۆتەکە دەبێت لە کەناڵ/گروپەکەدا ئەدمین بێت و دەسەڵاتی پۆستکردنی هەبێت.",
        reply_markup=cancel_keyboard(),
    )


@router.message(StateFilter(Form.target), F.text)
async def receive_target(message: Message, state: FSMContext, bot: Bot) -> None:
    text = (message.text or "").strip()
    match = re.search(r"(?:https?://)?t\.me/([A-Za-z0-9_]{5,})", text)
    if match:
        target: int | str = f"@{match.group(1)}"
    elif re.fullmatch(r"@[A-Za-z0-9_]{5,}", text):
        target = text
    elif re.fullmatch(r"-?\d+", text):
        target = int(text)
    else:
        await message.answer("ئەمە ڕاست نییە. @username یان IDی کەناڵ/گروپەکە بنووسە:")
        return
    try:
        chat = await bot.get_chat(target)
    except TelegramAPIError:
        await message.answer("ئەم کەناڵ/گروپە نەدۆزرایەوە. دووبارە بینووسە:")
        return
    await maybe_register_chat(bot, chat)
    label = chat.title or (f"@{chat.username}" if chat.username else str(chat.id))
    if chat.username:
        label += f" (@{chat.username})"
    await state.update_data(target_chat_id=chat.id, target_label=label)
    await show_preview(message, state)


@router.message(StateFilter(Form.target))
async def target_not_text(message: Message) -> None:
    await message.answer(
        f"ئەمە {received_kind(message)}ە، @username یان IDی کەناڵ/گروپەکە بە دەق بنووسە:"
    )


async def _send_extra_media(bot: Bot, target: int | str, data: dict[str, Any]) -> list[str]:
    """Send stored voice/video items AFTER the poll exists. One failing item
    never blocks the others; failures are reported as a note, not an error."""
    notes: list[str] = []
    for item in data.get("extra_media") or []:
        kind = item.get("type")
        file_id = item.get("file_id")
        if not kind or not file_id:
            continue
        try:
            if kind == "voice":
                await bot.send_voice(chat_id=target, voice=file_id)
            elif kind == "video":
                await bot.send_video(chat_id=target, video=file_id)
            elif kind == "video_note":
                await bot.send_video_note(chat_id=target, video_note=file_id)
            elif kind == "audio":
                await bot.send_audio(chat_id=target, audio=file_id)
            elif kind == "animation":
                await bot.send_animation(chat_id=target, animation=file_id)
        except TelegramAPIError:
            notes.append(f"میدیای {kind} نەنێردرا.")
    return notes


async def publish(bot: Bot, data: dict[str, Any]) -> str | None:
    """Send the quiz poll, then its accompanying media.

    Media (photo/sticker/voice/video) is ONLY sent after send_poll succeeds,
    so a failed poll can never leave stray messages in the target chat.
    """
    target = data["target_chat_id"]
    chat = await bot.get_chat(target)
    settings = {**default_settings(), **data.get("settings", {})}
    photo_id = data.get("photo_file_id")
    sticker_id = data.get("sticker_file_id")
    explanation_photo_id = data.get("explanation_photo_file_id")
    option_media = data.get("option_media", [])
    options = list(data["options"])
    # Drop stale correct ids (e.g. options were re-entered with fewer items).
    correct_ids = sorted(
        {int(item) for item in data.get("correct_ids", []) if 0 <= int(item) < len(options)}
    )

    is_channel = chat.type == ChatType.CHANNEL
    poll: dict[str, Any] = {
        "chat_id": target,
        "question": data["question"],
        "options": build_poll_options(options, option_media),
        "type": "quiz",
        "correct_option_ids": correct_ids,
        "explanation": data.get("explanation"),
        "explanation_media": (
            InputMediaPhoto(media=explanation_photo_id) if explanation_photo_id else None
        ),
        "description": data.get("description"),
        "media": InputMediaPhoto(media=photo_id) if photo_id else None,
        "is_anonymous": not bool(settings.get("show_usernames")),
        # Quiz polls never allow multiple answers per voter; several correct
        # options are carried by correct_option_ids instead.
        "allows_multiple_answers": False,
        "allows_revoting": bool(settings.get("revoting")),
        "shuffle_options": bool(settings.get("shuffle")),
        "allow_adding_options": False,
        "hide_results_until_closes": bool(settings.get("hide_results")),
        "members_only": bool(settings.get("members_only")) if is_channel else False,
        "country_codes": settings.get("country_codes", []) if is_channel else [],
        "open_period": int(settings.get("open_period", 0)) or None,
        "disable_notification": bool(settings.get("silent")),
        "protect_content": bool(settings.get("protect")),
    }

    note = None
    media_stripped = False
    try:
        sent = await bot.send_poll(**poll)
    except TelegramBadRequest:
        # Channels may force anonymous voting or reject channel-only settings.
        fallback = dict(poll)
        fallback["is_anonymous"] = True
        fallback["members_only"] = False
        fallback["country_codes"] = []
        try:
            sent = await bot.send_poll(**fallback)
            if settings.get("show_usernames"):
                note = "کەناڵەکە ناوی بەکارهێنەرەکانی پیشان نەدا، بۆیە کویزەکە بە نهێنی نێردرا."
        except TelegramBadRequest:
            # Last safe fallback: strip description/media/explanation AND the
            # per-option media too (plain text options) -- if option media is
            # what Telegram rejects, keeping it would fail every retry.
            fallback.update(
                {
                    "options": build_poll_options(options, option_media, strip_media=True),
                    "description": None,
                    "media": None,
                    "explanation_media": None,
                    "hide_results_until_closes": False,
                    "open_period": None,
                    "disable_notification": False,
                    "protect_content": False,
                }
            )
            media_stripped = True
            sent = await bot.send_poll(**fallback)
            note = "هەندێک ڕێکخستن لەو شوێنەدا قبوڵ نەکران، بەڵام کویزەکە نێردرا."

    # The poll exists now: send the accompanying media, each failure isolated.
    media_notes: list[str] = []
    if sent and sent.poll:
        if media_stripped and photo_id:
            try:
                await bot.send_photo(chat_id=target, photo=photo_id)
            except TelegramAPIError:
                media_notes.append("وێنە گشتییەکە نەنێردرا.")
        if sticker_id:
            try:
                await bot.send_sticker(chat_id=target, sticker=sticker_id)
            except TelegramAPIError:
                media_notes.append("ستیکەرەکە نەنێردرا.")
        media_notes.extend(await _send_extra_media(bot, target, data))

    if media_notes:
        note = (note + "\n" if note else "") + "\n".join(media_notes)

    if settings.get("notify_answers") and sent and sent.poll:
        # open_period is at most 7 days (604800s); 30 days always covers it.
        client = redis_client()
        try:
            await client.set(
                f"quizbot:poll:{sent.poll.id}",
                json.dumps(
                    {
                        "question": data["question"],
                        "options": data["options"],
                        "correct_ids": data["correct_ids"],
                    },
                    ensure_ascii=False,
                ),
                ex=60 * 60 * 24 * 30,
            )
        finally:
            await client.aclose()
    return note


@router.callback_query(StateFilter(Form.confirm), F.data == "confirm:restart")
async def restart(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message:
        return
    await callback.answer()
    await begin(callback.message, state)


@router.callback_query(StateFilter(Form.confirm), F.data == "confirm:send")
async def confirm_send(callback: CallbackQuery, state: FSMContext, bot: Bot) -> None:
    if not callback.message:
        return
    data = await state.get_data()
    if not {"question", "options", "correct_ids", "target_chat_id"}.issubset(data):
        await callback.answer("زانیارییەکان تەواو نین. لە سەرەتاوە دەست پێبکە.", show_alert=True)
        return
    await callback.answer("کویزەکە دەنێردرێت...")
    try:
        note = await publish(bot, data)
    except TelegramAPIError as exc:
        await callback.message.answer(
            "کویزەکە نەنێردرا ❌\n"
            "دڵنیابە بۆتەکە لە کەناڵ/گروپەکەدا ئەدمینە و دەسەڵاتی پۆستکردنی هەیە.\n\n"
            f"هەڵەکە: {exc}",
            reply_markup=keyboard(
                [
                    [("🚀 دووبارە هەوڵ بدە", "confirm:send", SUCCESS)],
                    [("🔄 لە سەرەتاوە", "confirm:restart", PRIMARY)],
                    cancel_row(),
                ]
            ),
        )
        return
    await state.clear()
    text = "👑 کویزەکە بە سەرکەوتوویی نێردرا ✅"
    if note:
        text += f"\n\n{note}"
    await callback.message.answer(text, reply_markup=main_keyboard())


# ---------------------------------------------------------------------------
# Sticker tools (v3): clone a pack, sticker -> premium emoji, emoji -> sticker
# ---------------------------------------------------------------------------
# Telegram limits (Bot API, verified 2026-12-11):
# - A sticker set has at most 120 stickers; a custom-emoji set at most 200.
# - createNewStickerSet takes 1-50 stickers at creation; the rest are added
#   with addStickerToSet, one by one.
# - A set name is 1-64 chars, only a-z / 0-9 / _, must start with a letter,
#   no consecutive underscores, and must end in "_by_<bot username>".
# - A VIDEO sticker can never become a custom emoji (custom emoji are only
#   static WEBP/PNG or animated TGS, 100x100). Video stickers are rejected
#   with an explanation, never silently dropped.
# - A typed unicode emoji has no file behind it, so it cannot be converted;
#   the user must send a real premium (custom) emoji.
# ---------------------------------------------------------------------------

STICKER_SET_LIMIT = 120
EMOJI_SET_LIMIT = 200
CREATE_INITIAL_LIMIT = 50










async def _bot_username(bot: Bot) -> str:
    try:
        me = await bot.get_me()
        return (me.username or "").lower()
    except TelegramAPIError:
        return ""


async def download_sticker_bytes(bot: Bot, file_id: str) -> bytes:
    file = await bot.get_file(file_id)
    if not file.file_path:
        raise ValueError("Telegram file path نەدۆزرایەوە.")
    data = await bot.download_file(file.file_path)
    if data is None:
        raise ValueError("داگرتنی فایلەکە سەرکەوتوو نەبوو.")
    return data.read()


async def upload_sticker(bot: Bot, user_id: int, data: bytes, fmt: str, filename: str) -> str:
    uploaded = await bot.upload_sticker_file(
        user_id=user_id,
        sticker=BufferedInputFile(data, filename=filename),
        sticker_format=fmt,
    )
    return uploaded.file_id


async def _free_set_name(bot: Bot, name: str) -> str:
    """If Telegram already has a set with this name, bump it (_2, _3, ...)."""
    candidate = name
    number = 2
    while number <= 20:
        try:
            await bot.get_sticker_set(candidate)
        except TelegramAPIError:
            return candidate
        if "_by_" in candidate:
            base, _, suffix = candidate.rpartition("_by_")
            base = re.sub(r"_\d+$", "", base)
            candidate = f"{base}_{number}_by_{suffix}"
        else:
            candidate = f"{candidate}_{number}"
        number += 1
    return candidate


def _input_sticker(item: dict[str, Any]) -> InputSticker:
    return InputSticker(
        sticker=item["file_id"],
        format=item["format"],
        emoji_list=item.get("emoji_list") or ["⭐"],
        mask_position=item.get("mask_position"),
    )


async def create_sticker_set_with_items(
    bot: Bot,
    user_id: int,
    name: str,
    title: str,
    items: list[dict[str, Any]],
    sticker_type: str,
    needs_repainting: bool = False,
) -> None:
    """createNewStickerSet takes at most 50 stickers; add the rest one by one."""
    await bot.create_new_sticker_set(
        user_id=user_id,
        name=name,
        title=(title or "Stickers")[:64],
        stickers=[_input_sticker(item) for item in items[:CREATE_INITIAL_LIMIT]],
        sticker_type=sticker_type,
        needs_repainting=needs_repainting if needs_repainting else None,
    )
    for item in items[CREATE_INITIAL_LIMIT:]:
        await bot.add_sticker_to_set(user_id=user_id, name=name, sticker=_input_sticker(item))


async def build_uploaded_items(
    bot: Bot,
    user_id: int,
    stickers: list[Any],
    progress: Callable[[int, int], Awaitable[None]] | None = None,
) -> list[dict[str, Any]]:
    """Download each sticker and re-upload it; returns InputSticker-ready items."""
    items: list[dict[str, Any]] = []
    ext = {"static": "webp", "animated": "tgs", "video": "webm"}
    for pos, sticker in enumerate(stickers):
        fmt = sticker_format_of(sticker)
        data = await download_sticker_bytes(bot, sticker.file_id)
        file_id = await upload_sticker(
            bot, user_id, data, fmt, f"sticker_{pos}.{ext[fmt]}"
        )
        emoji = getattr(sticker, "emoji", None)
        items.append(
            {
                "file_id": file_id,
                "format": fmt,
                "emoji_list": [emoji] if emoji else ["⭐"],
                "mask_position": getattr(sticker, "mask_position", None),
            }
        )
        if progress and (pos + 1) % 10 == 0:
            await progress(pos + 1, len(stickers))
    return items


def stickers_keyboard() -> InlineKeyboardMarkup:
    return keyboard(
        [
            [("📋 کۆپیکردنی پەکێک", "stickers:clone", SUCCESS)],
            [("🏷➡️😀 ستیکەر بکە بە ئیمۆجی پرێمیوم", "stickers:toemoji", PRIMARY)],
            [("😀➡️🏷 ئیمۆجی پرێمیوم بکە بە ستیکەر", "stickers:tosticker", SUCCESS)],
            [("🏠 گەڕانەوە بۆ سەرەتا", "stickers:home", PRIMARY)],
            cancel_row(),
        ]
    )


async def show_stickers_menu(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "🎭 ستیکەر و ئیمۆجی\n\n"
        "یەکێک هەڵبژێرە:\n"
        "📋 کۆپیکردنی پەکێک — لینکی پەکەکە بنێرە\n"
        "🏷➡️😀 ستیکەر بکە بە ئیمۆجی پرێمیوم\n"
        "😀➡️🏷 ئیمۆجی پرێمیوم بکە بە ستیکەر",
        reply_markup=stickers_keyboard(),
    )


@router.message(Command("stickers"))
async def stickers_command(message: Message, state: FSMContext) -> None:
    if message.chat.type != ChatType.PRIVATE:
        await message.answer("لە چاتی تایبەتی بۆتەکەدا /stickers بنێرە.")
        return
    await show_stickers_menu(message, state)


@router.callback_query(F.data == "stickers:menu")
async def stickers_menu_button(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message:
        return
    await callback.answer()
    await show_stickers_menu(callback.message, state)


@router.callback_query(F.data == "stickers:home")
async def stickers_home(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message:
        return
    await state.clear()
    await callback.answer()
    await callback.message.answer("👑 سڵاو کاک یوسف!", reply_markup=main_keyboard())


# --- A) Clone a sticker pack ---------------------------------------------

async def ask_clone(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(StickerTools.clone_wait)
    await message.answer(
        "📋 لینکی پەکەکە بنێرە، یان تەنها ناوی پەکەکە بنووسە.\n\n"
        "نموونە:\nhttps://t.me/addstickers/animals\n"
        "یان: animals\n\n"
        "دەتوانیت ستیکەرێکیش لە پەکەکە بنێریت و خۆم پەکەکەی دەدۆزمەوە.",
        reply_markup=cancel_keyboard(),
    )


@router.message(Command("clone"))
async def clone_command(message: Message, state: FSMContext) -> None:
    if message.chat.type != ChatType.PRIVATE:
        await message.answer("لە چاتی تایبەتی بۆتەکەدا /clone بنێرە.")
        return
    await ask_clone(message, state)


@router.callback_query(F.data == "stickers:clone")
async def clone_button(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message:
        return
    await callback.answer()
    await ask_clone(callback.message, state)


@router.message(StateFilter(StickerTools.clone_wait))
async def clone_receive(message: Message, state: FSMContext, bot: Bot) -> None:
    name: str | None = None
    if message.sticker and message.sticker.set_name:
        name = message.sticker.set_name
    elif message.text:
        name = parse_sticker_pack_link(message.text)
    if not name:
        await message.answer(
            f"ئەمە {received_kind(message)}ە. لینکی پەکەکە (t.me/addstickers/...) یان ناوی پەکەکە بنێرە، یان ستیکەرێک لە پەکەکە بنێرە:",
            reply_markup=cancel_keyboard(),
        )
        return
    await state.clear()
    await do_clone(message, bot, name)


async def do_clone(message: Message, bot: Bot, name: str) -> None:
    user_id = message.from_user.id if message.from_user else owner_id()
    progress_msg = await message.answer(f"⏳ پەکی «{name}» دەهێنرێت...")
    try:
        try:
            pack = await bot.get_sticker_set(name)
        except TelegramBadRequest:
            await progress_msg.edit_text(
                "❌ پەکەکە نەدۆزرایەوە.\n"
                "دڵنیابە لینکەکە ڕاستە و پەکەکە گشتییە (تایبەت نییە)."
            )
            return
        if not pack.stickers:
            await progress_msg.edit_text("❌ ئەم پەکە هیچ ستیکەرێکی تێدا نییە.")
            return
        bot_username = await _bot_username(bot)
        sticker_type = str(getattr(pack, "sticker_type", "regular") or "regular")
        limit = EMOJI_SET_LIMIT if sticker_type == "custom_emoji" else STICKER_SET_LIMIT

        async def progress(done: int, total: int) -> None:
            try:
                await progress_msg.edit_text(f"⏳ {done}/{total} ستیکەر ئامادە کرا...")
            except TelegramBadRequest:
                pass

        # A set normally has one format; split by format if it is mixed.
        groups: dict[str, list[Any]] = {}
        for sticker in pack.stickers:
            groups.setdefault(sticker_format_of(sticker), []).append(sticker)
        total_sets = sum(len(chunk_list(group, limit)) for group in groups.values())
        links: list[str] = []
        part = 0
        for group in groups.values():
            for chunk in chunk_list(group, limit):
                part += 1
                tag = f"part{part}" if total_sets > 1 else ""
                set_name = sanitize_set_name(pack.name, bot_username, tag=tag)
                set_name = await _free_set_name(bot, set_name)
                items = await build_uploaded_items(bot, user_id, chunk, progress)
                title = (pack.title or "Stickers")[:64]
                if total_sets > 1:
                    title = f"{title} ({part})"[:64]
                await create_sticker_set_with_items(
                    bot, user_id, set_name, title, items, sticker_type
                )
                kind = "addemoji" if sticker_type == "custom_emoji" else "addstickers"
                links.append(f"https://t.me/{kind}/{set_name}")
        text = "✅ پەکەکە کۆپی کرا:\n\n" + "\n".join(links)
        if len(links) > 1:
            text += (
                f"\n\n⚠️ پەکەکە {len(pack.stickers)} ستیکەری هەبوو، "
                f"بۆیە کرا بە {len(links)} بەش (هەر بەشێک تا {limit} ستیکەر)."
            )
        await progress_msg.edit_text(text)
    except TelegramAPIError as exc:
        try:
            await progress_msg.edit_text(
                "❌ کۆپیکردنەکە سەرکەوتوو نەبوو.\n"
                "لەوانەیە تیلیگرام فۆرماتەکە قبوڵ نەکات یان پەکەکە زۆر گەورە بێت.\n\n"
                f"هەڵەکە: {exc}"
            )
        except TelegramBadRequest:
            pass


# --- B) Sticker -> premium (custom) emoji --------------------------------

async def ask_to_emoji(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(StickerTools.to_emoji_collect)
    await state.update_data(to_emoji_items=[])
    await message.answer(
        "🏷➡️😀 ستیکەرەکان بنێرە و دوای تەواوبوون «تەواوە» دابگرە.\n\n"
        "⚠️ ستیکەری ڤیدیۆ نابێتە ئیمۆجی پرێمیوم؛ تەنها ستیکەری وێنە (static) و جووڵاو (animated) دەبێتە ئیمۆجی.",
        reply_markup=keyboard(
            [[("✅ تەواوە", "toemoji:done", SUCCESS)], cancel_row()]
        ),
    )


@router.message(Command("toemoji"))
async def to_emoji_command(message: Message, state: FSMContext) -> None:
    if message.chat.type != ChatType.PRIVATE:
        await message.answer("لە چاتی تایبەتی بۆتەکەدا /toemoji بنێرە.")
        return
    await ask_to_emoji(message, state)


@router.callback_query(F.data == "stickers:toemoji")
async def to_emoji_button(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message:
        return
    await callback.answer()
    await ask_to_emoji(callback.message, state)


@router.message(StateFilter(StickerTools.to_emoji_collect), F.sticker)
async def to_emoji_receive_sticker(message: Message, state: FSMContext) -> None:
    sticker = message.sticker
    if not sticker:
        return
    if sticker.is_video:
        await message.answer(
            "❌ ئەم ستیکەرە ڤیدیۆیە و نابێتە ئیمۆجی پرێمیوم.\n"
            "تیلیگرام تەنها ستیکەری وێنە (static) و جووڵاو (animated) دەکاتە ئیمۆجی.\n"
            "ئەمە زیاد نەکرا؛ ستیکەرێکی تر بنێرە.",
            reply_markup=keyboard(
                [[("✅ تەواوە", "toemoji:done", SUCCESS)], cancel_row()]
            ),
        )
        return
    data = await state.get_data()
    items = list(data.get("to_emoji_items", []))
    if len(items) >= EMOJI_SET_LIMIT:
        await message.answer(
            f"❌ گەیشتیتە سنووری {EMOJI_SET_LIMIT} ئیمۆجی بۆ یەک پەک. «تەواوە» دابگرە."
        )
        return
    items.append(
        {
            "file_id": sticker.file_id,
            "format": sticker_format_of(sticker),
            "emoji_list": [sticker.emoji] if sticker.emoji else ["⭐"],
            "mask_position": None,
        }
    )
    await state.update_data(to_emoji_items=items)
    await message.answer(
        f"وەرگیرا ✅ ({len(items)} دانە)\nستیکەرێکی تر بنێرە یان «تەواوە» دابگرە.",
        reply_markup=keyboard(
            [[("✅ تەواوە", "toemoji:done", SUCCESS)], cancel_row()]
        ),
    )


@router.message(StateFilter(StickerTools.to_emoji_collect))
async def to_emoji_wrong_type(message: Message) -> None:
    await message.answer(
        f"ئەمە {received_kind(message)}ە، لەم هەنگاوەدا تەنها ستیکەر قبوڵ دەکرێت.\n"
        "ستیکەرەکان بنێرە و دوای تەواوبوون «تەواوە» دابگرە.",
        reply_markup=keyboard(
            [[("✅ تەواوە", "toemoji:done", SUCCESS)], cancel_row()]
        ),
    )


@router.callback_query(StateFilter(StickerTools.to_emoji_collect), F.data == "toemoji:done")
async def to_emoji_done(callback: CallbackQuery, state: FSMContext, bot: Bot) -> None:
    if not callback.message:
        return
    data = await state.get_data()
    raw_items = list(data.get("to_emoji_items", []))
    if not raw_items:
        await callback.answer("هیچ ستیکەرێک نەنێردراوە.", show_alert=True)
        return
    await callback.answer("ئیمۆجییەکان دروست دەکرێن...")
    await state.clear()
    user_id = callback.from_user.id
    progress_msg = await callback.message.answer(
        f"⏳ {len(raw_items)} ستیکەر دەکرێنە ئیمۆجی پرێمیوم..."
    )
    try:
        bot_username = await _bot_username(bot)
        set_name = sanitize_set_name(f"emoji_{secrets.token_hex(3)}", bot_username)
        set_name = await _free_set_name(bot, set_name)
        # Re-upload through Telegram so the files are valid InputStickers.
        items: list[dict[str, Any]] = []
        ext = {"static": "webp", "animated": "tgs", "video": "webm"}
        for pos, raw in enumerate(raw_items):
            data = await download_sticker_bytes(bot, raw["file_id"])
            fid = await upload_sticker(
                bot, user_id, data, raw["format"], f"sticker_{pos}.{ext[raw['format']]}"
            )
            items.append(
                {
                    "file_id": fid,
                    "format": raw["format"],
                    "emoji_list": raw.get("emoji_list") or ["⭐"],
                    "mask_position": None,
                }
            )
        await create_sticker_set_with_items(
            bot, user_id, set_name, "ئیمۆجی پرێمیوم", items, "custom_emoji"
        )
        await progress_msg.edit_text(
            "✅ ئیمۆجی پرێمیومەکانت ئامادەن:\n\n"
            f"https://t.me/addemoji/{set_name}\n\n"
            "تێبینی: بەکارهێنانی ئیمۆجی پرێمیوم پێویستی بە Telegram Premium هەیە."
        )
    except TelegramAPIError as exc:
        try:
            await progress_msg.edit_text(
                "❌ دروستکردنی ئیمۆجییەکان سەرکەوتوو نەبوو.\n"
                "لەوانەیە تیلیگرام قەبارە یان فۆرماتی ستیکەرەکە قبوڵ نەکات.\n\n"
                f"هەڵەکە: {exc}"
            )
        except TelegramBadRequest:
            pass


# --- C) Premium (custom) emoji -> sticker --------------------------------

async def ask_to_sticker(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(StickerTools.to_sticker_wait)
    await message.answer(
        "😀➡️🏷 پەیامێک بنێرە کە ئیمۆجی پرێمیوم (custom emoji) تێدایە، "
        "یان ستیکەرێک لە پەکێکی ئیمۆجی پرێمیوم بنێرە.\n\n"
        "⚠️ ئەگەر ئیمۆجییەک بە دەست بنووسیت (وەک 😀)، هیچ فایلێکی لە پشتەوە نییە و نابێتە ستیکەر؛ "
        "دەبێت ئیمۆجی پرێمیومەکە خۆی لە کیبۆردی ئیمۆجییەوە بنێریت.",
        reply_markup=cancel_keyboard(),
    )


@router.message(Command("tosticker"))
async def to_sticker_command(message: Message, state: FSMContext) -> None:
    if message.chat.type != ChatType.PRIVATE:
        await message.answer("لە چاتی تایبەتی بۆتەکەدا /tosticker بنێرە.")
        return
    await ask_to_sticker(message, state)


@router.callback_query(F.data == "stickers:tosticker")
async def to_sticker_button(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.message:
        return
    await callback.answer()
    await ask_to_sticker(callback.message, state)


@router.message(StateFilter(StickerTools.to_sticker_wait))
async def to_sticker_receive(message: Message, state: FSMContext, bot: Bot) -> None:
    ids: list[str] = []
    if message.sticker and str(getattr(message.sticker, "type", "")) == "custom_emoji":
        custom_id = getattr(message.sticker, "custom_emoji_id", None)
        if custom_id:
            ids = [str(custom_id)]
        else:
            await message.answer(
                "ئەم ستیکەرە ئیمۆجی پرێمیومە، بەڵام ناسنامەکەی (ID) نەدۆزرایەوە. پەیامێک بنێرە کە ئیمۆجی پرێمیومەکەی تێدایە.",
                reply_markup=cancel_keyboard(),
            )
            return
    elif message.entities:
        ids = [
            str(entity.custom_emoji_id)
            for entity in message.entities
            if entity.type == "custom_emoji" and getattr(entity, "custom_emoji_id", None)
        ]
    elif message.sticker:
        await message.answer(
            "ئەم ستیکەرە ئیمۆجی پرێمیوم نییە.\n"
            "پەیامێک بنێرە کە ئیمۆجی پرێمیوم تێدایە، یان ستیکەرێک لە پەکێکی ئیمۆجی پرێمیوم بنێرە.",
            reply_markup=cancel_keyboard(),
        )
        return
    elif message.text:
        await message.answer(
            "ئەمە ئیمۆجی ئاساییە (بە دەست نووسراوە) و هیچ فایلێکی لە پشتەوە نییە، بۆیە نابێتە ستیکەر.\n"
            "ئیمۆجی پرێمیومەکە لە کیبۆردی ئیمۆجییەوە بنێرە، یان ستیکەرێک لە پەکێکی ئیمۆجی پرێمیوم بنێرە.",
            reply_markup=cancel_keyboard(),
        )
        return
    else:
        await message.answer(
            f"ئەمە {received_kind(message)}ە. پەیامێک بنێرە کە ئیمۆجی پرێمیوم تێدایە.",
            reply_markup=cancel_keyboard(),
        )
        return
    ids = list(dict.fromkeys(ids))[:200]
    if not ids:
        await message.answer(
            "هیچ ئیمۆجی پرێمیومێک لەم پەیامەدا نەدۆزرایەوە. ئیمۆجی پرێمیومەکە لە کیبۆردی ئیمۆجییەوە بنێرە.",
            reply_markup=cancel_keyboard(),
        )
        return
    await state.clear()
    user_id = message.from_user.id if message.from_user else owner_id()
    progress_msg = await message.answer(f"⏳ {len(ids)} ئیمۆجی دەکرێنە ستیکەر...")
    try:
        stickers = await bot.get_custom_emoji_stickers(ids)
        if not stickers:
            await progress_msg.edit_text("❌ هیچ ئیمۆجی پرێمیومێک نەدۆزرایەوە.")
            return
        bot_username = await _bot_username(bot)
        links: list[str] = []
        part = 0
        for chunk in chunk_list(list(stickers), STICKER_SET_LIMIT):
            part += 1
            tag = f"part{part}" if len(stickers) > STICKER_SET_LIMIT else ""
            set_name = sanitize_set_name(f"stickers_{secrets.token_hex(3)}", bot_username, tag=tag)
            set_name = await _free_set_name(bot, set_name)
            items = await build_uploaded_items(bot, user_id, chunk)
            title = "ستیکەر" if part == 1 else f"ستیکەر ({part})"
            await create_sticker_set_with_items(bot, user_id, set_name, title, items, "regular")
            links.append(f"https://t.me/addstickers/{set_name}")
        await progress_msg.edit_text("✅ ستیکەرەکانت ئامادەن:\n\n" + "\n".join(links))
    except TelegramAPIError as exc:
        try:
            await progress_msg.edit_text(
                "❌ دروستکردنی ستیکەرەکان سەرکەوتوو نەبوو.\n\n" f"هەڵەکە: {exc}"
            )
        except TelegramBadRequest:
            pass


@router.message(Command("help"))
async def help_command(message: Message, state: FSMContext) -> None:
    if message.chat.type != ChatType.PRIVATE:
        return
    await message.answer(
        "👑 یارمەتی — بۆتی کویز و ستیکەر\n\n"
        "📝 کویز:\n"
        "/start — دەستپێکردن\n"
        "/newquiz — کویزی نوێ\n"
        "/cancel — هەڵوەشاندنەوەی ئەوەی لە دروستکردندایە\n\n"
        "لە کویزدا دەتوانیت: وێنە (وەک وێنە یان وەک فایل)، ستیکەر، "
        "دەنگ/ڤیدیۆ/ڤیدیۆی بازنەیی/GIF زیاد بکەیت. دەنگ و ڤیدیۆ لەناو خودی "
        "کویزەکەدا نین — دوای کویزەکە بە جیا دەنێردرێن.\n\n"
        "🎭 ستیکەر و ئیمۆجی:\n"
        "/stickers — مێنیوی ستیکەر\n"
        "/clone — کۆپیکردنی پەکێک (لینکی t.me/addstickers/... بنێرە)\n"
        "/toemoji — ستیکەر بکە بە ئیمۆجی پرێمیوم (ستیکەری ڤیدیۆ نابێتە ئیمۆجی)\n"
        "/tosticker — ئیمۆجی پرێمیوم بکە بە ستیکەر (ئیمۆجی بە دەست نووسراو نابێتە ستیکەر)\n\n"
        "سنوورەکانی تیلیگرام: هەر پەکێکی ستیکەر تا 120 دانە، "
        "هەر پەکێکی ئیمۆجی پرێمیوم تا 200 دانە. ناوی پەک دەبێت بە پیتی "
        "ئینگلیزی بێت و بە _by_<ناوی بۆت> کۆتایی بێت.",
        reply_markup=main_keyboard(),
    )

@router.message()
async def fallback(message: Message) -> None:
    if message.chat.type != ChatType.PRIVATE:
        return
    if message.voice or message.video or message.video_note or message.audio or message.animation:
        await message.answer(
            f"ئەم {received_kind(message)}ە لێرە وەرناگیرێت، چونکە هیچ کویزێک لە دروستکردندا نییە.\n"
            "بۆ ناردنی دەنگ/ڤیدیۆ لەگەڵ کویز، /start بنێرە، کویزەکە دروست بکە "
            "و لە هەنگاوی «دەنگ/ڤیدیۆ»دا بینێرە.",
            reply_markup=main_keyboard(),
        )
        return
    if message.sticker:
        await message.answer(
            "ئەگەر دەتەوێت پەکی ئەم ستیکەرە کۆپی بکەیت، /clone بنێرە، "
            "یان بۆ ئیمۆجی پرێمیوم /toemoji بنێرە.",
            reply_markup=main_keyboard(),
        )
        return
    await message.answer(
        "بۆ دروستکردنی کویزی نوێ دوگمەکە دابگرە:",
        reply_markup=main_keyboard(),
    )


_dispatcher: Dispatcher | None = None
_dispatcher_key: tuple[int, str] | None = None


def get_dispatcher(owner: int, redis_url: str) -> Dispatcher:
    """Reuse one dispatcher in a warm serverless instance."""
    global _dispatcher, _dispatcher_key
    key = (owner, redis_url)
    if _dispatcher is None or _dispatcher_key != key:
        storage = RedisStorage.from_url(redis_url)
        dispatcher = Dispatcher(storage=storage)
        dispatcher.include_router(router)
        # Middleware is registered once at import time (see above); appending
        # it here would stack another copy on every dispatcher rebuild.
        _dispatcher = dispatcher
        _dispatcher_key = key
    return _dispatcher


@app.get("/")
async def health() -> dict[str, bool | str]:
    return {"ok": True, "service": "telegram-quiz-bot"}


@app.get("/api/setup")
async def setup_webhook(request: Request, key: str = Query(...)) -> JSONResponse:
    token, _owner, secret, _redis_url = require_settings()
    if not hmac.compare_digest(key, secret):
        raise HTTPException(status_code=403, detail="Wrong setup key.")

    production_host = setting("VERCEL_PROJECT_PRODUCTION_URL")
    if production_host:
        base_url = f"https://{production_host}".rstrip("/")
    else:
        base_url = str(request.base_url).rstrip("/")

    bot = Bot(token=token)
    try:
        await bot.set_webhook(
            url=f"{base_url}/api/webhook",
            secret_token=secret,
            allowed_updates=[
                "message",
                "callback_query",
                "channel_post",
                "my_chat_member",
                "poll_answer",
            ],
            drop_pending_updates=False,
        )
        me = await bot.get_me()
    finally:
        await bot.session.close()

    return JSONResponse(
        {
            "ok": True,
            "bot": f"@{me.username}",
            "webhook": f"{base_url}/api/webhook",
            "next": "Open the bot in Telegram and send /start.",
        }
    )


@app.post("/api/webhook")
async def telegram_webhook(
    request: Request,
    x_telegram_bot_api_secret_token: str | None = Header(default=None),
) -> JSONResponse:
    token, owner, secret, redis_url = require_settings()
    if not x_telegram_bot_api_secret_token or not hmac.compare_digest(
        x_telegram_bot_api_secret_token, secret
    ):
        raise HTTPException(status_code=403, detail="Wrong webhook secret.")

    update = Update.model_validate(await request.json())
    bot = Bot(token=token)
    dispatcher = get_dispatcher(owner, redis_url)
    try:
        await dispatcher.feed_update(bot, update)
    finally:
        await bot.session.close()
    return JSONResponse({"ok": True})
