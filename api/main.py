# ╔══════════════════════════════════════════════════════════════════════════╗
# ║   JackTik  ·  TikTok Downloader Bot for Telegram                         ║
# ║   Version : v64   (Pro)         Stack : FastAPI · PTB 21 · Firebase      ║
# ║   Owner   : @j4ck_721s          Deploy: Vercel (Python serverless)       ║
# ╚══════════════════════════════════════════════════════════════════════════╝
"""
JackTik v16 — TikTok downloader bot (Telegram webhook, Vercel serverless).

What changed in v16 (stage 1)
  • Download quality per user (Settings): HD · Standard · Audio only.
  • Instant repeats: Telegram file_ids are cached in Firebase (fc/ + uc/), so a link that
    was already downloaded is re-sent in about a second — no API call, download or upload.
  • New buttons under every video: 🎞 GIF · 🧩 Sticker · 💬 Comments (top 50 + .txt file).
  • Optional packages:  imageio-ffmpeg  (trimmed silent GIF + animated sticker)  and  Pillow
    (static sticker fallback).  Without them the bot still runs; only those two degrade.

What changed in v59: Pinterest video/photo downloading added (Yusuf 2026-12-21)
  — pinterest.* / pin.it links go through the same cobalt route, info caption,
  stats block and seven buttons as Instagram/Facebook.
What changed in v58: the TikTok stats block (👁 ❤️ 💬 🔁 + ⚡ @bot) now always
  appears under Instagram/Facebook videos exactly like TikTok (Yusuf 2026-12-21).
  Numbers fill in when a source provides them; IG/FB currently provide none to
  any free route (green + freeapi + embed scrape all checked), so those lines
  show — instead of fake numbers.
What changed in v57: Instagram/Facebook videos now carry the same SEVEN buttons
  as TikTok in the same layout (Yusuf 2026-12-21): MP3, original link, GIF
  (ffmpeg), sticker (first frame), comments (honest toast — IG/FB give comments
  to no bot), favourite (saved link toggle), delete. View/like/comment/share
  counts are shown in the TikTok blockquote whenever the source provides them;
  green-waterfall returns none for IG/FB (verified 2026-12-21), so no fake zeros.
What changed in v56: the Instagram/Facebook MP3 button is a download
  button like TikTok's, so it no longer uses up the one free audio-studio
  edit and is not VIP-only after one use; if Telegram will not hand the
  sent video back (over 20 MB) it re-downloads the source instead.
What changed in v55: TikTok-style buttons under Instagram/Facebook videos
  (Yusuf 2026-12-21: «کوا دوگمەکان وەک ئەوەی تیکتۆک؟») — MP3 (audio extracted
  from the sent video), original link, delete. GIF/sticker/comments/favourite
  stay TikTok-only (they need TikTok's own data).
What changed in v54: info caption for Instagram/Facebook like TikTok's (Yusuf
  2026-12-21) — title/description and any counts come from the green-waterfall
  API (he approved metadata use; downloading itself stays cobalt), formatted
  with the same blockquote stats block as build_caption.
What changed in v53: Facebook video downloading added (Yusuf 2026-12-21) —
  facebook.com / fb.watch / fb.com video, reel and watch links go through the
  same cobalt route as Instagram (process_instagram generalized with a brand).
What changed in v52: green-waterfall API is YouTube-only now (Yusuf 2026-12-21:
  «لە یوتوب زیاتر بۆ هیچی تر دایمەنێ») — the Instagram fallback added in v51 is
  removed; Instagram stays on cobalt only.
What changed in v51: green-waterfall API fallback (found by Yusuf 2026-12-21) —
  tested live: Instagram extraction works, YouTube failed that day. Wired as an
  extra fallback for Instagram (after cobalt) and YouTube (after cobalt, before
  giving up), so a dead cobalt instance no longer means a dead download.
What changed in v50: audio-studio guaranteed delivery — edit_message_media kept
  failing with "media not found" for every studio op (logs 2026-12-21 00:38, all
  10 features). Like the edit-names flow, the studio now falls back to sending the
  edited audio as the single studio message and deleting the old one, so the
  result always arrives and the chat still holds ONE message.
What changed in v49: cover edit fix — passing a thumbnail file inside
  edit_message_media still failed with "media not found" (logs 2026-12-21 00:32).
  The cover is already embedded in the MP3 (APIC), which is what Telegram shows,
  so the separate thumbnail attachment is dropped from the studio edit.
What changed in v48: audio-studio edit fix — every op failed with Telegram
  "Can't parse inputmedia: media not found" (runtime logs 2026-12-21 00:28)
  because thumbnail=None was passed explicitly in InputMediaAudio. The thumbnail
  is now only passed when a cover exists.
What changed in v47: voice conversion fix — Telegram cannot edit an audio
  message into a voice message, so the result arrived broken (00:00). Converting
  to voice now sends the voice message with the studio menu and deletes the old
  one (still one message), and ffmpeg drops any video stream for the ogg.
What changed in v46: one message only + VIP gate — audio-studio edits now happen
  IN PLACE on the bot's single audio message (no working/done extra messages, the
  user's original and prompt replies are deleted), same for the edit-names done
  notes. Normal users get ONE audio edit total; after that only VIP (paid) users
  can keep editing, unlimited (users/<uid>/au_edits counter, is_vip check).
What changed in v45: cover fix — Telegram's playlist reads the picture embedded
  INSIDE the file, and TikTok audio is usually m4a, where tag_mp3 cannot embed.
  Setting a cover now converts the audio to MP3 first (ffmpeg) so the APIC cover
  is really inside the file; verified from Yusuf's playlist screenshot 2026-12-21.
What changed in v44: audio cover + audio studio — the edit-names menu under an
  audio now also changes the cover picture (send a photo; it is embedded as ID3
  APIC and set as the Telegram thumbnail), and a new main-menu section
  "🎧 دەستکاری دەنگ" edits any audio/voice the user sends: title, artist, cover,
  cut (type 0:10-0:40), speed, volume, reverse, fade, convert to MP3 / voice.
What changed in v43: gentler YouTube retry — the cobalt relay answered
  error.too_many_requests (429, seen in runtime logs 2026-12-20 23:47) because v42
  asked twice per invocation and retries came back-to-back. Now one parallel ask per
  invocation, then the handover waits 20 s before the next try, up to 8 tries.
  Every other public instance needs a browser JWT or is dead (re-tested 2026-12-20).
What changed in v42: YouTube retry — the cobalt relay now fails most single tries
  (relay.all_instances_failed / youtube.login, verified live 2026-12-20 evening:
  1 of 3 tries opened a tunnel, 37 s), so one tap = one try kept failing even for a
  25 s / 10 MB video. _cobalt_get now asks all instances in parallel, 2 rounds; if
  resolving still fails, yt_callback hands the job to a fresh invocation and retries
  up to 5 times instead of answering yt_fail at once; _yt_run also sends the whole
  file straight when it fits, instead of always cutting parts.
What changed in v41: latest-videos send fix — the list now arrives (9 videos found)
  but TikTok's CDN answers 403 to plain downloads of yt-dlp's URLs (cookies needed),
  so every send failed. _send_latest_item now falls back to downloading the video
  through yt-dlp itself, which carries the right cookies. Verified live: the same
  video 403s with plain headers and downloads fine through yt-dlp.
What changed in v40: latest-videos real fix — tikwm now answers 403 to the bot's
  server for user/info and user/posts, so retries could never work. fetch_latest
  falls back to yt-dlp (already in requirements): flat-extract the profile for the
  newest video IDs, then resolve each video's direct MP4. Verified live against a
  real account: IDs in ~2.5 s, each video resolved in ~1.4 s.
What changed in v39: latest-videos fix — tikwm allows ~1 request/second, and the
  profile card + posts calls back-to-back hit that limit, so "latest videos" always
  said unavailable. fetch_latest now retries with a pause, tries POST and a smaller
  count, and logs the provider's real message.
What changed in v38: NEW Instagram downloads — send an Instagram reel / post / TV link
  and the bot fetches it through the same cobalt instances as YouTube (COBALT_API):
  videos, single photos and whole carousels (picker) are sent back, sniffed by bytes.
  Private accounts cannot be downloaded.
What changed in v37: YouTube high quality — when COBALT_API is set the bot now asks cobalt
  FIRST (before the helper API and the local innertube/yt-dlp extractors, which YouTube
  bot-blocks from Vercel and which burned most of the 60 s budget, so 1080p always timed
  out). COBALT_API may hold several comma-separated instances, tried in order, with a
  40 s timeout each (a tunnel can take ~25 s to open).
What changed in v36: YouTube fix — the bot called the helper API at /info /prepare /status /part,
  but the API server serves them under /api/... and needs the X-Key. Every call got the API's
  front-page JSON back, so no formats were found and YouTube always failed. Paths fixed to
  /api/..., a front-page reply is now reported as the real cause, the status wait fails fast
  instead of looping, and if the helper API does not answer the bot falls back to its own
  extractor instead of forcing API mode. Owner: set YT_API_KEY on the bot's Vercel project to
  the same value as API_KEY on jacktik-api.
What changed in v34: NEW YouTube downloads — quality buttons with sizes, ≤49 MB straight, bigger videos are cut into
  playable ≤46 MB parts that are sent automatically (hand-over between invocations). Needs yt-dlp and/or COBALT_API.
What changed in v33: realistic bones, 18 profession object fonts, 33 more animations, 25 more templates.
What changed in v32
  • NEW object letters: every letter, digit and symbol can be built from real-looking pieces —
    bones (with leather ties and a skull for the i-dot), wood logs, rope, chains, balloons,
    neon tubes, gold pipes, candy canes, bamboo, ice, pearls, jewels, stars, hearts, flowers,
    vines and lightning. They are the first "fonts" of the 🔠 Letter Emoji studio (22 new designs).
  • 57 new animations (v32: 24, v33: 33): colour changing (hue cycle / pulse / wipe, rainbow tint, colour flash,
    duotone swing, neon hue, strobe), motion (roll, pendulum, flip, tumble, spiral, dance, rubber
    band, camera flash) and PIECE animations (assemble, explode, rattle, wave, breathe, spin,
    drop, construct) where every bone / log / bead moves on its own.
  • The whole letters pack is created in ONE go: faster pipeline (the first 50 emoji go up in a
    single request), live progress bar, and when Vercel's time is up the bot hands the rest to a
    fresh invocation by itself — no "Continue" button any more (it only appears if that fails).

What changed in v31
  • NEW 🔠 "Letter Emoji" section (own main-menu button + /letters): a studio just for letters —
    24 ready-made designs, 16 new letter animations (3D spin/tilt, boing, orbit, confetti,
    fireworks, RGB split, scanline, wobble, pop, shimmer, spotlight, slide, pixelate, echo,
    sundial) and ONE pack with every English letter, digit and symbol (102 emoji).
  • Creation is resumable and survives Telegram flood control (RetryAfter): it waits when it
    can, otherwise it stops and shows a ➡️ Continue button.

What changed in v30
  • NEW 🔠 "All letters & symbols" (button under the emoji studio preview): the design you
    chose (font, colours, shape, style, motion) is applied to every English letter, digit and
    symbol — A–Z, a–z and 0–9 + symbols — each set becomes its own custom-emoji pack. All
    characters share one size and one baseline, like a real font.

What changed in v29
  • NEW 🖼 "Photo to Emoji" (main menu button, or /photoemoji): send any picture and it is cut
    into a 1×1, 2×2, 3×3, 4×4 or 6×6 pack of custom (premium) emoji. Crop / fit / stretch,
    normal / rounded / circle shape, rotate, live preview with the cut lines. The result is
    sent as a ready grid message (rows of emoji). Needs Pillow only.
  • The emoji-studio preview now always updates (fallback: resend if editing fails) and the
    pack title is "Created in @j4ck_721s".

What changed in v28
  • NEW 🎨 "Make Premium Emoji" (main menu button, or /emoji): any text becomes a pack of
    custom (premium) emoji, animated (WEBM) or still. Per-language fonts (Kurdish, Arabic,
    Persian, English, Kurmanji/Turkish, Russian, Hindi, Hebrew, Thai, Japanese, Korean,
    Chinese — downloaded from Google Fonts on first use), 43 colours, 16 shapes, 10 text
    styles, 27 animations and 28 ready-made templates, 👈 👉 carousels with live preview.
    Needs Pillow + imageio-ffmpeg (animated) and, for Kurdish/Arabic letters,
    libraqm OR arabic-reshaper + python-bidi. Owner command /emofonts checks the font list.

What changed in v27
  • Premium emoji no longer disappear when a message is EDITED (going into a
    section and back, the profile page, …). PTB's Message.edit_caption /
    edit_text pass parse_mode=None explicitly, and the premium-emoji wrapper
    only transformed when parse_mode was exactly "HTML" — so fresh sends got
    premium emoji and every edit silently lost them. The wrapper now treats
    parse_mode=None as the bot's HTML default, as it should.

What changed in v26
  • The main menu (welcome) picture is now the USER'S OWN Telegram profile
    photo instead of the fixed welcome image. If the user has no profile
    photo (or privacy hides it), the old welcome image is used as before,
    and if that is missing too, the plain text menu. The profile page edits
    the same message, so it shows the user's photo as well.

What changed in v25
  • Premium-emoji import: emoji whose character Firebase forbids in a key
    (. $ # [ ] / — e.g. the # keycap) are skipped instead of poisoning the
    whole save. One such emoji in a pack used to make the entire merged
    table fail to write. Everything else saves and is verified as in v24.

What changed in v24
  • Premium-emoji import now VERIFIES the save: the merged table is written to
    Firebase, retried once on failure, then read back and counted before the
    success reply is sent — a failed save is reported instead of a false
    "added" message. The admin panel force-reloads the config before drawing,
    so it never shows a stale pack/count. Nothing else changed.

What changed in v23
  • Premium-emoji import (section 9e) now MERGES packs instead of replacing:
    send one pack link or many links in a single message (up to 20) and every
    pack's emoji are added to the ones already saved; an emoji already saved
    keeps its current premium version, new packs only fill the gaps. The reply
    reports how many were newly added and the new total. "Remove pack" in the
    panel still clears everything. Nothing else changed; the sticker & emoji
    section removed in v22 stays removed.

What changed in v22
  • Voice/video downloads are verified BEFORE sending: every downloaded file is
    sniffed (real MP4 video vs M4A audio vs MP3 vs photo) and truncated downloads
    (content-length mismatch, MP4 without moov/mdat) are rejected, so a CDN link
    that hands back the wrong kind no longer arrives as a broken .mp4. Audio
    filenames now use the sniffed format (MP3/M4A/OGG) and MP3 tags are written
    on real MP3 bytes only. File-ids are only cached under the kind Telegram
    actually accepted (video vs audio).
  • The sticker & emoji section added in v17–v21 is REMOVED completely, as
    requested: no sticker menu, no pack-clone or conversion commands, no
    owner-import. The owner's original premium-emoji import (section 9e) is
    untouched, exactly as he wrote it in v16.
  • Dead /help and /ping commands are registered again; the status page says v22.
  • _input_sticker / _pack_create were verified against PTB 21.11 and left alone:
    InputSticker needs format= there, create_new_sticker_set has no sticker_format.

What changed in v15 (short version)
  • Media is DOWNLOADED by the bot and UPLOADED to Telegram (v14 handed the
    TikTok CDN URL to Telegram, which fails for a large share of videos/audio).
  • Robust URL extraction, TikWM rate-limit retry, HD preference, size limits,
    multiple candidate URLs per media, and a clean "too big" fallback.
  • Serverless-safe state (Firebase instead of in-memory), atomic counters,
    one HTTP client per invocation, per-user lock, duplicate-update guard.
  • Fixed crashes: PTB objects are immutable (`q.data = ...` raised), callback
    queries were answered twice, silent bare `except:` everywhere.
  • Optional webhook secret verification (WEBHOOK_SECRET).
  • Fully redesigned messages and menus (HTML, ku / en / ar).
"""

import asyncio
import base64
import ctypes
import functools
import hashlib
import hmac
import html
import importlib.util
import io
import json
import logging
import os
import re
import secrets
import shutil
import tempfile
import time
import traceback
import urllib.parse
import zlib
from contextvars import ContextVar
from datetime import datetime, timezone

import httpx
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from telegram import (
    ForceReply,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InputFile,
    InputMediaAudio,
    InputMediaPhoto,
    LabeledPrice,
    ReplyParameters,
    Update,
)
from telegram.constants import ChatAction, ChatMemberStatus, ParseMode
from telegram.error import BadRequest, Forbidden, RetryAfter, TelegramError
from telegram.ext import (
    Application,
    ApplicationBuilder,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    Defaults,
    ChatMemberHandler,
    MessageHandler,
    PreCheckoutQueryHandler,
    filters,
)

# ══════════════════════════════════════════════════════════════════════════════
# 1 · CONFIGURATION
# ══════════════════════════════════════════════════════════════════════════════
def _int_env(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, "") or default)
    except ValueError:
        return default


TOKEN          = os.getenv("BOT_TOKEN", "").strip()
DB_URL         = (os.getenv("DB_URL", "") or "").strip().rstrip("/")
DB_SECRET      = os.getenv("DB_SECRET", "").strip()
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "").strip()      # optional but recommended
CRON_SECRET    = os.getenv("CRON_SECRET", "").strip()         # protects /cron/follows (🔔 follow alerts)

# ⚠️  Set OWNER_ID in Vercel → Environment Variables to YOUR Telegram numeric ID.
#     The default below is the original developer's ID and gets full owner rights.
OWNER_ID       = _int_env("OWNER_ID", 5977475208)
DEV            = os.getenv("DEV_USERNAME", "@j4ck_721s")
CHANNEL_URL    = os.getenv("CHANNEL_URL", "https://t.me/jack_721_mod")
BOT_USERNAME   = os.getenv("BOT_USERNAME", "TikTok_Downloader_Jack_Robot").lstrip("@")

# Secret story viewer — optional extra provider. Use {username} as the placeholder, e.g.
#   STORY_API_URL     = https://your-provider.example/tiktok/story?username={username}
#   STORY_API_HEADERS = {"x-api-key": "..."}        (JSON, optional)
STORY_API_URL     = os.getenv("STORY_API_URL", "").strip()
STORY_API_HEADERS = os.getenv("STORY_API_HEADERS", "").strip()
STORY_MAX         = 40               # newest stories per request (VIP: STORY_MAX_VIP)
STORY_MAX_VIP     = 80
STORY_PAGES       = 8                # max provider pages fetched per username
LATEST_FREE       = 3                # latest videos per request for everyone
LATEST_VIP        = 12               # … for VIP

START_TIME     = time.time()
SESSION_TTL    = 3600                # seconds an audio/"again" session stays valid
WAIT_TTL       = 600                 # seconds an admin "type the ID" prompt stays valid
LOCK_TTL       = 90                  # seconds a per-user download lock lives
CFG_TTL        = 20                  # seconds between config reloads per instance
FUNC_BUDGET    = 52                  # seconds we allow ourselves (vercel maxDuration = 60)
TG_MAX_BYTES   = 49_000_000          # Telegram bot upload limit is 50 MB
TG_PHOTO_MAX   = 10_000_000          # photo limit for sendPhoto
COMMENTS_MAX   = 50                  # comments fetched per video
COMMENTS_SHOW  = 10                  # comments previewed in the chat message
GIF_SECONDS    = 10                  # longest GIF we make
STICKER_MAX    = 256_000             # Telegram video-sticker size limit
STICKER_RADIUS = 0.10                # rounded corners: radius = 10 % of the shorter side (matches the reference)
QUALITIES      = ("hd", "sd", "audio")

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
log = logging.getLogger("jacktik")
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

# In-memory cache of the shared config (reloaded from Firebase every CFG_TTL s)
super_admins_set: set  = {OWNER_ID}
admins_set:       set  = {OWNER_ID}
channels_list:    list = []
blocked_set:      set  = set()
vip_set:          set  = set()
vip_until:        dict = {}          # uid → epoch: temporary VIP earned through referrals
last_cfg_load:    float = 0.0

CFG: dict = {
    "maintenance":  False,
    "welcome_msg":  "",
    "default_lang": "ku",
    "max_photos":   15,
    "vip_photos":   35,
    "api_timeout":  40,
    "vip_bypass":   True,
    "admin_bypass": True,
    "total_dl":     0,
    "total_users":  0,
    "active_api":   "auto",
    "auto_audio":   False,
    "ref_on":       True,       # referral system (free VIP for invites)
    "ref_need":     5,          # invited users needed per reward
    "ref_days":     3,          # VIP days per reward
    "groups_on":    True,       # answer TikTok links posted in groups
    "pe_on":        False,      # premium (custom) emoji in texts and on buttons — needs Telegram Premium on the bot owner's account
    "btn_style":    False,      # coloured inline buttons (Bot API 9.4)
    "yt_on":        True,       # YouTube downloads (v34)
    "del_link":     True,       # v60: delete the user's link message after the file was delivered (private chats)
    "yt_api":       "auto",     # auto | ytdlp | cobalt
    "yt_max_mb":    4000,       # biggest YouTube video (estimated MB) we will cut into parts
    "stars_on":     False,      # sell VIP for Telegram Stars (turn on in the panel after checking prices)
    "stars_plans":  [[7, 50], [30, 150], [90, 400]],   # [days, Stars]
}

# ══════════════════════════════════════════════════════════════════════════════
# 2 · LANGUAGES  (Sorani Kurdish · English · Arabic)
#     Every message is HTML.  Dynamic values are escaped before formatting.
# ══════════════════════════════════════════════════════════════════════════════
L: dict = {}

L["ku"] = {
    # ── user-facing ───────────────────────────────────────────────────────────
    "welcome": (
        "👋🏻 <b>سڵاو، {name}</b> {badge}\n\n"
        "🤖 بەخێربێیت بۆ <b>پێشکەوتووترین بۆتی دابەزاندنی تیکتۆک</b> 🎬⬇️\n\n"
        "<blockquote>📥 ڤیدیۆ <b>بێ لۆگۆ</b> بە کوالێتی بەرز 🎬✨\n"
        "🖼️ هەموو وێنەکان بە <b>HD</b> 📸💎\n"
        "🎧 گۆرانی <b>MP3</b> 🎵🔥\n"
        "🧩 هەر وێنە یان ڤیدیۆیەک بکە بە <b>ستیکەر</b> — قوژبن خڕ، چوارگۆشە یان بازنە ✨\n"
        "🔔 ئاگاداری کاتێک ئەکاونتە دڵخوازەکانت ڤیدیۆی نوێ دادەنێن 📌</blockquote>\n\n"
        "⚡ خێرایی بەرز 🚀  ·  🏆 کوالێتی بەرز 💯  ·  👍🏻 بەکارهێنانی ئاسان 🎯\n"
        "🎁 هاوڕێکانت بهێنە و <b>VIPی بەخۆڕایی</b> وەربگرە 💎\n\n"
        "━━━━━━━━━━━━━━━━━━━\n\n"
        "👇🏻 تەنیا <b>لینکی تیکتۆکەکە</b> 🔗 بنێرە بۆ دەستپێکردن 🚀"
    ),
    "help": (
        "<b>📖 ڕێنمایی بەکارهێنان</b>\n\n"
        "<b>١</b> · لە تیکتۆک دوگمەی <b>Share</b> دابگرە و <b>Copy link</b> هەڵبژێرە.\n"
        "<b>٢</b> · لینکەکە لێرە پەیست بکە و بینێرە.\n"
        "<b>٣</b> · چەند چرکەیەک چاوەڕێ بکە — ئامادەیە ⚡\n\n"
        "<blockquote>🎬 ڤیدیۆ — بێ لۆگۆ و بە کوالێتی بەرز\n"
        "▶️ YouTube — لینکی یوتیوب بنێرە، کوالێتی هەڵبژێرە (ڤیدیۆی گەورە بە پارچە دەنێردرێت)\n"
        "🖼 وێنە — هەموو وێنەکانی پۆستەکە وەک ئەلبوم\n"
        "🎵 گۆرانی — دوگمەی <b>MP3</b> لە ژێر ڤیدیۆکە\n"
        "👤 پرۆفایل — یوزەرنەیمێک بنێرە بۆ کارتی پرۆفایل + وێنەی HD + ستۆری + ڤیدیۆکان\n"
        "🔥 دۆزینەوە — گەڕان لە تیکتۆک و ترێندی وڵاتان\n"
        "🕵️ ستۆری — دوگمەی <b>ستۆری نهێنی</b> دابگرە و یوزەرنەیمێک بنێرە\n"
        "🎞 GIF · 🧩 ستیکەر · 💬 کۆمێنت — دوگمەکانی ژێر ڤیدیۆکە\n"
        "🖼 ستیکەر — وێنە یان ڤیدیۆ بنێرە (ستیکەری جوڵاو)، یان پاکێجی خۆت دروست بکە\n"
        "📜 مێژوو · ⭐ دڵخواز — ڤیدیۆکانت بە یەک پەنجە دووبارە بنێرە\n"
        "🎁 بانگهێشت — هاوڕێ بهێنە و VIP وەربگرە\n"
        "⚙️ کوالێتی — لە ڕێکخستن HD / ئاسایی / تەنیا دەنگ هەڵبژێرە</blockquote>\n"
        "💎 <b>VIP</b> — بێ جۆینی ناچاری و وێنەی زیاتر.\n"
        "📩 پەیوەندی: {dev}"
    ),
    "profile": (
        "<b>👤 پرۆفایلی من</b>\n\n"
        "<blockquote>🆔 ئایدی: <code>{id}</code>\n"
        "✨ ناو: {name}\n"
        "🔗 یوزەرنەیم: {user}\n"
        "🏅 پلە: {rank}\n"
        "🌐 زمان: {ulang}\n"
        "📥 دابەزاندن: <b>{dl}</b>\n"
        "📅 بەشداربوون: {date}</blockquote>"
    ),
    "vip_info": (
        "<b>💎 بەشی VIP</b>\n\n"
        "<blockquote>✅ بێ جۆینی ناچاری\n"
        "✅ ژمارەی وێنەی زیاتر لە هەر پۆستێک\n"
        "✅ پشتگیری تایبەت</blockquote>\n"
        "🛒 بۆ کڕینی VIP پەیوەندی بکە بە {dev}"
    ),
    "rank_owner": "👑 خاوەن", "rank_super": "🌌 سوپەر ئەدمین", "rank_admin": "🛡 ئەدمین",
    "rank_vip": "💎 VIP", "rank_user": "👤 بەکارهێنەر",
    "lang_title": "🌐 <b>زمانی خۆت هەڵبژێرە</b>",
    "lang_current": "🔵 ئێستا: {cur}",
    "lang_saved": "✅ زمانەکە گۆڕدرا",
    "q_title": "🎞 <b>کوالێتی دابەزاندن</b>",
    "q_current": "🔵 ئێستا: {cur}",
    "q_hd": "🎬 HD — باشترین کوالێتی",
    "q_sd": "📱 ئاسایی — داتای کەمتر",
    "q_audio": "🎵 تەنیا دەنگ (MP3)",
    "qb_hd": "🎬 HD", "qb_sd": "📱 ئاسایی", "qb_audio": "🎵 دەنگ",
    "q_saved": "✅ کوالێتی گۆڕدرا",
    "b_gif": "🎞 GIF", "b_sticker": "🧩 ستیکەر", "b_comments": "💬 کۆمێنت",
    "st_gif": "🎞 <b>GIF ئامادە دەکرێت…</b>\n{bar}",
    "st_stk": "🧩 <b>ستیکەر ئامادە دەکرێت…</b>\n{bar}",
    "st_cmt": "💬 <b>کۆمێنتەکان دەهێنرێن…</b>\n{bar}",
    "gif_fail": "❌ نەتوانرا GIF دروست بکرێت. دووبارە هەوڵبدەرەوە.",
    "stk_fail": "❌ نەتوانرا ستیکەر دروست بکرێت.",
    "stk_static": "ℹ️ ستیکەری جوڵاو لەم سێرڤەرەدا بەردەست نییە، بۆیە ستیکەری وێنە نێردرا.",
    "cmt_title": "💬 <b>کۆمێنتەکان</b> · {n}",
    "cmt_file": "📄 هەموو {n} کۆمێنتەکە",
    "cmt_none": "💬 ئەم ڤیدیۆیە کۆمێنتی نییە یان نەتوانرا بهێنرێت.",
    "cmt_fail": "❌ نەتوانرا کۆمێنتەکان بهێنرێت.",
    "b_mkstk": "🖼 دروستکردنی ستیکەر و ئیمۆجی",
    "ask_stk_prompt": "🖼 <b>دروستکردنی ستیکەر</b>\n\nوێنەیەک لە گەلەری مۆبایلەکەتەوە بنێرە، منیش دەیکەم بە ستیکەر 🧩\n\n💡 بۆ کوالێتی باشتر، وێنەکە وەک <b>فایل</b> بنێرە.",
    "st_mkstk": "🖼 <b>ستیکەرەکە ئامادە دەکرێت…</b>",
    "mkstk_fail": "❌ نەتوانرا ئەم وێنەیە بکرێت بە ستیکەر. وێنەیەکی تر تاقی بکەرەوە.",
    "mkstk_big": "⚠️ ئەم وێنەیە زۆر گەورەیە (زیاتر لە ٢٠MB).",
    "b_hist": "📜 مێژوو", "b_favs": "⭐ دڵخوازەکان", "b_ref": "🎁 بانگهێشت",
    "b_fav": "⭐ دڵخواز", "b_faved": "✅ دڵخوازە", "b_hist_clear": "🗑 پاککردنەوەی مێژوو",
    "hist_title": "📜 <b>مێژووی دابەزاندن</b> · {n}\n\nهەر یەکێکیان دابگرە بۆ ناردنەوەی 👇",
    "hist_empty": "📜 هێشتا هیچت دانەبەزاندووە.\nلینکی تیکتۆکێک بنێرە.",
    "favs_title": "⭐ <b>دڵخوازەکان</b> · {n}\n\nهەر یەکێکیان دابگرە بۆ ناردنەوەی 👇",
    "favs_empty": "⭐ لیستی دڵخوازەکان بەتاڵە.\nلە ژێر هەر ڤیدیۆیەک دوگمەی ⭐ دابگرە.",
    "hist_cleared": "🗑 مێژوو پاککرایەوە",
    "fav_added": "⭐ زیادکرا بۆ دڵخوازەکان",
    "fav_removed": "🗑 لە دڵخوازەکان لابرا",
    "fav_full": "⚠️ لیستی دڵخوازەکان پڕە ({n} دانە). یەکێک لابە.",
    "ref_info": "🎁 <b>هاوڕێکانت بانگهێشت بکە</b>\n\nهەر <b>{need}</b> کەس بە لینکی تۆوە بێن و یەک ڤیدیۆ دابەزێنن، <b>{days} ڕۆژ VIP</b> وەردەگریت 💎\n\n👥 بانگهێشتکراوان: <b>{cnt}</b>\n📊 بۆ خەڵاتی داهاتوو: <b>{left}</b> کەسی تر ماوە\n\n🔗 لینکی تایبەتی تۆ:\n<code>{link}</code>",
    "ref_vip_until": "💎 VIPەکەت تا <b>{until}</b> چالاکە",
    "ref_off": "🎁 سیستەمی بانگهێشتکردن ئێستا ناچالاکە.",
    "b_ref_share": "📤 ناردنی لینک بۆ هاوڕێکان",
    "ref_share_text": "🎬 باشترین بۆتی دابەزاندنی تیکتۆک، بێ لۆگۆ! لێرەوە دەست پێبکە:",
    "ref_progress": "👥 یەکێک بە لینکەکەتەوە هات و ڤیدیۆیەکی دابەزاند! ({cnt}/{need})",
    "ref_reward": "🎉 <b>پیرۆزە!</b> <b>{days} ڕۆژ VIP</b> وەرگرت 💎\nتا <b>{until}</b> چالاکە.",
    "b_sup_ref": "🎁 بانگهێشتکردن", "b_sup_groups": "👥 گرووپ: {status}",
    "b_ref_toggle": "🔘 بانگهێشتکردن: {status}",
    "sup_ref_title": "🎁 <b>ڕێکخستنی بانگهێشتکردن</b>\n\nدۆخ: {status}\n👥 ژمارەی بانگهێشتکراو بۆ خەڵات: <b>{need}</b>\n💎 ماوەی VIP: <b>{days}</b> ڕۆژ",
    "grp_welcome": "👋 سڵاو! من بۆتی دابەزاندنی تیکتۆکم.\n\nلینکی تیکتۆک لێرە بنێرە، ڤیدیۆکە بێ لۆگۆ دەنێرمەوە 🎬",
    "stk_menu_nopack": "🖼 <b>دروستکردنی ستیکەر</b>\n\nوێنەیەک لە گەلەریەکەتەوە بنێرە و دەیکەم بە ستیکەر 🧩\n🎞 ڤیدیۆیەکی کورت (تا ٣ چرکە) بنێرە و دەیکەم بە <b>ستیکەری جوڵاو</b>\n\n📦 دەتوانیت <b>پاکێجی ستیکەر</b> دروست بکەیت: هەموو ستیکەرەکانت دەچنە ناو یەک پاکێج و دەتوانیت لە تێلیگرام زیادی بکەیت.\n\n💡 بۆ کوالێتی باشتر، وێنەکە وەک <b>فایل</b> بنێرە.",
    "stk_menu_pack": "🖼 <b>دروستکردنی ستیکەر</b>\n\n📦 پاکێجی چالاک: <b>{title}</b> ({n}/120)\n\nهەر وێنەیەک بنێریت دەچێتە ناو ئەم پاکێجە 🧩\n🎞 ڤیدیۆ دەبێتە ستیکەری جوڵاو و دەچێتە ناو <b>پاکێجێکی جیاواز</b>، چونکە تێلیگرام ستیکەری وێنە و ڤیدیۆ تێکەڵ ناکات.\n💡 بۆ کوالێتی باشتر، وێنەکە وەک <b>فایل</b> بنێرە.",
    "stk_menu_pending": "🖼 <b>دروستکردنی ستیکەر</b>\n\n📦 پاکێجی نوێ: <b>{title}</b>\n\nیەکەم <b>وێنە یان ڤیدیۆ</b> بنێرە، پاکێجەکە پێی دروست دەکرێت (وێنە = پاکێجی ئاسایی، ڤیدیۆ = پاکێجی جوڵاو) 👇",
    "b_stk_new": "📦 پاکێجی نوێ", "b_stk_open": "🔗 کردنەوەی پاکێج", "b_stk_list": "📂 پاکێجەکانم",
    "stk_ask_title": "📦 <b>ناوی پاکێجەکە بنێرە</b>\n\nنموونە: <code>ستیکەرەکانی من</code>",
    "stk_title_ok": "✅ پاکێجی <b>{title}</b> ئامادەیە.\n\nئێستا یەکەم وێنە یان ڤیدیۆ بنێرە، پاکێجەکە پێی دروست دەکرێت 🖼",
    "stk_title_bad": "⚠️ ناوەکە دەبێت لە ١ بۆ ٦٠ پیت بێت. دووبارە بینێرە:",
    "stk_created": "🎉 <b>پاکێجەکەت دروست کرا!</b>\n📦 {title}\n\nدوگمەی خوارەوە دابگرە بۆ زیادکردنی بۆ تێلیگرام 👇",
    "stk_full": "⚠️ ئەم پاکێجە پڕە (١٢٠ ستیکەر). پاکێجێکی نوێ دروست بکە.",
    "stk_gone": "⚠️ ئەم پاکێجە لە تێلیگرام سڕاوەتەوە. پاکێجێکی نوێ دروست بکە.",
    "stk_list_title": "📂 <b>پاکێجەکانم</b>\n\nپاکێجی چالاک بە ✅ دیاری کراوە، هەر یەکێک دابگرە بۆ گۆڕین:",
    "stk_switched": "✅ پاکێجی چالاک گۆڕدرا",
    "stk_del_confirm": "⚠️ <b>دڵنیایت دەتەوێت ئەم پاکێجە بسڕیتەوە؟</b>\n\n📦 {title} ({n} ستیکەر)\n\nئەم کارە <b>ناگەڕێتەوە</b>: پاکێجەکە و هەموو ستیکەرەکانی لە تێلیگرام دەسڕدرێنەوە.",
    "b_stk_del_yes": "✅ بەڵێ، بیسڕەوە", "b_stk_del_no": "❌ نەخێر، گەڕانەوە",
    "stk_deleted": "🗑 پاکێجەکە سڕایەوە",
    "stk_del_fail": "❌ نەتوانرا پاکێجەکە بسڕدرێتەوە. دووبارە هەوڵبدەرەوە.",
    "stk_menu_vpack": "🎞 پاکێجی ستیکەری جوڵاو: <b>{title}</b> ({n}/120)",
    "vstk_noffmpeg": "⚠️ ستیکەری جوڵاو لەم سێرڤەرەدا بەردەست نییە (پێویستی بە ffmpeg هەیە).",
    "vstk_trim": "ℹ️ تێلیگرام تەنیا <b>٣ چرکە</b> بۆ ستیکەری جوڵاو ڕێگە دەدات، بۆیە سێ چرکەی یەکەمی ڤیدیۆکە بڕدرا.",
    "b_top": "🏆 باشترینەکان", "b_fwlist": "🔔 فۆڵۆکراوەکان",
    "lb_title": "🏆 <b>باشترین بانگهێشتکەران</b>\n<i>هەر کەسێک زیاتر هاوڕێ بهێنێت، پلەی بەرزتر دەبێت</i>",
    "lb_empty": "هێشتا کەس بانگهێشتی کەسی نەکردووە. یەکەم کەس بە! 🎁",
    "lb_you": "📍 پلەی تۆ: <b>#{rank}</b> — {n} بانگهێشتکراو",
    "lb_hidden": "🙈 ناوی شاراوە",
    "b_lb_hide": "🙈 ناوم بشارەوە", "b_lb_show": "👁 ناوم نیشان بدە",
    "lb_toast_hide": "🙈 ناوت شاردرایەوە", "lb_toast_show": "👁 ناوت نیشان دەدرێت",
    "stars_info": "⭐ <b>بە Telegram Stars بیکڕە</b> — یەکسەر چالاک دەبێت. هەر پلانێک بۆ ماوەیەکی دیاریکراوە و دەچێتە سەر VIPەکەی ئێستات.",
    "b_buy": "💎 {days} ڕۆژ — {stars} ⭐",
    "stars_off": "⚠️ کڕین ئێستا چالاک نییە.",
    "stars_changed": "نرخەکە گۆڕدراوە. تکایە پلانەکە دووبارە هەڵبژێرە.",
    "stars_thanks": "🎉 <b>سوپاس بۆ کڕینەکەت!</b>\n\n💎 {days} ڕۆژ VIP چالاک کرا\n📅 تا <b>{until}</b>",
    "inv_title": "💎 VIP — {days} ڕۆژ",
    "inv_desc": "{days} ڕۆژ VIP بۆ بۆتی دابەزاندنی تیکتۆک: ڤیدیۆی زیاتر و تایبەتمەندی تەواو.",
    "b_sup_stars": "💎 Stars: {status}", "b_stars_toggle": "🔘 کڕین بە Stars: {status}",
    "sup_stars_title": "💎 <b>ڕێکخستنی Telegram Stars</b>\n\nدۆخ: {status}\n💰 کۆی داهات: <b>{total}</b> ⭐\n\nنرخی هەر پلانێک بگۆڕە:",
    "fw_b_off": "🔔 فۆڵۆکردن", "fw_b_on": "✅ فۆڵۆ کراوە",
    "fw_on": "🔔 فۆڵۆ کرا! کاتێک ڤیدیۆی نوێ دابنێت ئاگادارت دەکەمەوە.",
    "fw_off": "🔕 فۆڵۆ لابرا",
    "fw_limit": "⚠️ گەیشتیتە سنووری فۆڵۆکردن ({n} ئەکاونت). VIP تا {vip} ئەکاونتی پێدەدات.",
    "fw_empty": "🔔 هێشتا هیچ ئەکاونتێکت فۆڵۆ نەکردووە.\nپرۆفایلی تیکتۆکێک بکەرەوە و 🔔 دابگرە.",
    "fw_list_title": "🔔 <b>فۆڵۆکراوەکانم</b> · {n}/{max}\n\nناوێک دابگرە بۆ دوایین ڤیدیۆکان، یان 🔕 بۆ لابردن:",
    "fw_new": "🔔 <b>@{user}</b> ڤیدیۆیەکی نوێی دانا!\n\n{title}",
    "fw_b_dl": "⬇️ دابەزاندن", "fw_b_stop": "🔕 ڕاگرتنی ئاگاداری",
    "stk_menu_tip": "🎨 دوای ناردنی وێنە یان ڤیدیۆ، شێوەی ستیکەرەکە هەڵدەبژێریت: قوژبن خڕ، چوارگۆشە یان بازنە.\n✍️ بۆ نووسین لەسەر ستیکەر (وێنە و ڤیدیۆ)، نووسینەکە وەک <b>کاپشنی</b> بنێرە، و فۆنت و ڕەنگەکەی هەڵبژێرە.",
    "ss_ask": "🎨 <b>چ شێوەیەک دەتەوێت بۆ ستیکەرەکە؟</b>\n\n▭ <b>قوژبن خڕ</b> — ڕێژەی ڕەسەنی وێنەکە دەمێنێتەوە\n⬛ <b>چوارگۆشە</b> — ناوەڕاستی وێنەکە دەبڕدرێت بۆ چوارگۆشە\n⚪ <b>بازنە</b> — وەک وێنەی پرۆفایل",
    "ss_expired": "⌛ ئەم داواکارییە بەسەرچوو. وێنە یان ڤیدیۆکە دووبارە بنێرە.",
    "b_font_auto": "🔄 خۆکار", "b_font_ku": "🔤 کوردی", "b_font_en": "🔠 ئینگلیزی",
    "ss_font_hint": "🔤 <b>فۆنت</b> و 🎨 <b>ڕەنگی</b> نووسینەکە هەڵبژێرە، پاشان شێوەکە.",
    "stk_font_missing": "ℹ️ فۆنتی هەڵبژێردراو هەندێک پیتی ئەم نووسینەی نییە، بۆیە فۆنتی ناوەکیی بۆتەکە بەکارهات.",
    "plink_label": "کردنەوەی پرۆفایل",
    "b_sup_users": "📄 لیستی بەکارهێنەران (.txt)",
    "users_preparing": "⏳ لیستەکە ئامادە دەکرێت…",
    "users_file_caption": "📄 لیستی بەکارهێنەران — کۆی گشتی: <b>{n}</b>",
    "ul_header": "📋 لیستی بەکارهێنەرانی بۆت — کۆی گشتی: {n} — {date} UTC",
    "ul_block": "\n🔔 بەکارهێنەر #{n}\n\n✨ ناو: {name}\n🔗 یوزەر: {user}\n🆔 ئایدی: {id}\n👤 لینک: tg://user?id={id}\n🌐 زمانی ئەپ: {al}\n📅 {date}\n📥 دابەزاندن: {dl}\n🏅 پلە: {rank}\n🚫 بلۆک: {blocked}\n🗣 زمانی بۆت: {botlang}",
    "b_sup_activity": "🕵️ چالاکی بەکارهێنەر",
    "act_ask": "🕵️ <b>چالاکی بەکارهێنەر</b>\n\nئایدی بەکارهێنەرەکە بنێرە، پێت دەڵێم چی دابەزاندووە و چی ناردووە بۆ بۆت.\n\n{write_id}",
    "act_head": "🕵️ <b>چالاکی بەکارهێنەر</b>\n\n✨ ناو: {name}\n🔗 یوزەر: {user}\n🆔 ئایدی: <code>{id}</code>\n👤 لینک: {plink}\n📅 بەشداربوون: {date}\n📥 کۆی دابەزاندن: <b>{dl}</b>",
    "act_dl_title": "📥 <b>دوایین دابەزاندنەکان</b> ({n})",
    "act_msg_title": "📨 <b>دوایین ناردنەکانی بۆ بۆت</b> ({n})",
    "act_none": "— هیچ تۆمارێک نییە —",
    "act_note": "ℹ️ تۆماری ناردنەکان لە ئێستاوە دەست پێدەکات و تەنیا دوایین ٦٠ دەمێنێتەوە.",
    "b_act_txt": "📄 هەمووی (.txt)",
    "act_txt_head": "🕵️ چالاکی بەکارهێنەر {id} — {name} — {date} UTC",
    "act_txt_dl": "📥 دابەزاندن ({n})",
    "act_txt_msg": "📨 ناردن بۆ بۆت ({n})",
    "b_sup_pe": "💎 ئیمۆجی و ڕەنگی دوگمە",
    "pe_title": "💎 <b>ئیمۆجی پریمیۆم و ڕەنگی دوگمە</b>\n\n💎 ئیمۆجی پریمیۆم: {pe}\n🎨 ڕەنگی دوگمەکان: {st}\n📦 پاکێج: {pack} ({n} ئیمۆجی)\n\nℹ️ ئیمۆجی پریمیۆم تەنیا کار دەکات ئەگەر خاوەنی بۆتەکە (ئەو ئەکاونتەی بە @BotFather بۆتەکەی دروست کردووە) Telegram Premiumی چالاک هەبێت. ڕەنگی دوگمەکان پێویستی بەمە نییە.",
    "b_pe_emoji": "💎 ئیمۆجی پریمیۆم: {status}",
    "b_pe_style": "🎨 ڕەنگی دوگمەکان: {status}",
    "b_pe_pack": "📦 زیادکردنی پاکێجی ئیمۆجی",
    "b_pe_test": "🧪 تاقیکردنەوە",
    "b_pe_del": "🗑 سڕینەوەی پاکێج",
    "pe_ask_pack": "📦 <b>پاکێجی ئیمۆجی</b>\n\nلینکی پاکێجێکی ئیمۆجی بنێرە، وەک <code>t.me/addemoji/...</code>\nدەتوانیت چەند لینکێکیش لە یەک نامەدا بنێریت؛ هەموویان پێکەوە دەبن و هیچیان نەسڕدرێتەوە.",
    "pe_pack_ok": "✅ <b>{pack}</b> خرایە ناو بۆتەکە: {added} ئیمۆجی نوێ زیاد بوو، کۆی گشتی ئێستا {n} ئیمۆجییە. ئێستا «تاقیکردنەوە» دابگرە.",
    "pe_pack_bad": "❌ {why}",
    "pe_why_link": "لینکەکە دروست نییە. وەک t.me/addemoji/ناو بینێرە.",
    "pe_why_type": "ئەمە پاکێجی ئیمۆجی نییە (پاکێجی ستیکەرە)، یان هیچ ئیمۆجییەکی تێدا نییە.",
    "pe_why_find": "پاکێجەکە نەدۆزرایەوە: {err}",
    "pe_why_save": "ئیمۆجییەکان خوێندرانەوە بەڵام لە داتابەیسەکەدا هەڵنەگیران. دووبارە لینکەکان بنێرەوە.",
    "pe_not_ready": "⚠️ سەرەتا پاکێجی ئیمۆجی زیاد بکە.",
    "pe_no_hooks": "⚠️ نەتوانرا پارێزەرەکە دابمەزرێت. بەکارهێنانی ئەم تایبەتمەندییە ناکرێت لەسەر ئەم وەشانەی کتێبخانە.",
    "pe_test_ok": "✅ تێلیگرام قبوڵی کرد. پەیامی تاقیکردنەوەکە ببینە: ئەگەر ئیمۆجییەکە ئەنیمەیتکراو نەبوو، Premium چالاک نییە.",
    "pe_test_fail": "❌ تێلیگرام ڕەتی کردەوە: {err}",
    "pe_autooff": "⚠️ ئیمۆجی پریمیۆم و ڕەنگی دوگمەکان خۆکارانە ناچالاک کران، چونکە تێلیگرام ڕەتی کردنەوە:\n<code>{err}</code>",
    "b_shape_round": "▭ قوژبن خڕ", "b_shape_sq": "⬛ چوارگۆشە", "b_shape_circle": "⚪ بازنە", "b_shape_cancel": "❌ هەڵوەشاندنەوە",
    "stk_text_unsupported": "ℹ️ نووسینی کوردی لەسەر ئەم سێرڤەرە پشتگیری ناکرێت، بۆیە ستیکەرەکە بێ نووسین دروست کرا.",
    "vstk_notext": "ℹ️ نووسین لەسەر ستیکەری جوڵاو پشتگیری ناکرێت (تەنیا لەسەر وێنە).",
    "force_join": (
        "🔒 <b>جۆینی ناچاری</b>\n\n"
        "بۆ بەردەوامبوون، سەرەتا ئەم چەناڵانە جۆین بکە، پاشان دوگمەی "
        "<b>«جۆینم کرد»</b> دابگرە 👇"
    ),
    "not_joined": "⚠️ هێشتا هەموو چەناڵەکانت جۆین نەکردووە!",
    "st_search": "🔎 <b>گەڕان بۆ لینکەکە…</b>\n{bar}",
    "st_download": "⬇️ <b>دابەزاندن…</b>\n{bar}",
    "st_upload": "📤 <b>ناردن بۆ تێلەگرام…</b>\n{bar}",
    "st_audio": "🎵 <b>گۆرانییەکە ئامادە دەکرێت…</b>\n{bar}",
    "blocked_msg": "⛔ <b>بلۆک کراویت</b>\nناتوانیت ئەم بۆتە بەکاربێنیت.",
    "maintenance_msg": (
        "🛠 <b>چاکسازی</b>\n\n"
        "بۆتەکە لە ژێر نوێکردنەوەدایە و زوو دەگەڕێتەوە ⏳\n"
        "📩 {dev}"
    ),
    "busy_msg": "⏳ داواکارییەکەی پێشووت هێشتا تەواو نەبووە — چەند چرکەیەک چاوەڕێ بکە.",
    "session_expired": "⚠️ کاتەکە بەسەرچوو — لینکەکە دووبارە بنێرە.",
    "invalid_link": (
        "❌ <b>لینکەکە نەدۆزرایەوە</b>\n\n"
        "دڵنیابە لینکەکە دروستە و پۆستەکە تایبەت (Private) نییە، پاشان دووبارە هەوڵبدەرەوە."
    ),
    "not_link": (
        "🔗 تکایە <b>لینکی تیکتۆک</b> یان <b>یوزەرنەیمێک</b> بنێرە.\n"
        "نموونە: <code>https://vm.tiktok.com/xxxxxxx</code> یان <code>@username</code>"
    ),
    "dl_fail": "❌ <b>دابەزاندن سەرکەوتوو نەبوو</b>\nتکایە دوای چەند چرکەیەک دووبارە هەوڵبدەرەوە.",
    "no_photo": "❌ ئەم پۆستە وێنەی تێدا نییە!",
    "no_video": "❌ ڤیدیۆکە نەدۆزرایەوە!",
    "no_audio": "❌ گۆرانییەکە بەردەست نییە!",
    "too_big": (
        "⚠️ <b>فایلەکە زۆر گەورەیە</b> بۆ تێلەگرام (زیاتر لە ٥٠ مێگابایت).\n"
        "لە دوگمەی خوارەوە ڕاستەوخۆ دایبەزێنە 👇"
    ),
    "photos_done": "🖼 <b>{n} وێنە</b> ئامادەیە ✅",
    "ask_link_prompt": "🔗 <b>لینکی تیکتۆکەکە بنێرە:</b>",
    "ask_avatar_prompt": "👤 <b>یوزەرنەیمی تیکتۆک بنێرە:</b>\nنموونە: <code>@username</code>",
    "avatar_caption": "👤 <b>وێنەی پرۆفایلی @{user}</b>\n\n⚡ <a href=\"https://t.me/{bot}\">@{bot}</a>",
    "no_avatar": "❌ وێنەی پرۆفایل نەدۆزرایەوە! ڕەنگە ئەکاونتەکە تایبەت بێت یان بوونی نەبێت.",
    "private_account": "🔒 <b>ئەم ئەکاونتە تایبەتییە!</b>\nتەنیا ئەکاونتی گشتی پشتگیری دەکرێت.",
    "st_avatar": "👤 <b>وێنەی پرۆفایل ئامادە دەکرێت…</b>\n{bar}",
    # ── secret story viewer ───────────────────────────────────────────────────
    "ask_story_prompt": "🕵️ <b>بینینی ستۆری نهێنی</b>\n\nیوزەرنەیمی تیکتۆکی کەسەکە بنێرە:\nنموونە: <code>@username</code>",
    "st_story": "🕵️ <b>بە نهێنی دەگەڕێم بۆ ستۆرییەکان…</b>\n{bar}",
    "story_header": (
        "🕵️ <b>ستۆری نهێنی · @{user}</b>\n\n"
        "<blockquote>📖 ستۆری چالاک: <b>{n}</b>\n"
        "🎬 ڤیدیۆ: <b>{v}</b>   🖼 وێنە: <b>{p}</b>\n"
        "👻 بێ شوێنپێ — لە لیستی بینەران دەرناکەویت</blockquote>"
    ),
    "story_caption": "🕵️ <b>@{user}</b> · ستۆری <b>{i}/{n}</b>\n🕒 {when}\n\n⚡ <a href=\"https://t.me/{bot}\">@{bot}</a>",
    "story_done": "✅ <b>{n} ستۆری</b> نێردرا 👻",
    "story_partial": "⏱ کاتەکە تەواو بوو — <b>{n}</b> ستۆری نێردرا، <b>{left}</b> ماوە. دوگمەی خوارەوە دابگرە بۆ بەردەوامبوون.",
    "b_story_more": "▶️ بەردەوامبە ({left} ماوە)",
    "story_expired": "⌛ ئەم بەردەوامبوونە بەسەرچووە. دووبارە داوای ستۆری بکەرەوە.",
    # ── edit audio title / artist ─────────────────────────────────────────────
    "b_aedit": "✏️ دەستکاری ناو",
    "b_aedit_title": "🎵 ناوی دەنگ", "b_aedit_perf": "👤 ناوی گۆرانیبێژ", "b_aedit_back": "↩️ گەڕانەوە",
    "ask_aedit_title": "✏️ <b>ناوی نوێی دەنگ بنووسە</b>\n\nئێستا: <code>{cur}</code>\n<i>(وەڵامی ئەم پەیامە بدەرەوە)</i>",
    "ask_aedit_perf": "✏️ <b>ناوی نوێی گۆرانیبێژ بنووسە</b>\n\nئێستا: <code>{cur}</code>\n<i>(وەڵامی ئەم پەیامە بدەرەوە)</i>",
    "aedit_done": "✅ <b>ناوەکان نوێ کرانەوە</b>\n🎵 {title}\n👤 {perf}",
    "aedit_fail": "❌ نەتوانرا ناوەکە بگۆڕدرێت. دووبارە دەنگەکە دابەزێنە و هەوڵبدەرەوە.",
    "aedit_expired": "⌛ کاتی دەستکاریکردنەکە بەسەرچوو. دووبارە دوگمەی ✏️ دابگرە.",
    "aedit_empty": "⚠️ ناوێکی ڕاست بنووسە (نووسین).",
    "aedit_noaudio": "ئەم فایلە وەک گۆرانی نەنێردراوە، ناتوانرێت ناوەکەی بگۆڕدرێت.",
    "aedit_same": "ℹ️ ئەمە هەمان ناوی ئێستایە.",
    "b_aedit_cover": "🖼 وێنەی دەنگ",
    "ask_aedit_cover": "🖼 <b>وێنە نوێیەکە بنێرە</b>\n<i>(وەڵامی ئەم پەیامە بدەرەوە بە وێنەکە)</i>",
    "aedit_cover_done": "✅ <b>وێنەی دەنگەکە نوێ کرایەوە</b> 🖼",
    "b_austudio": "🎧 دەستکاری دەنگ",
    "austudio_ask": "🎧 <b>دەنگەکە بنێرە</b>\nهەر دەنگێک یان دەنگی دەمی (voice) بنێرە، دواتر هەڵبژێرە چی لێ بکەم 👇",
    "austudio_menu": "🎧 <b>دەستکاری دەنگ</b>\n🎵 {title}\nچی لێ بکەم؟ 👇",
    "b_au_cut": "✂️ بڕین", "b_au_speed": "⏩ خێرایی", "b_au_vol": "🔊 دەنگ بەرز/نزم",
    "b_au_rev": "🔄 پێچەوانە", "b_au_fade": "🌅 کاڵبوونەوە", "b_au_mp3": "🎵 بۆ MP3",
    "b_au_voice": "🎤 بۆ دەنگی دەمی",
    "ask_au_cut": "✂️ <b>کاتەکە بنووسە</b>\nوەک: <code>0:10-0:40</code> یان <code>10-40</code>\n<i>(وەڵامی ئەم پەیامە بدەرەوە)</i>",
    "au_working": "⏳ دەستکاری دەکرێت…",
    "au_done": "✅ <b>تەواو بوو</b> 🎧",
    "au_fail": "❌ نەتوانرا دەستکاری بکرێت. دووبارە هەوڵبدەرەوە.",
    "au_expired": "⌛ کاتەکە بەسەرچوو. دەنگەکە دووبارە بنێرەوە.",
    "au_badcut": "⚠️ کاتەکە ڕاست بنووسە، وەک: <code>0:10-0:40</code>",
    "au_vip_only": "💎 دەستکاری دەنگ بۆ بەکارهێنەری ئاسایی تەنیا <b>یەک جارە</b>.\nبۆ دەستکاری بێ سنوور <b>VIP</b> بکڕە 👇",
    # ── discover (search + trending) ──────────────────────────────────────────
    "b_disc_kurd": "🏔 ڤیدیۆی کوردی",
    "disc_kurd_title": "🏔 <b>ڤیدیۆی کوردی</b>\n\nبابەتێک هەڵبژێرە و باشترین ڤیدیۆکانی کوردستانت بۆ دێنم:",
    "b_disc": "🔥 دۆزینەوە", "b_disc_search": "🔍 گەڕان بە وشە", "b_disc_more": "➡️ زیاتر", "b_disc_new": "🔍 گەڕانی نوێ",
    "disc_title": "🔥 <b>دۆزینەوە</b>\n\nلە تیکتۆک بگەڕێ یان ڤیدیۆی ترێندی وڵاتێک ببینە، ئینجا هەر ڤیدیۆیەک هەڵبژێرە بۆ دابەزاندن.\n\n🌍 <b>ترێندی وڵات:</b>",
    "ask_search_prompt": "🔍 <b>گەڕان لە تیکتۆک</b>\n\nوشەیەک یان ناوێک بنووسە:\nنموونە: <code>football</code>",
    "st_disc": "🔎 <b>دەگەڕێم…</b>\n{bar}",
    "disc_res_search": "🔍 <b>«{q}»</b>", "disc_res_trend": "🔥 <b>ترێند {region}</b>",
    "disc_pick": "👇 ژمارەی ڤیدیۆکە هەڵبژێرە بۆ دابەزاندن",
    "disc_none": "📭 هیچ ئەنجامێک نەدۆزرایەوە.",
    "disc_fail": "⚠️ ناتوانرێت ئێستا ئەنجامەکان بهێنرێن. دواتر دووبارە هەوڵبدەرەوە.",
    "disc_expired": "⌛ ئەم لیستە کۆنە — دووبارە بگەڕێ.",
    # ── profile hub ───────────────────────────────────────────────────────────
    "profile_card": "👤 <b>{name}</b> {badge}\n<code>@{user}</code>{stats}{bio}\n\n⚡ <a href=\"https://t.me/{bot}\">@{bot}</a>",
    "pf_followers": "👥 فۆڵۆوەر", "pf_following": "➕ فۆڵۆو", "pf_likes": "❤️ لایک", "pf_videos": "🎬 ڤیدیۆ",
    "pf_b_vids": "🎬 دوایین ڤیدیۆکان", "pf_b_file": "📎 وێنە بە HD (فایل)", "pf_b_open": "🔗 پرۆفایل",
    "st_latest": "🎬 <b>دوایین ڤیدیۆکان دەهێنرێن…</b>\n{bar}",
    "latest_header": "🎬 <b>دوایین ڤیدیۆکانی @{user}</b>\n<blockquote>📥 {n} ڤیدیۆ دەنێردرێت</blockquote>",
    "latest_none": "📭 <b>@{user}</b> ڤیدیۆی نییە (یان تەنیا پۆستی وێنەی هەیە).",
    "latest_unavailable": "⚠️ ناتوانرێت ڤیدیۆکانی ئەم ئەکاونتە بهێنرێت. دواتر دووبارە هەوڵبدەرەوە.",
    "latest_done": "✅ <b>{n} ڤیدیۆ</b> نێردرا",
    "latest_partial": "⏱ کاتەکە تەواو بوو — <b>{n}</b> ڤیدیۆ نێردرا، <b>{left}</b> ماوە. دوگمەی خوارەوە دابگرە بۆ بەردەوامبوون.",
    "latest_vip_hint": "💎 بەکارهێنەری ئاسایی {free} ڤیدیۆ وەردەگرێت — بە <b>VIP</b> تا {vip} ڤیدیۆ.",
    "no_story": "📭 <b>@{user}</b> ئێستا ستۆری چالاکی نییە.\nستۆری تیکتۆک ٢٤ کاتژمێر دەمێنێتەوە.",
    "story_unavailable": "⚠️ ستۆری ئەم ئەکاونتە بەردەست نییە (ڕەنگە تایبەت بێت یان سەرچاوەکە پشتگیری نەکات).",
    "b_story": "🕵️ ستۆری نهێنی", "b_story_again": "🔄 ستۆری کەسێکی تر",
    # ── buttons ───────────────────────────────────────────────────────────────
    "b_dl": "📥 دابەزاندنی نوێ", "b_profile": "👤 پرۆفایل", "b_vip": "💎 VIP", "b_avatar": "🔎 پرۆفایلی تیکتۆک",
    "b_lang": "⚙️ ڕێکخستن", "b_help": "📖 ڕێنمایی", "b_channel": "📢 کەناڵی بۆت",
    "b_panel": "🛠 پانێڵی کۆنتڕۆڵ", "b_back": "🔙 گەڕانەوە", "b_delete": "🗑 سڕینەوە",
    "b_joined": "✅ جۆینم کرد", "b_audio": "🎵 گۆرانی MP3", "b_orig": "🔗 لینکی ڕەسەن",
    "b_direct": "⬇️ دابەزاندنی ڕاستەوخۆ", "b_cancel": "✖️ هەڵوەشاندنەوە",
    "b_confirm": "✅ بەڵێ، دڵنیام", "b_deny": "✖️ نەخێر", "b_refresh": "🔄 نوێکردنەوە",
    "b_clear": "🧹 پاککردنەوە", "b_add": "➕ زیادکردن", "b_remove": "➖ سڕینەوە",
    "b_add_vip": "➕ VIP", "b_rm_vip": "➖ VIP",
    "on": "🟢 چالاک", "off": "🔴 ناچالاک",
    # ── admin panel ───────────────────────────────────────────────────────────
    "panel_title": (
        "🛠 <b>پانێڵی کۆنتڕۆڵ</b>\n\n"
        "<blockquote>👥 بەکارهێنەران: <b>{users}</b>\n"
        "💎 VIP: <b>{vip}</b>\n"
        "🚫 بلۆککراو: <b>{blocked}</b>\n"
        "📥 دابەزاندن: <b>{dl}</b></blockquote>"
    ),
    "adm_stats": (
        "📊 <b>ئامارەکان</b>\n\n"
        "<blockquote>👥 کۆی بەکارهێنەران: <b>{users}</b>\n"
        "💎 VIP: <b>{vip}</b>\n"
        "🚫 بلۆککراو: <b>{blocked}</b>\n"
        "🛡 ئەدمین: <b>{admins}</b>\n"
        "📢 چەناڵی ناچاری: <b>{channels}</b>\n"
        "📥 کۆی دابەزاندن: <b>{dl}</b>\n"
        "🛠 چاکسازی: {maint}\n"
        "⚙️ سەرچاوە: <b>{api}</b></blockquote>"
    ),
    "b_adm_stats": "📊 ئامار", "b_adm_broadcast": "📢 برۆدکاست", "b_adm_block": "🚫 بلۆککردن",
    "b_adm_unblock": "✅ لابردنی بلۆک", "b_adm_info": "🔎 زانیاری کەس",
    "b_sup_admins": "👮 ئەدمینەکان", "b_sup_vip": "💎 VIP", "b_sup_channels": "📢 چەناڵەکان",
    "b_sup_maint": "🛠 چاکسازی: {status}", "b_sup_api": "⚙️ سەرچاوەی API",
    "b_sup_botlang": "🌍 زمانی بۆت", "b_sup_audio": "🎵 گۆرانی خۆکار: {status}",
    "b_own_super": "🌌 سوپەر ئەدمینەکان", "b_own_welcome": "📝 نامەی بەخێرهاتن",
    "b_own_reset": "♻️ سفرکردنەوەی ئامار", "b_own_backup": "💾 باکئەپ",
    "adm_broadcast_ask": "✍️ <b>پەیامەکەت بنێرە</b>\n(دەق، وێنە، ڤیدیۆ یان هەر شتێک):",
    "adm_block_ask": "🚫 <b>بلۆککردنی بەکارهێنەر</b>\n\n{write_id}",
    "adm_unblock_ask": "✅ <b>لابردنی بلۆک</b>\n\n{write_id}",
    "adm_info_ask": "🔎 <b>زانیاری بەکارهێنەر</b>\n\n{write_id}",
    "write_id": "✍️ ئایدی ژمارەییەکەی بنووسە و بینێرە:",
    "write_ch": "✍️ یوزەرنەیمی چەناڵ بنووسە (نموونە: <code>@mychannel</code>):",
    "write_welcome": (
        "✍️ <b>نامەی بەخێرهاتن بنووسە</b>\n"
        "دەتوانیت <code>{name}</code> و <code>{badge}</code> بەکاربێنیت.\n"
        "فۆرماتی تێلەگرام (Bold و…) پاڵپشتی دەکرێت."
    ),
    "userinfo": (
        "🔎 <b>زانیاری بەکارهێنەر</b>\n\n"
        "<blockquote>✨ ناو: {name}\n🔗 یوزەر: {user}\n🆔 ئایدی: <code>{id}</code>\n👤 لینک: {plink}\n"
        "🌐 زمانی ئەپ: {al}\n🏅 پلە: {rank}\n🚫 بلۆک: {blocked}\n🗣 زمانی بۆت: {lang}\n"
        "📥 دابەزاندن: <b>{dl}</b>\n📅 بەشداربوون: {date}</blockquote>"
    ),
    "yes": "بەڵێ", "no": "نەخێر",
    "broadcast_start": "⏳ ناردن دەستی پێکرد بۆ <b>{total}</b> کەس…",
    "broadcast_progress": "⏳ ناردن: <b>{done}</b> / {total}",
    "broadcast_done": "📢 <b>برۆدکاست تەواو بوو</b>\n\n✅ گەیشت: <b>{ok}</b>\n❌ نەگەیشت: <b>{fail}</b>",
    "broadcast_partial": (
        "📢 <b>برۆدکاست بەشێکی نێردرا</b>\n\n✅ گەیشت: <b>{ok}</b>\n❌ نەگەیشت: <b>{fail}</b>\n"
        "⏱ کاتەکە تەواو بوو — <b>{left}</b> کەس ماوە."
    ),
    "welcome_set": "✅ نامەی بەخێرهاتن گۆڕدرا.",
    "invalid_id": "❌ ئایدییەکە دروست نییە! تەنیا ژمارە بنووسە.",
    "user_not_found": "⚠️ ئەم بەکارهێنەرە نەدۆزرایەوە.",
    "cant_touch": "⛔ ناتوانیت ئەم کەسە بلۆک بکەیت.",
    "no_perm": "⛔ دەسەڵاتت نییە.",
    "act_blocked": "🚫 {id} بلۆک کرا.", "act_unblocked": "✅ بلۆکی {id} لابرا.",
    "act_adm_added": "✅ {id} بوو بە ئەدمین.", "act_adm_removed": "➖ {id} لە ئەدمین لابرا.",
    "act_sup_added": "🌌 {id} بوو بە سوپەر ئەدمین.", "act_sup_removed": "➖ {id} لە سوپەر ئەدمین لابرا.",
    "act_vip_added": "💎 {id} کرایە VIP.", "act_vip_removed": "➖ VIP لە {id} سەندرایەوە.",
    "act_ch_bad": "❌ فۆرماتەکە هەڵەیە! بنووسە: <code>@channelname</code>",
    "ch_not_admin": (
        "⚠️ بۆتەکە لە {ch} <b>ئەدمین</b> نییە یان چەناڵەکە نەدۆزرایەوە.\n"
        "سەرەتا بۆتەکە بکە بە ئەدمین لە چەناڵەکە، پاشان دووبارە هەوڵبدەرەوە."
    ),
    "sup_admins_title": "👮 <b>ئەدمینەکان</b> ({count})",
    "sup_vip_title": "💎 <b>VIP</b> ({count})",
    "sup_ch_title": "📢 <b>چەناڵەکانی جۆینی ناچاری</b> ({count})",
    "sup_ch_empty": "📭 بەتاڵە",
    "sup_ch_remove_q": "کام چەناڵ دەسڕیتەوە؟",
    "sup_ch_added": "✅ {ch} زیاد کرا.",
    "sup_add_adm_ask": "➕ <b>زیادکردنی ئەدمین</b>\n\n{write_id}",
    "sup_add_vip_ask": "💎 <b>پێدانی VIP</b>\n\n{write_id}",
    "sup_add_ch_ask": "📢 <b>زیادکردنی چەناڵ</b>\n\n{write_ch}",
    "own_super_title": "🌌 <b>سوپەر ئەدمینەکان</b> ({count})",
    "own_add_sup_ask": "➕ <b>زیادکردنی سوپەر ئەدمین</b>\n\n{write_id}",
    "confirm_rm": "⚠️ دڵنیایت دەتەوێت ئەمە بسڕیتەوە؟\n<b>{what}</b>",
    "api_title": "⚙️ <b>سەرچاوەی دابەزاندن هەڵبژێرە</b>",
    "bot_lang_title": "🌍 <b>زمانی سەرەکی بۆتەکە</b>\n<i>بۆ هەموو ئەو کەسانەی هێشتا زمانیان هەڵنەبژاردووە.</i>",
    "bot_lang_saved": "✅ زمانی سەرەکی گۆڕدرا بۆ: {lang}",
    "reset_confirm": "⚠️ <b>ئاماری دابەزاندن سفر دەکرێتەوە.</b>\nدڵنیایت؟",
    "reset_done": "✅ ئامار سفر کرایەوە.",
    "backup_prep": "⏳ ئامادە دەکرێت…",
    "new_user_notify": (
        "🔔 <b>بەکارهێنەری نوێ</b>\n\n"
        "<blockquote>✨ ناو: {name}\n🔗 یوزەر: {uname}\n🆔 ئایدی: <code>{uid}</code>\n👤 لینک: {plink}\n"
        "🌐 زمانی ئەپ: {app_lang}\n📅 {date}</blockquote>"
    ),
    "b_notify_block": "🚫 بلۆک", "b_notify_vip": "💎 VIP", "b_notify_admin": "🛡 ئەدمین", "b_notify_info": "🔎 زانیاری",
}

L["en"] = {
    "welcome": (
        "👋🏻 <b>Hello, {name}</b> {badge}\n\n"
        "🤖 Welcome to the <b>most advanced TikTok downloader bot</b> 🎬⬇️\n\n"
        "<blockquote>📥 Videos <b>without watermark</b>, in high quality 🎬✨\n"
        "🖼️ Every photo in <b>HD</b> 📸💎\n"
        "🎧 <b>MP3</b> music 🎵🔥\n"
        "🧩 Turn any photo or video into a <b>sticker</b> — rounded, square or circle ✨\n"
        "🔔 Get alerts when your favourite accounts post a new video 📌</blockquote>\n\n"
        "⚡ Lightning fast 🚀  ·  🏆 Top quality 💯  ·  👍🏻 Easy to use 🎯\n"
        "🎁 Invite friends and earn <b>free VIP</b> 💎\n\n"
        "━━━━━━━━━━━━━━━━━━━\n\n"
        "👇🏻 Just send a <b>TikTok link</b> 🔗 to get started 🚀"
    ),
    "help": (
        "<b>📖 How to use</b>\n\n"
        "<b>1</b> · In TikTok tap <b>Share</b> and choose <b>Copy link</b>.\n"
        "<b>2</b> · Paste the link here and send it.\n"
        "<b>3</b> · Wait a few seconds — done ⚡\n\n"
        "<blockquote>🎬 Video — no watermark, high quality\n"
        "▶️ YouTube — send a YouTube link, pick a quality (big videos arrive in parts)\n"
        "🖼 Photos — the whole post as an album\n"
        "🎵 Music — tap the <b>MP3</b> button under the video\n"
        "👤 Profile — send a username for a profile card + HD picture + stories + latest videos\n"
        "🔥 Discover — search TikTok or browse trending by country\n"
        "🕵️ Stories — tap <b>Secret story</b> and send a username\n"
        "🎞 GIF · 🧩 Sticker · 💬 Comments — buttons under the video\n"
        "🖼 Sticker — send a photo or a video (animated), or build your own pack\n"
        "📜 History · ⭐ Favorites — re-send your videos in one tap\n"
        "🎁 Invite — bring friends and earn VIP\n"
        "⚙️ Quality — pick HD / Standard / Audio only in Settings</blockquote>\n"
        "💎 <b>VIP</b> — no forced join, more photos.\n"
        "📩 Contact: {dev}"
    ),
    "profile": (
        "<b>👤 My profile</b>\n\n"
        "<blockquote>🆔 ID: <code>{id}</code>\n"
        "✨ Name: {name}\n"
        "🔗 Username: {user}\n"
        "🏅 Rank: {rank}\n"
        "🌐 Language: {ulang}\n"
        "📥 Downloads: <b>{dl}</b>\n"
        "📅 Joined: {date}</blockquote>"
    ),
    "vip_info": (
        "<b>💎 VIP</b>\n\n"
        "<blockquote>✅ No forced channel join\n"
        "✅ More photos per post\n"
        "✅ Priority support</blockquote>\n"
        "🛒 To get VIP contact {dev}"
    ),
    "rank_owner": "👑 Owner", "rank_super": "🌌 Super Admin", "rank_admin": "🛡 Admin",
    "rank_vip": "💎 VIP", "rank_user": "👤 User",
    "lang_title": "🌐 <b>Choose your language</b>",
    "lang_current": "🔵 Current: {cur}",
    "lang_saved": "✅ Language changed",
    "q_title": "🎞 <b>Download quality</b>",
    "q_current": "🔵 Current: {cur}",
    "q_hd": "🎬 HD — best quality",
    "q_sd": "📱 Standard — less data",
    "q_audio": "🎵 Audio only (MP3)",
    "qb_hd": "🎬 HD", "qb_sd": "📱 Standard", "qb_audio": "🎵 Audio",
    "q_saved": "✅ Quality changed",
    "b_gif": "🎞 GIF", "b_sticker": "🧩 Sticker", "b_comments": "💬 Comments",
    "st_gif": "🎞 <b>Making the GIF…</b>\n{bar}",
    "st_stk": "🧩 <b>Making the sticker…</b>\n{bar}",
    "st_cmt": "💬 <b>Fetching comments…</b>\n{bar}",
    "gif_fail": "❌ Could not make the GIF. Please try again.",
    "stk_fail": "❌ Could not make the sticker.",
    "stk_static": "ℹ️ Animated stickers are not available on this server, so a static sticker was sent.",
    "cmt_title": "💬 <b>Comments</b> · {n}",
    "cmt_file": "📄 All {n} comments",
    "cmt_none": "💬 This video has no comments, or they could not be loaded.",
    "cmt_fail": "❌ Could not fetch the comments.",
    "b_mkstk": "🖼 Make stickers & emoji",
    "ask_stk_prompt": "🖼 <b>Make a sticker</b>\n\nSend a photo from your gallery and I'll turn it into a sticker 🧩\n\n💡 For better quality, send the photo as a <b>file</b>.",
    "st_mkstk": "🖼 <b>Making your sticker…</b>",
    "mkstk_fail": "❌ Could not turn this image into a sticker. Try another one.",
    "mkstk_big": "⚠️ This image is too large (over 20 MB).",
    "b_hist": "📜 History", "b_favs": "⭐ Favorites", "b_ref": "🎁 Invite",
    "b_fav": "⭐ Favorite", "b_faved": "✅ Saved", "b_hist_clear": "🗑 Clear history",
    "hist_title": "📜 <b>Download history</b> · {n}\n\nTap one to send it again 👇",
    "hist_empty": "📜 You haven't downloaded anything yet.\nSend a TikTok link.",
    "favs_title": "⭐ <b>Favorites</b> · {n}\n\nTap one to send it again 👇",
    "favs_empty": "⭐ Your favorites list is empty.\nTap ⭐ under any video to add it.",
    "hist_cleared": "🗑 History cleared",
    "fav_added": "⭐ Added to favorites",
    "fav_removed": "🗑 Removed from favorites",
    "fav_full": "⚠️ Favorites are full ({n} items). Remove one first.",
    "ref_info": "🎁 <b>Invite your friends</b>\n\nFor every <b>{need}</b> people who join with your link and download a video, you get <b>{days} days of VIP</b> 💎\n\n👥 Invited: <b>{cnt}</b>\n📊 Next reward: <b>{left}</b> more\n\n🔗 Your personal link:\n<code>{link}</code>",
    "ref_vip_until": "💎 Your VIP is active until <b>{until}</b>",
    "ref_off": "🎁 The invite system is currently off.",
    "b_ref_share": "📤 Share your link",
    "ref_share_text": "🎬 The best TikTok downloader bot — no watermark! Start here:",
    "ref_progress": "👥 Someone joined with your link and downloaded a video! ({cnt}/{need})",
    "ref_reward": "🎉 <b>Congratulations!</b> You earned <b>{days} days of VIP</b> 💎\nActive until <b>{until}</b>.",
    "b_sup_ref": "🎁 Invites", "b_sup_groups": "👥 Groups: {status}",
    "b_ref_toggle": "🔘 Invites: {status}",
    "sup_ref_title": "🎁 <b>Invite settings</b>\n\nStatus: {status}\n👥 Invites needed per reward: <b>{need}</b>\n💎 VIP length: <b>{days}</b> days",
    "grp_welcome": "👋 Hi! I'm a TikTok downloader bot.\n\nSend a TikTok link here and I'll reply with the video, no watermark 🎬",
    "stk_menu_nopack": "🖼 <b>Make a sticker</b>\n\nSend a photo from your gallery and I'll turn it into a sticker 🧩\n🎞 Send a short video (up to 3 s) and I'll turn it into an <b>animated sticker</b>\n\n📦 You can also create a <b>sticker pack</b>: your stickers go into one pack that you can add to Telegram.\n\n💡 For better quality, send the photo as a <b>file</b>.",
    "stk_menu_pack": "🖼 <b>Make a sticker</b>\n\n📦 Active pack: <b>{title}</b> ({n}/120)\n\nEvery photo you send is added to this pack 🧩\n🎞 A video becomes an animated sticker in a <b>separate pack</b>, because Telegram doesn't mix photo and video stickers.\n💡 For better quality, send the photo as a <b>file</b>.",
    "stk_menu_pending": "🖼 <b>Make a sticker</b>\n\n📦 New pack: <b>{title}</b>\n\nSend the first <b>photo or video</b> and the pack will be created with it (photo = normal pack, video = animated pack) 👇",
    "b_stk_new": "📦 New pack", "b_stk_open": "🔗 Open pack", "b_stk_list": "📂 My packs",
    "stk_ask_title": "📦 <b>Send a name for your pack</b>\n\nExample: <code>My stickers</code>",
    "stk_title_ok": "✅ Pack <b>{title}</b> is ready.\n\nNow send the first photo or video and the pack will be created with it 🖼",
    "stk_title_bad": "⚠️ The name must be 1–60 characters. Send it again:",
    "stk_created": "🎉 <b>Your pack is ready!</b>\n📦 {title}\n\nTap the button to add it to Telegram 👇",
    "stk_full": "⚠️ This pack is full (120 stickers). Create a new pack.",
    "stk_gone": "⚠️ This pack no longer exists on Telegram. Create a new pack.",
    "stk_list_title": "📂 <b>My packs</b>\n\nThe active pack is marked ✅ — tap one to switch:",
    "stk_switched": "✅ Active pack changed",
    "stk_del_confirm": "⚠️ <b>Are you sure you want to delete this pack?</b>\n\n📦 {title} ({n} stickers)\n\nThis <b>cannot be undone</b>: the pack and all its stickers will be deleted from Telegram.",
    "b_stk_del_yes": "✅ Yes, delete it", "b_stk_del_no": "❌ No, go back",
    "stk_deleted": "🗑 Pack deleted",
    "stk_del_fail": "❌ Could not delete the pack. Please try again.",
    "stk_menu_vpack": "🎞 Animated pack: <b>{title}</b> ({n}/120)",
    "vstk_noffmpeg": "⚠️ Animated stickers are not available on this server (ffmpeg is missing).",
    "vstk_trim": "ℹ️ Telegram only allows <b>3 seconds</b> for an animated sticker, so the first 3 seconds of your video were used.",
    "b_top": "🏆 Top inviters", "b_fwlist": "🔔 Following",
    "lb_title": "🏆 <b>Top inviters</b>\n<i>The more friends you bring, the higher you climb</i>",
    "lb_empty": "Nobody has invited anyone yet. Be the first! 🎁",
    "lb_you": "📍 Your rank: <b>#{rank}</b> — {n} invited",
    "lb_hidden": "🙈 Hidden name",
    "b_lb_hide": "🙈 Hide my name", "b_lb_show": "👁 Show my name",
    "lb_toast_hide": "🙈 Your name is hidden", "lb_toast_show": "👁 Your name is visible",
    "stars_info": "⭐ <b>Buy with Telegram Stars</b> — active instantly. Each plan lasts a fixed time and is added on top of your current VIP.",
    "b_buy": "💎 {days} days — {stars} ⭐",
    "stars_off": "⚠️ Purchases are not available right now.",
    "stars_changed": "The price has changed. Please pick the plan again.",
    "stars_thanks": "🎉 <b>Thank you for your purchase!</b>\n\n💎 {days} days of VIP activated\n📅 Until <b>{until}</b>",
    "inv_title": "💎 VIP — {days} days",
    "inv_desc": "{days} days of VIP for the TikTok downloader bot: more videos and every feature.",
    "b_sup_stars": "💎 Stars: {status}", "b_stars_toggle": "🔘 Selling with Stars: {status}",
    "sup_stars_title": "💎 <b>Telegram Stars settings</b>\n\nStatus: {status}\n💰 Total earned: <b>{total}</b> ⭐\n\nChange the price of each plan:",
    "fw_b_off": "🔔 Follow", "fw_b_on": "✅ Following",
    "fw_on": "🔔 Followed! I'll tell you when they post a new video.",
    "fw_off": "🔕 Unfollowed",
    "fw_limit": "⚠️ You reached the follow limit ({n} accounts). VIP allows up to {vip}.",
    "fw_empty": "🔔 You don't follow any account yet.\nOpen a TikTok profile and tap 🔔.",
    "fw_list_title": "🔔 <b>Following</b> · {n}/{max}\n\nTap a name for the latest videos, or 🔕 to unfollow:",
    "fw_new": "🔔 <b>@{user}</b> posted a new video!\n\n{title}",
    "fw_b_dl": "⬇️ Download", "fw_b_stop": "🔕 Stop alerts",
    "stk_menu_tip": "🎨 After you send a photo or video you choose the shape: rounded, square or circle.\n✍️ To put text on a sticker (photo or video), send it as the <b>caption</b>, then pick its font and colour.",
    "ss_ask": "🎨 <b>Which shape do you want for the sticker?</b>\n\n▭ <b>Rounded</b> — keeps the photo's proportions\n⬛ <b>Square</b> — centre-cropped to a square\n⚪ <b>Circle</b> — like a profile picture",
    "ss_expired": "⌛ This request expired. Please send the photo or video again.",
    "b_font_auto": "🔄 Auto", "b_font_ku": "🔤 Kurdish", "b_font_en": "🔠 English",
    "ss_font_hint": "🔤 Pick the <b>font</b> and 🎨 <b>colour</b> of your text, then the shape.",
    "stk_font_missing": "ℹ️ The chosen font doesn't have some letters of this text, so the bot's built-in font was used.",
    "plink_label": "Open profile",
    "b_sup_users": "📄 Users list (.txt)",
    "users_preparing": "⏳ Preparing the list…",
    "users_file_caption": "📄 Users list — total: <b>{n}</b>",
    "ul_header": "📋 Bot users — total: {n} — {date} UTC",
    "ul_block": "\n🔔 User #{n}\n\n✨ Name: {name}\n🔗 User: {user}\n🆔 ID: {id}\n👤 Link: tg://user?id={id}\n🌐 App language: {al}\n📅 {date}\n📥 Downloads: {dl}\n🏅 Rank: {rank}\n🚫 Blocked: {blocked}\n🗣 Bot language: {botlang}",
    "b_sup_activity": "🕵️ User activity",
    "act_ask": "🕵️ <b>User activity</b>\n\nSend the user's ID and I'll tell you what they downloaded and what they sent to the bot.\n\n{write_id}",
    "act_head": "🕵️ <b>User activity</b>\n\n✨ Name: {name}\n🔗 User: {user}\n🆔 ID: <code>{id}</code>\n👤 Link: {plink}\n📅 Joined: {date}\n📥 Total downloads: <b>{dl}</b>",
    "act_dl_title": "📥 <b>Latest downloads</b> ({n})",
    "act_msg_title": "📨 <b>Latest things sent to the bot</b> ({n})",
    "act_none": "— nothing recorded —",
    "act_note": "ℹ️ Sent-message logging starts now and keeps only the latest 60.",
    "b_act_txt": "📄 Everything (.txt)",
    "act_txt_head": "🕵️ User activity {id} — {name} — {date} UTC",
    "act_txt_dl": "📥 Downloads ({n})",
    "act_txt_msg": "📨 Sent to the bot ({n})",
    "b_sup_pe": "💎 Emoji & button colours",
    "pe_title": "💎 <b>Premium emoji & button colours</b>\n\n💎 Premium emoji: {pe}\n🎨 Button colours: {st}\n📦 Pack: {pack} ({n} emoji)\n\nℹ️ Premium emoji only work when the bot's owner (the account that created it in @BotFather) has an active Telegram Premium. Button colours don't need it.",
    "b_pe_emoji": "💎 Premium emoji: {status}",
    "b_pe_style": "🎨 Button colours: {status}",
    "b_pe_pack": "📦 Add an emoji pack",
    "b_pe_test": "🧪 Test",
    "b_pe_del": "🗑 Remove pack",
    "pe_ask_pack": "📦 <b>Emoji pack</b>\n\nSend the link of an emoji pack, like <code>t.me/addemoji/...</code>\nYou can also send several links in one message; they are merged and nothing is removed.",
    "pe_pack_ok": "✅ <b>{pack}</b> added: {added} new emoji, {n} in total now. Now tap \"Test\".",
    "pe_pack_bad": "❌ {why}",
    "pe_why_link": "That link is not valid. Send it like t.me/addemoji/name.",
    "pe_why_type": "This is not an emoji pack (it is a sticker pack), or it has no emoji.",
    "pe_why_find": "Pack not found: {err}",
    "pe_why_save": "The emoji were read but could not be saved to the database. Send the links again.",
    "pe_not_ready": "⚠️ Add an emoji pack first.",
    "pe_no_hooks": "⚠️ The safety layer could not be installed, so this feature can't be used with this library version.",
    "pe_test_ok": "✅ Telegram accepted it. Look at the test message: if the emoji is not animated, Premium is not active.",
    "pe_test_fail": "❌ Telegram refused: {err}",
    "pe_autooff": "⚠️ Premium emoji and button colours were switched off automatically because Telegram refused them:\n<code>{err}</code>",
    "b_shape_round": "▭ Rounded", "b_shape_sq": "⬛ Square", "b_shape_circle": "⚪ Circle", "b_shape_cancel": "❌ Cancel",
    "stk_text_unsupported": "ℹ️ Kurdish/Arabic text isn't supported on this server, so the sticker was made without text.",
    "vstk_notext": "ℹ️ Text on animated stickers is not supported (photos only).",
    "force_join": (
        "🔒 <b>Forced join</b>\n\n"
        "To continue, join the channels below first, then tap <b>“I joined”</b> 👇"
    ),
    "not_joined": "⚠️ You haven't joined all the channels yet!",
    "st_search": "🔎 <b>Looking up the link…</b>\n{bar}",
    "st_download": "⬇️ <b>Downloading…</b>\n{bar}",
    "st_upload": "📤 <b>Uploading to Telegram…</b>\n{bar}",
    "st_audio": "🎵 <b>Preparing the audio…</b>\n{bar}",
    "blocked_msg": "⛔ <b>You are blocked</b>\nYou can't use this bot.",
    "maintenance_msg": (
        "🛠 <b>Maintenance</b>\n\n"
        "The bot is being updated and will be back soon ⏳\n"
        "📩 {dev}"
    ),
    "busy_msg": "⏳ Your previous request is still running — please wait a few seconds.",
    "session_expired": "⚠️ This request expired — please send the link again.",
    "invalid_link": (
        "❌ <b>Link not found</b>\n\n"
        "Make sure the link is valid and the post isn't private, then try again."
    ),
    "not_link": (
        "🔗 Please send a <b>TikTok link</b> or a <b>username</b>.\n"
        "Example: <code>https://vm.tiktok.com/xxxxxxx</code> or <code>@username</code>"
    ),
    "dl_fail": "❌ <b>Download failed</b>\nPlease try again in a few seconds.",
    "no_photo": "❌ This post has no photos!",
    "no_video": "❌ Video not found!",
    "no_audio": "❌ Audio not available!",
    "too_big": (
        "⚠️ <b>The file is too large</b> for Telegram (over 50 MB).\n"
        "Use the button below to download it directly 👇"
    ),
    "photos_done": "🖼 <b>{n} photos</b> ready ✅",
    "ask_link_prompt": "🔗 <b>Send the TikTok link:</b>",
    "ask_avatar_prompt": "👤 <b>Send a TikTok username:</b>\nExample: <code>@username</code>",
    "avatar_caption": "👤 <b>Profile picture of @{user}</b>\n\n⚡ <a href=\"https://t.me/{bot}\">@{bot}</a>",
    "no_avatar": "❌ Profile picture not found! The account may be private or not exist.",
    "private_account": "🔒 <b>This account is private!</b>\nOnly public accounts are supported.",
    "st_avatar": "👤 <b>Preparing the profile picture…</b>\n{bar}",
    "ask_story_prompt": "🕵️ <b>Secret story viewer</b>\n\nSend the TikTok username:\nExample: <code>@username</code>",
    "st_story": "🕵️ <b>Quietly looking for stories…</b>\n{bar}",
    "story_header": (
        "🕵️ <b>Secret stories · @{user}</b>\n\n"
        "<blockquote>📖 Active stories: <b>{n}</b>\n"
        "🎬 Videos: <b>{v}</b>   🖼 Photos: <b>{p}</b>\n"
        "👻 Zero trace — you won't appear in the viewer list</blockquote>"
    ),
    "story_caption": "🕵️ <b>@{user}</b> · story <b>{i}/{n}</b>\n🕒 {when}\n\n⚡ <a href=\"https://t.me/{bot}\">@{bot}</a>",
    "story_done": "✅ <b>{n} stories</b> delivered 👻",
    "story_partial": "⏱ Time limit reached — <b>{n}</b> stories sent, <b>{left}</b> left. Tap the button below to continue.",
    "b_story_more": "▶️ Continue ({left} left)",
    "story_expired": "⌛ This continuation expired. Request the stories again.",
    # ── edit audio title / artist ─────────────────────────────────────────────
    "b_aedit": "✏️ Edit names",
    "b_aedit_title": "🎵 Sound title", "b_aedit_perf": "👤 Artist name", "b_aedit_back": "↩️ Back",
    "ask_aedit_title": "✏️ <b>Type the new sound title</b>\n\nCurrent: <code>{cur}</code>\n<i>(reply to this message)</i>",
    "ask_aedit_perf": "✏️ <b>Type the new artist name</b>\n\nCurrent: <code>{cur}</code>\n<i>(reply to this message)</i>",
    "aedit_done": "✅ <b>Names updated</b>\n🎵 {title}\n👤 {perf}",
    "aedit_fail": "❌ Couldn't change the name. Download the audio again and retry.",
    "aedit_expired": "⌛ This edit expired. Tap ✏️ again.",
    "aedit_empty": "⚠️ Please send a valid name (text).",
    "aedit_noaudio": "This file wasn't sent as audio, so its name can't be changed.",
    "aedit_same": "ℹ️ That is already the current name.",
    "b_aedit_cover": "🖼 Cover picture",
    "ask_aedit_cover": "🖼 <b>Send the new picture</b>\n<i>(reply to this message with the photo)</i>",
    "aedit_cover_done": "✅ <b>Cover updated</b> 🖼",
    "b_austudio": "🎧 Edit audio",
    "austudio_ask": "🎧 <b>Send the audio</b>\nSend any audio or voice message, then choose what to do 👇",
    "austudio_menu": "🎧 <b>Edit audio</b>\n🎵 {title}\nWhat shall I do? 👇",
    "b_au_cut": "✂️ Cut", "b_au_speed": "⏩ Speed", "b_au_vol": "🔊 Volume",
    "b_au_rev": "🔄 Reverse", "b_au_fade": "🌅 Fade", "b_au_mp3": "🎵 To MP3",
    "b_au_voice": "🎤 To voice",
    "ask_au_cut": "✂️ <b>Type the times</b>\nLike: <code>0:10-0:40</code> or <code>10-40</code>\n<i>(reply to this message)</i>",
    "au_working": "⏳ Editing…",
    "au_done": "✅ <b>Done</b> 🎧",
    "au_fail": "❌ Couldn't edit it. Try again.",
    "au_expired": "⌛ Expired. Send the audio again.",
    "au_badcut": "⚠️ Type the times like: <code>0:10-0:40</code>",
    "au_vip_only": "💎 Audio editing is <b>one time only</b> for free users.\nBuy <b>VIP</b> for unlimited editing 👇",
    # ── discover (search + trending) ──────────────────────────────────────────
    "b_disc_kurd": "🏔 Kurdish videos",
    "disc_kurd_title": "🏔 <b>Kurdish videos</b>\n\nPick a topic and I will bring you the best videos from Kurdistan:",
    "b_disc": "🔥 Discover", "b_disc_search": "🔍 Search by keyword", "b_disc_more": "➡️ More", "b_disc_new": "🔍 New search",
    "disc_title": "🔥 <b>Discover</b>\n\nSearch TikTok or browse a country's trending videos, then pick any video to download.\n\n🌍 <b>Trending by country:</b>",
    "ask_search_prompt": "🔍 <b>Search TikTok</b>\n\nType a word or a name:\nExample: <code>football</code>",
    "st_disc": "🔎 <b>Searching…</b>\n{bar}",
    "disc_res_search": "🔍 <b>“{q}”</b>", "disc_res_trend": "🔥 <b>Trending {region}</b>",
    "disc_pick": "👇 Tap a number to download that video",
    "disc_none": "📭 Nothing found.",
    "disc_fail": "⚠️ Couldn't load results right now. Try again later.",
    "disc_expired": "⌛ This list is outdated — search again.",
    # ── profile hub ───────────────────────────────────────────────────────────
    "profile_card": "👤 <b>{name}</b> {badge}\n<code>@{user}</code>{stats}{bio}\n\n⚡ <a href=\"https://t.me/{bot}\">@{bot}</a>",
    "pf_followers": "👥 Followers", "pf_following": "➕ Following", "pf_likes": "❤️ Likes", "pf_videos": "🎬 Videos",
    "pf_b_vids": "🎬 Latest videos", "pf_b_file": "📎 HD picture (file)", "pf_b_open": "🔗 Profile",
    "st_latest": "🎬 <b>Fetching the latest videos…</b>\n{bar}",
    "latest_header": "🎬 <b>Latest videos of @{user}</b>\n<blockquote>📥 {n} videos on the way</blockquote>",
    "latest_none": "📭 <b>@{user}</b> has no videos (or only photo posts).",
    "latest_unavailable": "⚠️ Couldn't fetch this account's videos. Try again later.",
    "latest_done": "✅ <b>{n} videos</b> delivered",
    "latest_partial": "⏱ Time limit reached — <b>{n}</b> videos sent, <b>{left}</b> left. Tap the button below to continue.",
    "latest_vip_hint": "💎 Free users get {free} videos — <b>VIP</b> gets up to {vip}.",
    "no_story": "📭 <b>@{user}</b> has no active stories right now.\nTikTok stories last 24 hours.",
    "story_unavailable": "⚠️ This account's stories aren't available (it may be private, or the source doesn't support them).",
    "b_story": "🕵️ Secret story", "b_story_again": "🔄 Another story",
    "b_dl": "📥 New download", "b_profile": "👤 Profile", "b_vip": "💎 VIP", "b_avatar": "🔎 TikTok profile",
    "b_lang": "⚙️ Settings", "b_help": "📖 Help", "b_channel": "📢 Bot channel",
    "b_panel": "🛠 Control panel", "b_back": "🔙 Back", "b_delete": "🗑 Delete",
    "b_joined": "✅ I joined", "b_audio": "🎵 MP3 audio", "b_orig": "🔗 Original link",
    "b_direct": "⬇️ Direct download", "b_cancel": "✖️ Cancel",
    "b_confirm": "✅ Yes, I'm sure", "b_deny": "✖️ No", "b_refresh": "🔄 Refresh",
    "b_clear": "🧹 Clear", "b_add": "➕ Add", "b_remove": "➖ Remove",
    "b_add_vip": "➕ VIP", "b_rm_vip": "➖ VIP",
    "on": "🟢 ON", "off": "🔴 OFF",
    "panel_title": (
        "🛠 <b>Control panel</b>\n\n"
        "<blockquote>👥 Users: <b>{users}</b>\n"
        "💎 VIP: <b>{vip}</b>\n"
        "🚫 Blocked: <b>{blocked}</b>\n"
        "📥 Downloads: <b>{dl}</b></blockquote>"
    ),
    "adm_stats": (
        "📊 <b>Statistics</b>\n\n"
        "<blockquote>👥 Total users: <b>{users}</b>\n"
        "💎 VIP: <b>{vip}</b>\n"
        "🚫 Blocked: <b>{blocked}</b>\n"
        "🛡 Admins: <b>{admins}</b>\n"
        "📢 Forced channels: <b>{channels}</b>\n"
        "📥 Total downloads: <b>{dl}</b>\n"
        "🛠 Maintenance: {maint}\n"
        "⚙️ Source: <b>{api}</b></blockquote>"
    ),
    "b_adm_stats": "📊 Stats", "b_adm_broadcast": "📢 Broadcast", "b_adm_block": "🚫 Block",
    "b_adm_unblock": "✅ Unblock", "b_adm_info": "🔎 User info",
    "b_sup_admins": "👮 Admins", "b_sup_vip": "💎 VIP", "b_sup_channels": "📢 Channels",
    "b_sup_maint": "🛠 Maintenance: {status}", "b_sup_api": "⚙️ API source",
    "b_sup_botlang": "🌍 Bot language", "b_sup_audio": "🎵 Auto audio: {status}",
    "b_own_super": "🌌 Super admins", "b_own_welcome": "📝 Welcome message",
    "b_own_reset": "♻️ Reset stats", "b_own_backup": "💾 Backup",
    "adm_broadcast_ask": "✍️ <b>Send your message</b>\n(text, photo, video — anything):",
    "adm_block_ask": "🚫 <b>Block a user</b>\n\n{write_id}",
    "adm_unblock_ask": "✅ <b>Unblock a user</b>\n\n{write_id}",
    "adm_info_ask": "🔎 <b>User info</b>\n\n{write_id}",
    "write_id": "✍️ Type the numeric user ID and send:",
    "write_ch": "✍️ Type the channel username (e.g. <code>@mychannel</code>):",
    "write_welcome": (
        "✍️ <b>Write the welcome message</b>\n"
        "You can use <code>{name}</code> and <code>{badge}</code>.\n"
        "Telegram formatting (bold etc.) is supported."
    ),
    "userinfo": (
        "🔎 <b>User info</b>\n\n"
        "<blockquote>✨ Name: {name}\n🔗 User: {user}\n🆔 ID: <code>{id}</code>\n👤 Link: {plink}\n"
        "🌐 App language: {al}\n🏅 Rank: {rank}\n🚫 Blocked: {blocked}\n🗣 Bot language: {lang}\n"
        "📥 Downloads: <b>{dl}</b>\n📅 Joined: {date}</blockquote>"
    ),
    "yes": "Yes", "no": "No",
    "broadcast_start": "⏳ Sending to <b>{total}</b> users…",
    "broadcast_progress": "⏳ Sending: <b>{done}</b> / {total}",
    "broadcast_done": "📢 <b>Broadcast complete</b>\n\n✅ Delivered: <b>{ok}</b>\n❌ Failed: <b>{fail}</b>",
    "broadcast_partial": (
        "📢 <b>Broadcast partially sent</b>\n\n✅ Delivered: <b>{ok}</b>\n❌ Failed: <b>{fail}</b>\n"
        "⏱ Time limit reached — <b>{left}</b> users left."
    ),
    "welcome_set": "✅ Welcome message updated.",
    "invalid_id": "❌ Invalid ID! Numbers only.",
    "user_not_found": "⚠️ User not found.",
    "cant_touch": "⛔ You can't block this person.",
    "no_perm": "⛔ You don't have permission.",
    "act_blocked": "🚫 {id} has been blocked.", "act_unblocked": "✅ {id} has been unblocked.",
    "act_adm_added": "✅ {id} is now an Admin.", "act_adm_removed": "➖ {id} removed from Admin.",
    "act_sup_added": "🌌 {id} is now a Super Admin.", "act_sup_removed": "➖ {id} removed from Super Admin.",
    "act_vip_added": "💎 {id} is now VIP.", "act_vip_removed": "➖ VIP removed from {id}.",
    "act_ch_bad": "❌ Wrong format! Write: <code>@channelname</code>",
    "ch_not_admin": (
        "⚠️ The bot is not an <b>admin</b> in {ch}, or the channel doesn't exist.\n"
        "Make the bot an admin of the channel first, then try again."
    ),
    "sup_admins_title": "👮 <b>Admins</b> ({count})",
    "sup_vip_title": "💎 <b>VIP</b> ({count})",
    "sup_ch_title": "📢 <b>Forced-join channels</b> ({count})",
    "sup_ch_empty": "📭 Empty",
    "sup_ch_remove_q": "Which channel do you want to remove?",
    "sup_ch_added": "✅ {ch} added.",
    "sup_add_adm_ask": "➕ <b>Add admin</b>\n\n{write_id}",
    "sup_add_vip_ask": "💎 <b>Give VIP</b>\n\n{write_id}",
    "sup_add_ch_ask": "📢 <b>Add channel</b>\n\n{write_ch}",
    "own_super_title": "🌌 <b>Super admins</b> ({count})",
    "own_add_sup_ask": "➕ <b>Add super admin</b>\n\n{write_id}",
    "confirm_rm": "⚠️ Are you sure you want to remove this?\n<b>{what}</b>",
    "api_title": "⚙️ <b>Choose the download source</b>",
    "bot_lang_title": "🌍 <b>Bot default language</b>\n<i>Applies to everyone who hasn't picked a language yet.</i>",
    "bot_lang_saved": "✅ Default language changed to: {lang}",
    "reset_confirm": "⚠️ <b>Download stats will be reset.</b>\nAre you sure?",
    "reset_done": "✅ Stats have been reset.",
    "backup_prep": "⏳ Preparing…",
    "new_user_notify": (
        "🔔 <b>New user</b>\n\n"
        "<blockquote>✨ Name: {name}\n🔗 User: {uname}\n🆔 ID: <code>{uid}</code>\n👤 Link: {plink}\n"
        "🌐 App language: {app_lang}\n📅 {date}</blockquote>"
    ),
    "b_notify_block": "🚫 Block", "b_notify_vip": "💎 VIP", "b_notify_admin": "🛡 Admin", "b_notify_info": "🔎 Info",
}

L["ar"] = {
    "welcome": (
        "👋🏻 <b>أهلاً، {name}</b> {badge}\n\n"
        "🤖 مرحبًا بك في <b>أكثر بوتات تحميل تيك توك تطورًا</b> 🎬⬇️\n\n"
        "<blockquote>📥 فيديو <b>بدون علامة مائية</b> بجودة عالية 🎬✨\n"
        "🖼️ كل الصور بجودة <b>HD</b> 📸💎\n"
        "🎧 موسيقى <b>MP3</b> 🎵🔥\n"
        "🧩 حوّل أي صورة أو فيديو إلى <b>ملصق</b> — حواف مستديرة أو مربع أو دائرة ✨\n"
        "🔔 تنبيهات عند نشر حساباتك المفضلة لفيديو جديد 📌</blockquote>\n\n"
        "⚡ سرعة عالية 🚀  ·  🏆 جودة ممتازة 💯  ·  👍🏻 سهل الاستخدام 🎯\n"
        "🎁 ادعُ أصدقاءك واحصل على <b>VIP مجانًا</b> 💎\n\n"
        "━━━━━━━━━━━━━━━━━━━\n\n"
        "👇🏻 فقط أرسل <b>رابط تيك توك</b> 🔗 للبدء 🚀"
    ),
    "help": (
        "<b>📖 طريقة الاستخدام</b>\n\n"
        "<b>١</b> · في تيك توك اضغط <b>Share</b> ثم اختر <b>Copy link</b>.\n"
        "<b>٢</b> · الصق الرابط هنا وأرسله.\n"
        "<b>٣</b> · انتظر ثوانٍ قليلة — جاهز ⚡\n\n"
        "<blockquote>🎬 الفيديو — بدون علامة مائية وبجودة عالية\n"
        "🖼 الصور — كل صور المنشور كألبوم\n"
        "🎵 الموسيقى — زر <b>MP3</b> أسفل الفيديو\n"
        "👤 الملف الشخصي — أرسل اسم مستخدم لبطاقة الحساب + صورة HD + القصص + آخر الفيديوهات\n"
        "🔥 اكتشف — ابحث في تيك توك أو تصفّح الرائج حسب البلد\n"
        "🕵️ القصص — اضغط <b>قصة سرية</b> وأرسل اسم مستخدم\n"
        "🎞 GIF · 🧩 ملصق · 💬 التعليقات — أزرار أسفل الفيديو\n"
        "🖼 ملصق — أرسل صورة أو فيديو (متحرك)، أو أنشئ حزمتك الخاصة\n"
        "📜 السجل · ⭐ المفضلة — أعد إرسال فيديوهاتك بضغطة واحدة\n"
        "🎁 دعوة — أحضر أصدقاءك واحصل على VIP\n"
        "⚙️ الجودة — اختر HD / عادية / صوت فقط من الإعدادات</blockquote>\n"
        "💎 <b>VIP</b> — بدون اشتراك إجباري وصور أكثر.\n"
        "📩 للتواصل: {dev}"
    ),
    "profile": (
        "<b>👤 ملفي الشخصي</b>\n\n"
        "<blockquote>🆔 المعرّف: <code>{id}</code>\n"
        "✨ الاسم: {name}\n"
        "🔗 اسم المستخدم: {user}\n"
        "🏅 الرتبة: {rank}\n"
        "🌐 اللغة: {ulang}\n"
        "📥 التحميلات: <b>{dl}</b>\n"
        "📅 تاريخ الانضمام: {date}</blockquote>"
    ),
    "vip_info": (
        "<b>💎 قسم VIP</b>\n\n"
        "<blockquote>✅ بدون اشتراك إجباري\n"
        "✅ عدد صور أكبر لكل منشور\n"
        "✅ دعم مميز</blockquote>\n"
        "🛒 للحصول على VIP تواصل مع {dev}"
    ),
    "rank_owner": "👑 المالك", "rank_super": "🌌 مشرف عام", "rank_admin": "🛡 مشرف",
    "rank_vip": "💎 VIP", "rank_user": "👤 مستخدم",
    "lang_title": "🌐 <b>اختر لغتك</b>",
    "lang_current": "🔵 الحالية: {cur}",
    "lang_saved": "✅ تم تغيير اللغة",
    "q_title": "🎞 <b>جودة التحميل</b>",
    "q_current": "🔵 الحالية: {cur}",
    "q_hd": "🎬 HD — أفضل جودة",
    "q_sd": "📱 عادية — بيانات أقل",
    "q_audio": "🎵 الصوت فقط (MP3)",
    "qb_hd": "🎬 HD", "qb_sd": "📱 عادية", "qb_audio": "🎵 صوت",
    "q_saved": "✅ تم تغيير الجودة",
    "b_gif": "🎞 GIF", "b_sticker": "🧩 ملصق", "b_comments": "💬 التعليقات",
    "st_gif": "🎞 <b>جارٍ تجهيز GIF…</b>\n{bar}",
    "st_stk": "🧩 <b>جارٍ تجهيز الملصق…</b>\n{bar}",
    "st_cmt": "💬 <b>جارٍ جلب التعليقات…</b>\n{bar}",
    "gif_fail": "❌ تعذّر إنشاء GIF. حاول مرة أخرى.",
    "stk_fail": "❌ تعذّر إنشاء الملصق.",
    "stk_static": "ℹ️ الملصق المتحرك غير متاح على هذا الخادم، لذلك أُرسل ملصق ثابت.",
    "cmt_title": "💬 <b>التعليقات</b> · {n}",
    "cmt_file": "📄 جميع التعليقات ({n})",
    "cmt_none": "💬 لا توجد تعليقات لهذا الفيديو أو تعذّر جلبها.",
    "cmt_fail": "❌ تعذّر جلب التعليقات.",
    "b_mkstk": "🖼 صنع ملصقات وإيموجي",
    "ask_stk_prompt": "🖼 <b>إنشاء ملصق</b>\n\nأرسل صورة من معرض هاتفك وسأحوّلها إلى ملصق 🧩\n\n💡 لجودة أفضل، أرسل الصورة كـ<b>ملف</b>.",
    "st_mkstk": "🖼 <b>جارٍ تجهيز الملصق…</b>",
    "mkstk_fail": "❌ تعذّر تحويل هذه الصورة إلى ملصق. جرّب صورة أخرى.",
    "mkstk_big": "⚠️ هذه الصورة كبيرة جدًا (أكثر من 20 ميغابايت).",
    "b_hist": "📜 السجل", "b_favs": "⭐ المفضلة", "b_ref": "🎁 دعوة",
    "b_fav": "⭐ مفضلة", "b_faved": "✅ تم الحفظ", "b_hist_clear": "🗑 مسح السجل",
    "hist_title": "📜 <b>سجل التحميل</b> · {n}\n\nاضغط على أي عنصر لإرساله مجددًا 👇",
    "hist_empty": "📜 لم تقم بتحميل أي شيء بعد.\nأرسل رابط تيك توك.",
    "favs_title": "⭐ <b>المفضلة</b> · {n}\n\nاضغط على أي عنصر لإرساله مجددًا 👇",
    "favs_empty": "⭐ قائمة المفضلة فارغة.\nاضغط ⭐ أسفل أي فيديو لإضافته.",
    "hist_cleared": "🗑 تم مسح السجل",
    "fav_added": "⭐ أُضيف إلى المفضلة",
    "fav_removed": "🗑 أُزيل من المفضلة",
    "fav_full": "⚠️ قائمة المفضلة ممتلئة ({n} عنصر). احذف عنصرًا أولًا.",
    "ref_info": "🎁 <b>ادعُ أصدقاءك</b>\n\nلكل <b>{need}</b> أشخاص ينضمون عبر رابطك ويحمّلون فيديو، تحصل على <b>{days} أيام VIP</b> 💎\n\n👥 المدعوون: <b>{cnt}</b>\n📊 للمكافأة التالية: <b>{left}</b> آخرون\n\n🔗 رابطك الخاص:\n<code>{link}</code>",
    "ref_vip_until": "💎 اشتراك VIP فعّال حتى <b>{until}</b>",
    "ref_off": "🎁 نظام الدعوات متوقف حاليًا.",
    "b_ref_share": "📤 مشاركة الرابط",
    "ref_share_text": "🎬 أفضل بوت لتحميل تيك توك بدون علامة مائية! ابدأ من هنا:",
    "ref_progress": "👥 انضم شخص عبر رابطك وحمّل فيديو! ({cnt}/{need})",
    "ref_reward": "🎉 <b>مبروك!</b> حصلت على <b>{days} أيام VIP</b> 💎\nفعّال حتى <b>{until}</b>.",
    "b_sup_ref": "🎁 الدعوات", "b_sup_groups": "👥 المجموعات: {status}",
    "b_ref_toggle": "🔘 الدعوات: {status}",
    "sup_ref_title": "🎁 <b>إعدادات الدعوات</b>\n\nالحالة: {status}\n👥 عدد الدعوات لكل مكافأة: <b>{need}</b>\n💎 مدة VIP: <b>{days}</b> يوم",
    "grp_welcome": "👋 مرحبًا! أنا بوت تحميل تيك توك.\n\nأرسل رابط تيك توك هنا وسأرد بالفيديو بدون علامة مائية 🎬",
    "stk_menu_nopack": "🖼 <b>إنشاء ملصق</b>\n\nأرسل صورة من معرض هاتفك وسأحوّلها إلى ملصق 🧩\n🎞 أرسل فيديو قصيرًا (حتى 3 ثوانٍ) وسأحوّله إلى <b>ملصق متحرك</b>\n\n📦 يمكنك أيضًا إنشاء <b>حزمة ملصقات</b>: تذهب ملصقاتك إلى حزمة واحدة يمكنك إضافتها إلى تيليجرام.\n\n💡 لجودة أفضل، أرسل الصورة كـ<b>ملف</b>.",
    "stk_menu_pack": "🖼 <b>إنشاء ملصق</b>\n\n📦 الحزمة الحالية: <b>{title}</b> ({n}/120)\n\nكل صورة ترسلها تُضاف إلى هذه الحزمة 🧩\n🎞 يتحول الفيديو إلى ملصق متحرك في <b>حزمة منفصلة</b>، لأن تيليجرام لا يخلط ملصقات الصور والفيديو.\n💡 لجودة أفضل، أرسل الصورة كـ<b>ملف</b>.",
    "stk_menu_pending": "🖼 <b>إنشاء ملصق</b>\n\n📦 حزمة جديدة: <b>{title}</b>\n\nأرسل أول <b>صورة أو فيديو</b> وستُنشأ الحزمة به (صورة = حزمة عادية، فيديو = حزمة متحركة) 👇",
    "b_stk_new": "📦 حزمة جديدة", "b_stk_open": "🔗 فتح الحزمة", "b_stk_list": "📂 حزمي",
    "stk_ask_title": "📦 <b>أرسل اسمًا لحزمتك</b>\n\nمثال: <code>ملصقاتي</code>",
    "stk_title_ok": "✅ الحزمة <b>{title}</b> جاهزة.\n\nأرسل الآن أول صورة أو فيديو وستُنشأ الحزمة به 🖼",
    "stk_title_bad": "⚠️ يجب أن يكون الاسم من 1 إلى 60 حرفًا. أرسله مرة أخرى:",
    "stk_created": "🎉 <b>تم إنشاء حزمتك!</b>\n📦 {title}\n\nاضغط الزر لإضافتها إلى تيليجرام 👇",
    "stk_full": "⚠️ هذه الحزمة ممتلئة (120 ملصقًا). أنشئ حزمة جديدة.",
    "stk_gone": "⚠️ هذه الحزمة لم تعد موجودة في تيليجرام. أنشئ حزمة جديدة.",
    "stk_list_title": "📂 <b>حزمي</b>\n\nالحزمة الحالية معلّمة بـ ✅ — اضغط على أي حزمة للتبديل:",
    "stk_switched": "✅ تم تغيير الحزمة الحالية",
    "stk_del_confirm": "⚠️ <b>هل أنت متأكد أنك تريد حذف هذه الحزمة؟</b>\n\n📦 {title} ({n} ملصقًا)\n\nلا يمكن التراجع عن هذا: ستُحذف الحزمة وكل ملصقاتها من تيليجرام.",
    "b_stk_del_yes": "✅ نعم، احذفها", "b_stk_del_no": "❌ لا، رجوع",
    "stk_deleted": "🗑 تم حذف الحزمة",
    "stk_del_fail": "❌ تعذّر حذف الحزمة. حاول مرة أخرى.",
    "stk_menu_vpack": "🎞 الحزمة المتحركة: <b>{title}</b> ({n}/120)",
    "vstk_noffmpeg": "⚠️ الملصقات المتحركة غير متاحة على هذا الخادم (ffmpeg غير موجود).",
    "vstk_trim": "ℹ️ يسمح تيليجرام بـ<b>3 ثوانٍ</b> فقط للملصق المتحرك، لذلك استُخدمت أول 3 ثوانٍ من الفيديو.",
    "b_top": "🏆 الأفضل", "b_fwlist": "🔔 المتابَعون",
    "lb_title": "🏆 <b>أفضل الداعين</b>\n<i>كلما أحضرت أصدقاء أكثر ارتفع ترتيبك</i>",
    "lb_empty": "لم يدعُ أحد أحدًا بعد. كن الأول! 🎁",
    "lb_you": "📍 ترتيبك: <b>#{rank}</b> — {n} مدعو",
    "lb_hidden": "🙈 اسم مخفي",
    "b_lb_hide": "🙈 أخفِ اسمي", "b_lb_show": "👁 أظهر اسمي",
    "lb_toast_hide": "🙈 تم إخفاء اسمك", "lb_toast_show": "👁 اسمك ظاهر الآن",
    "stars_info": "⭐ <b>اشترِ بنجوم تيليجرام</b> — يتفعل فورًا. كل خطة لمدة محددة وتُضاف إلى VIP الحالي.",
    "b_buy": "💎 {days} أيام — {stars} ⭐",
    "stars_off": "⚠️ الشراء غير متاح حاليًا.",
    "stars_changed": "تغيّر السعر. يرجى اختيار الخطة مرة أخرى.",
    "stars_thanks": "🎉 <b>شكرًا على الشراء!</b>\n\n💎 تم تفعيل {days} أيام VIP\n📅 حتى <b>{until}</b>",
    "inv_title": "💎 VIP — {days} أيام",
    "inv_desc": "{days} أيام VIP لبوت تحميل تيك توك: فيديوهات أكثر وكل المزايا.",
    "b_sup_stars": "💎 النجوم: {status}", "b_stars_toggle": "🔘 البيع بالنجوم: {status}",
    "sup_stars_title": "💎 <b>إعدادات نجوم تيليجرام</b>\n\nالحالة: {status}\n💰 إجمالي الأرباح: <b>{total}</b> ⭐\n\nعدّل سعر كل خطة:",
    "fw_b_off": "🔔 متابعة", "fw_b_on": "✅ تتم المتابعة",
    "fw_on": "🔔 تمت المتابعة! سأخبرك عندما ينشر فيديو جديدًا.",
    "fw_off": "🔕 تم إلغاء المتابعة",
    "fw_limit": "⚠️ وصلت إلى حد المتابعة ({n} حسابات). VIP يتيح حتى {vip}.",
    "fw_empty": "🔔 لا تتابع أي حساب بعد.\nافتح ملف تيك توك واضغط 🔔.",
    "fw_list_title": "🔔 <b>المتابَعون</b> · {n}/{max}\n\nاضغط على اسم لأحدث الفيديوهات، أو 🔕 لإلغاء المتابعة:",
    "fw_new": "🔔 <b>@{user}</b> نشر فيديو جديدًا!\n\n{title}",
    "fw_b_dl": "⬇️ تحميل", "fw_b_stop": "🔕 إيقاف التنبيهات",
    "stk_menu_tip": "🎨 بعد إرسال صورة أو فيديو تختار الشكل: حواف مستديرة أو مربع أو دائرة.\n✍️ لكتابة نص على الملصق (صورة أو فيديو)، أرسله كـ<b>تعليق</b> ثم اختر خطه ولونه.",
    "ss_ask": "🎨 <b>ما الشكل الذي تريده للملصق؟</b>\n\n▭ <b>حواف مستديرة</b> — تبقى نسبة الصورة كما هي\n⬛ <b>مربع</b> — قص من الوسط إلى مربع\n⚪ <b>دائرة</b> — مثل صورة الملف الشخصي",
    "ss_expired": "⌛ انتهت صلاحية هذا الطلب. أرسل الصورة أو الفيديو مرة أخرى.",
    "b_font_auto": "🔄 تلقائي", "b_font_ku": "🔤 كردي", "b_font_en": "🔠 إنجليزي",
    "ss_font_hint": "🔤 اختر <b>خط</b> النص و🎨 <b>لونه</b>، ثم الشكل.",
    "stk_font_missing": "ℹ️ الخط المختار لا يحتوي بعض أحرف هذا النص، لذلك استُخدم الخط المدمج في البوت.",
    "plink_label": "فتح الملف الشخصي",
    "b_sup_users": "📄 قائمة المستخدمين (.txt)",
    "users_preparing": "⏳ جارٍ تجهيز القائمة…",
    "users_file_caption": "📄 قائمة المستخدمين — الإجمالي: <b>{n}</b>",
    "ul_header": "📋 مستخدمو البوت — الإجمالي: {n} — {date} UTC",
    "ul_block": "\n🔔 مستخدم #{n}\n\n✨ الاسم: {name}\n🔗 المستخدم: {user}\n🆔 المعرّف: {id}\n👤 الرابط: tg://user?id={id}\n🌐 لغة التطبيق: {al}\n📅 {date}\n📥 التحميلات: {dl}\n🏅 الرتبة: {rank}\n🚫 محظور: {blocked}\n🗣 لغة البوت: {botlang}",
    "b_sup_activity": "🕵️ نشاط المستخدم",
    "act_ask": "🕵️ <b>نشاط المستخدم</b>\n\nأرسل معرّف المستخدم وسأخبرك بما حمّله وما أرسله إلى البوت.\n\n{write_id}",
    "act_head": "🕵️ <b>نشاط المستخدم</b>\n\n✨ الاسم: {name}\n🔗 المستخدم: {user}\n🆔 المعرّف: <code>{id}</code>\n👤 الرابط: {plink}\n📅 الانضمام: {date}\n📥 إجمالي التحميلات: <b>{dl}</b>",
    "act_dl_title": "📥 <b>آخر التحميلات</b> ({n})",
    "act_msg_title": "📨 <b>آخر ما أرسله إلى البوت</b> ({n})",
    "act_none": "— لا يوجد تسجيل —",
    "act_note": "ℹ️ تسجيل الرسائل المرسلة يبدأ الآن ويحتفظ بآخر 60 فقط.",
    "b_act_txt": "📄 الكل (.txt)",
    "act_txt_head": "🕵️ نشاط المستخدم {id} — {name} — {date} UTC",
    "act_txt_dl": "📥 التحميلات ({n})",
    "act_txt_msg": "📨 المرسل إلى البوت ({n})",
    "b_sup_pe": "💎 الإيموجي وألوان الأزرار",
    "pe_title": "💎 <b>الإيموجي المميز وألوان الأزرار</b>\n\n💎 الإيموجي المميز: {pe}\n🎨 ألوان الأزرار: {st}\n📦 الحزمة: {pack} ({n} إيموجي)\n\nℹ️ الإيموجي المميز يعمل فقط إذا كان لدى مالك البوت (الحساب الذي أنشأه في @BotFather) اشتراك Telegram Premium فعّال. ألوان الأزرار لا تحتاج إلى ذلك.",
    "b_pe_emoji": "💎 الإيموجي المميز: {status}",
    "b_pe_style": "🎨 ألوان الأزرار: {status}",
    "b_pe_pack": "📦 إضافة حزمة إيموجي",
    "b_pe_test": "🧪 اختبار",
    "b_pe_del": "🗑 حذف الحزمة",
    "pe_ask_pack": "📦 <b>حزمة الإيموجي</b>\n\nأرسل رابط حزمة إيموجي، مثل <code>t.me/addemoji/...</code>\nيمكنك أيضًا إرسال عدة روابط في رسالة واحدة؛ تُدمج كلها ولا يُحذف شيء.",
    "pe_pack_ok": "✅ أُضيفت <b>{pack}</b>: {added} إيموجي جديد، والمجموع الآن {n}. الآن اضغط «اختبار».",
    "pe_pack_bad": "❌ {why}",
    "pe_why_link": "الرابط غير صالح. أرسله بهذا الشكل t.me/addemoji/name.",
    "pe_why_type": "هذه ليست حزمة إيموجي (إنها حزمة ملصقات)، أو لا تحتوي على إيموجي.",
    "pe_why_find": "لم يتم العثور على الحزمة: {err}",
    "pe_why_save": "تمت قراءة الإيموجي لكن لم تُحفظ في قاعدة البيانات. أرسل الروابط مرة أخرى.",
    "pe_not_ready": "⚠️ أضف حزمة إيموجي أولًا.",
    "pe_no_hooks": "⚠️ تعذّر تركيب طبقة الحماية، لذلك لا يمكن استخدام هذه الميزة مع هذا الإصدار من المكتبة.",
    "pe_test_ok": "✅ قبِلها تيليجرام. انظر إلى رسالة الاختبار: إذا لم يكن الإيموجي متحركًا فإن Premium غير مفعّل.",
    "pe_test_fail": "❌ رفض تيليجرام: {err}",
    "pe_autooff": "⚠️ تم إيقاف الإيموجي المميز وألوان الأزرار تلقائيًا لأن تيليجرام رفضها:\n<code>{err}</code>",
    "b_shape_round": "▭ حواف مستديرة", "b_shape_sq": "⬛ مربع", "b_shape_circle": "⚪ دائرة", "b_shape_cancel": "❌ إلغاء",
    "stk_text_unsupported": "ℹ️ النص الكردي/العربي غير مدعوم على هذا الخادم، لذلك أُنشئ الملصق بدون نص.",
    "vstk_notext": "ℹ️ النص على الملصقات المتحركة غير مدعوم (للصور فقط).",
    "force_join": (
        "🔒 <b>الاشتراك الإجباري</b>\n\n"
        "للمتابعة اشترك في القنوات التالية أولاً ثم اضغط <b>«اشتركت»</b> 👇"
    ),
    "not_joined": "⚠️ لم تشترك في جميع القنوات بعد!",
    "st_search": "🔎 <b>جارٍ البحث عن الرابط…</b>\n{bar}",
    "st_download": "⬇️ <b>جارٍ التحميل…</b>\n{bar}",
    "st_upload": "📤 <b>جارٍ الرفع إلى تيليجرام…</b>\n{bar}",
    "st_audio": "🎵 <b>جارٍ تجهيز الصوت…</b>\n{bar}",
    "blocked_msg": "⛔ <b>أنت محظور</b>\nلا يمكنك استخدام هذا البوت.",
    "maintenance_msg": (
        "🛠 <b>وضع الصيانة</b>\n\n"
        "البوت قيد التحديث وسيعود قريباً ⏳\n"
        "📩 {dev}"
    ),
    "busy_msg": "⏳ طلبك السابق لم ينتهِ بعد — انتظر ثوانٍ قليلة.",
    "session_expired": "⚠️ انتهت صلاحية الطلب — أرسل الرابط مجدداً.",
    "invalid_link": (
        "❌ <b>لم يتم العثور على الرابط</b>\n\n"
        "تأكد أن الرابط صحيح وأن المنشور ليس خاصاً، ثم حاول مرة أخرى."
    ),
    "not_link": (
        "🔗 من فضلك أرسل <b>رابط تيك توك</b> أو <b>اسم مستخدم</b>.\n"
        "مثال: <code>https://vm.tiktok.com/xxxxxxx</code> أو <code>@username</code>"
    ),
    "dl_fail": "❌ <b>فشل التحميل</b>\nحاول مرة أخرى بعد ثوانٍ.",
    "no_photo": "❌ هذا المنشور لا يحتوي على صور!",
    "no_video": "❌ لم يتم العثور على الفيديو!",
    "no_audio": "❌ الصوت غير متاح!",
    "too_big": (
        "⚠️ <b>الملف كبير جداً</b> على تيليجرام (أكثر من 50 ميغابايت).\n"
        "استخدم الزر أدناه للتحميل المباشر 👇"
    ),
    "photos_done": "🖼 <b>{n} صورة</b> جاهزة ✅",
    "ask_link_prompt": "🔗 <b>أرسل رابط تيك توك:</b>",
    "ask_avatar_prompt": "👤 <b>أرسل اسم مستخدم تيك توك:</b>\nمثال: <code>@username</code>",
    "avatar_caption": "👤 <b>صورة الملف الشخصي لـ @{user}</b>\n\n⚡ <a href=\"https://t.me/{bot}\">@{bot}</a>",
    "no_avatar": "❌ لم يتم العثور على صورة الملف الشخصي! ربما الحساب خاص أو غير موجود.",
    "private_account": "🔒 <b>هذا الحساب خاص!</b>\nيتم دعم الحسابات العامة فقط.",
    "st_avatar": "👤 <b>جارٍ تجهيز صورة الملف الشخصي…</b>\n{bar}",
    "ask_story_prompt": "🕵️ <b>مشاهدة القصص السرية</b>\n\nأرسل اسم مستخدم تيك توك:\nمثال: <code>@username</code>",
    "st_story": "🕵️ <b>جارٍ البحث عن القصص بسرّية…</b>\n{bar}",
    "story_header": (
        "🕵️ <b>قصص سرية · @{user}</b>\n\n"
        "<blockquote>📖 القصص النشطة: <b>{n}</b>\n"
        "🎬 فيديو: <b>{v}</b>   🖼 صور: <b>{p}</b>\n"
        "👻 بلا أثر — لن تظهر في قائمة المشاهدين</blockquote>"
    ),
    "story_caption": "🕵️ <b>@{user}</b> · قصة <b>{i}/{n}</b>\n🕒 {when}\n\n⚡ <a href=\"https://t.me/{bot}\">@{bot}</a>",
    "story_done": "✅ تم إرسال <b>{n} قصة</b> 👻",
    "story_partial": "⏱ انتهى الوقت — أُرسلت <b>{n}</b> قصة وتبقّت <b>{left}</b>. اضغط الزر أدناه للمتابعة.",
    "b_story_more": "▶️ متابعة (تبقّى {left})",
    "story_expired": "⌛ انتهت صلاحية المتابعة. اطلب القصص مجدداً.",
    # ── edit audio title / artist ─────────────────────────────────────────────
    "b_aedit": "✏️ تعديل الأسماء",
    "b_aedit_title": "🎵 اسم الصوت", "b_aedit_perf": "👤 اسم الفنان", "b_aedit_back": "↩️ رجوع",
    "ask_aedit_title": "✏️ <b>اكتب اسم الصوت الجديد</b>\n\nالحالي: <code>{cur}</code>\n<i>(رُدّ على هذه الرسالة)</i>",
    "ask_aedit_perf": "✏️ <b>اكتب اسم الفنان الجديد</b>\n\nالحالي: <code>{cur}</code>\n<i>(رُدّ على هذه الرسالة)</i>",
    "aedit_done": "✅ <b>تم تحديث الأسماء</b>\n🎵 {title}\n👤 {perf}",
    "aedit_fail": "❌ تعذّر تغيير الاسم. حمّل الصوت مجدداً وحاول.",
    "aedit_expired": "⌛ انتهت صلاحية التعديل. اضغط ✏️ مجدداً.",
    "aedit_empty": "⚠️ أرسل اسماً صالحاً (نص).",
    "aedit_noaudio": "لم يُرسل هذا الملف كصوت لذا لا يمكن تغيير اسمه.",
    "aedit_same": "ℹ️ هذا هو الاسم الحالي بالفعل.",
    "b_aedit_cover": "🖼 صورة الصوت",
    "ask_aedit_cover": "🖼 <b>أرسل الصورة الجديدة</b>\n<i>(رُدّ على هذه الرسالة بالصورة)</i>",
    "aedit_cover_done": "✅ <b>تم تحديث الصورة</b> 🖼",
    "b_austudio": "🎧 تعديل الصوت",
    "austudio_ask": "🎧 <b>أرسل الصوت</b>\nأرسل أي صوت أو رسالة صوتية ثم اختر ماذا أفعل 👇",
    "austudio_menu": "🎧 <b>تعديل الصوت</b>\n🎵 {title}\nماذا أفعل؟ 👇",
    "b_au_cut": "✂️ قص", "b_au_speed": "⏩ السرعة", "b_au_vol": "🔊 الصوت",
    "b_au_rev": "🔄 عكس", "b_au_fade": "🌅 تلاشي", "b_au_mp3": "🎵 إلى MP3",
    "b_au_voice": "🎤 إلى رسالة صوتية",
    "ask_au_cut": "✂️ <b>اكتب الوقت</b>\nمثل: <code>0:10-0:40</code> أو <code>10-40</code>\n<i>(رُدّ على هذه الرسالة)</i>",
    "au_working": "⏳ جارٍ التعديل…",
    "au_done": "✅ <b>تم</b> 🎧",
    "au_fail": "❌ تعذّر التعديل. حاول مجدداً.",
    "au_expired": "⌛ انتهت الصلاحية. أرسل الصوت مجدداً.",
    "au_badcut": "⚠️ اكتب الوقت مثل: <code>0:10-0:40</code>",
    "au_vip_only": "💎 تعديل الصوت للمستخدم العادي <b>مرة واحدة فقط</b>.\nاشترِ <b>VIP</b> للتعديل بلا حدود 👇",
    # ── discover (search + trending) ──────────────────────────────────────────
    "b_disc_kurd": "🏔 فيديوهات كردية",
    "disc_kurd_title": "🏔 <b>فيديوهات كردية</b>\n\nاختر موضوعاً وسأحضر لك أفضل الفيديوهات من كوردستان:",
    "b_disc": "🔥 اكتشف", "b_disc_search": "🔍 بحث بكلمة", "b_disc_more": "➡️ المزيد", "b_disc_new": "🔍 بحث جديد",
    "disc_title": "🔥 <b>اكتشف</b>\n\nابحث في تيك توك أو تصفّح الفيديوهات الرائجة في بلد ما، ثم اختر أي فيديو لتحميله.\n\n🌍 <b>الرائج حسب البلد:</b>",
    "ask_search_prompt": "🔍 <b>البحث في تيك توك</b>\n\nاكتب كلمة أو اسماً:\nمثال: <code>football</code>",
    "st_disc": "🔎 <b>جارٍ البحث…</b>\n{bar}",
    "disc_res_search": "🔍 <b>«{q}»</b>", "disc_res_trend": "🔥 <b>الرائج {region}</b>",
    "disc_pick": "👇 اضغط على رقم الفيديو لتحميله",
    "disc_none": "📭 لم يتم العثور على نتائج.",
    "disc_fail": "⚠️ تعذّر تحميل النتائج الآن. حاول لاحقاً.",
    "disc_expired": "⌛ هذه القائمة قديمة — ابحث من جديد.",
    # ── profile hub ───────────────────────────────────────────────────────────
    "profile_card": "👤 <b>{name}</b> {badge}\n<code>@{user}</code>{stats}{bio}\n\n⚡ <a href=\"https://t.me/{bot}\">@{bot}</a>",
    "pf_followers": "👥 المتابعون", "pf_following": "➕ يتابع", "pf_likes": "❤️ الإعجابات", "pf_videos": "🎬 الفيديوهات",
    "pf_b_vids": "🎬 آخر الفيديوهات", "pf_b_file": "📎 صورة HD (ملف)", "pf_b_open": "🔗 الحساب",
    "st_latest": "🎬 <b>جارٍ جلب آخر الفيديوهات…</b>\n{bar}",
    "latest_header": "🎬 <b>آخر فيديوهات @{user}</b>\n<blockquote>📥 {n} فيديو قيد الإرسال</blockquote>",
    "latest_none": "📭 <b>@{user}</b> ليس لديه فيديوهات (أو منشورات صور فقط).",
    "latest_unavailable": "⚠️ تعذّر جلب فيديوهات هذا الحساب. حاول لاحقاً.",
    "latest_done": "✅ تم إرسال <b>{n} فيديو</b>",
    "latest_partial": "⏱ انتهى الوقت — أُرسل <b>{n}</b> فيديو وتبقّى <b>{left}</b>. اضغط الزر أدناه للمتابعة.",
    "latest_vip_hint": "💎 المستخدم العادي يحصل على {free} فيديو — و<b>VIP</b> حتى {vip}.",
    "no_story": "📭 <b>@{user}</b> لا يملك قصصاً نشطة حالياً.\nقصص تيك توك تبقى 24 ساعة.",
    "story_unavailable": "⚠️ قصص هذا الحساب غير متاحة (ربما الحساب خاص أو المصدر لا يدعمها).",
    "b_story": "🕵️ قصة سرية", "b_story_again": "🔄 قصة أخرى",
    "b_dl": "📥 تحميل جديد", "b_profile": "👤 الملف الشخصي", "b_vip": "💎 VIP", "b_avatar": "🔎 حساب تيك توك",
    "b_lang": "⚙️ الإعدادات", "b_help": "📖 المساعدة", "b_channel": "📢 قناة البوت",
    "b_panel": "🛠 لوحة التحكم", "b_back": "🔙 رجوع", "b_delete": "🗑 حذف",
    "b_joined": "✅ اشتركت", "b_audio": "🎵 صوت MP3", "b_orig": "🔗 الرابط الأصلي",
    "b_direct": "⬇️ تحميل مباشر", "b_cancel": "✖️ إلغاء",
    "b_confirm": "✅ نعم، متأكد", "b_deny": "✖️ لا", "b_refresh": "🔄 تحديث",
    "b_clear": "🧹 مسح", "b_add": "➕ إضافة", "b_remove": "➖ إزالة",
    "b_add_vip": "➕ VIP", "b_rm_vip": "➖ VIP",
    "on": "🟢 مفعّل", "off": "🔴 معطّل",
    "panel_title": (
        "🛠 <b>لوحة التحكم</b>\n\n"
        "<blockquote>👥 المستخدمون: <b>{users}</b>\n"
        "💎 VIP: <b>{vip}</b>\n"
        "🚫 المحظورون: <b>{blocked}</b>\n"
        "📥 التحميلات: <b>{dl}</b></blockquote>"
    ),
    "adm_stats": (
        "📊 <b>الإحصائيات</b>\n\n"
        "<blockquote>👥 إجمالي المستخدمين: <b>{users}</b>\n"
        "💎 VIP: <b>{vip}</b>\n"
        "🚫 المحظورون: <b>{blocked}</b>\n"
        "🛡 المشرفون: <b>{admins}</b>\n"
        "📢 قنوات الاشتراك: <b>{channels}</b>\n"
        "📥 إجمالي التحميلات: <b>{dl}</b>\n"
        "🛠 الصيانة: {maint}\n"
        "⚙️ المصدر: <b>{api}</b></blockquote>"
    ),
    "b_adm_stats": "📊 الإحصائيات", "b_adm_broadcast": "📢 بث", "b_adm_block": "🚫 حظر",
    "b_adm_unblock": "✅ فك الحظر", "b_adm_info": "🔎 معلومات مستخدم",
    "b_sup_admins": "👮 المشرفون", "b_sup_vip": "💎 VIP", "b_sup_channels": "📢 القنوات",
    "b_sup_maint": "🛠 الصيانة: {status}", "b_sup_api": "⚙️ مصدر API",
    "b_sup_botlang": "🌍 لغة البوت", "b_sup_audio": "🎵 صوت تلقائي: {status}",
    "b_own_super": "🌌 المشرفون العامون", "b_own_welcome": "📝 رسالة الترحيب",
    "b_own_reset": "♻️ تصفير الإحصائيات", "b_own_backup": "💾 نسخة احتياطية",
    "adm_broadcast_ask": "✍️ <b>أرسل رسالتك</b>\n(نص، صورة، فيديو — أي شيء):",
    "adm_block_ask": "🚫 <b>حظر مستخدم</b>\n\n{write_id}",
    "adm_unblock_ask": "✅ <b>فك حظر مستخدم</b>\n\n{write_id}",
    "adm_info_ask": "🔎 <b>معلومات مستخدم</b>\n\n{write_id}",
    "write_id": "✍️ اكتب معرّف المستخدم الرقمي وأرسله:",
    "write_ch": "✍️ اكتب معرّف القناة (مثال: <code>@mychannel</code>):",
    "write_welcome": (
        "✍️ <b>اكتب رسالة الترحيب</b>\n"
        "يمكنك استخدام <code>{name}</code> و <code>{badge}</code>.\n"
        "تنسيق تيليجرام (الخط العريض وغيره) مدعوم."
    ),
    "userinfo": (
        "🔎 <b>معلومات المستخدم</b>\n\n"
        "<blockquote>✨ الاسم: {name}\n🔗 المستخدم: {user}\n🆔 المعرّف: <code>{id}</code>\n👤 الرابط: {plink}\n"
        "🌐 لغة التطبيق: {al}\n🏅 الرتبة: {rank}\n🚫 محظور: {blocked}\n🗣 لغة البوت: {lang}\n"
        "📥 التحميلات: <b>{dl}</b>\n📅 الانضمام: {date}</blockquote>"
    ),
    "yes": "نعم", "no": "لا",
    "broadcast_start": "⏳ بدأ الإرسال إلى <b>{total}</b> مستخدم…",
    "broadcast_progress": "⏳ الإرسال: <b>{done}</b> / {total}",
    "broadcast_done": "📢 <b>اكتمل البث</b>\n\n✅ وصلت: <b>{ok}</b>\n❌ لم تصل: <b>{fail}</b>",
    "broadcast_partial": (
        "📢 <b>تم إرسال جزء من البث</b>\n\n✅ وصلت: <b>{ok}</b>\n❌ لم تصل: <b>{fail}</b>\n"
        "⏱ انتهى الوقت المسموح — تبقّى <b>{left}</b> مستخدم."
    ),
    "welcome_set": "✅ تم تحديث رسالة الترحيب.",
    "invalid_id": "❌ المعرّف غير صحيح! أرقام فقط.",
    "user_not_found": "⚠️ المستخدم غير موجود.",
    "cant_touch": "⛔ لا يمكنك حظر هذا الشخص.",
    "no_perm": "⛔ ليست لديك صلاحية.",
    "act_blocked": "🚫 تم حظر {id}.", "act_unblocked": "✅ تم فك حظر {id}.",
    "act_adm_added": "✅ {id} أصبح مشرفاً.", "act_adm_removed": "➖ تمت إزالة {id} من المشرفين.",
    "act_sup_added": "🌌 {id} أصبح مشرفاً عاماً.", "act_sup_removed": "➖ تمت إزالة {id} من المشرفين العامين.",
    "act_vip_added": "💎 {id} أصبح VIP.", "act_vip_removed": "➖ تم سحب VIP من {id}.",
    "act_ch_bad": "❌ الصيغة خاطئة! اكتب: <code>@channelname</code>",
    "ch_not_admin": (
        "⚠️ البوت ليس <b>مشرفاً</b> في {ch} أو أن القناة غير موجودة.\n"
        "اجعل البوت مشرفاً في القناة أولاً ثم حاول مجدداً."
    ),
    "sup_admins_title": "👮 <b>المشرفون</b> ({count})",
    "sup_vip_title": "💎 <b>VIP</b> ({count})",
    "sup_ch_title": "📢 <b>قنوات الاشتراك الإجباري</b> ({count})",
    "sup_ch_empty": "📭 فارغة",
    "sup_ch_remove_q": "أي قناة تريد إزالتها؟",
    "sup_ch_added": "✅ تمت إضافة {ch}.",
    "sup_add_adm_ask": "➕ <b>إضافة مشرف</b>\n\n{write_id}",
    "sup_add_vip_ask": "💎 <b>منح VIP</b>\n\n{write_id}",
    "sup_add_ch_ask": "📢 <b>إضافة قناة</b>\n\n{write_ch}",
    "own_super_title": "🌌 <b>المشرفون العامون</b> ({count})",
    "own_add_sup_ask": "➕ <b>إضافة مشرف عام</b>\n\n{write_id}",
    "confirm_rm": "⚠️ هل أنت متأكد أنك تريد إزالة هذا؟\n<b>{what}</b>",
    "api_title": "⚙️ <b>اختر مصدر التحميل</b>",
    "bot_lang_title": "🌍 <b>اللغة الافتراضية للبوت</b>\n<i>تُطبَّق على كل من لم يختر لغة بعد.</i>",
    "bot_lang_saved": "✅ تم تغيير اللغة الافتراضية إلى: {lang}",
    "reset_confirm": "⚠️ <b>سيتم تصفير إحصائيات التحميل.</b>\nهل أنت متأكد؟",
    "reset_done": "✅ تم تصفير الإحصائيات.",
    "backup_prep": "⏳ جارٍ التجهيز…",
    "new_user_notify": (
        "🔔 <b>مستخدم جديد</b>\n\n"
        "<blockquote>✨ الاسم: {name}\n🔗 المستخدم: {uname}\n🆔 المعرّف: <code>{uid}</code>\n👤 الرابط: {plink}\n"
        "🌐 لغة التطبيق: {app_lang}\n📅 {date}</blockquote>"
    ),
    "b_notify_block": "🚫 حظر", "b_notify_vip": "💎 VIP", "b_notify_admin": "🛡 مشرف", "b_notify_info": "🔎 معلومات",
}

LANG_NAMES = {"ku": "🔴🔆🟢 کوردی", "en": "🇺🇸 English", "ar": "🇸🇦 العربية"}


def tx(lang: str, key: str, /, **kw) -> str:
    """Translate `key` into `lang` (falls back to Kurdish, then to the key)."""
    text = L.get(lang, L["ku"]).get(key) or L["ku"].get(key) or key
    try:
        return text.format(**kw)
    except (KeyError, IndexError, ValueError):
        return text


# ══════════════════════════════════════════════════════════════════════════════
# 3 · SMALL HELPERS
# ══════════════════════════════════════════════════════════════════════════════
UA = ("Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0.0.0 Mobile Safari/537.36")


def esc(s) -> str:
    """HTML-escape any value for Telegram's HTML parse mode."""
    return html.escape("" if s is None else str(s), quote=False)


def clip(s, n: int) -> str:
    s = (s or "").strip()
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def fmt_num(n) -> str:
    """1234 → 1.2K · 5_600_000 → 5.6M"""
    try:
        n = int(n)
    except (TypeError, ValueError):
        return "0"
    for lim, suf in ((1_000_000_000, "B"), (1_000_000, "M"), (1_000, "K")):
        if n >= lim:
            return f"{n / lim:.1f}".rstrip("0").rstrip(".") + suf
    return str(n)


class Kb(InlineKeyboardMarkup):
    """InlineKeyboardMarkup that colours every button (see `_paint`) once coloured buttons are switched on."""

    def __init__(self, inline_keyboard, *args, **kwargs):
        super().__init__(_paint(inline_keyboard) if _STY["on"] else inline_keyboard, *args, **kwargs)


def now_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")


def bar(step: int, total: int = 5) -> str:
    step = max(0, min(step, total))
    return "▰" * step + "▱" * (total - step)


def as_list(v) -> list:
    """Firebase returns lists as list / dict / None depending on shape."""
    if not v:
        return []
    if isinstance(v, dict):
        v = list(v.values())
    return [x for x in v if x is not None]


def is_owner(uid) -> bool:   return uid == OWNER_ID
def is_super(uid) -> bool:   return uid in super_admins_set or is_owner(uid)
def is_admin(uid) -> bool:   return uid in admins_set or is_super(uid)
def is_vip(uid) -> bool:     return uid in vip_set or is_super(uid) or vip_until.get(uid, 0) > time.time()
def is_blocked(uid) -> bool: return uid in blocked_set and not is_owner(uid)


def rank_key(uid) -> str:
    return ("owner" if is_owner(uid) else "super" if is_super(uid) else
            "admin" if is_admin(uid) else "vip" if is_vip(uid) else "user")


def badge_of(uid) -> str:
    return {"owner": "👑", "super": "🌌", "admin": "🛡", "vip": "💎", "user": ""}[rank_key(uid)]


def bypass_join(uid) -> bool:
    return (is_admin(uid) and CFG.get("admin_bypass", True)) or \
           (is_vip(uid) and CFG.get("vip_bypass", True))


def deadline_left(started: float) -> float:
    return FUNC_BUDGET - (time.monotonic() - started)


# ══════════════════════════════════════════════════════════════════════════════
# 4 · HTTP + FIREBASE (REST)
#     One httpx client per webhook invocation (stored in a ContextVar) so
#     connections are reused and nothing outlives the serverless request.
# ══════════════════════════════════════════════════════════════════════════════
_http_ctx: ContextVar = ContextVar("http_client", default=None)


def new_client() -> httpx.AsyncClient:
    return httpx.AsyncClient(
        timeout=httpx.Timeout(20.0, connect=10.0),
        follow_redirects=True,
        headers={"User-Agent": UA},
        limits=httpx.Limits(max_connections=30, max_keepalive_connections=10),
    )


def http() -> httpx.AsyncClient:
    c = _http_ctx.get()
    if c is None or c.is_closed:          # only happens outside the webhook (tests)
        c = new_client()
        _http_ctx.set(c)
    return c


def _fb(path: str) -> str:
    return f"{DB_URL}/{path}.json"


def _auth() -> dict:
    return {"auth": DB_SECRET} if DB_SECRET else {}


async def db_get(path: str, default=None):
    if not DB_URL:
        return default
    try:
        r = await http().get(_fb(path), params=_auth(), timeout=10)
        if r.status_code == 200:
            v = r.json()
            return default if v is None else v
        log.warning("db_get %s → HTTP %s", path, r.status_code)
    except Exception as e:
        log.warning("db_get %s failed: %s", path, e)
    return default


async def db_put(path: str, value) -> bool:
    if not DB_URL:
        return False
    try:
        r = await http().put(_fb(path), params=_auth(), json=value, timeout=10)
        if r.status_code == 200:
            return True
        log.warning("db_put %s → HTTP %s", path, r.status_code)
    except Exception as e:
        log.warning("db_put %s failed: %s", path, e)
    return False


async def db_patch(path: str, value: dict) -> bool:
    if not DB_URL:
        return False
    try:
        r = await http().patch(_fb(path), params=_auth(), json=value, timeout=10)
        return r.status_code == 200
    except Exception as e:
        log.warning("db_patch %s failed: %s", path, e)
    return False


async def db_del(path: str) -> bool:
    if not DB_URL:
        return False
    try:
        r = await http().delete(_fb(path), params=_auth(), timeout=10)
        return r.status_code == 200
    except Exception as e:
        log.warning("db_del %s failed: %s", path, e)
    return False


async def db_incr(path: str, n: int = 1) -> bool:
    """Atomic server-side increment (no read-modify-write race)."""
    return await db_put(path, {".sv": {"increment": n}})


# ── shared configuration ──────────────────────────────────────────────────────
async def load_cfg(force: bool = False) -> None:
    global super_admins_set, admins_set, channels_list, blocked_set, vip_set, vip_until, last_cfg_load
    if not DB_URL:
        return
    if not force and time.time() - last_cfg_load < CFG_TTL:
        return
    d = await db_get("sys")
    last_cfg_load = time.time()             # even when empty/down: don't hammer the DB
    if not isinstance(d, dict):
        return
    super_admins_set = {OWNER_ID} | {int(x) for x in as_list(d.get("super_admins"))}
    admins_set       = {OWNER_ID} | super_admins_set | {int(x) for x in as_list(d.get("admins"))}
    channels_list    = [str(x) for x in as_list(d.get("channels"))]
    blocked_set      = {int(x) for x in as_list(d.get("blocked"))}
    vip_set          = {int(x) for x in as_list(d.get("vips"))}
    vu = d.get("vip_until")
    if isinstance(vu, dict):
        now = time.time()
        vip_until = {int(k): int(v) for k, v in vu.items()
                     if str(k).isdigit() and isinstance(v, (int, float)) and v > now}
    if isinstance(d.get("cfg"), dict):
        CFG.update(d["cfg"])
    pe_apply_cfg(d)


_SYS_KEYS = {
    "super_admins": lambda: sorted(super_admins_set),
    "admins":       lambda: sorted(admins_set),
    "channels":     lambda: list(channels_list),
    "blocked":      lambda: sorted(blocked_set),
    "vips":         lambda: sorted(vip_set),
}


async def save_sys(*keys: str) -> None:
    """Persist only the given keys → concurrent edits to other keys survive."""
    for k in keys:
        await db_put(f"sys/{k}", _SYS_KEYS[k]())


async def set_cfg(**kv) -> None:
    CFG.update(kv)
    await db_patch("sys/cfg", kv)


# ── users / sessions / admin prompts / locks ─────────────────────────────────
async def all_users() -> dict:
    d = await db_get("users", {})
    return d if isinstance(d, dict) else {}


def user_lang(ud: dict | None) -> str:
    lg = (ud or {}).get("lang")
    return lg if lg in L else (CFG.get("default_lang", "ku") if CFG.get("default_lang") in L else "ku")


async def ensure_user(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> tuple[dict, str]:
    """Load the user's record (creating + notifying the owner on first contact)."""
    u = update.effective_user
    ud = await db_get(f"users/{u.id}")
    if not isinstance(ud, dict):
        ud = {
            "name": u.first_name or "", "user": u.username or "", "al": u.language_code or "", "date": now_str(),
            "vip": False, "dl": 0, "lang": "",                    # "" = not chosen yet → follows the bot's default language
        }
        await db_put(f"users/{u.id}", ud)
        await db_incr("sys/cfg/total_users")
        await notify_new_user(ctx, u)
        ud["_new"] = True                                         # in-memory only: first contact (not saved)
    else:                                                          # keep the record complete (name, @username, app language)
        fresh = {"name": u.first_name or "", "user": u.username or "", "al": u.language_code or ""}
        changes = {k: v for k, v in fresh.items() if (v or k == "user") and ud.get(k, "") != v}
        if changes:
            ud.update(changes)
            await db_patch(f"users/{u.id}", changes)
    return ud, user_lang(ud)


def profile_link(lang: str, uid: int) -> str:
    return f'<a href="tg://user?id={int(uid)}">{tx(lang, "plink_label")}</a>'


async def notify_new_user(ctx, u) -> None:
    try:
        kb = Kb([
            [Btn(tx("ku", "b_notify_block"), callback_data=f"quick_blk_{u.id}"),
             Btn(tx("ku", "b_notify_vip"),   callback_data=f"quick_vip_{u.id}")],
            [Btn(tx("ku", "b_notify_admin"), callback_data=f"quick_adm_{u.id}"),
             Btn(tx("ku", "b_notify_info"),  callback_data=f"quick_inf_{u.id}")],
        ])
        await ctx.bot.send_message(
            OWNER_ID,
            tx("ku", "new_user_notify", name=esc(u.first_name), uname=f"@{u.username}" if u.username else "—",
               uid=u.id, app_lang=esc(u.language_code or "—"), date=now_str(), plink=profile_link("ku", u.id)),
            reply_markup=kb,
        )
    except TelegramError as e:
        log.info("owner notification failed: %s", e)


async def session_save(key: str, data: dict) -> None:
    data["_ts"] = int(time.time())
    await db_put(f"sessions/{key}", data)


async def session_get(key: str) -> dict | None:
    d = await db_get(f"sessions/{key}")
    if isinstance(d, dict) and time.time() - d.get("_ts", 0) <= SESSION_TTL:
        return d
    return None


async def set_wait(uid: int, state: str) -> None:
    await db_put(f"wait/{uid}", {"s": state, "t": int(time.time())})


async def pop_wait(uid: int) -> str | None:
    d = await db_get(f"wait/{uid}")
    if not isinstance(d, dict):
        return None
    await db_del(f"wait/{uid}")
    return d.get("s") if time.time() - d.get("t", 0) <= WAIT_TTL else None


async def acquire_lock(uid: int) -> bool:
    """Per-user download lock: stops double-taps, spam and Telegram webhook retries."""
    t = await db_get(f"locks/{uid}")
    if isinstance(t, (int, float)) and time.time() - t < LOCK_TTL:
        return False
    await db_put(f"locks/{uid}", time.time())
    return True


async def release_lock(uid: int) -> None:
    await db_del(f"locks/{uid}")


# ── media cache (Telegram file_ids) + per-user quality ───────────────────────
_KEY_RE = re.compile(r"[A-Za-z0-9]{1,24}")


def safe_key(k) -> bool:
    """Media keys are digits (TikTok id) or a short hex hash — nothing else may reach a DB path."""
    return isinstance(k, str) and _KEY_RE.fullmatch(k) is not None


def _url_hash(url: str) -> str:
    return hashlib.md5(url.strip().encode()).hexdigest()[:20]


def bot_tag() -> str:
    return f"⚡ <a href=\"https://t.me/{BOT_USERNAME}\">@{esc(BOT_USERNAME)}</a>"


async def user_quality(uid: int) -> str:
    q = await db_get(f"users/{uid}/q")
    return q if q in QUALITIES else "hd"


async def cache_get(key: str) -> dict | None:
    if not safe_key(key):
        return None
    d = await db_get(f"fc/{key}")
    return d if isinstance(d, dict) and d.get("src") else None


async def remember_media(media: dict, url: str) -> None:
    """Store the (small) metadata of a result + a link→key map, so a repeated link is instant."""
    key = media.get("key")
    if not safe_key(key):
        return
    await db_patch(f"fc/{key}", {
        "key": key, "src": media.get("src") or url,
        "creator": clip(media.get("creator") or "", 80), "title": clip(media.get("title") or "", 300),
        "duration": _to_int(media.get("duration")),
        "views": _to_int(media.get("views")), "likes": _to_int(media.get("likes")),
        "comments": _to_int(media.get("comments")), "shares": _to_int(media.get("shares")),
        "hv": 1 if media.get("videos") else 0, "ha": 1 if media.get("audio") else 0,
        "ts": int(time.time()),
    })
    await db_put(f"uc/{_url_hash(url)}", key)


async def save_fid(key: str, field: str, sent, attr: str) -> None:
    """Remember the file_id Telegram gave us (video / audio / animation) → next time: no upload."""
    try:
        fid = getattr(getattr(sent, attr, None), "file_id", None)
        if fid and safe_key(key):
            await db_put(f"fc/{key}/{field}", fid)
    except Exception as e:                                   # noqa: BLE001 — caching is best effort
        log.info("save_fid failed: %s", e)


def media_from_cache(hit: dict) -> dict:
    return {
        "key": hit.get("key") or "", "src": hit.get("src") or "",
        "creator": hit.get("creator") or "TikTok", "title": hit.get("title") or "", "cover": "",
        "duration": _to_int(hit.get("duration")),
        "videos": [("cache", 0)] if hit.get("hv") else [],          # marker only: "this post has a video"
        "audio": "cache" if hit.get("ha") else "", "a_title": "", "a_author": "", "images": [],
        "views": _to_int(hit.get("views")), "likes": _to_int(hit.get("likes")),
        "comments": _to_int(hit.get("comments")), "shares": _to_int(hit.get("shares")),
    }


async def send_from_cache(ctx, chat_id: int, lang: str, url: str, quality: str) -> dict | None:
    """Repeated link → send by file_id (≈1 s, no API call, no download, no upload). None → do it the normal way."""
    key = await db_get(f"uc/{_url_hash(url)}")
    if not safe_key(key):
        return None
    hit = await cache_get(key)
    if not hit:
        return None
    m = media_from_cache(hit)
    auto = bool(CFG.get("auto_audio"))
    try:
        if quality == "audio" and hit.get("fid_a"):
            await ctx.bot.send_audio(chat_id, hit["fid_a"], caption=f"🎵 {bot_tag()}",
                                     reply_markup=audio_kb(lang), **_UP)
            return m
        if quality == "audio":
            return None
        fid = hit.get("fid_hd" if quality == "hd" else "fid_sd")          # exactly the quality the user chose
        if not fid or (auto and m["audio"] and not hit.get("fid_a")):
            return None
        await ctx.bot.send_video(chat_id, fid, caption=build_caption(m),
                                 reply_markup=result_kb(lang, m, with_audio=not auto), **_UP)
        if auto and hit.get("fid_a"):
            await ctx.bot.send_audio(chat_id, hit["fid_a"], caption=f"🎵 {bot_tag()}",
                                     reply_markup=audio_kb(lang), **_UP)
        return m
    except TelegramError as e:
        log.info("cache send failed (%s) → normal path", e)
        return None


async def count_download(uid: int, ctx=None) -> None:
    await db_incr("sys/cfg/total_dl")
    await db_incr(f"users/{uid}/dl")
    if ctx is not None and CFG.get("ref_on", True):                 # an invited user's first download pays the inviter
        try:
            await credit_referral(ctx, uid)
        except Exception as e:                                       # noqa: BLE001 — never block a download
            log.info("referral credit failed: %s", e)


# ══════════════════════════════════════════════════════════════════════════════
# 9c · REFERRAL (free VIP) · HISTORY · FAVORITES · GROUPS
# ══════════════════════════════════════════════════════════════════════════════
HIST_MAX, FAV_MAX, LIST_PAGE = 40, 60, 8


def ref_link(uid: int) -> str:
    return f"https://t.me/{BOT_USERNAME}?start=ref_{uid}"


def fmt_ts(ts: int) -> str:
    return time.strftime("%Y-%m-%d", time.gmtime(ts))


async def grant_temp_vip(uid: int, days: float) -> int:
    """Add `days` of VIP on top of what the user still has. → new expiry (epoch seconds)."""
    until = max(vip_until.get(uid, 0), int(time.time())) + int(days * 86400)
    vip_until[uid] = until
    await db_put(f"sys/vip_until/{uid}", until)
    return until


async def register_referral(new_uid: int, raw: str) -> None:
    """/start ref_<inviter> by a brand-new user → remembered; it counts after the first download."""
    if not CFG.get("ref_on", True) or not raw.isdigit():
        return
    inviter = int(raw)
    if inviter == new_uid or not await user_exists(inviter):
        return
    await db_put(f"users/{new_uid}/ref_by", inviter)


async def credit_referral(ctx, uid: int) -> None:
    """The invited user finished a first download → progress (or reward) for the inviter."""
    inviter = await db_get(f"users/{uid}/ref_by")
    if not isinstance(inviter, int):
        return
    await db_del(f"users/{uid}/ref_by")                        # one-shot: each invited user counts once
    await db_incr(f"users/{inviter}/ref_cnt")
    cnt = int(await db_get(f"users/{inviter}/ref_cnt", 0) or 0)
    done = int(await db_get(f"users/{inviter}/ref_done", 0) or 0)
    need = max(1, int(CFG.get("ref_need", 5)))
    days = max(1, int(CFG.get("ref_days", 3)))
    iud = await db_get(f"users/{inviter}") or {}
    lang = user_lang(iud)
    await db_put(f"lb/{inviter}", {"n": cnt, "name": clip(iud.get("name") or "", 20), "h": 1 if iud.get("hide_lb") else 0})
    if cnt // need > done:
        n = cnt // need - done
        until = await grant_temp_vip(inviter, days * n)
        await db_put(f"users/{inviter}/ref_done", cnt // need)
        text = tx(lang, "ref_reward", days=days * n, until=fmt_ts(until))
    else:
        text = tx(lang, "ref_progress", cnt=cnt % need, need=need)
    try:
        await ctx.bot.send_message(inviter, text)
    except TelegramError as e:
        log.info("referral notice failed: %s", e)


async def ref_view(uid: int, lang: str) -> tuple[str, Kb]:
    if not CFG.get("ref_on", True):
        return tx(lang, "ref_off"), Kb([back_row(lang)])
    ud = await db_get(f"users/{uid}")
    cnt = int((ud or {}).get("ref_cnt", 0) or 0)
    need = max(1, int(CFG.get("ref_need", 5)))
    days = max(1, int(CFG.get("ref_days", 3)))
    link = ref_link(uid)
    text = tx(lang, "ref_info", need=need, days=days, cnt=cnt, left=need - cnt % need, link=link)
    until = vip_until.get(uid, 0)
    if until > time.time():
        text += "\n\n" + tx(lang, "ref_vip_until", until=fmt_ts(until))
    share = (f"https://t.me/share/url?url={urllib.parse.quote(link)}"
             f"&text={urllib.parse.quote(tx(lang, 'ref_share_text'))}")
    return text, Kb([[Btn(tx(lang, "b_ref_share"), url=share)], back_row(lang)])


# ── history / favorites ──────────────────────────────────────────────────────
async def hist_add(uid: int, media: dict) -> None:
    key = media.get("key")
    if not safe_key(key):
        return
    try:
        await db_put(f"hist/{uid}/{key}", {"c": clip(media.get("creator") or "", 30),
                                           "t": clip(media.get("title") or "", 60),
                                           "ts": int(time.time()), "i": 1 if media.get("images") else 0})
    except Exception as e:                                           # noqa: BLE001 — history is best effort
        log.info("hist_add failed: %s", e)


async def _load_items(path: str, cap: int) -> list:
    d = await db_get(path)
    if not isinstance(d, dict):
        return []
    items = [(k, v) for k, v in d.items() if safe_key(k) and isinstance(v, dict)]
    items.sort(key=lambda kv: kv[1].get("ts", 0), reverse=True)
    for k, _ in items[cap:]:                                         # keep the list tidy
        await db_del(f"{path}/{k}")
    return items[:cap]


def _item_label(it: dict) -> str:
    text = f"{'🖼' if it.get('i') else '🎬'} {it.get('c') or 'TikTok'}"
    if it.get("t"):
        text += f" · {it['t']}"
    return clip(text, 40)


async def list_view(uid: int, lang: str, kind: str, page: int) -> tuple[str, Kb]:
    """kind: "hist" (download history) | "fav" (favorites)."""
    hist = kind == "hist"
    items = await _load_items(f"{'hist' if hist else 'fav'}/{uid}", HIST_MAX if hist else FAV_MAX)
    if not items:
        return tx(lang, "hist_empty" if hist else "favs_empty"), Kb([back_row(lang)])
    pages = -(-len(items) // LIST_PAGE)
    page = max(0, min(page, pages - 1))
    rows = [[Btn(_item_label(v), callback_data=f"rs_{k}")] for k, v in items[page * LIST_PAGE:(page + 1) * LIST_PAGE]]
    if pages > 1:
        nav = []
        if page > 0:
            nav.append(Btn("◀️", callback_data=f"my_{kind}_{page - 1}"))
        nav.append(Btn(f"{page + 1}/{pages}", callback_data="noop"))
        if page < pages - 1:
            nav.append(Btn("▶️", callback_data=f"my_{kind}_{page + 1}"))
        rows.append(nav)
    if hist:
        rows.append([Btn(tx(lang, "b_hist_clear"), callback_data="hist_clr")])
    rows.append(back_row(lang))
    return tx(lang, "hist_title" if hist else "favs_title", n=len(items)), Kb(rows)


async def _mark_fav_button(cb: "CB", key: str, on: bool) -> None:
    try:
        old = cb.q.message.reply_markup.inline_keyboard
    except AttributeError:
        return
    rows = []
    for row in old:
        new = []
        for b in row:
            if b.callback_data == f"fav_{key}":
                new.append(Btn(cb.t("b_faved" if on else "b_fav"), callback_data=b.callback_data))
            elif b.callback_data:
                new.append(Btn(b.text, callback_data=b.callback_data, api_kwargs=dict(getattr(b, "api_kwargs", None) or {})))
            else:
                new.append(Btn(b.text, url=b.url, api_kwargs=dict(getattr(b, "api_kwargs", None) or {})))
        rows.append(new)
    try:
        await cb.q.message.edit_reply_markup(reply_markup=Kb(rows))
    except TelegramError:
        pass


async def toggle_fav(cb: "CB", key: str) -> None:
    if not safe_key(key):
        return await cb.answer()
    uid = cb.uid
    if await db_get(f"fav/{uid}/{key}") is not None:
        await db_del(f"fav/{uid}/{key}")
        await cb.answer(cb.t("fav_removed"))
        return await _mark_fav_button(cb, key, False)
    if len((await db_get(f"fav/{uid}")) or {}) >= FAV_MAX:
        return await cb.answer(cb.t("fav_full", n=FAV_MAX), True)
    hit = await cache_get(key) or {}
    await db_put(f"fav/{uid}/{key}", {"c": clip(hit.get("creator") or "TikTok", 30),
                                      "t": clip(hit.get("title") or "", 60), "ts": int(time.time()), "i": 0})
    await cb.answer(cb.t("fav_added"))
    await _mark_fav_button(cb, key, True)


# ── admin: referral settings ─────────────────────────────────────────────────
async def ref_admin_view(cb: "CB") -> None:
    need, days = int(CFG.get("ref_need", 5)), int(CFG.get("ref_days", 3))
    on = CFG.get("ref_on", True)
    rows = [
        [Btn(cb.t("b_ref_toggle", status=status_word(cb.lang, on)), callback_data="sup_ref_t")],
        [Btn("➖", callback_data="sup_ref_n-1"), Btn(f"👥 {need}", callback_data="noop"),
         Btn("➕", callback_data="sup_ref_n+1")],
        [Btn("-7", callback_data="sup_ref_d-7"), Btn("-1", callback_data="sup_ref_d-1"),
         Btn(f"💎 {days}d", callback_data="noop"),
         Btn("+1", callback_data="sup_ref_d+1"), Btn("+7", callback_data="sup_ref_d+7")],
        back_row(cb.lang, "panel_unified"),
    ]
    await cb.edit(cb.t("sup_ref_title", status=status_word(cb.lang, on), need=need, days=days), Kb(rows))


async def route_ref_admin(cb: "CB", data: str) -> None:
    if data == "sup_ref_t":
        await set_cfg(ref_on=not CFG.get("ref_on", True))
    elif data.startswith(("sup_ref_n", "sup_ref_d")):
        try:
            delta = int(data[len("sup_ref_n"):])
        except ValueError:
            return await cb.answer()
        if data.startswith("sup_ref_n"):
            await set_cfg(ref_need=max(1, min(100, int(CFG.get("ref_need", 5)) + delta)))
        else:
            await set_cfg(ref_days=max(1, min(365, int(CFG.get("ref_days", 3)) + delta)))
    await cb.answer()
    await ref_admin_view(cb)


# ── groups ───────────────────────────────────────────────────────────────────
class _ReplyBot:
    """In a group, every send to that chat becomes a reply to the user's link message."""
    _WRAP = {"send_video", "send_audio", "send_photo", "send_document", "send_animation",
             "send_media_group", "send_message"}

    def __init__(self, bot, chat_id: int, mid: int):
        self._bot, self._chat, self._mid = bot, chat_id, mid

    def __getattr__(self, name):
        fn = getattr(self._bot, name)
        if name not in self._WRAP:
            return fn

        async def call(*a, **k):
            target = a[0] if a else k.get("chat_id")
            if target == self._chat:
                k.setdefault("reply_parameters",
                             ReplyParameters(message_id=self._mid, allow_sending_without_reply=True))
            return await fn(*a, **k)
        return call


class _ReplyCtx:
    def __init__(self, ctx, chat_id: int, mid: int):
        self._ctx = ctx
        self.bot = _ReplyBot(ctx.bot, chat_id, mid)

    def __getattr__(self, name):
        return getattr(self._ctx, name)


async def on_my_chat_member(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """The bot was added to / removed from a group."""
    ev = update.my_chat_member
    if not ev or ev.chat.type not in ("group", "supergroup"):
        return
    old, new = ev.old_chat_member.status, ev.new_chat_member.status
    gone = (ChatMemberStatus.LEFT, ChatMemberStatus.BANNED)
    if new in gone:
        await db_del(f"groups/{ev.chat.id}")
        return
    if old in gone and new in (ChatMemberStatus.MEMBER, ChatMemberStatus.ADMINISTRATOR):
        await db_put(f"groups/{ev.chat.id}", {"title": clip(ev.chat.title or "", 60), "ts": int(time.time())})
        if CFG.get("groups_on", True):
            lang = CFG.get("default_lang", "ku")
            try:
                await ctx.bot.send_message(ev.chat.id, tx(lang if lang in L else "ku", "grp_welcome"))
            except TelegramError:
                pass


async def display_name(uid: int) -> str:
    ud = await db_get(f"users/{uid}")
    if isinstance(ud, dict):
        name = esc(clip(ud.get("name") or str(uid), 24))
        return f"{name} (@{esc(ud['user'])})" if ud.get("user") else f"{name} [{uid}]"
    return str(uid)


# ══════════════════════════════════════════════════════════════════════════════
# 5 · TIKTOK PROVIDERS
# ══════════════════════════════════════════════════════════════════════════════
_URL_RE = re.compile(
    r"(?<![\w@.\-])(?:https?://)?(?:[a-z0-9\-]+\.)*tiktok\.com/[^\s<>\"']+", re.I
)


def extract_url(text: str) -> str | None:
    """Pull the first TikTok URL out of arbitrary text (people paste 'Look at this <link>')."""
    m = _URL_RE.search(text or "")
    if not m:
        return None
    u = m.group(0).rstrip(".,;:!?)]}>»«’”،؟")
    return u if u.lower().startswith("http") else "https://" + u


def abs_url(u, base: str = "") -> str:
    u = (u or "").strip() if isinstance(u, str) else ""
    if not u:
        return ""
    if u.startswith("//"):
        return "https:" + u
    if u.startswith("/") and base:
        return base + u
    return u if u.lower().startswith("http") else ""


def _to_int(v) -> int:
    try:
        return int(v)
    except (TypeError, ValueError):
        return 0


def _media_key(vid: str, url: str) -> str:
    vid = str(vid or "")
    return vid if vid.isdigit() and len(vid) <= 24 else hashlib.md5(url.encode()).hexdigest()[:14]


def parse_tikwm(d: dict, src: str) -> dict:
    base = "https://www.tikwm.com"
    def _cands(order: tuple) -> list:
        out: list = []
        for key, skey in order:
            u = abs_url(d.get(key), base)
            if u and u not in [c[0] for c in out]:
                out.append((u, _to_int(d.get(skey))))
        return out

    cands    = _cands((("hdplay", "hd_size"), ("play", "size"), ("wmplay", "wm_size")))    # HD first
    cands_sd = _cands((("play", "size"), ("hdplay", "hd_size"), ("wmplay", "wm_size")))    # standard first
    mi = d.get("music_info") if isinstance(d.get("music_info"), dict) else {}
    au = d.get("author") if isinstance(d.get("author"), dict) else {}
    return {
        "key":      _media_key(d.get("id"), src),
        "src":      src,
        "creator":  au.get("nickname") or au.get("unique_id") or "TikTok",
        "title":    d.get("title") or "",
        "cover":    abs_url(d.get("cover"), base),
        "duration": _to_int(d.get("duration")),
        "videos":   cands,
        "videos_sd": cands_sd,
        "audio":    abs_url(d.get("music") or mi.get("play"), base),
        "a_title":  mi.get("title") or "",
        "a_author": mi.get("author") or au.get("nickname") or "TikTok",
        "images":   [abs_url(i, base) for i in (d.get("images") or []) if isinstance(i, str) and abs_url(i, base)],
        "views":    _to_int(d.get("play_count")),
        "likes":    _to_int(d.get("digg_count")),
        "comments": _to_int(d.get("comment_count")),
        "shares":   _to_int(d.get("share_count")),
    }


def parse_hyper(d: dict, src: str) -> dict:
    det   = d.get("details") or {}
    stats = det.get("stats") or {}
    vurl  = abs_url((det.get("video") or {}).get("play"))
    return {
        "key":      _media_key("", src),
        "src":      src,
        "creator":  d.get("creator") or "TikTok",
        "title":    det.get("title") or "",
        "cover":    abs_url((det.get("cover") or {}).get("cover")),
        "duration": 0,
        "videos":   [(vurl, 0)] if vurl else [],
        "audio":    abs_url((det.get("audio") or {}).get("play")),
        "a_title":  "",
        "a_author": d.get("creator") or "TikTok",
        "images":   [i for i in (det.get("images") or []) if isinstance(i, str) and i.startswith("http")],
        "views":    _to_int(stats.get("views")),
        "likes":    _to_int(stats.get("likes")),
        "comments": _to_int(stats.get("comments")),
        "shares":   _to_int(stats.get("shares")),
    }


async def _via_tikwm(url: str) -> dict | None:
    t = min(int(CFG.get("api_timeout", 40)), 20)
    for attempt in range(3):
        try:
            r = await http().post("https://www.tikwm.com/api/", data={"url": url, "hd": 1}, timeout=t)
            j = r.json()
        except Exception as e:
            log.warning("tikwm attempt %s failed: %s", attempt + 1, e)
            await asyncio.sleep(0.8)
            continue
        if j.get("code") == 0 and isinstance(j.get("data"), dict):
            return parse_tikwm(j["data"], url)
        msg = str(j.get("msg", "")).lower()
        if "limit" in msg or "second" in msg:          # free tier: 1 request / second
            await asyncio.sleep(1.3)
            continue
        log.info("tikwm rejected %s: %s", url, msg)
        return None
    return None


async def _via_hyper(url: str) -> dict | None:
    try:
        r = await http().get("https://www.api.hyper-bd.site/Tiktok/", params={"url": url},
                             timeout=min(int(CFG.get("api_timeout", 40)), 20))
        j = r.json()
        if r.status_code == 200 and j.get("ok"):
            return parse_hyper(j.get("data") or {}, url)
    except Exception as e:
        log.warning("hyper failed: %s", e)
    return None


async def fetch_tiktok(url: str) -> dict | None:
    """Try the configured provider(s); returns a normalised media dict or None."""
    active = CFG.get("active_api", "auto")
    for name, fn in (("tikwm", _via_tikwm), ("hyper", _via_hyper)):
        if active in ("auto", name):
            m = await fn(url)
            if m and (m["videos"] or m["images"] or m["audio"]):
                return m
    return None


# ── profile picture ───────────────────────────────────────────────────────────
_USERNAME_RE = re.compile(r"^@?([\w.]{1,24})$")


def extract_username(text: str) -> str | None:
    """Pull a TikTok @handle out of a bare '@user', a profile link, or plain text."""
    t = (text or "").strip()
    m = _USERNAME_RE.match(t)
    if m:
        return m.group(1)
    m = re.search(r"tiktok\.com/@([\w.]{1,24})", t, re.I)
    return m.group(1) if m else None


async def _avatar_via_tikwm(username: str) -> dict | None:
    t = min(int(CFG.get("api_timeout", 40)), 20)
    try:
        r = await http().get("https://www.tikwm.com/api/user/info",
                             params={"unique_id": f"@{username}"}, timeout=t)
        j = r.json()
    except Exception as e:
        log.warning("tikwm avatar failed: %s", e)
        return None
    if j.get("code") != 0 or not isinstance(j.get("data"), dict):
        return None
    u = (j["data"].get("user") or {})
    if not u:
        return None
    if u.get("privateAccount"):
        return {"private": True, "user": u.get("uniqueId") or username}
    pic = abs_url(u.get("avatarLarger") or u.get("avatarMedium") or u.get("avatarThumb"), "https://www.tikwm.com")
    if not pic:
        return None
    return {"private": False, "user": u.get("uniqueId") or username, "pic": pic,
            "full_name": u.get("nickname") or ""}


async def _avatar_via_scrape(username: str) -> dict | None:
    try:
        r = await http().get(f"https://www.tiktok.com/@{username}",
                             headers={"User-Agent": "facebookexternalhit/1.1",
                                      "Accept-Language": "en-US,en;q=0.9"},
                             timeout=min(int(CFG.get("api_timeout", 40)), 20))
        if r.status_code != 200:
            return None
        m = re.search(r'<meta property="og:image" content="([^"]+)"', r.text)
        if not m:
            return None
        return {"private": False, "user": username, "pic": html.unescape(m.group(1)), "full_name": ""}
    except Exception as e:
        log.warning("tiktok avatar scrape failed: %s", e)
        return None


async def fetch_avatar(username: str) -> dict | None:
    """→ {'private': True, 'user': ...}  or  {'private': False, 'user','pic','full_name'}  or None."""
    for fn in (_avatar_via_tikwm, _avatar_via_scrape):
        r = await fn(username)
        if r:
            return r
    return None


# ── profile hub (info card) + latest videos ───────────────────────────────────
def _stat(st, *keys):
    """First present numeric stat among `keys` (None when the provider doesn't give it)."""
    if isinstance(st, dict):
        for k in keys:
            if st.get(k) not in (None, ""):
                return _to_int(st[k])
    return None


async def _profile_via_tikwm(username: str) -> dict | None:
    t = min(int(CFG.get("api_timeout", 40)), 20)
    try:
        r = await http().get("https://www.tikwm.com/api/user/info",
                             params={"unique_id": f"@{username}"}, timeout=t)
        j = r.json()
    except Exception as e:
        log.warning("tikwm profile failed: %s", e)
        return None
    data = j.get("data") if j.get("code") == 0 else None
    u = data.get("user") if isinstance(data, dict) else None
    if not isinstance(u, dict) or not u:
        return None
    handle = u.get("uniqueId") or username
    if u.get("privateAccount"):
        return {"private": True, "user": handle}
    st = data.get("stats") or data.get("statsV2") or {}
    return {
        "private": False, "user": handle, "name": u.get("nickname") or "",
        "bio": (u.get("signature") or "").strip(), "verified": bool(u.get("verified")),
        "pic": abs_url(u.get("avatarLarger") or u.get("avatarMedium") or u.get("avatarThumb"),
                       "https://www.tikwm.com"),
        "followers": _stat(st, "followerCount"), "following": _stat(st, "followingCount"),
        "likes": _stat(st, "heartCount", "heart"), "videos": _stat(st, "videoCount"),
    }


async def fetch_profile(username: str) -> dict | None:
    """Card data → {'private': True, 'user'} | full dict | picture-only fallback | None."""
    p = await _profile_via_tikwm(username)
    if p:
        return p
    r = await _avatar_via_scrape(username)
    if r:
        return {"private": False, "user": username, "name": "", "bio": "", "verified": False,
                "pic": r.get("pic", ""), "followers": None, "following": None, "likes": None, "videos": None}
    return None


def profile_card(lang: str, p: dict) -> str:
    rows = [f"{tx(lang, label)}: <b>{fmt_num(p[key])}</b>"
            for key, label in (("followers", "pf_followers"), ("following", "pf_following"),
                               ("likes", "pf_likes"), ("videos", "pf_videos"))
            if p.get(key) is not None]
    stats = "\n<blockquote>" + "\n".join(rows) + "</blockquote>" if rows else ""
    bio = f"\n\n📝 <i>{esc(clip(p['bio'], 220))}</i>" if p.get("bio") else ""
    return tx(lang, "profile_card", name=esc(clip(p.get("name") or p["user"], 60)),
              badge="✔️" if p.get("verified") else "", user=esc(p["user"]), stats=stats, bio=bio,
              bot=esc(BOT_USERNAME))


def profile_kb(lang: str, user: str, followed: bool = False) -> Kb:
    rows = []
    if user.isascii() and len(user) <= 24:            # callback_data is limited to 64 bytes
        rows.append([Btn(tx(lang, "b_story"), callback_data=f"pf_s_{user}"),
                     Btn(tx(lang, "pf_b_vids"), callback_data=f"pf_v_{user}")])
        rows.append([Btn(tx(lang, "pf_b_file"), callback_data=f"pf_f_{user}"),
                     Btn(tx(lang, "pf_b_open"), url=f"https://www.tiktok.com/@{user}")])
        if _USER_RE.fullmatch(user):
            rows.append([Btn(tx(lang, "fw_b_on" if followed else "fw_b_off"), callback_data=f"fw_{user}")])
    rows.append([Btn(tx(lang, "b_delete"), callback_data="close")])
    return Kb(rows)


async def fetch_latest(username: str, n: int) -> list | None:
    """Newest `n` VIDEO posts as normalised media dicts · [] = none · None = provider failure."""
    t = min(int(CFG.get("api_timeout", 40)), 20)
    j = None
    attempts = [("get", {"params": {"unique_id": f"@{username}", "count": 30, "cursor": 0}}),
                ("get", {"params": {"unique_id": f"@{username}", "count": 30, "cursor": 0}}),
                ("post", {"data": {"unique_id": f"@{username}", "count": 30, "cursor": 0}}),
                ("get", {"params": {"unique_id": username, "count": 10, "cursor": 0}})]
    for i, (meth, kw) in enumerate(attempts):
        if i:
            await asyncio.sleep(1.4)                   # provider allows ~1 request / second
        try:
            r = await getattr(http(), meth)("https://www.tikwm.com/api/user/posts", timeout=t, **kw)
            j = r.json()
        except Exception as e:                         # noqa: BLE001
            log.info("tikwm posts %s failed: %s", meth, e)
            j = None
            continue
        if isinstance(j, dict) and j.get("code") == 0 and isinstance(j.get("data"), dict):
            break
        log.info("tikwm posts %s → code=%s msg=%s", meth,
                 j.get("code") if isinstance(j, dict) else None,
                 j.get("msg") if isinstance(j, dict) else None)
    if not isinstance(j, dict) or j.get("code") != 0 or not isinstance(j.get("data"), dict):
        return await _latest_via_ytdlp(username, n)    # tikwm blocks this server (403)
    vids = [d for d in (j["data"].get("videos") or []) if isinstance(d, dict)]
    vids.sort(key=lambda d: _to_int(d.get("create_time") or d.get("createTime")), reverse=True)  # pinned posts lead otherwise
    out = []
    for d in vids:
        d = dict(d)
        d.setdefault("id", d.get("video_id"))
        if d.get("images"):
            continue                                   # photo post: its `play` link is only the music
        m = parse_tikwm(d, f"https://www.tiktok.com/@{username}/video/{d.get('id')}")
        if m["videos"]:
            out.append(m)
        if len(out) >= n:
            break
    return out


def _latest_ytdlp_sync(username: str, n: int) -> list | None:
    """Newest videos via yt-dlp (tikwm 403s this server). Blocking — run in a thread."""
    try:
        from yt_dlp import YoutubeDL
    except Exception:                                                      # noqa: BLE001
        return None
    base = {"quiet": True, "no_warnings": True, "socket_timeout": 15, "retries": 1}
    try:
        with YoutubeDL({**base, "extract_flat": True, "playlistend": n}) as ydl:
            info = ydl.extract_info(f"https://www.tiktok.com/@{username}", download=False)
    except Exception as e:                                                 # noqa: BLE001
        log.info("ytdlp latest %s failed: %s", username, e)
        return None
    entries = [e for e in (info.get("entries") or []) if isinstance(e, dict) and e.get("id")]
    if not entries:
        return []
    out = []
    for e in entries[:n]:
        vid = str(e["id"])
        src = f"https://www.tiktok.com/@{username}/video/{vid}"
        try:
            with YoutubeDL(base) as ydl:
                v = ydl.extract_info(src, download=False)
        except Exception as ex:                                            # noqa: BLE001
            log.info("ytdlp video %s failed: %s", vid, ex)
            continue
        cands = []
        for f in v.get("formats") or []:
            u = f.get("url") or ""
            if not u.startswith("http") or f.get("vcodec") in (None, "none"):
                continue
            size = _to_int(f.get("filesize") or f.get("filesize_approx"))
            cands.append((-(f.get("height") or 0), u, size))
        if not cands and (v.get("url") or "").startswith("http"):
            cands = [(0, v["url"], 0)]
        if not cands:
            continue
        cands.sort()
        seen, uniq = set(), []
        for _h, u, size in cands:
            if u not in seen:
                seen.add(u)
                uniq.append((u, size))
        out.append({
            "key": _media_key(vid, src), "src": src,
            "creator": v.get("uploader") or username,
            "title": v.get("title") or e.get("title") or "",
            "cover": v.get("thumbnail") or "",
            "duration": _to_int(v.get("duration")),
            "videos": uniq, "videos_sd": list(reversed(uniq)),
            "audio": "", "a_title": "", "a_author": v.get("uploader") or username,
            "images": [],
            "views": _to_int(v.get("view_count")), "likes": _to_int(v.get("like_count")),
            "comments": _to_int(v.get("comment_count")), "shares": _to_int(v.get("repost_count")),
        })
    return out


async def _latest_via_ytdlp(username: str, n: int) -> list | None:
    try:
        return await asyncio.wait_for(asyncio.to_thread(_latest_ytdlp_sync, username, n), 45)
    except Exception as e:                                                 # noqa: BLE001
        log.info("ytdlp latest timeout %s: %s", username, e)
        return None


# ── discover: keyword search + country trending ───────────────────────────────
DISC_REGIONS = (("🇮🇶", "IQ"), ("🇸🇦", "SA"), ("🇦🇪", "AE"), ("🇹🇷", "TR"), ("🇺🇸", "US"), ("🇬🇧", "GB"))
DISC_PAGE = 10
_DISC_ERR = {"msg": ""}
# (label per language, search keywords)
_KURD_ANY = re.compile(r"[ڕڵۆێۊ]|کورد|kurd|erbil|hewler|hawler|duhok|dohuk|slemani|sulaym|هەولێر|سلێمانی|دهۆک|کەرکووک|kirkuk|zakho|زاخۆ", re.I)
KURD_TOPICS = (
    ({"ku": "🏔 هەموو ڤیدیۆی کوردی", "en": "🏔 All Kurdish videos", "ar": "🏔 كل الفيديوهات الكردية"}, r""),
    ({"ku": "🎤 گۆرانی", "en": "🎤 Songs", "ar": "🎤 أغاني"}, r"گۆرانی|گورانی|ستران|song|music|singer|ئاواز|دەنگ"),
    ({"ku": "😂 کۆمیدی", "en": "😂 Comedy", "ar": "😂 كوميديا"}, r"کۆمیدی|پێکەنین|comedy|funny|😂|🤣|گاڵتە"),
    ({"ku": "💃 هەڵپەڕکێ", "en": "💃 Dance", "ar": "💃 رقص"}, r"هەڵپەڕکێ|هەلپەرکێ|halparke|govend|dance|dabke|💃"),
    ({"ku": "🏙 هەولێر", "en": "🏙 Erbil", "ar": "🏙 أربيل"}, r"هەولێر|erbil|hewler|hawler"),
    ({"ku": "🏙 سلێمانی", "en": "🏙 Sulaymaniyah", "ar": "🏙 السليمانية"}, r"سلێمانی|slemani|sulaym"),
    ({"ku": "🏙 دهۆک", "en": "🏙 Duhok", "ar": "🏙 دهوك"}, r"دهۆک|duhok|dohuk|zakho|زاخۆ"),
    ({"ku": "🌄 سروشت", "en": "🌄 Nature", "ar": "🌄 طبيعة"}, r"سروشت|nature|چیا|کێو|mountain|🌄|🏔|⛰"),
)


async def fetch_discover(kind: str, q: str = "", region: str = "US", cursor: int = 0):
    """→ (items | None, next_cursor). Items: {'url','title','creator','views','likes'}; None = provider failure."""
    t = 10
    ckey = "dq_" + hashlib.md5(f"{q.lower()}|{cursor}".encode()).hexdigest()[:14]
    if kind == "search":
        hit = await session_get(ckey)
        if hit and time.time() - hit.get("_ts", 0) < 600 and hit.get("items"):
            return _as_list(hit["items"]), _to_int(hit.get("next"))
        base = "https://www.tikwm.com/api/feed/search"
        p = {"keywords": q, "count": DISC_PAGE, "cursor": cursor, "web": 1, "hd": 1}
        attempts = [("post", {"data": p}), ("get", {"params": p}), ("post", {"params": p})]
    else:
        base = "https://www.tikwm.com/api/feed/list"
        attempts = [("get", {"params": {"region": region, "count": DISC_PAGE}})]
    j = None
    for n, (meth, kw) in enumerate(attempts):
        for retry in (0, 1):
            try:
                r = await getattr(http(), meth)(base, timeout=t, **kw)
                j = r.json()
            except Exception as e:
                log.info("discover %s failed: %s", meth, e)
                j = None
                break
            msg_ = str(j.get("msg") or "").lower() if isinstance(j, dict) else ""
            if isinstance(j, dict) and j.get("code") != 0 and "limit" in msg_ and not retry:
                await asyncio.sleep(1.3)                # provider allows ~1 request / second
                continue
            break
        ok = isinstance(j, dict) and j.get("code") == 0 and (
            isinstance(j.get("data"), list) or (isinstance(j.get("data"), dict) and j["data"].get("videos")))
        if ok:
            break
        log.info("discover %s %s → code=%s msg=%s", kind, meth, (j or {}).get("code") if isinstance(j, dict) else None,
                 (j or {}).get("msg") if isinstance(j, dict) else None)
        if n + 1 < len(attempts):
            await asyncio.sleep(1.2)
    if not isinstance(j, dict) or j.get("code") != 0:
        _DISC_ERR["msg"] = f"{kind}: code={j.get('code') if isinstance(j, dict) else None} msg={j.get('msg') if isinstance(j, dict) else 'no/invalid response'}"
        if kind == "search":                               # last resort: hashtag (challenge) videos
            items = await _fetch_challenge(q, t)
            if items:
                return items, 0
        return None, 0
    data = j.get("data")
    vids = data if isinstance(data, list) else (data.get("videos") if isinstance(data, dict) else None)
    if not isinstance(vids, list):
        return None, 0
    items = []
    for d in vids:
        if not isinstance(d, dict):
            continue
        au = d.get("author") if isinstance(d.get("author"), dict) else {}
        user, vid = au.get("unique_id") or au.get("uniqueId"), d.get("video_id") or d.get("id")
        if not user or not vid:
            continue
        items.append({"url": f"https://www.tiktok.com/@{user}/video/{vid}", "title": d.get("title") or "",
                      "creator": au.get("nickname") or user, "views": _to_int(d.get("play_count")),
                      "likes": _to_int(d.get("digg_count"))})
    nxt = _to_int(data.get("cursor")) if isinstance(data, dict) else 0
    if kind == "search" and items:
        await session_save(ckey, {"items": items, "next": nxt})
    return items, nxt


def _disc_items(vids) -> list:
    items = []
    for d in vids or []:
        if not isinstance(d, dict):
            continue
        au = d.get("author") if isinstance(d.get("author"), dict) else {}
        user, vid = au.get("unique_id") or au.get("uniqueId"), d.get("video_id") or d.get("id")
        if user and vid:
            items.append({"url": f"https://www.tiktok.com/@{user}/video/{vid}", "title": d.get("title") or "",
                          "creator": au.get("nickname") or user, "views": _to_int(d.get("play_count")),
                          "likes": _to_int(d.get("digg_count"))})
    return items


async def _fetch_challenge(q: str, t: int) -> list:
    """Hashtag fallback: find the #tag matching the keyword, return its videos."""
    try:
        r = await http().post("https://www.tikwm.com/api/challenge/search", data={"keywords": q, "count": 1, "cursor": 0}, timeout=t)
        d = (r.json() or {}).get("data") or {}
        lst = d.get("challenge_list") or d.get("challenges") or (d if isinstance(d, list) else [])
        cid = (lst[0].get("id") or lst[0].get("cid")) if lst and isinstance(lst[0], dict) else None
        if not cid:
            return []
        await asyncio.sleep(1.2)
        r = await http().get("https://www.tikwm.com/api/challenge/posts", params={"challenge_id": cid, "count": DISC_PAGE, "cursor": 0}, timeout=t)
        d = (r.json() or {}).get("data")
        return _disc_items(d if isinstance(d, list) else (d or {}).get("videos"))[:DISC_PAGE]
    except Exception as e:
        log.info("challenge fallback failed: %s", e)
        return []


KURD_POOL_FRESH = 600      # seconds a cached pool is served without touching the provider
KURD_POOL_MAX = 150


def _as_list(x) -> list:
    if isinstance(x, dict):                           # Firebase may hand a list back as {"0":…, "1":…}
        x = [x[k] for k in sorted(x, key=lambda k: int(k) if str(k).isdigit() else 0)]
    return [i for i in (x or []) if isinstance(i, dict)]


async def fetch_kurdish(topic: int, budget: float = 22.0) -> list | None:
    """Kurdish videos from the IQ trending feed (keeps Kurdish letters / words). The pool is cached and
    SHARED by all users, so most taps answer instantly; a refresh is time-boxed to `budget` seconds."""
    t0 = time.monotonic()
    cached = await session_get("kurd_pool") or {}
    pool = _as_list(cached.get("items"))
    fresh = time.time() - cached.get("_ts", 0) < KURD_POOL_FRESH and len(pool) >= DISC_PAGE
    ok = bool(pool)
    if not fresh:
        seen = {it.get("url") for it in pool}
        new, calls = 0, 0
        while time.monotonic() - t0 < budget and calls < 6 and new < 40:
            if calls:
                await asyncio.sleep(1.05)             # provider allows ~1 request / second
            calls += 1
            try:
                r = await http().get("https://www.tikwm.com/api/feed/list", params={"region": "IQ", "count": 20}, timeout=8)
                j = r.json()
            except Exception as e:
                log.info("kurdish feed failed: %s", e)
                continue
            if isinstance(j, dict) and j.get("code") == 0:
                ok = True
                d = j.get("data")
                for it in _disc_items(d if isinstance(d, list) else (d or {}).get("videos")):
                    if it["url"] not in seen and _KURD_ANY.search(f"{it['title']} {it['creator']}"):
                        seen.add(it["url"]); pool.insert(0, it); new += 1
        if new or not cached:
            pool = pool[:KURD_POOL_MAX]
            await session_save("kurd_pool", {"items": pool})
    if not ok:
        return None
    pat = KURD_TOPICS[topic][1] if 0 <= topic < len(KURD_TOPICS) else ""
    if pat:
        rx = re.compile(pat, re.I)
        pool = sorted(pool, key=lambda it: 0 if rx.search(f"{it['title']} {it['creator']}") else 1)
    return pool[:DISC_PAGE]


def disc_menu_view(lang: str) -> tuple[str, Kb]:
    rows = [[Btn(tx(lang, "b_disc_search"), callback_data="disc_search")]]
    flags = [Btn(f"{f} {c}", callback_data=f"disc_t_{c}") for f, c in DISC_REGIONS]
    rows += [flags[i:i + 3] for i in range(0, len(flags), 3)]
    rows.append([Btn(tx(lang, "b_disc_kurd"), callback_data="disc_kurd")])
    rows.append(back_row(lang))
    return tx(lang, "disc_title"), Kb(rows)


def kurd_menu_view(lang: str) -> tuple[str, Kb]:
    btns = [Btn(lbl.get(lang) or lbl["en"], callback_data=f"disc_k_{i}") for i, (lbl, _) in enumerate(KURD_TOPICS)]
    rows = [btns[i:i + 2] for i in range(0, len(btns), 2)]
    rows.append([Btn(tx(lang, "b_disc_search"), callback_data="disc_search")])
    rows.append(back_row(lang, "ask_disc"))
    return tx(lang, "disc_kurd_title"), Kb(rows)


def disc_kb(lang: str, tok: str, n: int, more: bool) -> Kb:
    nums = [Btn(str(i + 1), callback_data=f"dv_{tok}_{i}") for i in range(n)]
    rows = [nums[i:i + 5] for i in range(0, len(nums), 5)]
    tail = []
    if more:
        tail.append(Btn(tx(lang, "b_disc_more"), callback_data="disc_p"))
    tail.append(Btn(tx(lang, "b_disc_new"), callback_data="disc_search"))
    rows.append(tail)
    rows.append([Btn(tx(lang, "b_delete"), callback_data="close")])
    return Kb(rows)


async def process_discover(update: Update, ctx, lang: str, kind: str, q: str = "", region: str = "US",
                           cursor: int = 0) -> None:
    msg, uid = update.effective_message, update.effective_user.id
    if not await gate_message(update, ctx, uid, lang):
        return
    status = await msg.reply_text(tx(lang, "st_disc", bar=bar(2)))
    try:
        try:
            if kind == "kurd":
                ti = int(q) if q.isdigit() and int(q) < len(KURD_TOPICS) else 0
                items, nxt = await asyncio.wait_for(fetch_kurdish(ti), 40), 0
            else:
                items, nxt = await asyncio.wait_for(fetch_discover(kind, q, region, cursor), 40)
        except asyncio.TimeoutError:                        # never leave the "searching…" bar hanging
            items, nxt = None, 0
            _DISC_ERR["msg"] = f"{kind}: timeout"
        if items is None:
            note = f"\n\n<code>{esc(_DISC_ERR['msg'][:160])}</code>" if is_admin(uid) and _DISC_ERR["msg"] else ""
            return await safe_edit(status, tx(lang, "disc_fail") + note)
        if not items:
            return await safe_edit(status, tx(lang, "disc_none"))
        tok = os.urandom(2).hex()
        await session_save(f"disc_{uid}", {"tok": tok, "kind": kind, "q": q, "region": region,
                                           "cursor": nxt, "items": items})
        if kind == "kurd":
            lbl = KURD_TOPICS[ti][0]
            head = f"<b>{lbl.get(lang) or lbl['en']}</b>"
        elif kind == "search":
            head = tx(lang, "disc_res_search", q=esc(clip(q, 40)))
        else:
            head = tx(lang, "disc_res_trend", region=esc(region))
        lines = [f"<b>{i + 1}.</b> {esc(clip(it['title'] or it['creator'], 55))}\n"
                 f"      👤 {esc(clip(it['creator'], 24))} · ▶️ {fmt_num(it['views'])} · ❤️ {fmt_num(it['likes'])}"
                 for i, it in enumerate(items)]
        text = head + "\n\n" + "\n".join(lines) + "\n\n" + tx(lang, "disc_pick")
        await safe_edit(status, text, disc_kb(lang, tok, len(items), kind in ("trend", "kurd") or (kind == "search" and nxt > 0)))
    except Exception as e:                                              # noqa: BLE001
        await report_error(ctx, e, "process_discover")
        await safe_edit(status, tx(lang, "disc_fail"))


def _is_search_reply(msg) -> bool:
    """True when the user is replying to the bot's 'type a keyword' search prompt."""
    r = getattr(msg, "reply_to_message", None)
    if not r or not r.from_user or not r.from_user.is_bot or not r.text:
        return False
    heads = {plain(tx(l, "ask_search_prompt")).split("\n")[0] for l in L}
    return r.text.split("\n")[0].strip() in heads


# ── secret stories ────────────────────────────────────────────────────────────
def _first_url(v, base: str = "") -> str:
    """Find the first http(s) URL inside a str / dict / list (providers differ a lot)."""
    if isinstance(v, str):
        return abs_url(v, base)
    if isinstance(v, dict):
        for k in ("url", "play", "play_addr", "playAddr", "download_addr", "downloadAddr", "url_list", "src"):
            if k in v:
                r = _first_url(v[k], base)
                if r:
                    return r
        return ""
    if isinstance(v, list):
        for x in v:
            r = _first_url(x, base)
            if r:
                return r
    return ""


def _all_urls(v, base: str = "") -> list:
    """Every image URL in a str / dict / list (a photo story can hold several pictures)."""
    if isinstance(v, str):
        u = abs_url(v, base)
        return [u] if u else []
    if isinstance(v, list):
        return [u for u in (_first_url(x, base) for x in v) if u]
    if isinstance(v, dict):
        u = _first_url(v, base)
        return [u] if u else []
    return []


def _story_list(data) -> list:
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for k in ("stories", "story", "storyItems", "list", "items", "itemList", "videos", "data"):
            v = data.get(k)
            if isinstance(v, (list, dict)):
                r = _story_list(v)
                if r:
                    return r
    return []


def parse_story_items(data, base: str = "") -> list:
    """Normalise whatever a provider returns → [{'type','url','cover','ts','dur'}]."""
    out = []
    raw = _story_list(data)
    for it in raw:
        if not isinstance(it, dict):
            continue
        vurl = ""
        for k in ("hdplay", "play", "playAddr", "video_url", "video", "downloadAddr", "download_addr"):
            vurl = _first_url(it.get(k), base)
            if vurl:
                break
        cover = ""
        for k in ("cover", "origin_cover", "originCover", "thumbnail", "dynamicCover"):
            cover = _first_url(it.get(k), base)
            if cover:
                break
        ts = _to_int(it.get("create_time") or it.get("createTime") or it.get("time") or it.get("timestamp"))
        dur = _to_int(it.get("duration"))
        # Photo story: its `play` link is only the background MUSIC, so pictures win over `play`.
        pics = (_all_urls(it.get("images"), base) or _all_urls(it.get("image"), base)
                or _all_urls(it.get("photos"), base) or _all_urls(it.get("photo"), base))
        if pics:
            for u in pics:
                out.append({"type": "photo", "url": u, "cover": u, "ts": ts, "dur": 0})
            continue
        if vurl:
            out.append({"type": "video", "url": vurl, "cover": cover, "ts": ts, "dur": dur})
            continue
        iurl = _first_url(it.get("images")) or _first_url(it.get("image")) or _first_url(it.get("photo")) or cover
        if iurl:
            out.append({"type": "photo", "url": iurl, "cover": iurl, "ts": ts, "dur": 0})
    seen, uniq = set(), []
    for x in out:
        if x["url"] not in seen:
            seen.add(x["url"]); uniq.append(x)
    uniq.sort(key=lambda x: x["ts"] or 0)           # oldest → newest, like the TikTok app
    if len(raw) != len(uniq):
        log.info("story parse: %s raw entries → %s usable items", len(raw), len(uniq))
    return uniq


def _page_meta(data) -> tuple:
    """(next_cursor, has_more) under whatever names the provider uses · has_more None = unknown."""
    d = data if isinstance(data, dict) else {}
    nxt = None
    for k in ("cursor", "next_cursor", "nextCursor", "max_cursor", "maxCursor"):
        if d.get(k) not in (None, "", 0, "0"):
            nxt = d[k]
            break
    more = None
    for k in ("hasMore", "has_more", "hasmore", "more"):
        if k in d:
            more = bool(d[k]) and str(d[k]).strip().lower() not in ("0", "false")
            break
    return nxt, more


async def _story_via_tikwm(username: str) -> list | None:
    """ALL active stories: the endpoint answers page by page (a page holds only a few stories)."""
    t = min(int(CFG.get("api_timeout", 40)), 20)
    t0 = time.monotonic()
    items, seen, cursor, reached = [], set(), None, False
    for page in range(STORY_PAGES):
        params = {"unique_id": f"@{username}", "count": 30}
        if cursor is not None:
            params["cursor"] = cursor
        j = None
        for _ in range(2):
            try:
                r = await http().get("https://www.tikwm.com/api/user/story", params=params, timeout=t)
                j = r.json()
            except Exception as e:
                log.info("tikwm story page %s failed: %s", page, e)
                j = None
                break
            if j.get("code") == 0:
                break
            if "limit" in str(j.get("msg", "")).lower():       # tikwm: ~1 request / second
                await asyncio.sleep(1.3)
                continue
            break
        if not j or j.get("code") != 0:
            break
        reached = True
        data = j.get("data")
        got = parse_story_items(data, "https://www.tikwm.com")
        new = [x for x in got if x["url"] not in seen]
        nxt, more = _page_meta(data)
        log.info("tikwm story page %s: %s items (%s new) next=%r more=%r keys=%s", page, len(got), len(new),
                 nxt, more, sorted(data)[:12] if isinstance(data, dict) else type(data).__name__)
        for x in new:
            seen.add(x["url"])
        items += new
        if not new or more is False or time.monotonic() - t0 > 14:
            break
        if nxt is None or nxt == cursor:
            nxt = len(items)                                   # no cursor given → offset-style probe
        cursor = nxt
        await asyncio.sleep(1.1)
    if not reached:
        return None
    items.sort(key=lambda x: x["ts"] or 0)                     # oldest → newest, like the app
    return items


def _shorten(o):
    if isinstance(o, str):
        return o if len(o) <= 70 else o[:67] + "…"
    if isinstance(o, dict):
        return {k: _shorten(v) for k, v in list(o.items())[:40]}
    if isinstance(o, list):
        return [_shorten(v) for v in o[:3]] + ([f"…+{len(o) - 3} more"] if len(o) > 3 else [])
    return o


async def story_debug(username: str) -> str:
    """Admin tool: the SHAPE of the provider's answer (keys, cursors, counts) — URLs are shortened."""
    out = [f"story debug @{username}"]
    cursor = None
    for page in range(3):
        params = {"unique_id": f"@{username}", "count": 30}
        if cursor is not None:
            params["cursor"] = cursor
        try:
            r = await http().get("https://www.tikwm.com/api/user/story", params=params, timeout=20)
            j = r.json()
        except Exception as e:
            out.append(f"\npage {page}: ERROR {e}")
            break
        data = j.get("data")
        out.append(f"\n── page {page}  params={params}\ncode={j.get('code')} msg={j.get('msg')!r}")
        if isinstance(data, dict):
            out.append("scalar fields: " + json.dumps(
                {k: _shorten(v) for k, v in data.items() if not isinstance(v, (list, dict))}, ensure_ascii=False))
            for k, v in data.items():
                if isinstance(v, (list, dict)):
                    out.append(f"{type(v).__name__} '{k}': {len(v)} entries")
        lst = _story_list(data)
        out.append(f"stories found: {len(lst)}")
        out.append("create_time values: " + ", ".join(
            str(_to_int(x.get("create_time") or x.get("createTime"))) for x in lst if isinstance(x, dict)))
        for n, it in enumerate(lst[:2]):
            out.append(f"item {n}: " + json.dumps(_shorten(it), ensure_ascii=False)[:1800])
        nxt, more = _page_meta(data)
        out.append(f"next_cursor={nxt!r} has_more={more!r} → parsed: "
                   f"{[(x['type'], x['ts']) for x in parse_story_items(data, 'https://www.tikwm.com')]}")
        if nxt is None:
            break
        cursor = nxt
        await asyncio.sleep(1.2)
    return "\n".join(out)


async def _story_via_custom(username: str) -> list | None:
    if not STORY_API_URL:
        return None
    try:
        headers = json.loads(STORY_API_HEADERS) if STORY_API_HEADERS else {}
        r = await http().get(STORY_API_URL.replace("{username}", username), headers=headers,
                             timeout=min(int(CFG.get("api_timeout", 40)), 20))
        return parse_story_items(r.json()) if r.status_code == 200 else None
    except Exception as e:
        log.info("custom story provider failed: %s", e)
        return None


async def fetch_story(username: str) -> list | None:
    """→ list of stories (maybe empty = none active) · None = every provider failed."""
    reached = False
    for fn in (_story_via_custom, _story_via_tikwm):
        res = await fn(username)
        if res:
            return res
        reached = reached or res == []
    return [] if reached else None


def story_when(ts: int) -> str:
    if not ts:
        return "—"
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


# ══════════════════════════════════════════════════════════════════════════════
# 6 · MEDIA: download bytes → upload to Telegram
# ══════════════════════════════════════════════════════════════════════════════
class TooBig(Exception):
    """File exceeds the limit Telegram allows bots to upload."""


async def download_bytes(url: str, max_bytes: int = TG_MAX_BYTES, timeout: float = 40.0) -> tuple[bytes, str] | None:
    """Stream `url` into memory. → (data, content_type) · None on failure · raises TooBig."""
    headers = {"User-Agent": UA, "Referer": "https://www.tiktok.com/", "Accept": "*/*"}

    async def _run():
        async with http().stream("GET", url, headers=headers,
                                 timeout=httpx.Timeout(timeout, connect=10.0)) as r:
            if r.status_code != 200:
                log.info("download %s → HTTP %s", url[:80], r.status_code)
                return None
            ctype = r.headers.get("content-type", "").lower()
            if ctype.startswith(("text/", "application/json")):
                return None
            cl = r.headers.get("content-length", "")
            if cl.isdigit() and int(cl) > max_bytes:
                raise TooBig
            buf = bytearray()
            async for chunk in r.aiter_bytes(65536):
                buf += chunk
                if len(buf) > max_bytes:
                    raise TooBig
            if cl.isdigit() and len(buf) != int(cl):   # cut off mid-download → junk, not a file
                log.info("download truncated %s: got %s of %s bytes", url[:80], len(buf), cl)
                return None
            return (bytes(buf), ctype) if len(buf) > 1024 else None

    try:
        return await asyncio.wait_for(_run(), timeout=timeout + 15)
    except TooBig:
        raise
    except Exception as e:
        log.info("download failed %s: %s", url[:80], e)
        return None


async def fetch_video(media: dict, quality: str = "hd") -> tuple[bytes | None, str | None]:
    """Try every candidate URL (HD first, or standard first when quality == "sd").
    → (bytes | None, direct_url_if_too_big | None)"""
    big = None
    cands = (media.get("videos_sd") or media["videos"]) if quality == "sd" else media["videos"]
    for url, size in cands:
        if size and size > TG_MAX_BYTES:
            big = big or url
            continue
        try:
            res = await download_bytes(url)
        except TooBig:
            big = big or url
            continue
        if res:
            kind = sniff_kind(res[0])
            if kind not in ("video", "unknown"):
                # a "video" URL that really serves audio / a picture → try the next candidate
                log.info("fetch_video: %s served %s, trying next candidate", url[:80], kind)
                continue
            if kind == "video" and not media_complete(res[0], kind):
                log.info("fetch_video: %s is truncated, trying next candidate", url[:80])
                continue
            return res[0], big
    return None, big


async def fetch_images(urls: list, limit: int) -> list:
    sem = asyncio.Semaphore(6)

    async def one(u):
        async with sem:
            try:
                return await download_bytes(u, max_bytes=20_000_000, timeout=25)
            except TooBig:
                return None

    got = await asyncio.gather(*(one(u) for u in urls[:limit]))
    out = []
    for g in got:
        if not g:
            continue
        if sniff_kind(g[0]) in ("audio", "video"):   # a "photo" URL that serves sound/video → drop it
            continue
        out.append(g)
    return out


def _ext(ctype: str, default: str) -> str:
    for needle, ext in (("jpeg", "jpg"), ("jpg", "jpg"), ("png", "png"), ("webp", "webp"),
                        ("mpeg", "mp3"), ("mp3", "mp3"), ("mp4", "mp4"), ("aac", "m4a"), ("m4a", "m4a")):
        if needle in ctype:
            return ext
    return default


def sniff_kind(data: bytes) -> str:
    """What the bytes REALLY are (a CDN link may hand back audio/other for a 'video' URL):
    jpg · png · webp · heic · video · audio · unknown."""
    h = data[:16]
    if h[:3] == b"\xff\xd8\xff":
        return "jpg"
    if h[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"
    if h[:4] == b"RIFF" and h[8:12] == b"WEBP":
        return "webp"
    if h[4:8] == b"ftyp":
        brand = h[8:12]
        if brand in (b"M4A ", b"M4B ", b"F4A "):
            return "audio"
        if brand[:3] == b"hei" or brand in (b"mif1", b"msf1"):
            return "heic"
        if _mp4_is_audio(data):      # "isom" container that only carries an audio track
            return "audio"
        return "video"
    if h[:4] == b"\x1aE\xdf\xa3":                       # webm / mkv
        return "video"
    if h[:3] == b"ID3" or (len(h) > 1 and h[0] == 0xFF and (h[1] & 0xE0) == 0xE0) or h[:4] == b"OggS":
        return "audio"
    return "unknown"


def _mp4_is_audio(data: bytes) -> bool:
    """True when an MP4 container holds an audio track but no video track
    (some CDNs serve the music as a `play` URL with an `isom` brand)."""
    head = data[:131072]
    if b"mp4a" not in head:
        return False
    return not any(box in head for box in (b"avc1", b"mp4v", b"hev1", b"hvc1", b"vp09", b"av01", b"encv"))


def sniff_audio_ext(data: bytes) -> str | None:
    """The real audio container: mp3 · m4a · ogg · None (not audio)."""
    if not data or sniff_kind(data) != "audio":
        return None
    if data[:4] == b"OggS":
        return "ogg"
    if data[4:8] == b"ftyp":
        return "m4a"
    return "mp3"


def audio_ext_for(data: bytes, ctype: str) -> str:
    """Filename extension for an audio download — from the bytes, never the header."""
    return sniff_audio_ext(data) or _ext(ctype or "", "mp3")


def media_complete(data: bytes, kind: str) -> bool:
    """True when the bytes look whole, not cut off mid-download. An MP4 video/audio
    needs its moov or mdat box; an MP3 needs real frames after any ID3 tag;
    anything else we cannot judge is passed through."""
    if not data or len(data) <= 1024:
        return False
    if kind == "video":
        if data[4:8] == b"ftyp":
            return b"moov" in data or b"mdat" in data
        return True                                    # webm / mkv: no cheap whole-file check
    if kind == "audio":
        if data[:4] == b"OggS":
            return True
        if data[4:8] == b"ftyp":
            return b"moov" in data or b"mdat" in data
        body = data
        if body[:3] == b"ID3" and len(body) > 10:      # skip the ID3v2 tag, then look for frames
            size = (body[6] << 21) | (body[7] << 14) | (body[8] << 7) | body[9]
            body = body[10 + size + (10 if body[5] & 0x10 else 0):]
        return len(body) > 2 and body[0] == 0xFF and (body[1] & 0xE0) == 0xE0
    return True


def sent_kind(sent) -> str:
    """What Telegram actually accepted: video · audio · photo · animation · document · ''."""
    if sent is None:
        return ""
    for attr, kind in (("video", "video"), ("audio", "audio"), ("photo", "photo"),
                       ("animation", "animation"), ("document", "document")):
        if getattr(sent, attr, None):
            return kind
    return ""


def safe_name(s: str, default: str = "tiktok") -> str:
    s = re.sub(r"[^\w\- ]+", "", s or "", flags=re.U).strip()[:40]
    return s or default


def build_caption(m: dict) -> str:
    title = esc(clip(m["title"], 200)) or "TikTok"
    stats = (f"👁 {fmt_num(m['views'])}\n❤️ {fmt_num(m['likes'])}\n"
             f"💬 {fmt_num(m['comments'])}\n🔁 {fmt_num(m['shares'])}")
    return (f"🎬 <b>{title}</b>\n👤 {esc(clip(m['creator'], 60))}\n\n"
            f"<blockquote>{stats}</blockquote>\n"
            f"⚡ <a href=\"https://t.me/{BOT_USERNAME}\">@{esc(BOT_USERNAME)}</a>")


def _valid_button_url(u: str) -> bool:
    return bool(u) and len(u) <= 500 and re.match(r"^https?://[^\s]+$", u) is not None


def result_kb(lang: str, m: dict, with_audio: bool, direct: str | None = None) -> Kb:
    rows = []
    top = []
    if with_audio and m.get("audio"):
        top.append(Btn(tx(lang, "b_audio"), callback_data=f"dl_audio_{m['key']}"))
    if _valid_button_url(m.get("src", "")):
        top.append(Btn(tx(lang, "b_orig"), url=m["src"]))
    if top:
        rows.append(top)
    if direct and _valid_button_url(direct):
        rows.append([Btn(tx(lang, "b_direct"), url=direct)])
    extra = []
    key = str(m.get("key") or "")
    if safe_key(key) and _valid_button_url(m.get("src", "")):
        if m.get("videos"):
            extra += [Btn(tx(lang, "b_gif"), callback_data=f"dl_gif_{key}"),
                      Btn(tx(lang, "b_sticker"), callback_data=f"dl_stk_{key}")]
        extra.append(Btn(tx(lang, "b_comments"), callback_data=f"dl_cmt_{key}"))
    if extra:
        rows.append(extra)
    last = [Btn(tx(lang, "b_delete"), callback_data="close")]
    if safe_key(key):
        last.insert(0, Btn(tx(lang, "b_fav"), callback_data=f"fav_{key}"))
    rows.append(last)
    return Kb(rows)


# ── Telegram uploaders (all have generous timeouts: uploads are slow) ────────
_UP = dict(read_timeout=120, write_timeout=120, connect_timeout=20, pool_timeout=20)


async def send_video_file(ctx, chat_id: int, m: dict, data: bytes, kb: Kb):
    """Upload a video; returns the sent Message (its file_id is cached by the caller).
    The bytes are sniffed first: a "video" URL that really serves audio is sent
    as audio, a picture as a photo — never as a broken .mp4."""
    kind = sniff_kind(data)
    if kind == "audio":
        s = {"a_title": m.get("title") or "TikTok", "a_author": m.get("creator") or "TikTok",
             "title": m.get("title") or "TikTok", "creator": m.get("creator") or "TikTok"}
        return await send_audio_file(ctx, chat_id, s, data, "", kb)
    if kind in ("jpg", "png", "webp"):
        try:
            return await ctx.bot.send_photo(
                chat_id, InputFile(data, filename=f"{safe_name(m['creator'])}_{m['key']}.{kind}"),
                caption=build_caption(m), reply_markup=kb, **_UP)
        except BadRequest:
            pass
    if kind == "heic":
        return await ctx.bot.send_document(
            chat_id, InputFile(data, filename=f"{safe_name(m['creator'])}_{m['key']}.heic"),
            caption=build_caption(m), reply_markup=kb, **_UP)
    name = f"{safe_name(m['creator'])}_{m['key']}.mp4"
    try:
        return await ctx.bot.send_video(
            chat_id, InputFile(data, filename=name), caption=build_caption(m),
            duration=m.get("duration") or None, supports_streaming=True, reply_markup=kb, **_UP,
        )
    except BadRequest as e:                       # e.g. codec/format rejected → send as a file
        log.info("send_video rejected (%s) → document fallback", e)
        return await ctx.bot.send_document(chat_id, InputFile(data, filename=name),
                                           caption=build_caption(m), reply_markup=kb, **_UP)


async def send_photo_album(ctx, chat_id: int, m: dict, files: list) -> int:
    """Send photos as albums of ≤10. Returns how many were delivered."""
    sent = 0
    cap = pe_text(noskin(build_caption(m)))
    for start in range(0, len(files), 10):
        chunk = files[start:start + 10]
        items = []
        for i, (data, ctype) in enumerate(chunk):
            _k = sniff_kind(data)
            _e = _k if _k in ("jpg", "png", "webp", "heic") else _ext(ctype, "jpg")
            f = InputFile(data, filename=f"{m['key']}_{start + i + 1}.{_e}")
            if start == 0 and i == 0:
                items.append(InputMediaPhoto(f, caption=cap, parse_mode=ParseMode.HTML))
            else:
                items.append(InputMediaPhoto(f))
        try:
            await ctx.bot.send_media_group(chat_id, items, **_UP)
            sent += len(chunk)
        except BadRequest as e:
            log.info("album rejected (%s) → one by one", e)
            for i, (data, ctype) in enumerate(chunk):
                _k = sniff_kind(data)
                _e = _k if _k in ("jpg", "png", "webp", "heic") else _ext(ctype, "jpg")
                fn = f"{m['key']}_{start + i + 1}.{_e}"
                kw = dict(caption=cap) if (start == 0 and i == 0) else {}
                try:
                    if len(data) <= TG_PHOTO_MAX:
                        await ctx.bot.send_photo(chat_id, InputFile(data, filename=fn), **kw, **_UP)
                    else:
                        raise BadRequest("photo too large")
                except BadRequest:
                    try:
                        await ctx.bot.send_document(chat_id, InputFile(data, filename=fn), **kw, **_UP)
                    except TelegramError as e2:
                        log.info("photo lost: %s", e2)
                        continue
                sent += 1
        if start + 10 < len(files):
            await asyncio.sleep(0.6)
    return sent


def audio_kb(lang: str) -> Kb:
    return Kb([[Btn(tx(lang, "b_aedit"), callback_data="aedit")],
               [Btn(tx(lang, "b_delete"), callback_data="close")]])


def aedit_menu_kb(lang: str) -> Kb:
    return Kb([[Btn(tx(lang, "b_aedit_title"), callback_data="aedit_t"),
                Btn(tx(lang, "b_aedit_perf"), callback_data="aedit_p")],
               [Btn(tx(lang, "b_aedit_cover"), callback_data="aedit_c")],
               [Btn(tx(lang, "b_aedit_back"), callback_data="aedit_x")]])


async def send_audio_file(ctx, chat_id: int, s: dict, data: bytes, ctype: str, kb: Kb | None = None):
    """Upload audio; the filename extension comes from the sniffed bytes (an MP3
    served as audio/mp4 used to arrive as a broken .mp4). A "video" in disguise
    is sent as video instead of failing as audio."""
    kind = sniff_kind(data)
    title = clip(s.get("a_title") or s.get("title") or "TikTok", 60)
    performer = clip(s.get("a_author") or s.get("creator") or "TikTok", 60)
    if kind == "video":
        m = {"key": "audio", "src": s.get("src") or "", "creator": performer, "title": title,
             "duration": 0, "views": 0, "likes": 0, "comments": 0, "shares": 0}
        return await send_video_file(ctx, chat_id, m, data, kb)
    ext = audio_ext_for(data, ctype)
    if kind in ("jpg", "png", "webp", "heic"):        # an "audio" URL that serves a picture → send the file, not junk audio
        fn = f"{safe_name(title, 'audio')}.{kind}"
        return await ctx.bot.send_document(chat_id, InputFile(data, filename=fn), reply_markup=kb, **_UP)
    if ext == "mp3":
        data = tag_mp3(data, title, performer)        # tag_mp3 is a no-op on non-MP3 bytes
    fn = f"{safe_name(title, 'audio')}.{ext}"
    try:
        return await ctx.bot.send_audio(chat_id, InputFile(data, filename=fn), title=title, performer=performer,
                                        caption=f"🎵 {bot_tag()}", reply_markup=kb, **_UP)
    except BadRequest:
        return await ctx.bot.send_document(chat_id, InputFile(data, filename=fn), reply_markup=kb, **_UP)


async def send_avatar_photo(ctx, chat_id: int, lang: str, username: str, data: bytes, ctype: str,
                            kb: Kb | None = None, caption: str | None = None) -> None:
    """Deliver a profile picture. HD avatars are usually a few hundred KB → send as photo,
    but fall back to a document if Telegram's photo pipeline rejects it (rare, large PNGs)."""
    _k = sniff_kind(data)
    ext = _k if _k in ("jpg", "png", "webp", "heic") else _ext(ctype, "jpg")
    fn = f"{safe_name(username, 'profile')}.{ext}"
    caption = caption or tx(lang, "avatar_caption", user=esc(username), bot=esc(BOT_USERNAME))
    try:
        if len(data) <= TG_PHOTO_MAX:
            await ctx.bot.send_photo(chat_id, InputFile(data, filename=fn), caption=caption,
                                     reply_markup=kb, **_UP)
        else:
            raise BadRequest("avatar too large for sendPhoto")
    except BadRequest:
        await ctx.bot.send_document(chat_id, InputFile(data, filename=fn), caption=caption,
                                    reply_markup=kb, **_UP)


# ══════════════════════════════════════════════════════════════════════════════
# 7 · UI BUILDERS + ACCESS GATES
# ══════════════════════════════════════════════════════════════════════════════
def plain(text: str) -> str:
    """Strip HTML → plain text (callback-query alerts don't support markup)."""
    return html.unescape(re.sub(r"<[^>]+>", "", text or ""))


def back_row(lang: str, to: str = "main_menu_render") -> list:
    return [Btn(tx(lang, "b_back"), callback_data=to)]


def cancel_row(lang: str, to: str = "panel_unified") -> list:
    return [Btn(tx(lang, "b_cancel"), callback_data=to)]


def status_word(lang: str, on: bool) -> str:
    return tx(lang, "on" if on else "off")


def menu_view(uid: int, lang: str, name: str) -> tuple[str, Kb]:
    wm = CFG.get("welcome_msg", "")
    badge = badge_of(uid)
    text = (wm.replace("{name}", esc(name)).replace("{badge}", badge) if wm
            else tx(lang, "welcome", name=esc(name), badge=badge))
    rows = [
        [Btn(tx(lang, "b_dl"), callback_data="ask_link"),
         Btn(tx(lang, "b_avatar"), callback_data="ask_avatar")],
        [Btn(tx(lang, "b_story"), callback_data="ask_story"),
         Btn(tx(lang, "b_disc"), callback_data="ask_disc")],
        [Btn(tx(lang, "b_mkstk"), callback_data="ask_sticker"),
         Btn(tx(lang, "b_ref"), callback_data="show_ref")],
        [Btn(tx(lang, "b_austudio"), callback_data="au_new")],
        [Btn(tx(lang, "b_hist"), callback_data="my_hist_0"),
         Btn(tx(lang, "b_favs"), callback_data="my_fav_0")],
        [Btn(tx(lang, "b_fwlist"), callback_data="fw_list"),
         Btn(tx(lang, "b_top"), callback_data="show_top")],
        [Btn(tx(lang, "b_profile"), callback_data="show_profile"),
         Btn(tx(lang, "b_vip"), callback_data="show_vip")],
        [Btn(tx(lang, "b_lang"), callback_data="show_settings"),
         Btn(tx(lang, "b_help"), callback_data="show_help")],
        [Btn(tx(lang, "b_channel"), url=CHANNEL_URL)],
    ]
    if is_admin(uid):
        rows.append([Btn(tx(lang, "b_panel"), callback_data="panel_unified")])
    return text, Kb(rows)


async def settings_view(uid: int, lang: str) -> tuple[str, Kb]:
    """Language + download quality."""
    q = await user_quality(uid)
    text = (f"{tx(lang, 'lang_title')}\n\n{tx(lang, 'lang_current', cur=LANG_NAMES.get(lang, '?'))}\n\n"
            f"{tx(lang, 'q_title')}\n{tx(lang, 'q_current', cur=tx(lang, 'q_' + q))}")
    qrow = [Btn(("✅ " if q == c else "") + tx(lang, "qb_" + c), callback_data=f"set_q_{c}") for c in QUALITIES]
    return text, Kb(lang_buttons("set_lang_") + [qrow, back_row(lang)])


def lang_buttons(prefix: str) -> list:
    return [[Btn(LANG_NAMES[c], callback_data=f"{prefix}{c}") for c in ("ku", "en", "ar")]]


async def check_join(uid: int, ctx) -> tuple[bool, list]:
    if not channels_list:
        return True, []
    missing = []
    for ch in channels_list:
        try:
            m = await ctx.bot.get_chat_member(ch, uid)
            if m.status in (ChatMemberStatus.LEFT, ChatMemberStatus.BANNED) or \
               (m.status == ChatMemberStatus.RESTRICTED and getattr(m, "is_member", True) is False):
                missing.append(ch)
        except TelegramError as e:      # bot not admin / channel gone → fail open, but log it
            log.warning("check_join(%s) failed: %s", ch, e)
    return not missing, missing


def join_view(lang: str, missing: list) -> tuple[str, Kb]:
    rows = [[Btn(f"📢 {ch}", url=f"https://t.me/{ch.lstrip('@')}")] for ch in missing]
    rows.append([Btn(tx(lang, "b_joined"), callback_data="check_join_btn")])
    return tx(lang, "force_join"), Kb(rows)


async def gate_message(update: Update, ctx, uid: int, lang: str) -> bool:
    """True → user may continue. Otherwise the right notice was already sent."""
    msg = update.effective_message
    if is_blocked(uid):
        await msg.reply_text(tx(lang, "blocked_msg"))
        return False
    if CFG.get("maintenance") and not is_admin(uid):
        await msg.reply_text(tx(lang, "maintenance_msg", dev=esc(DEV)))
        return False
    ok, missing = await check_join(uid, ctx)
    if not ok and not bypass_join(uid):
        text, kb = join_view(lang, missing)
        await msg.reply_text(text, reply_markup=kb)
        return False
    return True


async def safe_edit(message, text: str, kb: Kb | None = None) -> None:
    try:
        if getattr(message, "photo", None):                 # picture message → the text is its caption
            if len(plain(text)) <= 1000:
                await message.edit_caption(caption=text, reply_markup=kb)
            else:                                           # too long for a caption → replace by a text message
                await message.get_bot().send_message(message.chat_id, text, reply_markup=kb)
                try:
                    await message.delete()
                except TelegramError:
                    pass
            return
        await message.edit_text(text, reply_markup=kb)
    except BadRequest as e:
        if "not modified" not in str(e).lower():
            log.info("safe_edit: %s", e)
    except TelegramError as e:
        log.info("safe_edit: %s", e)


async def user_ids() -> list:
    """All user IDs via Firebase `shallow=true` (keys only, tiny payload)."""
    if not DB_URL:
        return []
    try:
        r = await http().get(_fb("users"), params={**_auth(), "shallow": "true"}, timeout=15)
        if r.status_code == 200 and isinstance(r.json(), dict):
            return [int(k) for k in r.json().keys() if str(k).isdigit()]
    except Exception as e:
        log.warning("user_ids failed: %s", e)
    return []


async def db_ping() -> tuple[bool, int]:
    """(reachable, milliseconds) — cheap shallow read used by /ping and the status page."""
    if not DB_URL:
        return False, 0
    t0 = time.perf_counter()
    try:
        r = await http().get(_fb("sys/cfg/total_dl"), params={**_auth(), "shallow": "true"}, timeout=8)
        return r.status_code == 200, int((time.perf_counter() - t0) * 1000)
    except Exception:
        return False, int((time.perf_counter() - t0) * 1000)


async def chat_action(ctx, chat_id: int, action: str) -> None:
    try:
        await ctx.bot.send_chat_action(chat_id, action)
    except TelegramError:
        pass


# ══════════════════════════════════════════════════════════════════════════════
# 8 · COMMANDS
# ══════════════════════════════════════════════════════════════════════════════
WELCOME_IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "welcome.jpg")
_welcome_fid: dict = {"id": None}


async def send_menu(ctx, chat_id: int, uid: int, lang: str, name: str) -> None:
    """Main menu = the user's own profile photo, with the welcome text as its caption and the menu
    buttons under it (falls back to the fixed welcome picture, then to the plain text menu)."""
    text, kb = menu_view(uid, lang, name)
    if len(plain(text)) <= 1000:
        try:
            photos = await ctx.bot.get_user_profile_photos(uid, limit=1)
            if photos.total_count and photos.photos and photos.photos[0]:
                await ctx.bot.send_photo(chat_id, photos.photos[0][-1].file_id,
                                         caption=text, reply_markup=kb)
                return
        except TelegramError as e:
            log.info("profile photo unavailable for %s: %s", uid, e)
    if len(plain(text)) <= 1000 and (os.path.exists(WELCOME_IMG) or _welcome_fid["id"] or DB_URL):
        try:
            fid = _welcome_fid["id"] or (await db_get("sys/welcome_fid") if DB_URL else None)
            if isinstance(fid, str) and fid:
                try:
                    await ctx.bot.send_photo(chat_id, fid, caption=text, reply_markup=kb)
                    _welcome_fid["id"] = fid
                    return
                except TelegramError as e:
                    log.info("welcome file_id rejected: %s", e)
                    _welcome_fid["id"] = None
            if os.path.exists(WELCOME_IMG):
                with open(WELCOME_IMG, "rb") as f:
                    m = await ctx.bot.send_photo(chat_id, InputFile(f.read(), filename="welcome.jpg"),
                                                 caption=text, reply_markup=kb)
                if m.photo:
                    _welcome_fid["id"] = m.photo[-1].file_id
                    if DB_URL:
                        await db_put("sys/welcome_fid", m.photo[-1].file_id)
                return
        except TelegramError as e:
            log.info("send_menu photo failed: %s", e)
    await ctx.bot.send_message(chat_id, text, reply_markup=kb)


async def cmd_start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    ud, lang = await ensure_user(update, ctx)
    arg = (ctx.args[0] if getattr(ctx, "args", None) else "") or ""
    if arg.startswith("ref_") and ud.get("_new"):                    # came through someone's invite link
        await register_referral(uid, arg[4:])
    if not await gate_message(update, ctx, uid, lang):
        return
    await send_menu(ctx, update.effective_chat.id, uid, lang, update.effective_user.first_name or "")


async def cmd_help(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    ud, lang = await ensure_user(update, ctx)
    await update.effective_message.reply_text(
        tx(lang, "help", dev=esc(DEV)), reply_markup=Kb([back_row(lang)]))


async def cmd_ping(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.effective_user.id):
        return
    ok, ms = await db_ping()
    await update.effective_message.reply_text(
        f"✅ <b>PONG</b>\n<blockquote>🗄 Firebase: {'✅' if ok else '❌'} · {ms} ms\n"
        f"👥 Admins: {len(admins_set)} · 💎 VIP: {len(vip_set)} · 🚫 {len(blocked_set)}</blockquote>")


# ══════════════════════════════════════════════════════════════════════════════
# 9 · CALLBACKS
# ══════════════════════════════════════════════════════════════════════════════
class CB:
    """Per-callback helper: answers the query exactly once, edits safely."""

    def __init__(self, update: Update, ctx, lang: str):
        self.update, self.ctx, self.lang = update, ctx, lang
        self.q = update.callback_query
        self.uid = self.q.from_user.id
        self.name = self.q.from_user.first_name or ""
        self.answered = False

    async def answer(self, text: str | None = None, alert: bool = False) -> None:
        if self.answered:
            return
        self.answered = True
        try:
            await self.q.answer(plain(text)[:190] if text else None, show_alert=alert)
        except TelegramError:
            pass

    async def edit(self, text: str, kb: Kb | None = None) -> None:
        await safe_edit(self.q.message, text, kb)

    def t(self, key: str, **kw) -> str:
        return tx(self.lang, key, **kw)


def _tail_id(data: str) -> int | None:
    tail = data.rsplit("_", 1)[-1]
    return int(tail) if tail.lstrip("-").isdigit() else None


async def on_callback(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    ud, lang = await ensure_user(update, ctx)
    cb = CB(update, ctx, lang)
    try:
        await route(cb, update.callback_query.data or "")
    finally:
        await cb.answer()          # always stop the client-side spinner


async def route(cb: CB, data: str):
    uid, lang = cb.uid, cb.lang

    # ── gates ────────────────────────────────────────────────────────────────
    if is_blocked(uid):
        return await cb.answer(cb.t("blocked_msg"), True)
    if CFG.get("maintenance") and not is_admin(uid):
        return await cb.answer(cb.t("maintenance_msg", dev=DEV), True)
    if data == "noop":
        return

    # ── owner quick actions from the "new user" notification ─────────────────
    if data.startswith("quick_"):
        if not is_owner(uid):
            return
        _, action, raw = data.split("_", 2)
        tid = int(raw)
        await load_cfg(force=True)
        if action == "blk":
            if is_super(tid):
                return await cb.answer(cb.t("cant_touch"), True)
            blocked_set.add(tid); await save_sys("blocked")
            return await cb.answer(cb.t("act_blocked", id=tid), True)
        if action == "vip":
            await grant_vip(tid, True)
            return await cb.answer(cb.t("act_vip_added", id=tid), True)
        if action == "adm":
            admins_set.add(tid); await save_sys("admins")
            return await cb.answer(cb.t("act_adm_added", id=tid), True)
        if action == "inf":                                        # a real message: an alert is cut at 190 chars and can't hold a link
            await cb.answer()
            return await cb.ctx.bot.send_message(cb.q.message.chat_id, await userinfo_text(cb.lang, tid))
        return

    # ── user area ────────────────────────────────────────────────────────────
    if data in ("main_menu_render", "check_join_btn"):
        ok, _ = await check_join(uid, cb.ctx)
        if not ok and not bypass_join(uid):
            return await cb.answer(cb.t("not_joined"), True)
        if cb.q.message.photo:
            text, kb = menu_view(uid, lang, cb.name)
            return await cb.edit(text, kb)
        try:                                                # coming back from a text page → picture menu again
            await cb.q.message.delete()
        except TelegramError:
            pass
        await cb.answer()
        return await send_menu(cb.ctx, cb.q.message.chat_id, uid, lang, cb.name)

    if data == "soc_mp3":
        return await soc_mp3(cb)
    if data == "soc_gif":
        return await soc_gif(cb)
    if data == "soc_stk":
        return await soc_stk(cb)
    if data == "soc_fav":
        return await soc_fav(cb)
    if data == "soc_cmt":
        return await cb.answer("💬 کۆمێنتەکان تەنیا بۆ تیکتۆک دەهێنرێن", True)

    if data == "close":
        try:
            await cb.q.message.delete()
        except TelegramError:
            pass
        return

    if data == "ask_link":
        await cb.answer()
        return await cb.q.message.reply_text(cb.t("ask_link_prompt"), reply_markup=ForceReply(selective=True))

    if data == "ask_sticker":                                              # v63: ONE button → four sections
        await cb.answer()
        return await cb.edit(tx(lang, "mk_hub"), Kb([
            [Btn(tx(lang, "mk_b_stk"), callback_data="stk_home")],
            [Btn(tx(lang, "b_emo"), callback_data="emo_new")],
            [Btn(tx(lang, "b_pem"), callback_data="pem_new")],
            [Btn(tx(lang, "b_lt"), callback_data="lt_new")],
            back_row(lang)]))

    if data == "stk_home":
        await cb.answer()
        text, kb = await stk_menu_view(uid, lang)
        return await cb.edit(text, kb)

    if data == "stk_new":
        await cb.answer()
        return await cb.q.message.reply_text(cb.t("stk_ask_title"), reply_markup=ForceReply(selective=True))

    if data == "stk_list":
        await cb.answer()
        text, kb = await stk_list_view(uid, lang)
        return await cb.edit(text, kb)

    if data.startswith("stk_use_"):
        hx = data[len("stk_use_"):]
        packs = await stk_packs(uid)
        if _HEX_RE.fullmatch(hx) and hx in packs:
            await db_put(f"stk/{uid}/{_active_key(packs[hx])}", hx)
            await db_del(f"stk/{uid}/pending")
            await cb.answer(cb.t("stk_switched"))
        else:
            await cb.answer()
        text, kb = await stk_list_view(uid, lang)
        return await cb.edit(text, kb)

    if data.startswith("stk_del_"):                                      # step 1: ask "are you sure?"
        hx = data[len("stk_del_"):]
        p = (await stk_packs(uid)).get(hx) if _HEX_RE.fullmatch(hx) else None
        await cb.answer()
        if not p:
            text, kb = await stk_list_view(uid, lang)
            return await cb.edit(text, kb)
        return await cb.edit(cb.t("stk_del_confirm", title=esc(p["title"]), n=int(p.get("n", 0))),
                             Kb([[Btn(cb.t("b_stk_del_yes"), callback_data=f"stk_delyes_{hx}")],
                                 [Btn(cb.t("b_stk_del_no"), callback_data="stk_list")]]))

    if data.startswith("stk_delyes_"):                                   # step 2: really delete
        hx = data[len("stk_delyes_"):]
        packs = await stk_packs(uid)
        p = packs.get(hx) if _HEX_RE.fullmatch(hx) else None             # only the user's own packs
        if p:
            try:
                await cb.ctx.bot.delete_sticker_set(p["name"])
            except TelegramError as e:
                if not any(w in str(e).lower() for w in ("stickerset_invalid", "invalid", "not found")):
                    await report_error(cb.ctx, e, "stk_delete")
                    return await cb.answer(cb.t("stk_del_fail"), True)    # (already gone in Telegram → just clean up)
            await db_del(f"stkpacks/{uid}/{hx}")
            akey = _active_key(p)
            if (await stk_state(uid)).get(akey) == hx:
                rest = {k: v for k, v in packs.items() if k != hx and _fmt_of(v) == _fmt_of(p)}
                if rest:
                    await db_put(f"stk/{uid}/{akey}", max(rest, key=lambda k: rest[k].get("ts", 0)))
                else:
                    await db_del(f"stk/{uid}/{akey}")
            await cb.answer(cb.t("stk_deleted"))
        else:
            await cb.answer()
        text, kb = await stk_list_view(uid, lang)
        return await cb.edit(text, kb)

    if data.startswith("emo_"):                                          # 🎨 premium-emoji studio
        return await emo_route(cb, data)

    if data.startswith("lt_"):                                           # 🔠 letters studio
        return await emo_route(cb, data)

    if data.startswith("pem_"):                                          # 🖼 photo → emoji grid
        return await pem_route(cb, data)

    if data == "ask_avatar":
        await cb.answer()
        return await cb.q.message.reply_text(cb.t("ask_avatar_prompt"), reply_markup=ForceReply(selective=True))

    if data == "aedit":                                  # open the 2-button menu under an audio message
        if not cb.q.message.audio:
            return await cb.answer(cb.t("aedit_noaudio"), True)
        await cb.answer()
        try:
            await cb.q.message.edit_reply_markup(reply_markup=aedit_menu_kb(lang))
        except TelegramError:
            pass
        return

    if data == "aedit_x":
        await cb.answer()
        try:
            await cb.q.message.edit_reply_markup(reply_markup=audio_kb(lang))
        except TelegramError:
            pass
        return

    if data in ("aedit_t", "aedit_p"):
        m = cb.q.message
        a = m.audio
        if not a:
            return await cb.answer(cb.t("aedit_noaudio"), True)
        await cb.answer()
        field = "title" if data == "aedit_t" else "performer"
        cur = (a.title if field == "title" else a.performer) or ""
        await session_save(f"aedit_{uid}", {"chat": m.chat_id, "mid": m.message_id, "field": field,
                                            "file_id": a.file_id, "dur": a.duration or 0,
                                            "title": a.title or "", "performer": a.performer or ""})
        try:
            await m.edit_reply_markup(reply_markup=audio_kb(lang))
        except TelegramError:
            pass
        return await m.reply_text(cb.t("ask_aedit_title" if field == "title" else "ask_aedit_perf",
                                       cur=esc(clip(cur, 80))), reply_markup=ForceReply(selective=True))

    if data == "aedit_c":
        m = cb.q.message
        a = m.audio
        if not a:
            return await cb.answer(cb.t("aedit_noaudio"), True)
        await cb.answer()
        await session_save(f"aedit_{uid}", {"chat": m.chat_id, "mid": m.message_id, "field": "cover",
                                            "file_id": a.file_id, "dur": a.duration or 0,
                                            "title": a.title or "", "performer": a.performer or ""})
        try:
            await m.edit_reply_markup(reply_markup=audio_kb(lang))
        except TelegramError:
            pass
        return await m.reply_text(cb.t("ask_aedit_cover"), reply_markup=ForceReply(selective=True))

    if data == "au_new":
        await cb.answer()
        return await cb.q.message.reply_text(cb.t("austudio_ask"))

    if data.startswith("au_"):
        return await au_callback(cb, data)

    if data.startswith("pf_"):                           # profile-hub buttons: pf_<s|v|f>_<username>
        parts = data.split("_", 2)
        if len(parts) == 3 and re.fullmatch(r"[\w.]{1,24}", parts[2]):
            act, user = parts[1], parts[2]
            if act == "f":
                return await send_profile_file(cb, user)
            await cb.answer()
            if act == "s":
                return await process_story(cb.update, cb.ctx, user, lang, time.monotonic())
            if act == "v":
                return await process_latest(cb.update, cb.ctx, user, lang, time.monotonic())
        return

    if data == "latest_more":
        await cb.answer()
        s = await session_get(f"latest_{uid}")
        items = s.get("items") if s else None
        if isinstance(items, dict):                      # Firebase may hand a list back as {"0":…, "1":…}
            items = [items[k] for k in sorted(items, key=lambda x: int(x))]
        if not items:
            return await cb.q.message.reply_text(cb.t("story_expired"))
        try:
            await cb.q.message.edit_reply_markup(reply_markup=None)    # a used button can't be tapped twice
        except TelegramError:
            pass
        s["items"] = items
        return await process_latest(cb.update, cb.ctx, s.get("user", ""), lang, time.monotonic(), resume=s)

    if data == "ask_disc":
        await cb.answer()
        text, kb = disc_menu_view(lang)
        return await cb.edit(text, kb)

    if data == "disc_kurd":
        await cb.answer()
        text, kb = kurd_menu_view(lang)
        return await cb.edit(text, kb)

    if data.startswith("disc_k_") and data[7:].isdigit() and int(data[7:]) < len(KURD_TOPICS):
        await cb.answer()
        return await process_discover(cb.update, cb.ctx, lang, "kurd", q=data[7:])

    if data == "disc_search":
        await cb.answer()
        return await cb.q.message.reply_text(cb.t("ask_search_prompt"), reply_markup=ForceReply(selective=True))

    if data.startswith("disc_t_") and re.fullmatch(r"[A-Z]{2}", data[7:]):
        await cb.answer()
        return await process_discover(cb.update, cb.ctx, lang, "trend", region=data[7:])

    if data in ("disc_p", ) or data.startswith("dv_"):
        s = await session_get(f"disc_{uid}")
        items = s.get("items") if s else None
        if isinstance(items, dict):
            items = [items[k] for k in sorted(items, key=lambda x: int(x))]
        if data == "disc_p":
            await cb.answer()
            if not s:
                return await cb.q.message.reply_text(cb.t("disc_expired"))
            try:
                await cb.q.message.edit_reply_markup(reply_markup=None)
            except TelegramError:
                pass
            return await process_discover(cb.update, cb.ctx, lang, s.get("kind", "search"), s.get("q", ""),
                                          s.get("region", "US"), int(s.get("cursor") or 0))
        parts = data.split("_")
        try:
            tok, i = parts[1], int(parts[2])
        except (IndexError, ValueError):
            return await cb.answer()
        if not s or not items or s.get("tok") != tok or not (0 <= i < len(items)):
            return await cb.answer(cb.t("disc_expired"), True)
        await cb.answer()
        return await process_link(cb.update, cb.ctx, items[i]["url"], lang, time.monotonic())

    if data == "ask_story":
        await cb.answer()
        return await cb.q.message.reply_text(cb.t("ask_story_prompt"), reply_markup=ForceReply(selective=True))

    if data == "story_more":
        await cb.answer()
        s = await session_get(f"story_{uid}")
        items = s.get("items") if s else None
        if isinstance(items, dict):                      # Firebase may hand a list back as {"0":…, "1":…}
            items = [items[k] for k in sorted(items, key=lambda x: int(x))]
        if not items:
            return await cb.q.message.reply_text(cb.t("story_expired"))
        try:
            await cb.q.message.edit_reply_markup(reply_markup=None)    # a used button can't be tapped twice
        except TelegramError:
            pass
        s["items"] = items
        return await process_story(cb.update, cb.ctx, s.get("user", ""), cb.lang, time.monotonic(), resume=s)

    if data == "show_profile":
        ud = await db_get(f"users/{uid}") or {}
        text = cb.t("profile", id=uid, name=esc(cb.name),
                    user=f"@{esc(cb.q.from_user.username)}" if cb.q.from_user.username else "—",
                    rank=cb.t(f"rank_{rank_key(uid)}"), ulang=LANG_NAMES.get(lang, lang),
                    dl=fmt_num(ud.get("dl", 0)), date=esc(ud.get("date", "—")))
        return await cb.edit(text, Kb([back_row(lang)]))

    if data == "show_vip":
        text, kb = await vip_view(uid, lang)
        return await cb.edit(text, kb)

    if data.startswith("buy_"):                                          # 💎 pay with Telegram Stars
        tail = data[len("buy_"):]
        return await send_stars_invoice(cb, int(tail) if tail.isdigit() else -1)

    if data == "show_top":                                               # 🏆 best inviters
        text, kb = await lb_view(uid, lang)
        return await cb.edit(text, kb)

    if data == "lb_hide":
        hide = await lb_toggle_hide(uid)
        await cb.answer(cb.t("lb_toast_hide" if hide else "lb_toast_show"))
        text, kb = await lb_view(uid, lang)
        return await cb.edit(text, kb)

    if data == "fw_list":                                                # 🔔 followed accounts
        await cb.answer()
        text, kb = await follow_list_view(uid, lang)
        return await cb.edit(text, kb)

    if data.startswith(("fwx_", "fwu_")):
        user = data[len("fwx_"):]
        if _USER_RE.fullmatch(user):
            await follow_remove(uid, user)
        await cb.answer(cb.t("fw_off"))
        if data.startswith("fwx_"):
            text, kb = await follow_list_view(uid, lang)
            return await cb.edit(text, kb)
        return

    if data.startswith("fw_"):
        return await toggle_follow(cb, data[len("fw_"):])

    if data.startswith("ss_"):                                           # 🎨 sticker shape chosen
        return await choose_shape(cb, data)

    if data == "show_ref":
        text, kb = await ref_view(uid, lang)
        return await cb.edit(text, kb)

    if data.startswith(("my_hist_", "my_fav_")):
        tail = data.rsplit("_", 1)[1]
        text, kb = await list_view(uid, lang, "hist" if data.startswith("my_hist_") else "fav",
                                   int(tail) if tail.isdigit() else 0)
        return await cb.edit(text, kb)

    if data == "hist_clr":
        await db_del(f"hist/{uid}")
        await cb.answer(cb.t("hist_cleared"))
        text, kb = await list_view(uid, lang, "hist", 0)
        return await cb.edit(text, kb)

    if data.startswith("fav_"):
        return await toggle_fav(cb, data[len("fav_"):])

    if data.startswith("rs_"):                                       # send a history / favorite item again
        hit = await cache_get(data[len("rs_"):])
        if not hit or not hit.get("src"):
            return await cb.answer(cb.t("session_expired"), True)
        await cb.answer()
        return await process_link(cb.update, cb.ctx, hit["src"], lang, time.monotonic())

    if data == "show_help":
        return await cb.edit(cb.t("help", dev=esc(DEV)), Kb([back_row(lang)]))

    if data == "show_settings":
        text, kb = await settings_view(uid, lang)
        return await cb.edit(text, kb)

    if data.startswith("set_q_"):
        q = data[len("set_q_"):]
        if q in QUALITIES:
            await db_put(f"users/{uid}/q", q)
            await cb.answer(cb.t("q_saved"))
            text, kb = await settings_view(uid, lang)
            return await cb.edit(text, kb)
        return

    if data.startswith("set_lang_"):
        chosen = data[len("set_lang_"):]
        if chosen in L:
            await db_put(f"users/{uid}/lang", chosen)
            cb.lang = chosen
            await cb.answer(tx(chosen, "lang_saved"))
            try:
                await cb.q.message.delete()
            except TelegramError:
                pass
            return await send_menu(cb.ctx, cb.q.message.chat_id, uid, chosen, cb.name)
        return

    if data.startswith("dl_audio_"):
        return await send_audio_from_session(cb, data[len("dl_audio_"):])

    if data.startswith(("dl_gif_", "dl_stk_", "dl_cmt_")):
        return await send_extra(cb, data)

    if data.startswith("yt_"):
        return await yt_callback(cb, data)

    # ── staff areas ──────────────────────────────────────────────────────────
    if is_admin(uid) and data != "noop":
        await set_wait_clear(uid)          # any navigation cancels a pending "type the ID" prompt
    if data == "panel_unified" or data.startswith("adm_"):
        return await route_admin(cb, data) if is_admin(uid) else await cb.answer(cb.t("no_perm"), True)
    if data.startswith(("sup_", "set_bot_lang_")):
        return await route_super(cb, data) if is_super(uid) else await cb.answer(cb.t("no_perm"), True)
    if data.startswith("own_"):
        return await route_owner(cb, data) if is_owner(uid) else await cb.answer(cb.t("no_perm"), True)


# ══════════════════════════════════════════════════════════════════════════════
# 9b · EXTRAS under a result:  GIF · sticker · comments   (+ ffmpeg helpers)
# ══════════════════════════════════════════════════════════════════════════════
_FF_UNSET = object()
_ff_path = _FF_UNSET


def ffmpeg_path() -> str | None:
    """System ffmpeg, or the one bundled by the optional `imageio-ffmpeg` package."""
    global _ff_path
    if _ff_path is _FF_UNSET:
        p = shutil.which("ffmpeg")
        if not p:
            try:
                import imageio_ffmpeg                                   # type: ignore
                p = imageio_ffmpeg.get_ffmpeg_exe()
            except Exception:                                           # noqa: BLE001
                p = None
        _ff_path = p
    return _ff_path


async def run_ffmpeg(args: list, data: bytes, out_ext: str, timeout: float = 30.0, extra: list | None = None) -> bytes | None:
    exe = ffmpeg_path()
    if not exe:
        return None
    with tempfile.TemporaryDirectory() as d:
        src, dst = os.path.join(d, "in.mp4"), os.path.join(d, f"out.{out_ext}")
        with open(src, "wb") as f:
            f.write(data)
        more: list = []
        for n, (pre, blob) in enumerate(extra or []):                    # e.g. a looped PNG mask as input #1
            path = os.path.join(d, f"extra{n}.png")
            with open(path, "wb") as f:
                f.write(blob)
            more += [*pre, "-i", path]
        proc = await asyncio.create_subprocess_exec(
            exe, "-y", "-v", "error", "-i", src, *more, *args, dst,
            stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.PIPE)
        try:
            _, err = await asyncio.wait_for(proc.communicate(), timeout)
        except asyncio.TimeoutError:
            proc.kill()
            log.info("ffmpeg timed out")
            return None
        if proc.returncode != 0 or not os.path.exists(dst):
            log.info("ffmpeg failed: %s", (err or b"")[-300:])
            return None
        with open(dst, "rb") as f:
            return f.read()


async def to_gif_mp4(data: bytes) -> bytes | None:
    """Telegram 'GIF' = silent looping MP4. Trim + shrink it (needs ffmpeg)."""
    out = await run_ffmpeg(
        ["-t", str(GIF_SECONDS), "-an", "-vf", "scale='min(480,iw)':-2,fps=24",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "28", "-pix_fmt", "yuv420p",
         "-movflags", "+faststart"], data, "mp4", 35)
    return out if out and len(out) <= TG_MAX_BYTES else None


async def ffmpeg_probe(data: bytes) -> dict:
    """{"w","h","dur"} of the video as it is DISPLAYED (rotation applied) — read from `ffmpeg -i` (no ffprobe needed)."""
    exe = ffmpeg_path()
    if not exe:
        return {}
    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, "in.mp4")
        with open(src, "wb") as f:
            f.write(data)
        proc = await asyncio.create_subprocess_exec(exe, "-hide_banner", "-i", src,
                                                    stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.PIPE)
        try:
            _, err = await asyncio.wait_for(proc.communicate(), 15)
        except asyncio.TimeoutError:
            proc.kill()
            return {}
    return _parse_probe((err or b"").decode("utf-8", "ignore"))


def _parse_probe(text: str) -> dict:
    out: dict = {}
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", text)
    if m:
        out["dur"] = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    m = re.search(r"Video:[^\n]*?[,\s](\d{2,5})x(\d{2,5})[\s,\[]", text)
    if m:
        w, h = int(m.group(1)), int(m.group(2))
        r = re.search(r"rotation of (-?\d+(?:\.\d+)?) degrees", text)
        if r and int(abs(float(r.group(1)))) % 180 == 90:               # phone videos are often stored sideways
            w, h = h, w
        out.update(w=w, h=h)
    return out


def _fit_size(w: int, h: int) -> tuple:
    """Even width/height with the longer side exactly 512 (what a Telegram video sticker needs)."""
    f = 512 / max(w, h)
    return max(2, int(round(w * f / 2)) * 2), max(2, int(round(h * f / 2)) * 2)


def _caption_png(size: tuple, text: str, shape: str, font_choice: str, color: str) -> bytes | None:
    layer = _caption_layer(size, text, shape, font_choice, color)
    if layer is None:
        return None
    buf = io.BytesIO()
    layer.save(buf, "PNG")
    return buf.getvalue()


async def to_sticker_webm(data: bytes, shape: str = "round", text: str = "", font_choice: str = "auto",
                          color: str = "w") -> bytes | None:
    """Telegram video sticker: WEBM/VP9, ≤3 s, one side exactly 512 px, ≤256 KB, no audio (needs ffmpeg).
    shape: round · sq · circle.  text: optional caption drawn over the video (needs Pillow)."""
    info = await ffmpeg_probe(data)
    lim = f"{min(2.9, float(info.get('dur') or 2.9)) + 0.1:.2f}"          # looped helper images must not outlive the video
    sq = shape in ("sq", "circle")
    pre = "crop='min(iw,ih)':'min(iw,ih)'," if sq else ""                # centre square crop
    overlay, size = None, (512, 512)
    if text and text_supported(text) and (sq or (info.get("w") and info.get("h"))):
        size = (512, 512) if sq else _fit_size(info["w"], info["h"])
        try:
            overlay = await asyncio.to_thread(_caption_png, size, text, shape, font_choice, color)
        except Exception as e:                                          # noqa: BLE001 — never lose the sticker over its text
            log.info("video caption failed: %s", e)
    alpha = {"round": _round_alpha_expr, "circle": _circle_alpha_expr}.get(shape)
    geq = f"geq=lum='p(X,Y)':cb='p(X,Y)':cr='p(X,Y)':a='{alpha()}'" if alpha else ""     # square → no mask
    mask = _circle_mask_png() if shape == "circle" else None
    for crf, fps in ((34, 30), (42, 24), (50, 20), (58, 15)):
        scale = f"scale={size[0]}:{size[1]},fps={fps}" if overlay else f"scale=512:512:force_original_aspect_ratio=decrease,fps={fps}"
        parts, extra, last, idx = [f"[0:v]{pre}{scale},format=yuva420p[b0]"], [], "b0", 1
        if overlay:                                                      # caption PNG, same size as the picture
            extra.append((["-loop", "1", "-t", lim], overlay))
            parts.append(f"[{idx}:v]format=rgba[t];[{last}][t]overlay=0:0:format=auto,format=yuva420p[b1]")
            last, idx = "b1", idx + 1
        if mask:                                                         # circle: alphamerge with a looped mask image
            extra.append((["-loop", "1", "-t", lim], mask))
            parts.append(f"[{last}]format=yuv420p[bv];[{idx}:v]format=gray[m];[bv][m]alphamerge[out]")
        else:
            parts.append(f"[{last}]{geq or 'null'}[out]")
        out = await run_ffmpeg(
            ["-t", "2.9", "-an", "-filter_complex", ";".join(parts), "-map", "[out]",
             "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", str(crf),
             "-deadline", "realtime", "-cpu-used", "5", "-row-mt", "1", "-auto-alt-ref", "0"],
            data, "webm", 25, extra or None)
        if out and len(out) <= STICKER_MAX:
            return out
    return None


_CIRCLE_MASK = None


def _circle_mask_png(size: int = 512) -> bytes | None:
    """512×512 anti-aliased circle (white inside) — fed to ffmpeg's alphamerge. None when Pillow is missing."""
    global _CIRCLE_MASK
    if _CIRCLE_MASK is None:
        try:
            from PIL import Image, ImageDraw                            # type: ignore
            k = 4
            m = Image.new("L", (size * k, size * k), 0)
            ImageDraw.Draw(m).ellipse((0, 0, size * k - 1, size * k - 1), fill=255)
            buf = io.BytesIO()
            m.resize((size, size), Image.LANCZOS).save(buf, "PNG")
            _CIRCLE_MASK = buf.getvalue()
        except Exception as e:                                          # noqa: BLE001
            log.info("circle mask failed: %s", e)
            _CIRCLE_MASK = b""
    return _CIRCLE_MASK or None


def _circle_alpha_expr() -> str:
    """ffmpeg geq expression → alpha 0 outside the inscribed circle (anti-aliased edge)."""
    r = "(min(W,H)/2)"
    return f"clip(255*({r}+0.5-hypot(X+0.5-W/2,Y+0.5-H/2)),0,255)"


def _round_alpha_expr() -> str:
    """ffmpeg geq expression → alpha 0 outside a rounded rectangle (anti-aliased edge)."""
    r = f"{STICKER_RADIUS}*min(W,H)"
    return (f"st(0,abs(X+0.5-W/2)-(W/2-{r}));st(1,abs(Y+0.5-H/2)-(H/2-{r}));"
            f"if(gt(ld(0),0)*gt(ld(1),0),clip(255*({r}+0.5-hypot(ld(0),ld(1))),0,255),255)")


def _static_sticker(img: bytes, shape: str = "round", text: str = "", font_choice: str = "auto", color: str = "w") -> bytes | None:
    """Fallback when ffmpeg is missing: the video cover as a static 512 px WEBP sticker (needs Pillow)."""
    try:
        from PIL import Image, ImageChops, ImageDraw, ImageOps          # type: ignore
        src = Image.open(io.BytesIO(img))
        try:
            src.draft("RGB", (1024, 1024))                              # JPEG: decode small → low memory
        except Exception:                                               # noqa: BLE001
            pass
        base = ImageOps.exif_transpose(src).convert("RGBA")
        im = (ImageOps.fit(base, (512, 512), Image.LANCZOS) if shape in ("sq", "circle")
              else ImageOps.contain(base, (512, 512)))
        layer = _caption_layer(im.size, text, shape, font_choice, color) if text else None
        if layer is not None:                                           # caption text under the rounded mask
            im = Image.alpha_composite(im, layer)
        w, h = im.size
        if shape != "sq":                                               # a plain square keeps its sharp corners
            k = 4                                                       # supersample → smooth edge
            mask = Image.new("L", (w * k, h * k), 0)
            if shape == "circle":
                ImageDraw.Draw(mask).ellipse((0, 0, w * k - 1, h * k - 1), fill=255)
            else:
                ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * k - 1, h * k - 1),
                                                       radius=int(min(w, h) * STICKER_RADIUS * k), fill=255)
            mask = mask.resize((w, h), Image.LANCZOS)
            im.putalpha(ImageChops.multiply(im.getchannel("A"), mask))
        for q in (90, 75, 60, 45):                                      # sticker limit: 512 KB
            buf = io.BytesIO()
            im.save(buf, "WEBP", quality=q, method=4)
            if len(buf.getvalue()) <= 512_000:
                return buf.getvalue()
        return None
    except Exception as e:                                              # noqa: BLE001
        log.info("static sticker failed: %s", e)
        return None


async def fetch_comments(src: str, limit: int = COMMENTS_MAX) -> list | None:
    """Top comments of a video (TikWM). → list (maybe empty) · None on failure."""
    t = min(int(CFG.get("api_timeout", 40)), 20)
    for attempt in range(3):
        try:
            r = await http().post("https://www.tikwm.com/api/comment/list/",
                                  data={"url": src, "count": limit, "cursor": 0}, timeout=t)
            j = r.json()
        except Exception as e:                                          # noqa: BLE001
            log.warning("comments attempt %s failed: %s", attempt + 1, e)
            await asyncio.sleep(0.8)
            continue
        if j.get("code") == 0 and isinstance(j.get("data"), dict):
            out = []
            for c in j["data"].get("comments") or []:
                if not isinstance(c, dict):
                    continue
                text = (c.get("text") or "").strip()
                if not text:
                    continue
                u = c.get("user") if isinstance(c.get("user"), dict) else {}
                out.append({"user": u.get("nickname") or u.get("unique_id") or "—",
                            "handle": u.get("unique_id") or "", "text": text,
                            "likes": _to_int(c.get("digg_count")), "replies": _to_int(c.get("reply_total"))})
            return out
        msg = str(j.get("msg", "")).lower()
        if "limit" in msg or "second" in msg:
            await asyncio.sleep(1.3)
            continue
        log.info("comments rejected: %s", msg)
        return None
    return None


def comments_preview(lang: str, items: list) -> str:
    text = tx(lang, "cmt_title", n=len(items))
    for i, c in enumerate(items[:COMMENTS_SHOW], 1):
        likes = f" · ❤️ {fmt_num(c['likes'])}" if c["likes"] else ""
        block = f"\n\n<b>{i}. {esc(clip(c['user'], 30))}</b>{likes}\n{esc(clip(c['text'], 260))}"
        if len(text) + len(block) > 3700:
            break
        text += block
    return text


def comments_txt(items: list) -> str:
    out = []
    for i, c in enumerate(items, 1):
        who = c["user"] + (f" (@{c['handle']})" if c["handle"] else "")
        out.append(f"#{i}  {who}  ·  ❤ {c['likes']}  ·  ↩ {c['replies']}\n{c['text']}\n")
    return "\n".join(out)


_TT_HOST = re.compile(r"^https?://([\w-]+\.)*tiktok\.com/", re.I)


def _src_from_markup(message) -> str | None:
    """The 'original link' button of the result message IS the TikTok link → no storage needed."""
    try:
        for row in message.reply_markup.inline_keyboard:
            for b in row:
                if b.url and _TT_HOST.match(b.url):
                    return b.url
    except AttributeError:
        pass
    return None


async def _src_for(cb: "CB", key: str) -> str | None:
    src = _src_from_markup(cb.q.message)
    if src:
        return src
    hit = await cache_get(key)
    if hit:
        return hit.get("src")
    s = await session_get(key)
    return s.get("src") if s else None


def _close_kb(lang: str) -> Kb:
    return Kb([[Btn(tx(lang, "b_delete"), callback_data="close")]])


async def _extra_gif(ctx, chat_id: int, lang: str, key: str, src: str) -> None:
    fid = await db_get(f"fc/{key}/fid_gif")
    if isinstance(fid, str) and fid:                                    # sent before → instant
        try:
            await ctx.bot.send_animation(chat_id, fid, caption=bot_tag(), reply_markup=_close_kb(lang), **_UP)
            return
        except TelegramError as e:
            log.info("cached gif failed (%s) → rebuild", e)
    await chat_action(ctx, chat_id, ChatAction.UPLOAD_VIDEO)
    m = await fetch_tiktok(src)
    if not m or not m["videos"]:
        raise RuntimeError("no video for gif")
    data, _ = await fetch_video(m, "sd")                                # smaller file is plenty for a GIF
    if not data:
        raise RuntimeError("gif download failed")
    data = await to_gif_mp4(data) or data                               # silent + trimmed when ffmpeg exists
    sent = await ctx.bot.send_animation(chat_id, InputFile(data, filename=f"{key}.mp4"),
                                        caption=bot_tag(), reply_markup=_close_kb(lang), **_UP)
    await save_fid(key, "fid_gif", sent, "animation")


async def _extra_sticker(ctx, chat_id: int, lang: str, key: str, src: str, uid: int = 0) -> None:
    await chat_action(ctx, chat_id, ChatAction.UPLOAD_VIDEO)
    m = await fetch_tiktok(src)
    if not m:
        raise RuntimeError("sticker: no media")
    if m["videos"] and ffmpeg_path():
        data, _ = await fetch_video(m, "sd")
        webm = await to_sticker_webm(data) if data else None
        if webm:
            if uid:
                return await deliver_sticker(ctx, uid, chat_id, lang, webm, "video")
            await ctx.bot.send_sticker(chat_id, InputFile(webm, filename="sticker.webm"),
                                       reply_markup=_close_kb(lang), **_UP)
            return
    cover = None
    for u in [m.get("cover")] + list(m.get("images") or [])[:1]:         # static fallback: cover / first photo
        if u:
            try:
                cover = await download_bytes(u, max_bytes=20_000_000, timeout=20)
            except TooBig:
                cover = None
            if cover:
                break
    webp = await asyncio.to_thread(_static_sticker, cover[0]) if cover else None
    if not webp:
        raise RuntimeError("sticker needs `imageio-ffmpeg` (animated) or `Pillow` (static) in requirements.txt")
    await ctx.bot.send_sticker(chat_id, InputFile(webp, filename="sticker.webp"),
                               reply_markup=_close_kb(lang), **_UP)
    await ctx.bot.send_message(chat_id, tx(lang, "stk_static"))


async def _extra_comments(ctx, chat_id: int, lang: str, key: str, src: str) -> None:
    await chat_action(ctx, chat_id, ChatAction.TYPING)
    items = await fetch_comments(src)
    if items is None:
        raise RuntimeError("comments failed")
    if not items:
        await ctx.bot.send_message(chat_id, tx(lang, "cmt_none"), reply_markup=_close_kb(lang))
        return
    await ctx.bot.send_message(chat_id, comments_preview(lang, items), reply_markup=_close_kb(lang))
    await ctx.bot.send_document(chat_id, InputFile(comments_txt(items).encode("utf-8"), filename=f"comments_{key}.txt"),
                                caption=tx(lang, "cmt_file", n=len(items)), **_UP)


# ── sticker packs (the "Make a sticker" section) ─────────────────────────────
_HEX_RE = re.compile(r"[0-9a-f]{6}")
PACK_MAX = 120                                  # static packs hold up to 120 stickers
STK_EMOJI = "🤎"


def pack_url(name: str) -> str:
    return f"https://t.me/addstickers/{name}"


async def stk_state(uid: int) -> dict:
    d = await db_get(f"stk/{uid}")
    return d if isinstance(d, dict) else {}


async def stk_packs(uid: int) -> dict:
    d = await db_get(f"stkpacks/{uid}")
    return {k: v for k, v in d.items() if _HEX_RE.fullmatch(k) and isinstance(v, dict) and v.get("name")} \
        if isinstance(d, dict) else {}


def _fmt_of(p: dict) -> str:
    return "video" if p.get("f") == "video" else "static"


def _active_key(fmt_or_pack) -> str:
    """Telegram never mixes photo and video stickers in one pack → each format has its own active pack."""
    fmt = fmt_or_pack if isinstance(fmt_or_pack, str) else _fmt_of(fmt_or_pack)
    return "vactive" if fmt == "video" else "active"


async def stk_menu_view(uid: int, lang: str) -> tuple[str, Kb]:
    st, packs = await stk_state(uid), await stk_packs(uid)
    act, vact = packs.get(st.get("active", "")), packs.get(st.get("vactive", ""))
    rows = []
    if st.get("pending"):
        text = tx(lang, "stk_menu_pending", title=esc(st["pending"]))
    else:
        text = (tx(lang, "stk_menu_pack", title=esc(act["title"]), n=int(act.get("n", 0)))
                if act else tx(lang, "stk_menu_nopack"))
        if vact:
            text += "\n\n" + tx(lang, "stk_menu_vpack", title=esc(vact["title"]), n=int(vact.get("n", 0)))
        text += "\n\n" + tx(lang, "stk_menu_tip")
        for p in (act, vact):
            if p:
                rows.append([Btn(clip(f"{'🎞' if _fmt_of(p) == 'video' else '🖼'} {p['title']}", 30),
                                 url=pack_url(p["name"]))])
    new_row = [Btn(tx(lang, "b_stk_new"), callback_data="stk_new")]
    if packs:
        new_row.append(Btn(tx(lang, "b_stk_list"), callback_data="stk_list"))
    rows += [new_row, back_row(lang, "ask_sticker")]
    return text, Kb(rows)


async def stk_list_view(uid: int, lang: str) -> tuple[str, Kb]:
    st, packs = await stk_state(uid), await stk_packs(uid)
    if not packs:
        return await stk_menu_view(uid, lang)
    rows = []
    for hx, p in sorted(packs.items(), key=lambda kv: kv[1].get("ts", 0), reverse=True)[:8]:
        mark = "✅" if st.get(_active_key(p)) == hx else "⚪"
        icon = "🎞" if _fmt_of(p) == "video" else "🖼"
        rows.append([Btn(clip(f"{mark}{icon} {p.get('title', '')} ({int(p.get('n', 0))})", 28), callback_data=f"stk_use_{hx}"),
                     Btn("🔗", url=pack_url(p["name"])),
                     Btn("🗑", callback_data=f"stk_del_{hx}")])
    rows += [[Btn(tx(lang, "b_stk_new"), callback_data="stk_new")], back_row(lang, "stk_home")]
    return tx(lang, "stk_list_title"), Kb(rows)


def _input_sticker(data: bytes, fmt: str = "static"):
    """InputSticker across PTB versions (Bot API ≥ 7.2 wants the `format`)."""
    from telegram import InputSticker                                   # type: ignore
    # A *named file-like object*: PTB attaches it to the request. (A ready-made InputFile is passed through
    # un-attached → Telegram answers "field sticker must be of type string".)
    f = io.BytesIO(data)
    f.name = "sticker.webm" if fmt == "video" else "sticker.webp"
    try:
        return InputSticker(sticker=f, emoji_list=[STK_EMOJI], format=fmt)
    except TypeError:
        return InputSticker(sticker=f, emoji_list=[STK_EMOJI])


async def _pack_create(ctx, uid: int, name: str, title: str, data: bytes, fmt: str = "static") -> None:
    try:
        await ctx.bot.create_new_sticker_set(user_id=uid, name=name, title=title,
                                             stickers=[_input_sticker(data, fmt)])
    except TypeError:                                                   # older PTB: separate sticker_format
        await ctx.bot.create_new_sticker_set(user_id=uid, name=name, title=title,
                                             stickers=[_input_sticker(data, fmt)], sticker_format=fmt)


async def _pack_add(ctx, uid: int, name: str, data: bytes, fmt: str = "static") -> None:
    await ctx.bot.add_sticker_to_set(user_id=uid, name=name, sticker=_input_sticker(data, fmt))


def _pack_kb(lang: str, name: str | None, extra: list | None = None) -> Kb:
    rows = []
    if name:
        rows.append([Btn(tx(lang, "b_stk_open"), url=pack_url(name))])
    rows += (extra or []) + [[Btn(tx(lang, "b_delete"), callback_data="close")]]
    return Kb(rows)


async def deliver_sticker(ctx, uid: int, chat_id: int, lang: str, data: bytes, fmt: str = "static") -> None:
    """Send the sticker (photo → WEBP "static", video → WEBM "video") and put it into the user's pack of that
    format — creating the pack with the first sticker when the user has just named a new one."""
    ext, akey = ("webm" if fmt == "video" else "webp"), _active_key(fmt)
    st, packs = await stk_state(uid), await stk_packs(uid)
    new_btn = [[Btn(tx(lang, "b_stk_new"), callback_data="stk_new")]]
    f = lambda: InputFile(data, filename=f"sticker.{ext}")              # noqa: E731 — fresh upload object per send

    if st.get("pending"):                                               # first sticker → create the pack
        hx = secrets.token_hex(3)
        name, title = f"s{uid}_{hx}_by_{BOT_USERNAME}", st["pending"]
        await _pack_create(ctx, uid, name, title, data, fmt)
        await db_put(f"stkpacks/{uid}/{hx}", {"name": name, "title": title, "n": 1, "ts": int(time.time()), "f": fmt})
        await db_put(f"stk/{uid}/{akey}", hx)
        await db_del(f"stk/{uid}/pending")
        await ctx.bot.send_sticker(chat_id, f(), reply_markup=_pack_kb(lang, name), **_UP)
        await ctx.bot.send_message(chat_id, tx(lang, "stk_created", title=esc(title)),
                                   reply_markup=Kb([[Btn(tx(lang, "b_stk_open"), url=pack_url(name))]]))
        return

    hx = st.get(akey, "")
    act = packs.get(hx)
    if act and _fmt_of(act) == fmt:
        if int(act.get("n", 0)) >= PACK_MAX:
            return await ctx.bot.send_message(chat_id, tx(lang, "stk_full"), reply_markup=Kb(new_btn))
        try:
            await _pack_add(ctx, uid, act["name"], data, fmt)
        except BadRequest as e:
            msg = str(e).lower()
            if "too_much" in msg or "too much" in msg:
                await db_put(f"stkpacks/{uid}/{hx}/n", PACK_MAX)
                return await ctx.bot.send_message(chat_id, tx(lang, "stk_full"), reply_markup=Kb(new_btn))
            if "stickerset_invalid" in msg or "invalid" in msg or "not found" in msg:   # deleted inside Telegram
                await db_del(f"stkpacks/{uid}/{hx}")
                await db_del(f"stk/{uid}/{akey}")
                return await ctx.bot.send_message(chat_id, tx(lang, "stk_gone"), reply_markup=Kb(new_btn))
            raise
        await db_incr(f"stkpacks/{uid}/{hx}/n")
        return await ctx.bot.send_sticker(chat_id, f(), reply_markup=_pack_kb(lang, act["name"]), **_UP)

    await ctx.bot.send_sticker(chat_id, f(), reply_markup=_pack_kb(lang, None, new_btn), **_UP)   # single sticker, no pack


def _video_file(msg) -> tuple[str, int, int] | None:
    """(file_id, size, seconds) of a gallery video / GIF / round video / video sent as a file."""
    for attr in ("video", "animation", "video_note"):
        o = getattr(msg, attr, None)
        if o:
            d = getattr(o, "duration", 0) or 0
            return o.file_id, o.file_size or 0, int(d.total_seconds()) if hasattr(d, "total_seconds") else int(d)
    d = getattr(msg, "document", None)
    if d and (getattr(d, "mime_type", None) or "").lower().startswith("video/"):
        return d.file_id, d.file_size or 0, 0
    return None


def _is_stk_title_reply(msg) -> bool:
    """True when the user is answering the 'send a name for your pack' prompt."""
    r = getattr(msg, "reply_to_message", None)
    if not r or not r.from_user or not r.from_user.is_bot or not r.text:
        return False
    heads = {plain(tx(l, "stk_ask_title")).split("\n")[0] for l in L}
    return r.text.split("\n")[0].strip() in heads


# ══════════════════════════════════════════════════════════════════════════════
# 9d · LEADERBOARD · STARS (paid VIP) · FOLLOW ACCOUNTS · STICKER OPTIONS (crop + caption text)
# ══════════════════════════════════════════════════════════════════════════════
MEDALS = ("🥇", "🥈", "🥉")
COLORS = {"w": ((255, 255, 255), (0, 0, 0)), "k": ((0, 0, 0), (255, 255, 255)), "y": ((255, 214, 0), (0, 0, 0)),
          "r": ((255, 59, 48), (0, 0, 0)), "g": ((52, 199, 89), (0, 0, 0)), "b": ((10, 132, 255), (0, 0, 0)),
          "p": ((255, 45, 146), (0, 0, 0))}               # code → (text colour, outline colour)
COLOR_DOTS = {"w": "⚪", "k": "⚫", "y": "🟡", "r": "🔴", "g": "🟢", "b": "🔵", "p": "🟣"}
FOLLOW_MAX, FOLLOW_MAX_VIP = 5, 20
_USER_RE = re.compile(r"[A-Za-z0-9_.]{1,24}")


# ── 🏆 leaderboard of the best inviters ──────────────────────────────────────
async def lb_view(uid: int, lang: str) -> tuple[str, Kb]:
    d = await db_get("lb")
    ranked = sorted(((int(k), v) for k, v in d.items() if str(k).isdigit() and isinstance(v, dict)),
                    key=lambda kv: -int(kv[1].get("n", 0))) if isinstance(d, dict) else []
    lines = []
    for i, (u, v) in enumerate(ranked[:10], 1):
        name = tx(lang, "lb_hidden") if v.get("h") else esc(clip(v.get("name") or "—", 20))
        lines.append(f"{MEDALS[i - 1] if i <= 3 else f'{i}.'} {name} — <b>{int(v.get('n', 0))}</b>{' ⬅️' if u == uid else ''}")
    text = tx(lang, "lb_title") + "\n\n" + ("\n".join(lines) if lines else tx(lang, "lb_empty"))
    mine = next(((i, v) for i, (u, v) in enumerate(ranked, 1) if u == uid), None)
    if mine and mine[0] > 10:
        text += "\n\n" + tx(lang, "lb_you", rank=mine[0], n=int(mine[1].get("n", 0)))
    hidden = bool(await db_get(f"users/{uid}/hide_lb"))
    return text, Kb([[Btn(tx(lang, "b_ref"), callback_data="show_ref")],
                     [Btn(tx(lang, "b_lb_show" if hidden else "b_lb_hide"), callback_data="lb_hide")],
                     back_row(lang)])


async def lb_toggle_hide(uid: int) -> bool:
    hide = not bool(await db_get(f"users/{uid}/hide_lb"))
    await db_put(f"users/{uid}/hide_lb", 1 if hide else 0)
    if await db_get(f"lb/{uid}") is not None:
        await db_put(f"lb/{uid}/h", 1 if hide else 0)
    return hide


# ── 💎 paid VIP with Telegram Stars (currency "XTR") ─────────────────────────
def stars_plans() -> list:
    """[(days, stars), …] from the admin config (validated)."""
    raw = CFG.get("stars_plans")
    out = []
    for p in (raw.values() if isinstance(raw, dict) else raw) or []:
        if isinstance(p, dict):
            p = [p.get("0"), p.get("1")]
        try:
            days, price = int(p[0]), int(p[1])
        except (TypeError, ValueError, IndexError):
            continue
        if days >= 1 and 1 <= price <= 2500:
            out.append((days, price))
    return out[:4] or [(7, 50), (30, 150), (90, 400)]


async def vip_view(uid: int, lang: str) -> tuple[str, Kb]:
    text = tx(lang, "vip_info", dev=esc(DEV))
    until = vip_until.get(uid, 0)
    if until > time.time():
        text += "\n\n" + tx(lang, "ref_vip_until", until=fmt_ts(until))
    rows = []
    if CFG.get("stars_on", False):
        text += "\n\n" + tx(lang, "stars_info")
        rows += [[Btn(tx(lang, "b_buy", days=d, stars=s), callback_data=f"buy_{i}")] for i, (d, s) in enumerate(stars_plans())]
    rows.append(back_row(lang))
    return text, Kb(rows)


async def send_stars_invoice(cb: "CB", idx: int) -> None:
    plans = stars_plans()
    if not CFG.get("stars_on", False) or not 0 <= idx < len(plans):
        return await cb.answer(cb.t("stars_off"), True)
    days, stars = plans[idx]
    await cb.answer()
    title = cb.t("inv_title", days=days)
    await cb.ctx.bot.send_invoice(chat_id=cb.q.message.chat_id, title=title,
                                  description=cb.t("inv_desc", days=days), payload=f"vip_{days}_{stars}",
                                  provider_token="", currency="XTR",                       # Stars: no provider token
                                  prices=[LabeledPrice(label=title, amount=stars)])


async def on_pre_checkout(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Telegram asks 'may I charge?' — answer within 10 s, no database work."""
    q = update.pre_checkout_query
    ok = False
    try:
        kind, days, stars = q.invoice_payload.split("_")
        ok = (kind == "vip" and bool(CFG.get("stars_on", False)) and q.currency == "XTR"
              and (int(days), int(stars)) in stars_plans() and int(q.total_amount) == int(stars))
    except (ValueError, AttributeError):
        ok = False
    lang = CFG.get("default_lang", "ku")
    await q.answer(ok=ok, error_message=None if ok else tx(lang if lang in L else "ku", "stars_changed"))


async def on_paid(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Stars arrived → VIP days on top of whatever the user still has. Idempotent per charge id."""
    msg, uid = update.effective_message, update.effective_user.id
    sp = msg.successful_payment
    charge = str(sp.telegram_payment_charge_id)
    ck = hashlib.md5(charge.encode()).hexdigest()[:20]
    if await db_get(f"pay/{ck}") is not None:
        return
    try:
        days = int(sp.invoice_payload.split("_")[1])
    except (ValueError, IndexError):
        days = 0
    stars = int(sp.total_amount)
    await db_put(f"pay/{ck}", {"c": charge, "u": uid, "d": days, "s": stars, "ts": int(time.time())})   # record first
    until = await grant_temp_vip(uid, days) if days > 0 else 0
    await db_incr("sys/cfg/stars_total", stars)
    await db_incr(f"users/{uid}/stars", stars)
    lang = user_lang(await db_get(f"users/{uid}"))
    await msg.reply_text(tx(lang, "stars_thanks", days=days, until=fmt_ts(until) if until else "—"))
    try:
        await ctx.bot.send_message(OWNER_ID, f"💰 <b>+{stars} ⭐</b> · VIP {days}d\nuser: <code>{uid}</code>\n"
                                             f"charge: <code>{esc(charge)}</code>")
    except TelegramError:
        pass


async def cmd_refund(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """/refund <charge_id> — owner only. Needs python-telegram-bot ≥ 21.4 (refund_star_payment)."""
    uid = update.effective_user.id
    if not is_super(uid):
        return
    args = getattr(ctx, "args", None) or []
    if len(args) != 1:
        return await update.effective_message.reply_text("Usage: <code>/refund CHARGE_ID</code>")
    rec = await db_get(f"pay/{hashlib.md5(args[0].encode()).hexdigest()[:20]}")
    if not isinstance(rec, dict):
        return await update.effective_message.reply_text("❌ Payment not found.")
    if not hasattr(ctx.bot, "refund_star_payment"):
        return await update.effective_message.reply_text("⚠️ Refunds need <code>python-telegram-bot&gt;=21.4</code> in requirements.txt.")
    await ctx.bot.refund_star_payment(user_id=int(rec["u"]), telegram_payment_charge_id=rec["c"])
    u = int(rec["u"])
    left = max(int(time.time()), vip_until.get(u, 0) - int(rec.get("d", 0)) * 86400)       # take the VIP days back
    vip_until[u] = left
    await db_put(f"sys/vip_until/{u}", left)
    await db_del(f"pay/{hashlib.md5(args[0].encode()).hexdigest()[:20]}")
    await db_incr("sys/cfg/stars_total", -int(rec.get("s", 0)))
    await update.effective_message.reply_text(f"✅ Refunded {int(rec.get('s', 0))} ⭐ to <code>{u}</code>.")


async def stars_admin_view(cb: "CB") -> None:
    plans, on = stars_plans(), CFG.get("stars_on", False)
    total = int(await db_get("sys/cfg/stars_total", 0) or 0)
    rows = [[Btn(cb.t("b_stars_toggle", status=status_word(cb.lang, on)), callback_data="sup_stars_t")]]
    for i, (days, price) in enumerate(plans):
        rows.append([Btn("-50", callback_data=f"sup_stars_p{i}-50"), Btn("-10", callback_data=f"sup_stars_p{i}-10"),
                     Btn(f"{days}d · {price}⭐", callback_data="noop"),
                     Btn("+10", callback_data=f"sup_stars_p{i}+10"), Btn("+50", callback_data=f"sup_stars_p{i}+50")])
    rows.append(back_row(cb.lang, "panel_unified"))
    await cb.edit(cb.t("sup_stars_title", status=status_word(cb.lang, on), total=total), Kb(rows))


async def route_stars_admin(cb: "CB", data: str) -> None:
    if data == "sup_stars_t":
        await set_cfg(stars_on=not CFG.get("stars_on", False))
    elif data.startswith("sup_stars_p"):
        rest = data[len("sup_stars_p"):]
        try:
            i, delta = int(rest[0]), int(rest[1:])
        except (ValueError, IndexError):
            return await cb.answer()
        plans = stars_plans()
        if 0 <= i < len(plans):
            plans[i] = (plans[i][0], max(1, min(2500, plans[i][1] + delta)))
            await set_cfg(stars_plans=[[d, s] for d, s in plans])
    await cb.answer()
    await stars_admin_view(cb)


# ── 🔔 follow TikTok accounts → a notice when they post ──────────────────────
def _ukey(user: str) -> str:
    return user.lower().replace(".", "~")                      # Firebase keys cannot contain "."


async def is_following(uid: int, user: str) -> bool:
    return await db_get(f"follow/{uid}/{_ukey(user)}") is not None


async def follow_add(uid: int, user: str) -> str:
    """→ "ok" | "exists" | "limit" """
    mine = await db_get(f"follow/{uid}")
    mine = mine if isinstance(mine, dict) else {}
    uk = _ukey(user)
    if uk in mine:
        return "exists"
    if len(mine) >= (FOLLOW_MAX_VIP if is_vip(uid) else FOLLOW_MAX):
        return "limit"
    await db_put(f"follow/{uid}/{uk}", int(time.time()))
    await db_put(f"fsub/{uk}/{uid}", 1)
    if await db_get(f"fmeta/{uk}") is None:                       # baseline NOW → only later videos are announced
        items = await fetch_latest(user, 1)
        last = max((int(m["key"]) for m in items or [] if str(m["key"]).isdigit()), default=0)
        await db_put(f"fmeta/{uk}", {"last": last, "chk": int(time.time()), "u": user})
    return "ok"


async def follow_remove(uid: int, user: str) -> None:
    uk = _ukey(user)
    await db_del(f"follow/{uid}/{uk}")
    await db_del(f"fsub/{uk}/{uid}")
    if not await db_get(f"fsub/{uk}"):
        await db_del(f"fmeta/{uk}")


async def drop_user_follows(uid: int) -> None:
    """The user blocked the bot → stop watching for them."""
    mine = await db_get(f"follow/{uid}")
    for uk in (mine if isinstance(mine, dict) else {}):
        await db_del(f"fsub/{uk}/{uid}")
        if not await db_get(f"fsub/{uk}"):
            await db_del(f"fmeta/{uk}")
    await db_del(f"follow/{uid}")


async def follow_list_view(uid: int, lang: str) -> tuple[str, Kb]:
    mine = await db_get(f"follow/{uid}")
    if not isinstance(mine, dict) or not mine:
        return tx(lang, "fw_empty"), Kb([back_row(lang)])
    rows = []
    for uk, ts in sorted(mine.items(), key=lambda kv: -int(kv[1] or 0)):
        user = uk.replace("~", ".")
        rows.append([Btn(clip(f"@{user}", 28), callback_data=f"pf_v_{user}"), Btn("🔕", callback_data=f"fwx_{user}")])
    rows.append(back_row(lang))
    return tx(lang, "fw_list_title", n=len(mine), max=FOLLOW_MAX_VIP if is_vip(uid) else FOLLOW_MAX), Kb(rows)


async def _relabel_button(cb: "CB", callback_data: str, text: str) -> None:
    try:
        old = cb.q.message.reply_markup.inline_keyboard
    except AttributeError:
        return
    rows = [[Btn(text, callback_data=b.callback_data) if b.callback_data == callback_data
             else (Btn(b.text, callback_data=b.callback_data, api_kwargs=dict(getattr(b, "api_kwargs", None) or {}))
                   if b.callback_data else Btn(b.text, url=b.url, api_kwargs=dict(getattr(b, "api_kwargs", None) or {})))
             for b in row] for row in old]
    try:
        await cb.q.message.edit_reply_markup(reply_markup=Kb(rows))
    except TelegramError:
        pass


async def toggle_follow(cb: "CB", user: str) -> None:
    if not _USER_RE.fullmatch(user):
        return await cb.answer()
    if await is_following(cb.uid, user):
        await follow_remove(cb.uid, user)
        await cb.answer(cb.t("fw_off"))
        return await _relabel_button(cb, f"fw_{user}", cb.t("fw_b_off"))
    res = await follow_add(cb.uid, user)
    if res == "limit":
        return await cb.answer(cb.t("fw_limit", n=FOLLOW_MAX, vip=FOLLOW_MAX_VIP), True)
    await cb.answer(cb.t("fw_on"))
    await _relabel_button(cb, f"fw_{user}", cb.t("fw_b_on"))


async def notify_follow(ctx, uid: int, lang: str, user: str, m: dict) -> bool:
    """One 'new video' notice. False when the user blocked the bot."""
    text = tx(lang, "fw_new", user=esc(user), title=esc(clip(m.get("title") or "", 150)))
    kb = Kb([[Btn(tx(lang, "fw_b_dl"), callback_data=f"rs_{m['key']}"), Btn(tx(lang, "pf_b_open"), url=m["src"])],
             [Btn(tx(lang, "fw_b_stop"), callback_data=f"fwu_{user}")]])
    try:
        if m.get("cover"):
            try:
                await ctx.bot.send_photo(uid, m["cover"], caption=text, reply_markup=kb)
                return True
            except Forbidden:
                raise
            except TelegramError:                                  # cover link refused → plain message
                pass
        await ctx.bot.send_message(uid, text, reply_markup=kb)
        return True
    except Forbidden:
        return False
    except TelegramError as e:
        log.info("follow notice failed for %s: %s", uid, e)
        return True


async def run_follow_checks(ctx, budget: float = 40.0) -> dict:
    """Called by the cron endpoint: look at the accounts that were checked longest ago, announce new videos."""
    t0 = time.monotonic()
    stats = {"accounts": 0, "new_videos": 0, "notices": 0}
    meta = await db_get("fmeta")
    if not isinstance(meta, dict):
        return stats
    langs: dict = {}
    for uk, mt in sorted(meta.items(), key=lambda kv: int((kv[1] or {}).get("chk", 0) or 0)):
        if time.monotonic() - t0 > budget - 8:
            break
        subs = await db_get(f"fsub/{uk}")
        if not isinstance(subs, dict) or not subs:
            await db_del(f"fmeta/{uk}")
            continue
        user = (mt or {}).get("u") or uk.replace("~", ".")
        items = await fetch_latest(user, 5)
        await db_put(f"fmeta/{uk}/chk", int(time.time()))
        await asyncio.sleep(1.1)                                   # TikWM: about one request per second
        stats["accounts"] += 1
        ids = {int(m["key"]): m for m in items or [] if str(m["key"]).isdigit()}
        if not ids:
            continue
        last = int((mt or {}).get("last", 0) or 0)
        newest = max(ids)
        if last == 0:                                              # first look → remember, announce nothing
            await db_put(f"fmeta/{uk}/last", newest)
            continue
        fresh = [ids[i] for i in sorted(ids) if i > last][-3:]     # oldest first, at most 3 per account per run
        if not fresh:
            continue
        await db_put(f"fmeta/{uk}/last", newest)
        for m in fresh:
            await remember_media(m, m["src"])                      # so the ⬇️ button can find the link later
            stats["new_videos"] += 1
            for s in list(subs):
                s = int(s)
                if s not in langs:
                    langs[s] = user_lang(await db_get(f"users/{s}"))
                if await notify_follow(ctx, s, langs[s], user, m):
                    stats["notices"] += 1
                else:
                    await drop_user_follows(s)
                    subs.pop(str(s), None)
                await asyncio.sleep(0.05)
    return stats


# ── ✂️ sticker options: square crop + caption text ───────────────────────────
_FONT_RAW = None
_TXT_ENGINE = None
_RTL_RE = re.compile(r"[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]")


def text_engine() -> str:
    """How Kurdish/Arabic text can be drawn here: 'raqm' (Pillow + libraqm) · 'reshape' (arabic-reshaper + python-bidi) · 'plain'."""
    global _TXT_ENGINE
    if _TXT_ENGINE is None:
        _TXT_ENGINE = "plain"
        try:
            from PIL import features                               # type: ignore
            if features.check("raqm"):
                _TXT_ENGINE = "raqm"
        except Exception:                                          # noqa: BLE001
            pass
        if _TXT_ENGINE == "plain":
            try:
                import arabic_reshaper                             # type: ignore  # noqa: F401
                import bidi                                        # type: ignore  # noqa: F401
                _TXT_ENGINE = "reshape"
            except Exception:                                      # noqa: BLE001
                pass
    return _TXT_ENGINE


def _asset_dirs() -> list:
    """Where uploaded files are searched: next to this file, /fonts, the repo root, the working dir, Vercel's /var/task."""
    here = os.path.dirname(os.path.abspath(__file__))
    return [here, os.path.join(here, "fonts"), os.path.dirname(here), os.path.join(os.path.dirname(here), "fonts"),
            os.getcwd(), os.path.join(os.getcwd(), "fonts"), os.path.join(os.getcwd(), "api"),
            "/var/task", "/var/task/api", "/var/task/fonts"]


_FRIBIDI = {"path": None, "loaded": False}


def _preload_fribidi() -> None:
    """Kurdish/Arabic shaping in Pillow (Raqm/HarfBuzz) needs libfribidi.so.0, which Vercel's Linux does not have.
    If a copy of it is uploaded next to this file, load it BEFORE Pillow first looks for it (done once, at import)."""
    for d in _asset_dirs():
        try:
            for fn in sorted(os.listdir(d)):
                if fn.lower().startswith("libfribidi") and ".so" in fn.lower():
                    path = os.path.join(d, fn)
                    ctypes.CDLL(path, mode=ctypes.RTLD_GLOBAL)      # Pillow's dlopen("libfribidi.so.0") now finds it
                    _FRIBIDI.update(path=path, loaded=True)
                    return
        except OSError:
            continue
        except Exception as e:                                       # noqa: BLE001 — wrong CPU / corrupt file: keep going
            log.info("libfribidi at %s could not be loaded: %s", d, e)


_preload_fribidi()

_CUSTOM_FONTS: dict = {}                                           # "kurdish" / "english" → (bytes | None, path | None)


def _custom_font(kind: str) -> tuple:
    """kurdish.ttf / english.ttf uploaded next to this file (or in /fonts, the repo root, …). Name case is ignored."""
    if kind not in _CUSTOM_FONTS:
        found = (None, None)
        for d in _asset_dirs():
            try:
                for fn in os.listdir(d):
                    if fn.lower() in (f"{kind}.ttf", f"{kind}.otf"):
                        path = os.path.join(d, fn)
                        with open(path, "rb") as f:
                            found = (f.read(), path)
                        break
            except OSError:
                continue
            if found[0]:
                break
        _CUSTOM_FONTS[kind] = found
    return _CUSTOM_FONTS[kind]


def fonts_status() -> str:
    parts = []
    for kind in ("kurdish", "english"):
        data, path = _custom_font(kind)
        parts.append(f"{kind} ✓ {os.path.basename(path)}" if data else f"{kind} ✗ (built-in)")
    return " · ".join(parts)


def _builtin_font() -> bytes:
    global _FONT_RAW
    if _FONT_RAW is None:
        _FONT_RAW = zlib.decompress(base64.b64decode(_FONT_Z))
    return _FONT_RAW


def _covers(raw: bytes, text: str) -> bool:
    return not _missing_chars(raw, text)


def _missing_chars(raw: bytes, text: str) -> list:
    """Characters this font cannot draw (a missing glyph draws a box or nothing)."""
    from PIL import Image, ImageDraw, ImageFont                    # type: ignore
    f = ImageFont.truetype(io.BytesIO(raw), 48, layout_engine=ImageFont.Layout.BASIC)

    def draw(ch: str):
        im = Image.new("L", (110, 110), 0)
        ImageDraw.Draw(im).text((20, 10), ch, font=f, fill=255)
        return im.getbbox(), im.tobytes()

    notdef = draw("\uffff")[1]
    missing = []
    for c in sorted(set(text)):
        if c.isspace() or c in "\u200c\u200d\u200e\u200f":
            continue
        box, data = draw(c)
        if box is None or data == notdef:
            missing.append(c)
    return missing


def _font_kind(rtl: bool, choice: str = "auto") -> str:
    """choice: "auto" (by script) · "ku" (always kurdish.ttf) · "en" (always english.ttf)"""
    return {"ku": "kurdish", "en": "english"}.get(choice) or ("kurdish" if rtl else "english")


def font_fallback(text: str, choice: str = "auto") -> bool:
    """True when the user's font for this choice exists but cannot draw every letter (the built-in font is used instead)."""
    text = " ".join(text.split())[:80]
    raw = _custom_font(_font_kind(bool(_RTL_RE.search(text)), choice))[0]
    if not raw or not text:
        return False
    try:
        return not _covers(raw, _shape(text, text_engine())[0])
    except Exception:                                              # noqa: BLE001
        return True


def font_diag(text: str, choice: str = "auto") -> str:
    """One technical line for the owner: engine, font file and the code points the font lacks."""
    text = " ".join(text.split())[:80]
    engine = text_engine()
    kind = _font_kind(bool(_RTL_RE.search(text)), choice)
    raw = _custom_font(kind)[0]
    try:
        miss = _missing_chars(raw, _shape(text, engine)[0]) if raw else []
    except Exception as e:                                         # noqa: BLE001
        return f"🛠 {engine} · {kind}.ttf · {type(e).__name__}"
    return f"🛠 {engine} · {kind}.ttf · missing: " + (" ".join(f"U+{ord(c):04X}" for c in miss[:12]) or "—")


def _font_source(text: str, engine: str, rtl: bool, choice: str = "auto") -> bytes:
    """The user's font for this caption when it covers every letter, else the built-in one."""
    raw = _custom_font(_font_kind(rtl, choice))[0]
    if raw:
        try:
            if _covers(raw, _shape(text, engine)[0]):
                return raw
            log.info("custom %s font lacks glyphs for this caption → built-in font", _font_kind(rtl, choice))
        except Exception as e:                                      # noqa: BLE001 — a broken font file must not break stickers
            log.info("custom font unusable: %s", e)
    return _builtin_font()


def _font(size: int, engine: str, raw: bytes | None = None):
    from PIL import ImageFont                                      # type: ignore
    layout = ImageFont.Layout.RAQM if engine == "raqm" else ImageFont.Layout.BASIC
    return ImageFont.truetype(io.BytesIO(raw or _builtin_font()), size, layout_engine=layout)


def _shape(line: str, engine: str) -> tuple:
    rtl = bool(_RTL_RE.search(line))
    if engine == "raqm":
        return line, ({"direction": "rtl", "language": "ckb"} if rtl else {})
    if engine == "reshape" and rtl:
        import arabic_reshaper                                     # type: ignore
        try:
            from bidi.algorithm import get_display                 # type: ignore
        except ImportError:
            from bidi import get_display                           # type: ignore
        return get_display(arabic_reshaper.reshape(line)), {}
    return line, {}


def text_supported(text: str) -> bool:
    return not (text and _RTL_RE.search(text) and text_engine() == "plain")


def _caption_layer(size: tuple, text: str, shape: str = "round", font_choice: str = "auto", color: str = "w"):
    """Transparent RGBA layer with the caption at the bottom: white text, black outline, ≤ 3 lines."""
    from PIL import Image, ImageDraw                               # type: ignore
    text = " ".join(text.split())[:80]
    if not text or not text_supported(text):
        return None
    engine = text_engine()
    w, h = size
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    lines: list = []
    fill, stroke = COLORS.get(color, COLORS["w"])
    raw = _font_source(text, engine, bool(_RTL_RE.search(text)), font_choice)
    for fs in range(max(28, w // 7), 23, -4):
        font, sw = _font(fs, engine, raw), max(2, fs // 12)
        maxw = int(w * 0.66) if shape == "circle" else w - 2 * (sw + 14)     # a circle is narrow near the bottom
        lines, cur = [], ""
        for word in text.split():
            trial = (cur + " " + word).strip()
            s, kw = _shape(trial, engine)
            if cur and d.textlength(s, font=font, **kw) > maxw:
                lines.append(cur)
                cur = word
            else:
                cur = trial
        if cur:
            lines.append(cur)
        widest = max(d.textlength(_shape(l, engine)[0], font=font, **_shape(l, engine)[1]) for l in lines)
        if len(lines) <= 3 and widest <= maxw:
            break
    lh = int(fs * 1.3)
    y = h - (int(h * 0.17) if shape == "circle" else 18) - lh * len(lines)
    for i, line in enumerate(lines):
        s, kw = _shape(line, engine)
        d.text((w / 2, y + i * lh), s, font=font, fill=fill + (255,), stroke_width=sw,
               stroke_fill=stroke + (255,), anchor="ma", **kw)
    return layer



# ── 🕵️ what a user did: downloads (from the history) + what they sent to the bot (owner only) ──────────────
ACT_KEEP = 60
ACT_ICONS = {"l": "🔗", "t": "✉️", "p": "🖼", "v": "🎞", "s": "🧩", "a": "🎙", "d": "📎", "c": "⌨️", "o": "❔"}
ACT_WORDS = {"l": "link", "t": "text", "p": "photo", "v": "video", "s": "sticker", "a": "audio", "d": "file", "c": "command", "o": "other"}


def _msg_kind(msg, text: str, url) -> str:
    if url:
        return "l"
    if getattr(msg, "photo", None):
        return "p"
    if any(getattr(msg, a, None) for a in ("video", "animation", "video_note")):
        return "v"
    if getattr(msg, "sticker", None):
        return "s"
    if any(getattr(msg, a, None) for a in ("voice", "audio")):
        return "a"
    if getattr(msg, "document", None):
        return "d"
    if text:
        return "c" if text.startswith("/") else "t"
    return "o"


async def act_log(uid: int, msg, text: str, url) -> None:
    """Remember one incoming message (kind + text/caption). Best effort — never blocks the real work."""
    try:
        kind = _msg_kind(msg, text, url)
        shown = text or ""
        if not shown and kind == "d":
            shown = getattr(getattr(msg, "document", None), "file_name", None) or ""
        now = time.time()
        await db_put(f"act/{uid}/{int(now * 1000)}", {"k": kind, "x": clip(shown, 200), "ts": int(now)})
        if secrets.randbelow(25) == 0:                                  # keep each user's log short
            d = await db_get(f"act/{uid}")
            if isinstance(d, dict) and len(d) > ACT_KEEP:
                for k in sorted(d)[:len(d) - ACT_KEEP]:
                    await db_del(f"act/{uid}/{k}")
    except Exception as e:                                              # noqa: BLE001
        log.info("act_log failed: %s", e)


async def _act_events(tid: int) -> list:
    d = await db_get(f"act/{tid}")
    items = sorted(((k, v) for k, v in d.items() if isinstance(v, dict)), key=lambda kv: kv[0], reverse=True) if isinstance(d, dict) else []
    return [(int(v.get("ts") or int(k) // 1000), v) for k, v in items if str(k).isdigit()]


async def _act_downloads(tid: int) -> list:
    d = await db_get(f"hist/{tid}")
    items = [(k, v) for k, v in d.items() if safe_key(k) and isinstance(v, dict)] if isinstance(d, dict) else []
    return sorted(items, key=lambda kv: -int(kv[1].get("ts", 0) or 0))


def _when(ts, full: bool = False) -> str:
    return time.strftime("%Y-%m-%d %H:%M" if full else "%m-%d %H:%M", time.gmtime(int(ts or 0)))


async def activity_report(lang: str, tid: int) -> str:
    ud = await db_get(f"users/{tid}")
    ud = ud if isinstance(ud, dict) else {}
    dls, evs = await _act_downloads(tid), await _act_events(tid)
    head = tx(lang, "act_head", name=esc(" ".join(str(ud.get("name") or "—").split())),
              user=f"@{esc(ud['user'])}" if ud.get("user") else "—", id=tid, plink=profile_link(lang, tid),
              date=esc(ud.get("date") or "—"), dl=fmt_num(ud.get("dl", 0)))
    srcs = {}
    for key, _ in dls[:10]:
        meta = await cache_get(key)
        srcs[key] = (meta or {}).get("src")

    def build(n: int) -> str:
        d_lines = []
        for key, it in dls[:n]:
            link = f' <a href="{html.escape(srcs[key], quote=True)}">🔗</a>' if srcs.get(key) else ""
            title = f" — {esc(clip(it['t'], 50))}" if it.get("t") else ""
            d_lines.append(f"• <code>{_when(it.get('ts'))}</code> {'🖼' if it.get('i') else '🎬'} {esc(clip(it.get('c') or 'TikTok', 24))}{title}{link}")
        e_lines = [f"• <code>{_when(ts)}</code> {ACT_ICONS.get(ev.get('k'), '❔')} {esc(clip(ev.get('x') or '—', 90))}"
                   for ts, ev in evs[:n + 2]]
        return (head + "\n\n" + tx(lang, "act_dl_title", n=len(dls)) + "\n" + ("\n".join(d_lines) or tx(lang, "act_none"))
                + "\n\n" + tx(lang, "act_msg_title", n=len(evs)) + "\n" + ("\n".join(e_lines) or tx(lang, "act_none"))
                + "\n\n" + tx(lang, "act_note"))
    for n in (10, 8, 6, 4, 2, 1):                                       # a message may hold 4096 characters
        text = build(n)
        if len(text) <= 3900:
            return text
    return text


async def activity_view(lang: str, tid: int) -> tuple:
    return await activity_report(lang, tid), Kb([
        [Btn(tx(lang, "b_act_txt"), callback_data=f"sup_actt_{tid}"), Btn(tx(lang, "b_refresh"), callback_data=f"sup_act_{tid}")],
        back_row(lang, "panel_unified")])


async def activity_txt(lang: str, tid: int) -> bytes:
    ud = await db_get(f"users/{tid}")
    ud = ud if isinstance(ud, dict) else {}
    dls, evs = await _act_downloads(tid), await _act_events(tid)
    one = lambda v: " ".join(str(v).split()) or "—"                     # noqa: E731
    out = [tx(lang, "act_txt_head", id=tid, name=one(ud.get("name") or ""), date=now_str()), "=" * 34, "",
           tx(lang, "act_txt_dl", n=len(dls)), ""]
    for key, it in dls:
        src = ((await cache_get(key)) or {}).get("src") or "—"
        out.append(f"[{_when(it.get('ts'), True)}] {one(it.get('c') or 'TikTok')} | {one(it.get('t') or '')} | {src}")
    out += ["", "=" * 34, tx(lang, "act_txt_msg", n=len(evs)), ""]
    for ts, ev in evs:
        out.append(f"[{_when(ts, True)}] {ACT_ICONS.get(ev.get('k'), '❔')} {ACT_WORDS.get(ev.get('k'), 'other')} | {one(ev.get('x') or '')}")
    return ("\ufeff" + "\n".join(out) + "\n").encode("utf-8")


# ══════════════════════════════════════════════════════════════════════════════
# 9e · PREMIUM EMOJI (Bot API 9.4: custom emoji in texts + button icons) AND COLOURED BUTTONS
#      Everything here is OFF until the owner switches it on in the panel (💎 ئیمۆجی و ڕەنگی دوگمە).
#      Premium emoji only work when the bot's owner account has Telegram Premium (Telegram's rule).
# ══════════════════════════════════════════════════════════════════════════════
_PE = {"on": False, "map": {}, "rev": {}, "rx": None, "pack": ""}      # premium-emoji state


_SKIN_RE = re.compile("[\U0001F3FB-\U0001F3FF]")


def noskin(s):
    """👍🏻 -> 👍 (removes the skin-tone / white colour modifier)"""
    return _SKIN_RE.sub("", s) if isinstance(s, str) else s


def _is_html_mode(pm) -> bool:
    try:
        from telegram._utils.defaultvalue import DefaultValue
        if isinstance(pm, DefaultValue):
            pm = pm.value
    except Exception:                                                   # noqa: BLE001
        pass
    return pm in (None, "HTML", ParseMode.HTML)


def _pe_load(d) -> dict:
    """sys/pemoji -> {emoji: id}  (new 'emoji|id' list format + the old map format)"""
    out: dict = {}
    if not isinstance(d, dict):
        return out
    for item in as_list(d.get("pairs")):
        if isinstance(item, str) and "|" in item:
            k, v = item.rsplit("|", 1)
            if k and v.isdigit():
                out[k.replace("\ufe0f", "")] = v
    if isinstance(d.get("map"), dict):
        for k, v in d["map"].items():
            out.setdefault(str(k).replace("\ufe0f", ""), str(v))
    return out


def _pe_dump(table: dict) -> list:
    return [f"{k}|{v}" for k, v in table.items()]
_STY = {"on": False}                                                    # coloured buttons
_HOOKS = {"installed": False, "orig": []}                               # wrapped PTB methods (for tests / undo)
_RAW = {"v": False}                                                     # True → send without any of the extras
_FAIL = {"ts": 0.0}
_PE_CAP = 90                                                            # custom emoji per message (Telegram allows 100 entities)
_TAG_SPLIT = re.compile(r"(<[^>]*>)")
_SKIP_OPEN = re.compile(r"<(code|pre|a|tg-emoji)\b", re.I)
_SKIP_CLOSE = re.compile(r"</(code|pre|a|tg-emoji)\s*>", re.I)


def pe_set_map(emoji_map: dict, pack: str = "") -> None:
    """Install the {emoji -> custom_emoji_id} table and compile the matcher (longest emoji first)."""
    clean = {str(k).replace("\ufe0f", ""): str(v) for k, v in (emoji_map or {}).items()
             if k and str(v).isdigit()}
    _PE["map"], _PE["pack"] = clean, pack or ""
    _PE["rev"] = {v: k for k, v in clean.items()}
    keys = sorted(clean, key=len, reverse=True)
    def _pat(k):                                                        # a hidden variation selector may sit between any two characters
        return "\ufe0f?".join(re.escape(c) for c in k) + "\ufe0f?"
    _PE["rx"] = (re.compile("(?<!\u200d)(?:" + "|".join(_pat(k) for k in keys) + ")(?!\u200d)")
                 if keys else None)


def pe_text(text: str) -> str:
    """HTML text → the same text with mapped emoji wrapped as <tg-emoji>. Skips <code>/<pre>/<a>, idempotent."""
    if not (_PE["on"] and _PE["rx"]) or not isinstance(text, str) or "<tg-emoji" in text:
        return text
    out, skip, n = [], 0, 0

    def swap(m):
        nonlocal n
        cid = _PE["map"].get(m.group(0).replace("\ufe0f", ""))
        if not cid or n >= _PE_CAP:
            return m.group(0)
        n += 1
        return f'<tg-emoji emoji-id="{cid}">{m.group(0)}</tg-emoji>'

    for part in _TAG_SPLIT.split(text):
        if part.startswith("<") and part.endswith(">"):
            if _SKIP_OPEN.match(part):
                skip += 1
            elif _SKIP_CLOSE.match(part):
                skip = max(0, skip - 1)
            out.append(part)
        else:
            out.append(part if skip else _PE["rx"].sub(swap, part))
    return "".join(out)


def _pe_icon(label: str) -> tuple:
    """'📥 Download' → ('Download', custom_emoji_id).  Emoji-only labels stay as they are."""
    if not (_PE["on"] and _PE["rx"]):
        return label, None
    m = _PE["rx"].search(label)
    if not m:
        return label, None
    rest = (label[:m.start()] + label[m.end():]).strip()
    if not rest:
        return label, None
    return " ".join(rest.split()), _PE["map"].get(m.group(0).replace("\ufe0f", ""))


_STY_DANGER = ("hist_clr", "ss_x_", "stk_del_", "stk_delyes_", "fwx_", "fwu_")
_STY_SUCCESS = ("buy_", "stk_new", "fw_", "emo_make", "lt_make", "lt_cont", "pem_make")
_STY_PRIMARY = ("ss_round_", "ss_sq_", "ss_circle_")


def _style_for(cbd: str | None) -> str | None:
    if not cbd:
        return None
    if cbd == "close" or cbd.startswith(_STY_DANGER):
        return "danger"
    if cbd.startswith(_STY_SUCCESS):
        return "success"
    if cbd in ("ask_link", "show_vip", "show_ref") or cbd.startswith(_STY_PRIMARY):
        return "primary"
    return None


def Btn(text: str, **kw):
    """InlineKeyboardButton + (when switched on) a premium-emoji icon and a colour. Plain button otherwise."""
    text = noskin(text)
    extra = dict(kw.pop("api_kwargs", None) or {})
    icon_id = None
    if _PE["on"] and "icon_custom_emoji_id" not in extra:
        text, icon_id = _pe_icon(text)
    if icon_id:
        extra["icon_custom_emoji_id"] = icon_id
    if _STY["on"] and "style" not in extra:
        st = _style_for(kw.get("callback_data"))
        if st:
            extra["style"] = st
    if extra:
        kw["api_kwargs"] = extra
    return InlineKeyboardButton(text, **kw)


def _paint(rows):
    """Colour for every button that has none yet: in a row with a ✅ the selected one is green and the others blue,
    otherwise a blue/green checkerboard. Page counters, emoji-only buttons and `noop` stay as they are."""
    try:
        out = []
        for ri, row in enumerate(rows):
            marked = any(str(getattr(b, "text", "")).startswith("✅") for b in row)
            new = []
            for ci, b in enumerate(row):
                ex = dict(getattr(b, "api_kwargs", None) or {})
                cbd, text = getattr(b, "callback_data", None), str(getattr(b, "text", ""))
                if "style" in ex or cbd == "noop" or not any(ch.isalnum() for ch in text):
                    new.append(b)
                    continue
                ex["style"] = ("success" if text.startswith("✅") else "primary") if marked else ("primary" if (ri + ci) % 2 == 0 else "success")
                new.append(InlineKeyboardButton(text, callback_data=cbd, api_kwargs=ex) if cbd
                           else InlineKeyboardButton(text, url=b.url, api_kwargs=ex))
            out.append(new)
        return out
    except Exception as e:                                              # noqa: BLE001 — colours are decoration, never an error
        log.info("paint skipped: %s", e)
        return rows


def _markup_has_extras(rm) -> bool:
    try:
        return any(getattr(b, "api_kwargs", None) for row in rm.inline_keyboard for b in row)
    except AttributeError:
        return False


def _strip_markup(rm):
    """The same keyboard without icons/colours (the emoji goes back into the label)."""
    try:
        rows = []
        for row in rm.inline_keyboard:
            new = []
            for b in row:
                ex = dict(getattr(b, "api_kwargs", None) or {})
                text = b.text
                if ex.get("icon_custom_emoji_id") and _PE["rev"].get(str(ex["icon_custom_emoji_id"])):
                    text = f"{_PE['rev'][str(ex['icon_custom_emoji_id'])]} {text}"
                new.append(InlineKeyboardButton(text, callback_data=b.callback_data) if b.callback_data
                           else InlineKeyboardButton(text, url=b.url))
            rows.append(new)
        return InlineKeyboardMarkup(rows)
    except AttributeError:
        return rm


def _make_wrapper(orig, text_arg: str, text_pos):
    @functools.wraps(orig)
    async def wrapper(self, *args, **kwargs):
        if _RAW["v"]:
            return await orig(self, *args, **kwargs)
        a, k, changed = list(args), dict(kwargs), False
        try:
            if _is_html_mode(k.get("parse_mode")) and not k.get("entities") and not k.get("caption_entities"):
                if isinstance(k.get(text_arg), str):
                    new = pe_text(noskin(k[text_arg]))
                    changed, k[text_arg] = changed or new != k[text_arg], new
                elif text_pos is not None and len(a) > text_pos and isinstance(a[text_pos], str):
                    new = pe_text(noskin(a[text_pos]))
                    changed, a[text_pos] = changed or new != a[text_pos], new
            changed = changed or _markup_has_extras(k.get("reply_markup"))
        except Exception as e:                                          # noqa: BLE001
            log.info("premium-emoji transform skipped: %s", e)
            a, k, changed = list(args), dict(kwargs), False
        if not changed:
            return await orig(self, *a, **k)
        try:
            return await orig(self, *a, **k)
        except BadRequest as e:
            msg = str(e).lower()
            if not any(w in msg for w in ("emoji", "entit", "icon", "style", "parse")):
                raise                                                   # other errors (e.g. "not modified") stay as they are
            log.warning("premium emoji refused for ONE message: %s", e)
            plain_kw = dict(kwargs)
            if "reply_markup" in plain_kw:
                plain_kw["reply_markup"] = _strip_markup(plain_kw["reply_markup"])
            return await orig(self, *args, **plain_kw)                  # only THIS message goes plain; nothing is switched off
    wrapper._jt = True
    return wrapper


async def _auto_disable(bot, err) -> None:
    """Telegram refused the extras but accepted the plain message → switch the extras off, tell the owner once an hour."""
    _PE["on"] = _STY["on"] = False
    try:
        await set_cfg(pe_on=False, btn_style=False)
    except Exception as e:                                              # noqa: BLE001
        log.info("could not save the auto-disable: %s", e)
    if time.time() - _FAIL["ts"] > 3600:
        _FAIL["ts"] = time.time()
        _RAW["v"] = True
        try:
            await bot.send_message(OWNER_ID, tx("ku", "pe_autooff", err=esc(str(err)[:160])))
        except Exception:                                               # noqa: BLE001
            pass
        finally:
            _RAW["v"] = False


def _install_hooks() -> bool:
    """Wrap PTB's send/edit methods once. False when PTB looks different from what we expect (then nothing is switched on)."""
    if _HOOKS["installed"]:
        return True
    try:
        import telegram as _tg
        from telegram.ext import ExtBot
    except Exception as e:                                              # noqa: BLE001
        log.info("hooks not installed: %s", e)
        return False
    specs = (("send_message", "text", 1), ("edit_message_text", "text", 0), ("send_photo", "caption", None),
             ("send_video", "caption", None), ("send_audio", "caption", None), ("send_document", "caption", None),
             ("send_animation", "caption", None), ("edit_message_caption", "caption", None))
    done = set()
    for name, arg, pos in specs:
        target = ExtBot if name in vars(ExtBot) else _tg.Bot            # the class the application's bot really uses
        orig = getattr(target, name, None)
        if not callable(orig) or getattr(orig, "_jt", False):
            continue
        setattr(target, name, _make_wrapper(orig, arg, pos))
        _HOOKS["orig"].append((target, name, orig))
        done.add(name)
    _HOOKS["installed"] = {"send_message", "edit_message_text"} <= done
    return _HOOKS["installed"]


def pe_apply_cfg(d: dict) -> None:
    """Called after every config load: map, switches, hooks. Premium emoji are ALWAYS on once a pack is saved."""
    pe = d.get("pemoji")
    table = _pe_load(pe)
    if table:
        if table != _PE["map"]:
            pe_set_map(table, str(pe.get("pack") or ""))
    elif not pe and _PE["map"]:
        pe_set_map({}, "")
    want_pe = bool(_PE["map"])
    want_sty = bool(CFG.get("btn_style"))
    if not _install_hooks():
        want_pe = want_sty = False
    _PE["on"], _STY["on"] = want_pe, want_sty
    CFG["pe_on"] = want_pe


async def pe_test(ctx, chat_id: int, kind: str) -> tuple:
    """Send one test message straight to Telegram (no safety net) → (accepted?, error text)."""
    _RAW["v"] = True
    try:
        if kind == "emoji":
            emoji, cid = next(iter(_PE["map"].items()))
            kb = Kb([[InlineKeyboardButton("Premium emoji", callback_data="noop", api_kwargs={"icon_custom_emoji_id": cid})]])
            await ctx.bot.send_message(chat_id, f'<tg-emoji emoji-id="{cid}">{emoji}</tg-emoji> premium emoji', reply_markup=kb)
        else:
            kb = Kb([[InlineKeyboardButton(n, callback_data="noop", api_kwargs={"style": n}) for n in ("primary", "success", "danger")]])
            await ctx.bot.send_message(chat_id, "🎨 button colours", reply_markup=kb)
        return True, ""
    except TelegramError as e:
        return False, str(e)[:160]
    finally:
        _RAW["v"] = False


async def pe_import_pack(ctx, raw: str) -> tuple:
    """Custom-emoji pack link(s) → MERGED into the saved emoji table.

    One link or many links in a single message (up to 20). Each pack emoji is paired
    with its normal emoji; an emoji already saved keeps its current premium version,
    so earlier packs win and later packs only fill the gaps. → (ok, text key, kwargs)"""
    raw = (raw or "").strip()
    names = re.findall(r"(?:addemoji|addstickers)/([A-Za-z0-9_]+)", raw)
    if not names:
        m = re.fullmatch(r"([A-Za-z0-9_]{3,64})", raw)
        names = [m.group(1)] if m else []
    names = list(dict.fromkeys(names))[:20]
    if not names:
        return False, "pe_why_link", {}
    saved = await db_get("sys/pemoji", {}) or {}
    table: dict = _pe_load(saved)
    if not table and _PE["map"]:
        table = dict(_PE["map"])
    before, done, failed = len(table), [], []
    for name in names:
        try:
            st = await ctx.bot.get_sticker_set(name)
        except TelegramError as e:
            failed.append(name)
            if len(names) == 1:
                return False, "pe_why_find", {"err": esc(str(e)[:120])}
            continue
        if str(getattr(st, "sticker_type", "") or "").lower() != "custom_emoji":
            failed.append(name)
            if len(names) == 1:
                return False, "pe_why_type", {}
            continue
        got = 0
        for s in st.stickers:
            key, cid = (getattr(s, "emoji", "") or "").replace("\ufe0f", ""), getattr(s, "custom_emoji_id", None)
            if key and cid and key not in table:
                table[key] = str(cid)
                got += 1
        done.append(name)
        log.info("pe import %s: +%d new, total %d", name, got, len(table))
    if not done or not table:
        return False, "pe_why_type", {}
    label = ", ".join(done) if len(done) <= 3 else f"{len(done)} packs"
    if failed:
        label += f" (failed: {', '.join(failed)})"
    payload = {"pack": label, "pairs": _pe_dump(table)}
    if not await db_put("sys/pemoji", payload):
        if not await db_put("sys/pemoji", payload):                     # one retry
            log.warning("pe import: save failed for %s (%d emoji)", label, len(table))
            return False, "pe_why_save", {}
    back = await db_get("sys/pemoji", {}) or {}
    saved_map = _pe_load(back)
    if len(saved_map) < len(table):
        log.warning("pe import: read-back mismatch (%s vs %d)", len(saved_map), len(table))
        return False, "pe_why_save", {}
    pe_set_map(saved_map, str(back.get("pack") or label))
    pe_apply_cfg({"pemoji": back})          # switch rendering on right away
    return True, "pe_pack_ok", {"pack": esc(label), "added": len(table) - before, "n": len(saved_map)}


async def pe_admin_view(cb: "CB", note: str = "") -> None:
    await load_cfg(force=True)
    pe_on, st_on = bool(CFG.get("pe_on")), bool(CFG.get("btn_style"))
    text = cb.t("pe_title", pe=status_word(cb.lang, pe_on), st=status_word(cb.lang, st_on),
                pack=esc(_PE["pack"] or "—"), n=len(_PE["map"]))
    rows = [[Btn(cb.t("b_pe_emoji", status=status_word(cb.lang, pe_on)), callback_data="sup_pe_emoji")],
            [Btn(cb.t("b_pe_style", status=status_word(cb.lang, st_on)), callback_data="sup_pe_style")],
            [Btn(cb.t("b_pe_pack"), callback_data="sup_pe_pack"), Btn(cb.t("b_pe_test"), callback_data="sup_pe_test")]]
    if _PE["map"]:
        rows.append([Btn(cb.t("b_pe_del"), callback_data="sup_pe_del")])
    rows.append(back_row(cb.lang, "panel_unified"))
    await cb.edit(text + (f"\n\n{note}" if note else ""), Kb(rows))


async def route_pe_admin(cb: "CB", data: str) -> None:
    chat_id = cb.q.message.chat_id
    if data == "sup_pe":
        await cb.answer()
        return await pe_admin_view(cb)
    if data == "sup_pe_pack":
        return await ask_input(cb, "pemoji", cb.t("pe_ask_pack"), "sup_pe")
    if data == "sup_pe_del":
        await db_del("sys/pemoji")
        await set_cfg(pe_on=False)
        pe_set_map({}, "")
        _PE["on"] = False
        await cb.answer()
        return await pe_admin_view(cb)
    if data in ("sup_pe_emoji", "sup_pe_style"):
        key, kind = ("pe_on", "emoji") if data == "sup_pe_emoji" else ("btn_style", "style")
        if CFG.get(key):                                                # switching off needs no checks
            await set_cfg(**{key: False})
            (_PE if kind == "emoji" else _STY)["on"] = False
            await cb.answer()
            return await pe_admin_view(cb)
        if kind == "emoji" and not _PE["map"]:
            return await cb.answer(cb.t("pe_not_ready"), True)
        if not _install_hooks():
            return await cb.answer(cb.t("pe_no_hooks"), True)
        ok, err = await pe_test(cb.ctx, chat_id, kind)
        if not ok:
            return await cb.answer(cb.t("pe_test_fail", err=err), True)
        await set_cfg(**{key: True})
        (_PE if kind == "emoji" else _STY)["on"] = True
        await cb.answer()
        return await pe_admin_view(cb, cb.t("pe_test_ok"))
    if data == "sup_pe_test":
        res = []
        for kind in (("emoji",) if _PE["map"] else ()) + ("style",):
            ok, err = await pe_test(cb.ctx, chat_id, kind)
            res.append(f"{'💎' if kind == 'emoji' else '🎨'} " + (cb.t("pe_test_ok") if ok else cb.t("pe_test_fail", err=err)))
        await cb.answer()
        return await pe_admin_view(cb, "\n".join(res))


def _photo_file(msg) -> tuple[str, int] | None:
    """(file_id, size) of a gallery photo, or of an image sent as a file; None otherwise."""
    if getattr(msg, "photo", None):
        ph = msg.photo[-1]
        return ph.file_id, ph.file_size or 0
    d = getattr(msg, "document", None)
    mime = (getattr(d, "mime_type", None) or "").lower()
    if d and mime.startswith("image/") and mime != "image/gif":
        return d.file_id, d.file_size or 0
    return None


# ── 🎨 sticker shape: ask first (rounded · square · circle), then build ──────
SHAPES = ("round", "sq", "circle")


def _shape_kb(lang: str, mid: int, with_font: bool, ft: str, cl: str = "w") -> Kb:
    rows = [[Btn(tx(lang, "b_shape_round"), callback_data=f"ss_round_{mid}"),
             Btn(tx(lang, "b_shape_sq"), callback_data=f"ss_sq_{mid}"),
             Btn(tx(lang, "b_shape_circle"), callback_data=f"ss_circle_{mid}")]]
    if with_font:                                                      # which font draws the caption?
        rows.append([Btn(("✅ " if ft == code else "") + tx(lang, key), callback_data=f"ss_f{code}_{mid}")
                     for code, key in (("auto", "b_font_auto"), ("ku", "b_font_ku"), ("en", "b_font_en"))])
        rows.append([Btn(("✅" if cl == code else "") + COLOR_DOTS[code], callback_data=f"ss_c{code}_{mid}") for code in COLORS])
    rows.append([Btn(tx(lang, "b_shape_cancel"), callback_data=f"ss_x_{mid}")])
    return Kb(rows)


async def ask_sticker_shape(update: Update, ctx, lang: str, kind: str) -> None:
    """A photo / video arrived → remember it and ask which shape the sticker should have."""
    msg, uid = update.effective_message, update.effective_user.id
    if not await gate_message(update, ctx, uid, lang):
        return
    seconds = 0
    if kind == "video":
        fid, size, seconds = _video_file(msg)
        if not ffmpeg_path():
            return await msg.reply_text(tx(lang, "vstk_noffmpeg"))
    else:
        fid, size = _photo_file(msg)
    if size > 20_000_000:                                              # bots can download up to 20 MB
        return await msg.reply_text(tx(lang, "mkstk_big"))
    mid = int(getattr(msg, "message_id", 0) or 0)
    old = await db_get(f"stkq/{uid}")                                  # forget questions nobody answered for an hour
    if isinstance(old, dict):
        for k, v in list(old.items()):
            if not isinstance(v, dict) or int(v.get("ts", 0)) < int(time.time()) - 3600:
                await db_del(f"stkq/{uid}/{k}")
    caption = clip((getattr(msg, "caption", None) or "").strip(), 80)
    await db_put(f"stkq/{uid}/{mid}", {"k": kind, "f": fid, "s": seconds, "ts": int(time.time()), "c": caption,
                                       "ft": "auto", "cl": "w"})
    text = tx(lang, "ss_ask") + (("\n\n" + tx(lang, "ss_font_hint")) if caption else "")
    await msg.reply_text(text, reply_markup=_shape_kb(lang, mid, bool(caption), "auto", "w"))


async def process_photo_sticker(update: Update, ctx, lang: str) -> None:
    await ask_sticker_shape(update, ctx, lang, "photo")


async def process_video_sticker(update: Update, ctx, lang: str) -> None:
    await ask_sticker_shape(update, ctx, lang, "video")


async def _build_sticker(ctx, uid: int, chat_id: int, lang: str, rec: dict, shape: str) -> str | None:
    """Download the user's media, render it in the chosen shape, deliver it. → None, or the key of an error text."""
    video = rec.get("k") == "video"
    await chat_action(ctx, chat_id, ChatAction.UPLOAD_VIDEO if video else ChatAction.UPLOAD_PHOTO)
    if not video and not importlib.util.find_spec("PIL"):
        raise RuntimeError("Pillow is missing — add `Pillow` to requirements.txt")
    tg_file = await ctx.bot.get_file(rec["f"])
    raw = bytes(await tg_file.download_as_bytearray())
    caption = (rec.get("c") or "").strip()
    font_choice = rec.get("ft") if rec.get("ft") in ("auto", "ku", "en") else "auto"
    color = rec.get("cl") if rec.get("cl") in COLORS else "w"
    if video:
        webm = await to_sticker_webm(raw, shape, caption, font_choice, color)
        if not webm:
            return "stk_fail"
        await deliver_sticker(ctx, uid, chat_id, lang, webm, "video")
        if int(rec.get("s", 0)) > 3:
            await ctx.bot.send_message(chat_id, tx(lang, "vstk_trim"))
        if caption and not text_supported(caption):
            await ctx.bot.send_message(chat_id, tx(lang, "stk_text_unsupported"))
        elif caption and font_fallback(caption, font_choice):
            note = tx(lang, "stk_font_missing") + (f"\n\n{font_diag(caption, font_choice)}" if is_super(uid) else "")
            await ctx.bot.send_message(chat_id, note)
        return None
    webp = await asyncio.to_thread(_static_sticker, raw, shape, caption, font_choice, color)
    if not webp:
        return "mkstk_fail"
    await deliver_sticker(ctx, uid, chat_id, lang, webp)
    if caption and not text_supported(caption):
        await ctx.bot.send_message(chat_id, tx(lang, "stk_text_unsupported"))
    elif caption and font_fallback(caption, font_choice):               # their font lacks some letters → say so
        note = tx(lang, "stk_font_missing") + (f"\n\n{font_diag(caption, font_choice)}" if is_super(uid) else "")
        await ctx.bot.send_message(chat_id, note)
    return None


async def choose_shape(cb: "CB", data: str) -> None:
    """ss_<round|sq|circle|x>_<message id> — the user answered the shape question."""
    parts = data.split("_", 2)
    if len(parts) != 3 or parts[1] not in SHAPES + ("x", "fauto", "fku", "fen") + tuple("c" + k for k in COLORS) or not parts[2].isdigit():
        return await cb.answer()
    shape, mid, uid, lang = parts[1], parts[2], cb.uid, cb.lang
    path, msg = f"stkq/{uid}/{mid}", cb.q.message
    if shape.startswith("f") or (len(shape) == 2 and shape[0] == "c"):  # 🔤 font / 🎨 colour row: remember it, mark it ✅
        cur = await db_get(path)
        if not isinstance(cur, dict):
            return await cb.answer(cb.t("ss_expired"), True)
        ft, cl = cur.get("ft", "auto"), cur.get("cl", "w")
        if shape.startswith("f"):
            ft = shape[1:]
            await db_put(f"{path}/ft", ft)
        else:
            cl = shape[1]
            await db_put(f"{path}/cl", cl)
        await cb.answer()
        try:
            await msg.edit_reply_markup(reply_markup=_shape_kb(lang, int(mid), True, ft, cl))
        except TelegramError:                                          # same choice tapped again → nothing changes
            pass
        return
    if shape == "x":                                                   # cancelled
        await db_del(path)
        await cb.answer()
        try:
            await msg.delete()
        except TelegramError:
            pass
        return
    rec = await db_get(path)
    if not isinstance(rec, dict):
        return await cb.answer(cb.t("ss_expired"), True)
    if not await acquire_lock(uid):
        return await cb.answer(cb.t("busy_msg"), True)
    err = None
    try:
        await cb.answer()
        await safe_edit(msg, tx(lang, "st_mkstk"))                    # replaces the question (buttons disappear)
        err = await _build_sticker(cb.ctx, uid, msg.chat_id, lang, rec, shape)
    except Exception as e:                                              # noqa: BLE001 — user gets a clean message
        await report_error(cb.ctx, e, "sticker_shape")
        err = "stk_fail" if rec.get("k") == "video" else "mkstk_fail"
    finally:
        await release_lock(uid)
    await db_del(path)
    if err:
        return await safe_edit(msg, tx(lang, err))
    try:
        await msg.delete()
    except TelegramError:
        pass


async def send_extra(cb: "CB", data: str) -> None:
    """dl_gif_<key> · dl_stk_<key> · dl_cmt_<key>"""
    parts = data.split("_", 2)
    if len(parts) != 3 or parts[1] not in ("gif", "stk", "cmt") or not safe_key(parts[2]):
        return await cb.answer()
    kind, key = parts[1], parts[2]
    src = await _src_for(cb, key)
    if not src:
        return await cb.answer(cb.t("session_expired"), True)
    if not await acquire_lock(cb.uid):
        return await cb.answer(cb.t("busy_msg"), True)
    chat_id = cb.q.message.chat_id
    try:
        await cb.answer(plain(cb.t(f"st_{kind}", bar="")).strip())
        if kind == "stk":
            await _extra_sticker(cb.ctx, chat_id, cb.lang, key, src, cb.uid)
        else:
            await {"gif": _extra_gif, "cmt": _extra_comments}[kind](cb.ctx, chat_id, cb.lang, key, src)
    except Exception as e:                                              # noqa: BLE001 — user gets a clean message
        await report_error(cb.ctx, e, f"extra_{kind}")
        try:
            await cb.ctx.bot.send_message(chat_id, cb.t(f"{kind}_fail"))
        except TelegramError:
            pass
    finally:
        await release_lock(cb.uid)


# ── audio on demand ──────────────────────────────────────────────────────────
async def send_audio_from_session(cb: CB, key: str):
    chat_id = cb.q.message.chat_id
    if not safe_key(key):
        return await cb.answer()
    fid = await db_get(f"fc/{key}/fid_a")                               # sent before → instant
    if isinstance(fid, str) and fid:
        await cb.answer()
        try:
            return await cb.ctx.bot.send_audio(chat_id, fid, caption=f"🎵 {bot_tag()}",
                                               reply_markup=audio_kb(cb.lang), **_UP)
        except TelegramError as e:
            log.info("cached audio failed (%s) → rebuild", e)
    s = await session_get(key)
    if not s or not s.get("audio"):                                     # session gone → rebuild from the link
        src = await _src_for(cb, key)
        m = await fetch_tiktok(src) if src else None
        if m and m["audio"]:
            s = {k: m[k] for k in ("audio", "a_title", "a_author", "title", "creator", "src")}
    if not s or not s.get("audio"):
        return await cb.answer(cb.t("session_expired"), True)
    await cb.answer(plain(cb.t("st_audio", bar="")).strip())
    await chat_action(cb.ctx, chat_id, ChatAction.UPLOAD_VOICE)
    try:
        res = await download_bytes(s["audio"])
    except TooBig:
        res = None
    if not res or sniff_kind(res[0]) in ("jpg", "png", "webp", "heic"):
        return await cb.ctx.bot.send_message(chat_id, cb.t("no_audio"))
    sent = await send_audio_file(cb.ctx, chat_id, s, res[0], res[1], audio_kb(cb.lang))
    if sent_kind(sent) == "audio":
        await save_fid(key, "fid_a", sent, "audio")


# ── shared admin helpers ─────────────────────────────────────────────────────
async def user_exists(uid: int) -> bool:
    return await db_get(f"users/{uid}/date") is not None


async def grant_vip(tid: int, on: bool) -> None:
    await load_cfg(force=True)
    (vip_set.add if on else vip_set.discard)(tid)
    await save_sys("vips")
    if not on:                                                    # removing VIP also ends a referral VIP
        vip_until.pop(tid, None)
        await db_del(f"sys/vip_until/{tid}")
    if await user_exists(tid):
        await db_put(f"users/{tid}/vip", on)


async def userinfo_text(lang: str, tid: int) -> str:
    ud = await db_get(f"users/{tid}")
    if not isinstance(ud, dict):
        return tx(lang, "user_not_found")
    return tx(lang, "userinfo", name=esc(ud.get("name") or "—"),
              user=f"@{esc(ud['user'])}" if ud.get("user") else "—", id=tid,
              rank=tx(lang, f"rank_{rank_key(tid)}"),
              blocked=tx(lang, "yes") if tid in blocked_set else tx(lang, "no"),
              lang=LANG_NAMES.get(user_lang(ud), "—"), al=esc(ud.get("al") or "—"), plink=profile_link(lang, tid),
              dl=fmt_num(ud.get("dl", 0)), date=esc(ud.get("date") or "—"))


async def export_users_txt(lang: str) -> tuple:
    """Every user, complete, as one UTF-8 text file. → (bytes, count)"""
    users = await all_users()
    ids = sorted((int(k) for k in users if str(k).isdigit()),
                 key=lambda i: ((users.get(str(i)) or {}).get("date") if isinstance(users.get(str(i)), dict) else "") or "", reverse=False)
    out = [tx(lang, "ul_header", n=len(ids), date=now_str()), "=" * 34, ""]
    for n, tid in enumerate(ids, 1):
        ud = users.get(str(tid))
        ud = ud if isinstance(ud, dict) else {}
        clean = lambda v: " ".join(str(v).split()) or "—"          # noqa: E731 — one line per field, never empty
        out.append(tx(lang, "ul_block", n=n, name=clean(ud.get("name") or ""),
                      user=f"@{ud['user']}" if ud.get("user") else "—", id=tid, al=clean(ud.get("al") or ""),
                      date=clean(ud.get("date") or ""), dl=int(ud.get("dl", 0) or 0),
                      rank=tx(lang, f"rank_{rank_key(tid)}"),
                      blocked=tx(lang, "yes") if tid in blocked_set else tx(lang, "no"),
                      botlang=LANG_NAMES.get(user_lang(ud), "—")))
        out.append("-" * 34)
    return ("\ufeff" + "\n".join(out) + "\n").encode("utf-8"), len(ids)


def confirm_kb(lang: str, yes_cb: str, no_cb: str) -> Kb:
    return Kb([[Btn(tx(lang, "b_confirm"), callback_data=yes_cb)], [Btn(tx(lang, "b_deny"), callback_data=no_cb)]])


async def list_menu(cb: CB, title_key: str, ids: list, back_to: str, extra_rows: list):
    """Render a removable list (admins / VIPs / super admins)."""
    lines = [f"• {await display_name(i)}" for i in ids]
    text = cb.t(title_key, count=len(ids)) + ("\n\n" + "\n".join(lines) if lines else "")
    await cb.edit(text, Kb(extra_rows + [back_row(cb.lang, back_to)]))


# ── ADMIN ────────────────────────────────────────────────────────────────────
async def show_panel(cb: CB):
    uid, lang = cb.uid, cb.lang
    n_users = len(await user_ids())
    rows = [
        [Btn(cb.t("b_adm_stats"), callback_data="adm_stats"),
         Btn(cb.t("b_adm_broadcast"), callback_data="adm_broadcast")],
        [Btn(cb.t("b_adm_block"), callback_data="adm_block"),
         Btn(cb.t("b_adm_unblock"), callback_data="adm_unblock")],
        [Btn(cb.t("b_adm_info"), callback_data="adm_userinfo")],
    ]
    if is_super(uid):
        rows.append([Btn("▬▬▬  🌌  ▬▬▬", callback_data="noop")])
        rows.append([Btn(cb.t("b_sup_admins"), callback_data="sup_admins"),
                     Btn(cb.t("b_sup_vip"), callback_data="sup_vips")])
        rows.append([Btn(cb.t("b_sup_channels"), callback_data="sup_channels"),
                     Btn(cb.t("b_sup_api"), callback_data="sup_api_settings")])
        rows.append([Btn(cb.t("b_sup_maint", status=status_word(lang, CFG.get("maintenance", False))),
                         callback_data="sup_toggle_maint")])
        rows.append([Btn(cb.t("b_sup_audio", status=status_word(lang, CFG.get("auto_audio", False))),
                         callback_data="sup_toggle_audio")])
        rows.append([Btn(cb.t("b_sup_ref"), callback_data="sup_ref"),
                     Btn(cb.t("b_sup_groups", status=status_word(lang, CFG.get("groups_on", True))),
                         callback_data="sup_toggle_groups")])
        rows.append([Btn(cb.t("b_sup_stars", status=status_word(lang, CFG.get("stars_on", False))),
                         callback_data="sup_stars")])
        rows.append([Btn(cb.t("b_sup_botlang"), callback_data="sup_bot_lang")])
        rows.append([Btn(cb.t("b_sup_users"), callback_data="sup_users_txt"),
                     Btn(cb.t("b_sup_activity"), callback_data="sup_activity")])
        rows.append([Btn(cb.t("b_sup_pe"), callback_data="sup_pe")])
    if is_owner(uid):
        rows.append([Btn("▬▬▬  👑  ▬▬▬", callback_data="noop")])
        rows.append([Btn(cb.t("b_own_super"), callback_data="own_super_adms"),
                     Btn(cb.t("b_own_welcome"), callback_data="own_welcome")])
        rows.append([Btn(cb.t("b_own_reset"), callback_data="own_reset_stats"),
                     Btn(cb.t("b_own_backup"), callback_data="own_backup")])
    rows.append(back_row(lang))
    await cb.edit(cb.t("panel_title", users=fmt_num(n_users), vip=len(vip_set),
                       blocked=len(blocked_set), dl=fmt_num(CFG.get("total_dl", 0))), Kb(rows))


async def set_wait_clear(uid: int) -> None:
    if DB_URL:
        await db_del(f"wait/{uid}")


async def ask_input(cb: CB, state: str, text: str, back_to: str):
    await set_wait(cb.uid, state)
    await cb.edit(text, Kb([cancel_row(cb.lang, back_to)]))


async def route_admin(cb: CB, data: str):
    lang = cb.lang
    if data == "panel_unified":
        return await show_panel(cb)

    if data == "adm_stats":
        users = len(await user_ids())
        text = cb.t("adm_stats", users=fmt_num(users), vip=len(vip_set), blocked=len(blocked_set),
                    admins=len(admins_set), channels=len(channels_list), dl=fmt_num(CFG.get("total_dl", 0)),
                    maint=status_word(lang, CFG.get("maintenance", False)), api=esc(CFG.get("active_api", "auto")))
        return await cb.edit(text, Kb([[Btn(cb.t("b_refresh"), callback_data="adm_stats")], back_row(lang, "panel_unified")]))

    if data == "adm_broadcast":
        return await ask_input(cb, "broadcast", cb.t("adm_broadcast_ask"), "panel_unified")
    if data == "adm_block":
        return await ask_input(cb, "blk_add", cb.t("adm_block_ask", write_id=cb.t("write_id")), "panel_unified")
    if data == "adm_unblock":
        return await ask_input(cb, "blk_rm", cb.t("adm_unblock_ask", write_id=cb.t("write_id")), "panel_unified")
    if data == "adm_userinfo":
        return await ask_input(cb, "info", cb.t("adm_info_ask", write_id=cb.t("write_id")), "panel_unified")


# ── SUPER ────────────────────────────────────────────────────────────────────
async def route_super(cb: CB, data: str):
    lang = cb.lang

    if data == "sup_toggle_maint":
        await set_cfg(maintenance=not CFG.get("maintenance", False))
        return await show_panel(cb)

    if data == "sup_toggle_groups":
        await set_cfg(groups_on=not CFG.get("groups_on", True))
        return await show_panel(cb)

    if data == "sup_pe" or data.startswith("sup_pe_"):                   # 💎 premium emoji + button colours
        return await route_pe_admin(cb, data)

    if data == "sup_activity":                                           # 🕵️ ask for a user ID
        return await ask_input(cb, "activity", cb.t("act_ask", write_id=cb.t("write_id")), "panel_unified")
    if data.startswith("sup_act_") and data[len("sup_act_"):].isdigit():   # refresh
        text, kb = await activity_view(lang, int(data[len("sup_act_"):]))
        return await cb.edit(text, kb)
    if data.startswith("sup_actt_") and data[len("sup_actt_"):].isdigit():  # the full log as a .txt file
        tid = int(data[len("sup_actt_"):])
        await cb.answer(cb.t("users_preparing"))
        return await cb.ctx.bot.send_document(
            cb.q.message.chat_id, InputFile(await activity_txt(lang, tid), filename=f"activity_{tid}.txt"), **_UP)

    if data == "sup_users_txt":                                          # 📄 every user, complete, as a .txt file
        await cb.answer(cb.t("users_preparing"))
        blob, n = await export_users_txt(lang)
        return await cb.ctx.bot.send_document(
            cb.q.message.chat_id, InputFile(blob, filename=f"users_{time.strftime('%Y-%m-%d')}.txt"),
            caption=cb.t("users_file_caption", n=n), **_UP)

    if data == "sup_ref":
        return await ref_admin_view(cb)
    if data == "sup_stars":
        return await stars_admin_view(cb)
    if data.startswith("sup_stars_"):
        return await route_stars_admin(cb, data)
    if data.startswith("sup_ref_"):
        return await route_ref_admin(cb, data)

    if data == "sup_toggle_audio":
        await set_cfg(auto_audio=not CFG.get("auto_audio", False))
        return await show_panel(cb)

    if data == "sup_bot_lang":
        cur = LANG_NAMES.get(CFG.get("default_lang", "ku"), "?")
        return await cb.edit(f"{cb.t('bot_lang_title')}\n\n{cb.t('lang_current', cur=cur)}",
                             Kb(lang_buttons("set_bot_lang_") + [back_row(lang, "panel_unified")]))

    if data.startswith("set_bot_lang_"):
        chosen = data[len("set_bot_lang_"):]
        if chosen in L:
            await set_cfg(default_lang=chosen)
            await cb.answer(cb.t("bot_lang_saved", lang=LANG_NAMES[chosen]), True)
        return await show_panel(cb)

    if data == "sup_api_settings":
        act = CFG.get("active_api", "auto")
        mark = lambda k: "✅ " if act == k else ""
        return await cb.edit(cb.t("api_title"), Kb([
            [Btn(f"{mark('auto')}Auto (TikWM → Hyper)", callback_data="sup_setapi_auto")],
            [Btn(f"{mark('tikwm')}TikWM", callback_data="sup_setapi_tikwm")],
            [Btn(f"{mark('hyper')}Hyper", callback_data="sup_setapi_hyper")],
            back_row(lang, "panel_unified"),
        ]))

    if data.startswith("sup_setapi_"):
        choice = data[len("sup_setapi_"):]
        if choice in ("auto", "tikwm", "hyper"):
            await set_cfg(active_api=choice)
        return await route_super(cb, "sup_api_settings")

    # ── admins ───────────────────────────────────────────────────────────────
    if data == "sup_admins":
        await load_cfg(force=True)
        ids = sorted(admins_set - super_admins_set - {OWNER_ID})
        rows = [[Btn(cb.t("b_add"), callback_data="sup_add_adm"), Btn(cb.t("b_remove"), callback_data="sup_rm_adm_list")]]
        return await list_menu(cb, "sup_admins_title", ids, "panel_unified", rows)

    if data == "sup_add_adm":
        return await ask_input(cb, "adm_add", cb.t("sup_add_adm_ask", write_id=cb.t("write_id")), "sup_admins")

    if data == "sup_rm_adm_list":
        ids = sorted(admins_set - super_admins_set - {OWNER_ID})
        if not ids:
            return await cb.answer("—", True)
        rows = [[Btn(f"❌ {plain(await display_name(i))}", callback_data=f"sup_cf_adm_{i}")] for i in ids]
        return await cb.edit(cb.t("sup_admins_title", count=len(ids)), Kb(rows + [back_row(lang, "sup_admins")]))

    if data.startswith("sup_cf_adm_"):
        tid = _tail_id(data)
        return await cb.edit(cb.t("confirm_rm", what=await display_name(tid)),
                             confirm_kb(lang, f"sup_do_adm_{tid}", "sup_admins"))

    if data.startswith("sup_do_adm_"):
        tid = _tail_id(data)
        await load_cfg(force=True)
        if tid not in (OWNER_ID,) and tid not in super_admins_set:
            admins_set.discard(tid); await save_sys("admins")
        await cb.answer(cb.t("act_adm_removed", id=tid), True)
        return await route_super(cb, "sup_admins")

    # ── VIPs ─────────────────────────────────────────────────────────────────
    if data == "sup_vips":
        await load_cfg(force=True)
        ids = sorted(vip_set - super_admins_set - {OWNER_ID})
        rows = [[Btn(cb.t("b_add_vip"), callback_data="sup_add_vip"), Btn(cb.t("b_rm_vip"), callback_data="sup_rm_vip_list")]]
        return await list_menu(cb, "sup_vip_title", ids, "panel_unified", rows)

    if data == "sup_add_vip":
        return await ask_input(cb, "vip_add", cb.t("sup_add_vip_ask", write_id=cb.t("write_id")), "sup_vips")

    if data == "sup_rm_vip_list":
        ids = sorted(vip_set - super_admins_set - {OWNER_ID})
        if not ids:
            return await cb.answer(cb.t("sup_ch_empty"), True)
        rows = [[Btn(f"❌ {plain(await display_name(i))}", callback_data=f"sup_cf_vip_{i}")] for i in ids]
        return await cb.edit(cb.t("sup_vip_title", count=len(ids)), Kb(rows + [back_row(lang, "sup_vips")]))

    if data.startswith("sup_cf_vip_"):
        tid = _tail_id(data)
        return await cb.edit(cb.t("confirm_rm", what=await display_name(tid)),
                             confirm_kb(lang, f"sup_do_vip_{tid}", "sup_vips"))

    if data.startswith("sup_do_vip_"):
        tid = _tail_id(data)
        await grant_vip(tid, False)
        await cb.answer(cb.t("act_vip_removed", id=tid), True)
        return await route_super(cb, "sup_vips")

    # ── channels ─────────────────────────────────────────────────────────────
    if data == "sup_channels":
        await load_cfg(force=True)
        body = "\n".join(f"• {esc(c)}" for c in channels_list) or cb.t("sup_ch_empty")
        rows = [[Btn(cb.t("b_add"), callback_data="sup_add_ch"), Btn(cb.t("b_remove"), callback_data="sup_rm_ch_list")],
                back_row(lang, "panel_unified")]
        return await cb.edit(f"{cb.t('sup_ch_title', count=len(channels_list))}\n\n{body}", Kb(rows))

    if data == "sup_add_ch":
        return await ask_input(cb, "add_ch", cb.t("sup_add_ch_ask", write_ch=cb.t("write_ch")), "sup_channels")

    if data == "sup_rm_ch_list":
        if not channels_list:
            return await cb.answer(cb.t("sup_ch_empty"), True)
        rows = [[Btn(f"❌ {c}", callback_data=f"sup_cf_ch_{c}")] for c in channels_list]
        return await cb.edit(cb.t("sup_ch_remove_q"), Kb(rows + [back_row(lang, "sup_channels")]))

    if data.startswith("sup_cf_ch_"):
        ch = data[len("sup_cf_ch_"):]
        return await cb.edit(cb.t("confirm_rm", what=esc(ch)), confirm_kb(lang, f"sup_do_ch_{ch}", "sup_channels"))

    if data.startswith("sup_do_ch_"):
        ch = data[len("sup_do_ch_"):]
        await load_cfg(force=True)
        if ch in channels_list:
            channels_list.remove(ch); await save_sys("channels")
        return await route_super(cb, "sup_channels")


# ── OWNER ────────────────────────────────────────────────────────────────────
async def route_owner(cb: CB, data: str):
    lang = cb.lang

    if data == "own_super_adms":
        await load_cfg(force=True)
        ids = sorted(super_admins_set - {OWNER_ID})
        rows = [[Btn(cb.t("b_add"), callback_data="own_add_sup"), Btn(cb.t("b_remove"), callback_data="own_rm_sup_list")]]
        return await list_menu(cb, "own_super_title", ids, "panel_unified", rows)

    if data == "own_add_sup":
        return await ask_input(cb, "sup_add", cb.t("own_add_sup_ask", write_id=cb.t("write_id")), "own_super_adms")

    if data == "own_rm_sup_list":
        ids = sorted(super_admins_set - {OWNER_ID})
        if not ids:
            return await cb.answer("—", True)
        rows = [[Btn(f"❌ {plain(await display_name(i))}", callback_data=f"own_cf_sup_{i}")] for i in ids]
        return await cb.edit(cb.t("own_super_title", count=len(ids)), Kb(rows + [back_row(lang, "own_super_adms")]))

    if data.startswith("own_cf_sup_"):
        tid = _tail_id(data)
        return await cb.edit(cb.t("confirm_rm", what=await display_name(tid)),
                             confirm_kb(lang, f"own_do_sup_{tid}", "own_super_adms"))

    if data.startswith("own_do_sup_"):
        tid = _tail_id(data)
        await load_cfg(force=True)
        super_admins_set.discard(tid); await save_sys("super_admins")
        await cb.answer(cb.t("act_sup_removed", id=tid), True)
        return await route_owner(cb, "own_super_adms")

    if data == "own_welcome":
        rows = [[Btn(cb.t("b_clear"), callback_data="own_clear_welcome")], cancel_row(lang)]
        await set_wait(cb.uid, "set_welcome")
        return await cb.edit(cb.t("write_welcome"), Kb(rows))

    if data == "own_clear_welcome":
        await set_cfg(welcome_msg="")
        return await show_panel(cb)

    if data == "own_reset_stats":
        return await cb.edit(cb.t("reset_confirm"), confirm_kb(lang, "own_do_reset", "panel_unified"))

    if data == "own_do_reset":
        await set_cfg(total_dl=0, total_users=0)
        await cb.answer(cb.t("reset_done"), True)
        return await show_panel(cb)

    if data == "own_backup":
        await cb.answer(cb.t("backup_prep"))
        payload = {"time": now_str(), "cfg": CFG, "users": await all_users(),
                   "sys": {k: fn() for k, fn in _SYS_KEYS.items()}}
        raw = json.dumps(payload, ensure_ascii=False, indent=2).encode()
        name = f"backup_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}.json"
        await cb.ctx.bot.send_document(cb.uid, InputFile(raw, filename=name), **_UP)


# ══════════════════════════════════════════════════════════════════════════════
# 10 · ADMIN TEXT PROMPTS  (state lives in Firebase → works across serverless instances)
# ══════════════════════════════════════════════════════════════════════════════
_NEEDS = {  # prompt → minimum role
    "broadcast": is_admin, "blk_add": is_admin, "blk_rm": is_admin, "info": is_admin,
    "adm_add": is_super, "vip_add": is_super, "add_ch": is_super,
    "sup_add": is_owner, "set_welcome": is_owner, "activity": is_super, "pemoji": is_super,
}


async def _copy_one(ctx, target: int, msg) -> bool:
    for attempt in range(2):
        try:
            await ctx.bot.copy_message(chat_id=target, from_chat_id=msg.chat_id, message_id=msg.message_id)
            return True
        except RetryAfter as e:
            await asyncio.sleep(min(float(e.retry_after), 5.0))
        except TelegramError:
            return False
    return False


async def run_broadcast(ctx, msg, lang: str, started: float) -> None:
    targets = await user_ids()
    status = await msg.reply_text(tx(lang, "broadcast_start", total=len(targets)))
    ok = fail = done = 0
    BATCH = 20                                   # ≈ 20 msg/s, below Telegram's 30/s limit
    while done < len(targets) and deadline_left(started) > 6:
        batch = targets[done:done + BATCH]
        res = await asyncio.gather(*(_copy_one(ctx, t, msg) for t in batch))
        ok += sum(res); fail += len(res) - sum(res); done += len(batch)
        if (done // BATCH) % 5 == 0 and done < len(targets):
            await safe_edit(status, tx(lang, "broadcast_progress", done=done, total=len(targets)))
        await asyncio.sleep(1.0)
    left = len(targets) - done
    await safe_edit(status, tx(lang, "broadcast_partial", ok=ok, fail=fail, left=left) if left
                    else tx(lang, "broadcast_done", ok=ok, fail=fail))


async def handle_prompt(update: Update, ctx, state: str, lang: str, started: float) -> None:
    msg, uid = update.effective_message, update.effective_user.id
    txt = (msg.text or "").strip()
    need = _NEEDS.get(state)
    if not need or not need(uid):
        return

    if state == "broadcast":
        return await run_broadcast(ctx, msg, lang, started)

    if state == "set_welcome":
        await set_cfg(welcome_msg=msg.text_html or "")
        return await msg.reply_text(tx(lang, "welcome_set"))

    if state == "pemoji":                                                # 💎 an emoji pack link
        ok, key, kw = await pe_import_pack(ctx, txt)
        return await msg.reply_text(tx(lang, key, **kw) if ok else tx(lang, "pe_pack_bad", why=tx(lang, key, **kw)))

    if state == "add_ch":
        ch = txt if txt.startswith("@") else ""
        if not re.fullmatch(r"@[A-Za-z][A-Za-z0-9_]{3,31}", ch):
            return await msg.reply_text(tx(lang, "act_ch_bad"))
        try:
            me = await ctx.bot.get_chat_member(ch, ctx.bot.id)
            good = me.status in (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER)
        except TelegramError:
            good = False
        if not good:
            return await msg.reply_text(tx(lang, "ch_not_admin", ch=esc(ch)))
        await load_cfg(force=True)
        if ch not in channels_list:
            channels_list.append(ch); await save_sys("channels")
        return await msg.reply_text(tx(lang, "sup_ch_added", ch=esc(ch)))

    # ── everything below expects a numeric Telegram ID ───────────────────────
    if not txt.isdigit():
        return await msg.reply_text(tx(lang, "invalid_id"))
    tid = int(txt)
    await load_cfg(force=True)

    if state == "blk_add":
        if is_super(tid) or (is_admin(tid) and not is_super(uid)):
            return await msg.reply_text(tx(lang, "cant_touch"))
        blocked_set.add(tid); await save_sys("blocked")
        return await msg.reply_text(tx(lang, "act_blocked", id=tid))
    if state == "blk_rm":
        blocked_set.discard(tid); await save_sys("blocked")
        return await msg.reply_text(tx(lang, "act_unblocked", id=tid))
    if state == "info":
        return await msg.reply_text(await userinfo_text(lang, tid))
    if state == "activity":
        text, kb = await activity_view(lang, tid)
        return await msg.reply_text(text, reply_markup=kb)
    if state == "adm_add":
        admins_set.add(tid); await save_sys("admins")
        return await msg.reply_text(tx(lang, "act_adm_added", id=tid))
    if state == "sup_add":
        super_admins_set.add(tid); admins_set.add(tid); await save_sys("super_admins", "admins")
        return await msg.reply_text(tx(lang, "act_sup_added", id=tid))
    if state == "vip_add":
        await grant_vip(tid, True)
        return await msg.reply_text(tx(lang, "act_vip_added", id=tid))


# ══════════════════════════════════════════════════════════════════════════════
# 11 · THE DOWNLOAD PIPELINE
# ══════════════════════════════════════════════════════════════════════════════
_last_error_ping = 0.0


async def report_error(ctx, err: BaseException, where: str = "") -> None:
    """Log + tell the owner (max once a minute per instance, so we never spam)."""
    global _last_error_ping
    log.error("ERROR %s: %s\n%s", where, err, "".join(traceback.format_exception(err))[-1500:])
    if time.time() - _last_error_ping < 60:
        return
    _last_error_ping = time.time()
    try:
        await ctx.bot.send_message(
            OWNER_ID, f"⚠️ <b>Error</b> {esc(where)}\n<code>{esc(type(err).__name__)}: {esc(clip(str(err), 300))}</code>")
    except TelegramError:
        pass


async def del_user_link(update: Update, ctx) -> None:
    """v60: after the file was delivered, remove the user's own link message (private chats only)."""
    try:
        if not CFG.get("del_link", True):
            return
        msg, usr, chat = update.effective_message, update.effective_user, update.effective_chat
        if not msg or not usr or not chat or chat.type != "private":
            return
        fu = msg.from_user
        if not fu or fu.is_bot or fu.id != usr.id:                      # a button press → the message is the bot's own: never touch it
            return
        await ctx.bot.delete_message(chat.id, msg.message_id)
    except Exception:                                                  # noqa: BLE001 — cosmetic only
        pass


async def process_link(update: Update, ctx, url: str, lang: str, started: float) -> None:
    msg, uid, chat_id = update.effective_message, update.effective_user.id, update.effective_chat.id

    if not await gate_message(update, ctx, uid, lang):
        return
    if not await acquire_lock(uid):
        return await msg.reply_text(tx(lang, "busy_msg"))

    if update.effective_chat.type != "private":                       # groups: answer as a reply to the link
        ctx = _ReplyCtx(ctx, chat_id, msg.message_id)

    status = None
    try:
        quality = await user_quality(uid)
        status = await msg.reply_text(tx(lang, "st_search", bar=bar(1)))

        # ⚡ repeated link → Telegram already holds the file: send it by file_id (no API call / download / upload)
        cached = await send_from_cache(ctx, chat_id, lang, url, quality)
        if cached:
            await count_download(uid, ctx)
            await hist_add(uid, cached)
            try:
                await status.delete()
            except TelegramError:
                pass
            await del_user_link(update, ctx)
            return

        media = await fetch_tiktok(url)
        if not media:
            return await safe_edit(status, tx(lang, "invalid_link"))

        try:                                                           # metadata + link map for the cache
            await remember_media(media, url)
        except Exception as e:                                         # noqa: BLE001 — never block a download
            log.info("remember_media failed: %s", e)

        # remember what the ".MP3" button needs
        if media["audio"]:
            await session_save(media["key"], {k: media[k] for k in ("audio", "a_title", "a_author", "title", "creator", "src")})

        await safe_edit(status, tx(lang, "st_download", bar=bar(3)))
        auto_audio = bool(CFG.get("auto_audio"))
        audio_only = quality == "audio" and bool(media["audio"]) and not media["images"]
        kb = result_kb(lang, media, with_audio=not auto_audio)
        delivered = False

        async def send_video_now(q: str) -> bool:
            data, big = await fetch_video(media, q)
            if data:
                await safe_edit(status, tx(lang, "st_upload", bar=bar(4)))
                await chat_action(ctx, chat_id, ChatAction.UPLOAD_VIDEO)
                sent = await send_video_file(ctx, chat_id, media, data, kb)
                kind = sent_kind(sent)
                if kind == "video":      # only a real video may be cached as the video file_id
                    await save_fid(media["key"], "fid_sd" if q == "sd" else "fid_hd", sent, "video")
                elif kind == "audio":    # the "video" URL really served the music
                    await save_fid(media["key"], "fid_a", sent, "audio")
                return True
            if big:                                                    # > 50 MB → link button
                await ctx.bot.send_message(chat_id, f"{build_caption(media)}\n\n{tx(lang, 'too_big')}",
                                           reply_markup=result_kb(lang, media, not auto_audio, direct=big))
                return True
            return False

        if audio_only:                                                 # quality = "audio only" → MP3 instead of video
            auto_audio = True

        elif media["images"]:                                          # ── photo post
            limit = int(CFG.get("vip_photos" if is_vip(uid) else "max_photos", 15))
            files = await fetch_images(media["images"], limit)
            if not files:
                return await safe_edit(status, tx(lang, "dl_fail"))
            await safe_edit(status, tx(lang, "st_upload", bar=bar(4)))
            await chat_action(ctx, chat_id, ChatAction.UPLOAD_PHOTO)
            n = await send_photo_album(ctx, chat_id, media, files)
            if n:
                await ctx.bot.send_message(chat_id, tx(lang, "photos_done", n=n), reply_markup=kb)
                delivered = True

        elif media["videos"]:                                          # ── video post
            delivered = await send_video_now(quality)

        elif media["audio"]:                                           # ── sound-only result
            auto_audio = True

        # automatic MP3 (panel toggle, or the user's "audio only" quality) — only if we still have time
        if auto_audio and media["audio"] and (not delivered or deadline_left(started) > 12):
            try:
                res = await download_bytes(media["audio"], timeout=max(10.0, min(30.0, deadline_left(started) - 8)))
            except TooBig:
                res = None
            if res and sniff_kind(res[0]) not in ("jpg", "png", "webp", "heic"):
                sent_a = await send_audio_file(ctx, chat_id, media, res[0], res[1], audio_kb(lang))
                if sent_kind(sent_a) == "audio":
                    await save_fid(media["key"], "fid_a", sent_a, "audio")
                delivered = True

        if audio_only and not delivered and media["videos"]:           # MP3 failed → fall back to the video
            delivered = await send_video_now("hd")

        if not delivered:
            return await safe_edit(status, tx(lang, "dl_fail"))

        await count_download(uid, ctx)
        await hist_add(uid, media)
        try:
            await status.delete()
        except TelegramError:
            pass
        await del_user_link(update, ctx)

    except Exception as e:                                              # noqa: BLE001 — user gets a clean message
        await report_error(ctx, e, "process_link")
        if status:
            await safe_edit(status, tx(lang, "dl_fail"))
    finally:
        await release_lock(uid)


async def process_avatar(update: Update, ctx, username: str, lang: str, started: float) -> None:
    """Profile hub: HD picture + info card (followers, likes, bio …) with buttons for the secret
    stories, the latest videos and the picture as an uncompressed file."""
    msg, uid, chat_id = update.effective_message, update.effective_user.id, update.effective_chat.id

    if not await gate_message(update, ctx, uid, lang):
        return
    if not await acquire_lock(uid):
        return await msg.reply_text(tx(lang, "busy_msg"))

    status = None
    try:
        status = await msg.reply_text(tx(lang, "st_search", bar=bar(1)))
        info = await fetch_profile(username)
        if not info:
            return await safe_edit(status, tx(lang, "no_avatar"))
        if info.get("private"):
            return await safe_edit(status, tx(lang, "private_account"))

        followed = bool(_USER_RE.fullmatch(info["user"])) and await is_following(uid, info["user"])
        card, kb = profile_card(lang, info), profile_kb(lang, info["user"], followed)
        await safe_edit(status, tx(lang, "st_avatar", bar=bar(3)))
        res = None
        if info.get("pic"):
            try:
                res = await download_bytes(info["pic"], max_bytes=20_000_000, timeout=25)
            except TooBig:
                res = None
        if res:
            await safe_edit(status, tx(lang, "st_upload", bar=bar(4)))
            await chat_action(ctx, chat_id, ChatAction.UPLOAD_PHOTO)
            await send_avatar_photo(ctx, chat_id, lang, info["user"], res[0], res[1], kb, caption=card)
        else:                                            # no picture → the card alone is still useful
            await ctx.bot.send_message(chat_id, card, reply_markup=kb)

        await db_incr("sys/cfg/total_dl")
        await db_incr(f"users/{uid}/dl")
        try:
            await status.delete()
        except TelegramError:
            pass

    except Exception as e:                                              # noqa: BLE001
        await report_error(ctx, e, "process_avatar")
        if status:
            await safe_edit(status, tx(lang, "dl_fail"))
    finally:
        await release_lock(uid)


async def send_profile_file(cb: "CB", username: str) -> None:
    """The profile picture as a FILE — Telegram doesn't recompress it."""
    await cb.answer(plain(cb.t("st_avatar", bar="")).strip())
    chat_id = cb.q.message.chat_id
    info = await fetch_profile(username)
    res = None
    if info and not info.get("private") and info.get("pic"):
        try:
            res = await download_bytes(info["pic"], max_bytes=20_000_000, timeout=25)
        except TooBig:
            res = None
    if not res:
        return await cb.ctx.bot.send_message(chat_id, cb.t("no_avatar"))
    await chat_action(cb.ctx, chat_id, ChatAction.UPLOAD_DOCUMENT)
    kind = sniff_kind(res[0])
    ext = kind if kind in ("jpg", "png", "webp") else _ext(res[1], "jpg")
    await cb.ctx.bot.send_document(
        chat_id, InputFile(res[0], filename=f"{safe_name(info['user'], 'profile')}_HD.{ext}"),
        caption=tx(cb.lang, "avatar_caption", user=esc(info["user"]), bot=esc(BOT_USERNAME)),
        reply_markup=Kb([[Btn(cb.t("b_delete"), callback_data="close")]]), **_UP)


def latest_kb(lang: str, left: int = 0) -> Kb:
    rows = []
    if left > 0:
        rows.append([Btn(tx(lang, "b_story_more", left=left), callback_data="latest_more")])
    rows.append([Btn(tx(lang, "b_delete"), callback_data="close")])
    return Kb(rows)


def _ytdlp_download_sync(url: str) -> bytes | None:
    """Download one TikTok video through yt-dlp (its CDN URLs 403 without cookies)."""
    try:
        from yt_dlp import YoutubeDL
    except Exception:                                                      # noqa: BLE001
        return None
    try:
        with tempfile.TemporaryDirectory() as td:
            out = os.path.join(td, "v.%(ext)s")
            opts = {"quiet": True, "no_warnings": True, "socket_timeout": 15, "retries": 1,
                    "outtmpl": out, "format": "bv*[height<=1080]+ba/b[height<=1080]/b",
                    "max_filesize": TG_MAX_BYTES}
            with YoutubeDL(opts) as ydl:
                ydl.download([url])
            for fn in os.listdir(td):
                fp = os.path.join(td, fn)
                if os.path.getsize(fp) > 2048:
                    with open(fp, "rb") as fh:
                        return fh.read()
    except Exception as e:                                                 # noqa: BLE001
        log.info("ytdlp download %s failed: %s", url, e)
    return None


async def _send_latest_item(ctx, chat_id: int, lang: str, m: dict) -> bool:
    """Download + upload ONE video of the batch → True when something was delivered."""
    await chat_action(ctx, chat_id, ChatAction.UPLOAD_VIDEO)
    data, big = await fetch_video(m)
    if not data and "tiktok.com" in (m.get("src") or ""):
        try:
            data = await asyncio.wait_for(
                asyncio.to_thread(_ytdlp_download_sync, m["src"]), 45)
        except Exception:                                                  # noqa: BLE001
            data = None
    if data and sniff_kind(data) != "video":             # a 'video' link that serves audio / junk
        data = None
    try:
        if data:
            await send_video_file(ctx, chat_id, m, data, result_kb(lang, m, False))
            return True
        if big and _valid_button_url(big):                # > 50 MB → link button
            await ctx.bot.send_message(chat_id, f"{build_caption(m)}\n\n{tx(lang, 'too_big')}",
                                       reply_markup=result_kb(lang, m, False, direct=big))
            return True
    except TelegramError as e:
        log.info("latest video not sent: %s", e)
    return False


async def process_latest(update: Update, ctx, username: str, lang: str, started: float,
                         resume: dict | None = None) -> None:
    """Latest videos of an account — LATEST_FREE for everyone, LATEST_VIP for VIP — sent in
    time-boxed batches; `resume` continues where the last batch stopped."""
    msg, uid, chat_id = update.effective_message, update.effective_user.id, update.effective_chat.id

    if not await gate_message(update, ctx, uid, lang):
        return
    if not await acquire_lock(uid):
        return await msg.reply_text(tx(lang, "busy_msg"))

    status = None
    try:
        if resume is None:
            status = await msg.reply_text(tx(lang, "st_latest", bar=bar(1)))
            items = await fetch_latest(username, LATEST_VIP if is_vip(uid) else LATEST_FREE)
            if items is None:
                return await safe_edit(status, tx(lang, "latest_unavailable"))
            if not items:
                return await safe_edit(status, tx(lang, "latest_none", user=esc(username)))
            await safe_edit(status, tx(lang, "latest_header", user=esc(username), n=len(items)))
            idx = 0
        else:
            items, idx = resume["items"], int(resume.get("next") or 0)
        total = len(items)

        sent = 0
        while idx < total and deadline_left(started) >= 14:      # videos are heavy → bigger safety margin
            if await _send_latest_item(ctx, chat_id, lang, items[idx]):
                sent += 1
            idx += 1

        left = total - idx
        if left > 0:                                     # out of time → remember the rest for the button
            await session_save(f"latest_{uid}", {"user": username, "items": items, "next": idx})
        if not sent and left <= 0:
            if status:
                return await safe_edit(status, tx(lang, "dl_fail"))
            return await msg.reply_text(tx(lang, "dl_fail"))

        text = tx(lang, "latest_partial", n=sent, left=left) if left > 0 else tx(lang, "latest_done", n=sent)
        if left <= 0 and not is_vip(uid) and total >= LATEST_FREE:
            text += "\n\n" + tx(lang, "latest_vip_hint", free=LATEST_FREE, vip=LATEST_VIP)
        await ctx.bot.send_message(chat_id, text, reply_markup=latest_kb(lang, left))
        if resume is None and sent:
            await db_incr("sys/cfg/total_dl")
            await db_incr(f"users/{uid}/dl")

    except Exception as e:                                              # noqa: BLE001
        await report_error(ctx, e, "process_latest")
        if status:
            await safe_edit(status, tx(lang, "dl_fail"))
    finally:
        await release_lock(uid)


def story_kb(lang: str, left: int = 0) -> Kb:
    rows = []
    if left > 0:
        rows.append([Btn(tx(lang, "b_story_more", left=left), callback_data="story_more")])
    rows.append([Btn(tx(lang, "b_story_again"), callback_data="ask_story")])
    rows.append([Btn(tx(lang, "b_delete"), callback_data="close")])
    return Kb(rows)


async def _send_story_item(ctx, chat_id: int, username: str, lang: str, it: dict, i: int, total: int) -> bool:
    """Download ONE story item and upload it to Telegram → True when it was delivered."""
    await chat_action(ctx, chat_id, ChatAction.UPLOAD_VIDEO if it.get("type") == "video" else ChatAction.UPLOAD_PHOTO)
    try:
        res = await download_bytes(it["url"], max_bytes=TG_MAX_BYTES, timeout=30)
    except TooBig:
        res = None
    if not res:
        return False
    data, ctype = res
    kind = sniff_kind(data)
    if kind == "video" and not media_complete(data, kind):   # cut-off video → skip the item, don't send a broken file
        return False
    if kind == "audio":                              # link gave only the music → show the picture instead
        res2 = None
        if it.get("cover"):
            try:
                res2 = await download_bytes(it["cover"], max_bytes=20_000_000, timeout=20)
            except TooBig:
                res2 = None
        if not res2 or sniff_kind(res2[0]) not in ("jpg", "png", "webp"):
            return False
        data, ctype = res2
        kind = sniff_kind(data)
    is_video = kind == "video" or (kind == "unknown" and it.get("type") == "video"
                                   and not ctype.startswith("image"))
    cap = tx(lang, "story_caption", user=esc(username), i=i, n=total,
             when=story_when(it.get("ts") or 0), bot=esc(BOT_USERNAME))
    name = f"{safe_name(username)}_story_{i}"
    try:
        if kind == "heic":                           # Telegram can't show HEIC as a photo
            await ctx.bot.send_document(chat_id, InputFile(data, filename=name + ".heic"), caption=cap, **_UP)
        elif is_video:
            try:
                await ctx.bot.send_video(chat_id, InputFile(data, filename=name + ".mp4"), caption=cap,
                                         duration=it.get("dur") or None, supports_streaming=True, **_UP)
            except BadRequest:
                await ctx.bot.send_document(chat_id, InputFile(data, filename=name + ".mp4"), caption=cap, **_UP)
        else:
            ext = kind if kind in ("jpg", "png", "webp") else _ext(ctype, "jpg")
            try:
                if len(data) > TG_PHOTO_MAX:
                    raise BadRequest("too large")
                await ctx.bot.send_photo(chat_id, InputFile(data, filename=f"{name}.{ext}"), caption=cap, **_UP)
            except BadRequest:
                await ctx.bot.send_document(chat_id, InputFile(data, filename=f"{name}.{ext}"), caption=cap, **_UP)
        return True
    except TelegramError as e:
        log.info("story item %s not sent: %s", i, e)
        return False


async def process_story(update: Update, ctx, username: str, lang: str, started: float,
                        resume: dict | None = None) -> None:
    """Secret story viewer: the bot (never the user's account) fetches the stories,
    so nothing is registered in the target's viewer list.
    A long list is sent in time-boxed batches; `resume` continues where the last batch stopped."""
    msg, uid, chat_id = update.effective_message, update.effective_user.id, update.effective_chat.id

    if not await gate_message(update, ctx, uid, lang):
        return
    if not await acquire_lock(uid):
        return await msg.reply_text(tx(lang, "busy_msg"))

    status = None
    try:
        if resume is None:
            status = await msg.reply_text(tx(lang, "st_story", bar=bar(1)))
            items = await fetch_story(username)
            if items is None:
                return await safe_edit(status, tx(lang, "story_unavailable"))
            if not items:
                return await safe_edit(status, tx(lang, "no_story", user=esc(username)), story_kb(lang))
            limit = STORY_MAX_VIP if is_vip(uid) else STORY_MAX
            items = items[-limit:]                       # newest N, oldest → newest like the app
            n_vid = sum(1 for x in items if x.get("type") == "video")
            await safe_edit(status, tx(lang, "story_header", user=esc(username), n=len(items),
                                       v=n_vid, p=len(items) - n_vid))
            idx = 0
        else:
            items, idx = resume["items"], int(resume.get("next") or 0)
        total = len(items)

        sent = 0
        while idx < total and deadline_left(started) >= 10:
            if await _send_story_item(ctx, chat_id, username, lang, items[idx], idx + 1, total):
                sent += 1
            idx += 1

        left = total - idx
        if left > 0:                                     # out of time → remember the rest for the button
            await session_save(f"story_{uid}", {"user": username, "items": items, "next": idx})
        if not sent and left <= 0:
            if status:
                return await safe_edit(status, tx(lang, "dl_fail"))
            return await msg.reply_text(tx(lang, "dl_fail"))

        await ctx.bot.send_message(
            chat_id,
            tx(lang, "story_partial", n=sent, left=left) if left > 0 else tx(lang, "story_done", n=sent),
            reply_markup=story_kb(lang, left))
        if resume is None and sent:
            await db_incr("sys/cfg/total_dl")
            await db_incr(f"users/{uid}/dl")      # the header card stays as a summary of the batch

    except Exception as e:                                              # noqa: BLE001
        await report_error(ctx, e, "process_story")
        if status:
            await safe_edit(status, tx(lang, "dl_fail"))
    finally:
        await release_lock(uid)


def tag_mp3(data: bytes, title: str, performer: str, cover: bytes | None = None) -> bytes:
    """Write title + artist into the file's OWN ID3v2.3 tag, so players and saved copies show the
    new names too (Telegram's own display comes from the send parameters). MP3 only; any other
    format — or anything unexpected — is returned untouched."""
    try:
        if data[:3] == b"ID3" and len(data) > 10:
            size = (data[6] << 21) | (data[7] << 14) | (data[8] << 7) | data[9]
            audio = data[10 + size + (10 if data[5] & 0x10 else 0):]       # drop the old ID3v2 tag
        else:
            audio = data
        if not (len(audio) > 2 and audio[0] == 0xFF and (audio[1] & 0xE0) == 0xE0):
            return data                                                      # not MP3 frames
        def frame(fid: bytes, text: str) -> bytes:
            body = b"\x01" + text.encode("utf-16") + b"\x00\x00"             # UTF-16 (BOM) + terminator
            return fid + len(body).to_bytes(4, "big") + b"\x00\x00" + body
        frames = frame(b"TIT2", title) + frame(b"TPE1", performer)
        if cover:                                            # APIC: embedded cover picture
            body = b"\x00image/jpeg\x00\x03\x00" + cover
            frames += b"APIC" + len(body).to_bytes(4, "big") + b"\x00\x00" + body
        n = len(frames)
        sync = bytes([(n >> 21) & 0x7F, (n >> 14) & 0x7F, (n >> 7) & 0x7F, n & 0x7F])
        return b"ID3\x03\x00\x00" + sync + frames + audio
    except Exception:                                                        # noqa: BLE001
        return data


def _aedit_field(msg) -> str | None:
    """'title' / 'performer' when the user is replying to one of the bot's 'type the new name' prompts."""
    r = getattr(msg, "reply_to_message", None)
    if not r or not r.from_user or not r.from_user.is_bot or not r.text:
        return None
    head = r.text.split("\n")[0].strip()
    for key, field in (("ask_aedit_title", "title"), ("ask_aedit_perf", "performer")):
        if head in {plain(tx(l, key, cur="")).split("\n")[0] for l in L}:
            return field
    return None


async def handle_audio_edit(update: Update, ctx, field: str, text: str, lang: str) -> None:
    """The user's reply to an 'edit name' prompt → the SAME audio message is re-published
    in place with the new title / artist (falls back to send-new + delete-old)."""
    msg, uid = update.effective_message, update.effective_user.id
    if not await gate_message(update, ctx, uid, lang):
        return
    value = clip(" ".join((text or "").split()), 60)
    if not value:
        return await msg.reply_text(tx(lang, "aedit_empty"))
    s = await session_get(f"aedit_{uid}")
    if not s or s.get("field") != field or not s.get("file_id"):
        return await msg.reply_text(tx(lang, "aedit_expired"))
    if value == (s.get(field) or ""):
        return await msg.reply_text(tx(lang, "aedit_same"))

    chat_id, mid = int(s["chat"]), int(s["mid"])
    title = value if field == "title" else (s.get("title") or "TikTok")
    perf = value if field == "performer" else (s.get("performer") or "TikTok")
    try:
        f = await ctx.bot.get_file(s["file_id"])
        data = bytes(await f.download_as_bytearray())
    except Exception as e:                                                   # noqa: BLE001
        log.info("audio edit: cannot fetch the file: %s", e)
        return await msg.reply_text(tx(lang, "aedit_fail"))

    data = tag_mp3(data, title, perf)
    is_m4a = data[4:8] == b"ftyp"
    fn = f"{safe_name(title, 'audio')}.{'m4a' if is_m4a else 'mp3'}"
    caption = pe_text(f"🎵 <a href=\"https://t.me/{BOT_USERNAME}\">@{esc(BOT_USERNAME)}</a>")
    try:
        await ctx.bot.edit_message_media(
            chat_id=chat_id, message_id=mid,
            media=InputMediaAudio(InputFile(data, filename=fn), caption=caption, parse_mode=ParseMode.HTML,
                                  title=title, performer=perf, duration=_to_int(s.get("dur")) or None),
            reply_markup=audio_kb(lang), **_UP)
    except TelegramError as e:
        log.info("audio edit: edit_message_media failed (%s) → re-sending", e)
        try:
            await send_audio_file(ctx, chat_id, {"a_title": title, "a_author": perf}, data,
                                  "audio/mp4" if is_m4a else "audio/mpeg", audio_kb(lang))
            try:
                await ctx.bot.delete_message(chat_id, mid)
            except TelegramError:
                pass
        except TelegramError as e2:
            log.info("audio edit: re-send failed: %s", e2)
            return await msg.reply_text(tx(lang, "aedit_fail"))

    for m_id in (msg.message_id, getattr(msg.reply_to_message, "message_id", None)):   # tidy the chat
        if m_id:
            try:
                await ctx.bot.delete_message(chat_id, m_id)
            except TelegramError:
                pass


def _cover_jpeg(data: bytes) -> bytes | None:
    """Square 320x320 JPEG for Telegram audio thumbnails / ID3 APIC."""
    try:
        import io
        from PIL import Image
        im = Image.open(io.BytesIO(data)).convert("RGB")
        w, h = im.size
        side = min(w, h)
        im = im.crop(((w - side) // 2, (h - side) // 2, (w + side) // 2, (h + side) // 2))
        im = im.resize((320, 320))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=85)
        return buf.getvalue()
    except Exception:                                                        # noqa: BLE001
        return None


def _is_cover_reply(msg) -> bool:
    r = getattr(msg, "reply_to_message", None)
    if not r or not r.from_user or not r.from_user.is_bot or not r.text:
        return False
    heads = {plain(tx(l, "ask_aedit_cover")).split("\n")[0] for l in L}
    return r.text.split("\n")[0].strip() in heads


async def handle_audio_cover(update: Update, ctx, lang: str) -> None:
    """Photo reply → same audio message re-published with the new cover."""
    msg, uid = update.effective_message, update.effective_user.id
    if not await gate_message(update, ctx, uid, lang):
        return
    s = await session_get(f"aedit_{uid}")
    if not s or s.get("field") != "cover" or not s.get("file_id"):
        return await msg.reply_text(tx(lang, "aedit_expired"))
    pf = _photo_file(msg)
    try:
        f = await ctx.bot.get_file(pf[0])
        cover = _cover_jpeg(bytes(await f.download_as_bytearray()))
        f2 = await ctx.bot.get_file(s["file_id"])
        data = bytes(await f2.download_as_bytearray())
    except Exception as e:                                                   # noqa: BLE001
        log.info("audio cover: fetch failed: %s", e)
        return await msg.reply_text(tx(lang, "aedit_fail"))
    if not cover:
        return await msg.reply_text(tx(lang, "aedit_fail"))
    title, perf = s.get("title") or "TikTok", s.get("performer") or "TikTok"
    if not (data[:3] == b"ID3" or (len(data) > 2 and data[0] == 0xFF and (data[1] & 0xE0) == 0xE0)):
        conv = await asyncio.to_thread(_au_ffmpeg_sync, data, "", "mp3", ["-b:a", "192k"])
        if conv:
            data = conv                              # MP3 so the cover embeds inside the file
    data = tag_mp3(data, title, perf, cover)
    is_m4a = data[4:8] == b"ftyp"
    fn = f"{safe_name(title, 'audio')}.{'m4a' if is_m4a else 'mp3'}"
    caption = pe_text(f"🎵 <a href=\"https://t.me/{BOT_USERNAME}\">@{esc(BOT_USERNAME)}</a>")
    chat_id, mid = int(s["chat"]), int(s["mid"])
    try:
        await ctx.bot.edit_message_media(
            chat_id=chat_id, message_id=mid,
            media=InputMediaAudio(InputFile(data, filename=fn), caption=caption, parse_mode=ParseMode.HTML,
                                  title=title, performer=perf, duration=_to_int(s.get("dur")) or None,
                                  thumbnail=InputFile(cover, filename="cover.jpg")),
            reply_markup=audio_kb(lang), **_UP)
    except TelegramError as e:
        log.info("audio cover: edit failed (%s) → re-sending", e)
        try:
            await ctx.bot.send_audio(chat_id, InputFile(data, filename=fn), title=title, performer=perf,
                                     caption=caption, thumbnail=InputFile(cover, filename="cover.jpg"),
                                     reply_markup=audio_kb(lang), **_UP)
            try:
                await ctx.bot.delete_message(chat_id, mid)
            except TelegramError:
                pass
        except TelegramError:
            return await msg.reply_text(tx(lang, "aedit_fail"))
    for m_id in (msg.message_id, getattr(msg.reply_to_message, "message_id", None)):
        if m_id:
            try:
                await ctx.bot.delete_message(chat_id, m_id)
            except TelegramError:
                pass


# ── 🎧 audio studio: edit any audio / voice the user sends ───────────────────
def au_menu_kb(lang: str) -> Kb:
    return Kb([[Btn(tx(lang, "b_aedit_title"), callback_data="au_t"),
                Btn(tx(lang, "b_aedit_perf"), callback_data="au_p")],
               [Btn(tx(lang, "b_aedit_cover"), callback_data="au_c"),
                Btn(tx(lang, "b_au_cut"), callback_data="au_cut")],
               [Btn(tx(lang, "b_au_speed"), callback_data="au_spd"),
                Btn(tx(lang, "b_au_vol"), callback_data="au_vol")],
               [Btn(tx(lang, "b_au_rev"), callback_data="au_rev"),
                Btn(tx(lang, "b_au_fade"), callback_data="au_fade")],
               [Btn(tx(lang, "b_au_mp3"), callback_data="au_mp3"),
                Btn(tx(lang, "b_au_voice"), callback_data="au_voice")],
               [Btn(tx(lang, "b_delete"), callback_data="close")]])


def au_speed_kb(lang: str) -> Kb:
    return Kb([[Btn(x, callback_data=f"au_sp_{x}") for x in ("0.5", "0.75", "1.25")],
               [Btn(x, callback_data=f"au_sp_{x}") for x in ("1.5", "2")],
               [Btn(tx(lang, "b_aedit_back"), callback_data="au_back")]])


def au_vol_kb(lang: str) -> Kb:
    return Kb([[Btn("🔊 +50%", callback_data="au_vo_1.5"), Btn("🔊 +100%", callback_data="au_vo_2")],
               [Btn("🔉 −50%", callback_data="au_vo_0.5")],
               [Btn(tx(lang, "b_aedit_back"), callback_data="au_back")]])


async def au_on_audio(update: Update, ctx, lang: str) -> None:
    msg, uid = update.effective_message, update.effective_user.id
    if not await gate_message(update, ctx, uid, lang):
        return
    a = msg.audio or msg.voice or msg.document
    title = clip(getattr(a, "title", "") or getattr(a, "file_name", "") or "audio", 60)
    perf = clip(getattr(a, "performer", "") or "", 60)
    cap = tx(lang, "austudio_menu", title=esc(title))
    try:
        if msg.voice:
            sent = await ctx.bot.send_voice(msg.chat_id, a.file_id, caption=cap,
                                            reply_markup=au_menu_kb(lang), **_UP)
        else:
            sent = await ctx.bot.send_audio(msg.chat_id, a.file_id, title=title,
                                            performer=perf or None, caption=cap,
                                            reply_markup=au_menu_kb(lang), **_UP)
    except TelegramError:
        return await msg.reply_text(tx(lang, "au_fail"))
    await session_save(f"au_{uid}", {"file_id": a.file_id, "title": title, "performer": perf,
                                     "dur": getattr(a, "duration", 0) or 0, "cover_fid": "",
                                     "chat": msg.chat_id, "mid": sent.message_id, "uid": uid})
    try:
        await msg.delete()                               # one message only
    except TelegramError:
        pass


def _au_reply_field(msg) -> str | None:
    r = getattr(msg, "reply_to_message", None)
    if not r or not r.from_user or not r.from_user.is_bot or not r.text:
        return None
    head = r.text.split("\n")[0].strip()
    for key, field in (("ask_aedit_title", "title"), ("ask_aedit_perf", "performer"),
                       ("ask_aedit_cover", "cover"), ("ask_au_cut", "cut")):
        if head in {plain(tx(l, key, cur="")).split("\n")[0] for l in L}:
            return field
    return None


async def _au_fetch(ctx, s: dict) -> bytes | None:
    try:
        f = await ctx.bot.get_file(s["file_id"])
        return bytes(await f.download_as_bytearray())
    except Exception as e:                                                   # noqa: BLE001
        log.info("au fetch failed: %s", e)
        return None


def _au_ffmpeg_sync(data: bytes, filt: str, ext: str, extra: list | None = None) -> bytes | None:
    ff = ffmpeg_path()
    if not ff:
        return None
    import subprocess
    with tempfile.TemporaryDirectory() as td:
        src, dst = os.path.join(td, "in"), os.path.join(td, f"out.{ext}")
        with open(src, "wb") as fh:
            fh.write(data)
        cmd = [ff, "-y", "-v", "error", "-i", src]
        if filt:
            cmd += ["-af", filt]
        cmd += (extra or []) + [dst]
        try:
            subprocess.run(cmd, timeout=45, check=True, capture_output=True)
            with open(dst, "rb") as fh:
                return fh.read()
        except Exception as e:                                               # noqa: BLE001
            log.info("au ffmpeg failed: %s", e)
            return None


async def _au_allowed(uid: int) -> bool:
    """Free users: ONE audio edit total. VIP: unlimited."""
    if is_vip(uid):
        return True
    n = await db_get(f"users/{uid}/au_edits")
    return not (isinstance(n, (int, float)) and n >= 1)


async def _au_count(uid: int) -> None:
    if not is_vip(uid):
        await db_incr(f"users/{uid}/au_edits")


async def _au_send(ctx, chat_id: int, lang: str, s: dict, data: bytes, voice: bool = False) -> bool:
    """Edit the ONE studio message in place — never a second message."""
    title, perf = s.get("title") or "audio", s.get("performer") or ""
    cover = None
    if s.get("cover_fid"):
        try:
            f = await ctx.bot.get_file(s["cover_fid"])
            cover = _cover_jpeg(bytes(await f.download_as_bytearray()))
        except Exception:                                                    # noqa: BLE001
            cover = None
    cap = tx(lang, "austudio_menu", title=esc(title))
    try:
        if voice:                                    # audio msg cannot become voice by editing
            sent = await ctx.bot.send_voice(chat_id, InputFile(data, filename="voice.ogg"),
                                            caption=cap, reply_markup=au_menu_kb(lang), **_UP)
            if s.get("mid"):
                try:
                    await ctx.bot.delete_message(int(s.get("chat") or chat_id), int(s["mid"]))
                except TelegramError:
                    pass
            s["mid"], s["chat"] = sent.message_id, chat_id
            if sent.voice:
                s["file_id"] = sent.voice.file_id
            if s.get("uid"):
                await session_save(f"au_{s['uid']}", s)
            return True
        else:
            data = tag_mp3(data, title, perf or "TikTok", cover)
            media = InputMediaAudio(InputFile(data, filename=f"{safe_name(title, 'audio')}.mp3"),
                                    caption=cap, parse_mode=ParseMode.HTML, title=title,
                                    performer=perf or None)
        try:
            if not s.get("mid"):
                raise TelegramError("no studio message")
            await ctx.bot.edit_message_media(chat_id=int(s.get("chat") or chat_id),
                                             message_id=int(s["mid"]), media=media,
                                             reply_markup=au_menu_kb(lang), **_UP)
        except TelegramError as e:                       # edit refused → replace the one message
            log.info("au edit failed (%s) -> replacing", e)
            sent = await ctx.bot.send_audio(chat_id, InputFile(data, filename=f"{safe_name(title, 'audio')}.mp3"),
                                            title=title, performer=perf or None, caption=cap,
                                            reply_markup=au_menu_kb(lang), **_UP)
            if s.get("mid"):
                try:
                    await ctx.bot.delete_message(int(s.get("chat") or chat_id), int(s["mid"]))
                except TelegramError:
                    pass
            s["mid"], s["chat"] = sent.message_id, chat_id
            if sent.audio:
                s["file_id"] = sent.audio.file_id
            if s.get("uid"):
                await session_save(f"au_{s['uid']}", s)
        return True
    except TelegramError as e:
        log.info("au send failed: %s", e)
        return False


async def _au_op(cb, s: dict, filt: str, ext: str = "mp3", extra: list | None = None,
                 voice: bool = False) -> None:
    lang, uid = cb.lang, cb.uid
    if not await _au_allowed(uid):
        return await cb.q.message.reply_text(cb.t("au_vip_only"),
                                             reply_markup=Kb([[Btn(tx(lang, "b_vip"), callback_data="show_vip")]]))
    data = await _au_fetch(cb.ctx, s)
    out = None
    if data:
        out = await asyncio.to_thread(_au_ffmpeg_sync, data, filt, ext, extra)
    ok = bool(out) and await _au_send(cb.ctx, cb.q.message.chat_id, lang, s, out, voice)
    if ok:
        await _au_count(uid)
    else:
        await cb.answer(cb.t("au_fail"), True)


async def au_callback(cb, data: str) -> None:
    lang, uid = cb.lang, cb.uid
    s = await session_get(f"au_{uid}")
    if not s or not s.get("file_id"):
        return await cb.answer(cb.t("au_expired"), True)
    await cb.answer()
    m = cb.q.message
    if data == "au_back":
        try:
            await m.edit_reply_markup(reply_markup=au_menu_kb(lang))
        except TelegramError:
            pass
        return
    if data in ("au_t", "au_p", "au_c", "au_cut"):
        s["pending"] = {"au_t": "title", "au_p": "performer", "au_c": "cover", "au_cut": "cut"}[data]
        await session_save(f"au_{uid}", s)
        key = {"au_t": "ask_aedit_title", "au_p": "ask_aedit_perf",
               "au_c": "ask_aedit_cover", "au_cut": "ask_au_cut"}[data]
        cur = s.get("title") if data == "au_t" else s.get("performer") or ""
        return await m.reply_text(cb.t(key, cur=esc(clip(cur or "", 80))),
                                  reply_markup=ForceReply(selective=True))
    if data == "au_spd":
        try:
            await m.edit_reply_markup(reply_markup=au_speed_kb(lang))
        except TelegramError:
            pass
        return
    if data == "au_vol":
        try:
            await m.edit_reply_markup(reply_markup=au_vol_kb(lang))
        except TelegramError:
            pass
        return
    if data.startswith("au_sp_"):
        x = float(data[6:])
        return await _au_op(cb, s, f"atempo={x}", extra=["-b:a", "192k"])
    if data.startswith("au_vo_"):
        return await _au_op(cb, s, f"volume={data[6:]}", extra=["-b:a", "192k"])
    if data == "au_rev":
        return await _au_op(cb, s, "areverse", extra=["-b:a", "192k"])
    if data == "au_fade":
        dur = int(s.get("dur") or 0)
        filt = "afade=t=in:st=0:d=3" + (f",afade=t=out:st={max(0, dur - 3)}:d=3" if dur > 6 else "")
        return await _au_op(cb, s, filt, extra=["-b:a", "192k"])
    if data == "au_mp3":
        return await _au_op(cb, s, "", extra=["-b:a", "192k"])
    if data == "au_voice":
        return await _au_op(cb, s, "", ext="ogg", extra=["-vn", "-c:a", "libopus", "-b:a", "64k", "-ar", "48000"], voice=True)


def _au_parse_time(t: str) -> float | None:
    t = t.strip()
    try:
        if ":" in t:
            parts = [float(x) for x in t.split(":")]
            sec = 0.0
            for x in parts:
                sec = sec * 60 + x
            return sec
        return float(t)
    except ValueError:
        return None


async def au_on_reply(update: Update, ctx, lang: str) -> None:
    msg, uid = update.effective_message, update.effective_user.id
    if not await gate_message(update, ctx, uid, lang):
        return
    s = await session_get(f"au_{uid}")
    field = _au_reply_field(msg)
    if not s or not s.get("file_id") or s.get("pending") != field:
        return await msg.reply_text(tx(lang, "au_expired"))
    if not await _au_allowed(uid):
        return await msg.reply_text(tx(lang, "au_vip_only"),
                                    reply_markup=Kb([[Btn(tx(lang, "b_vip"), callback_data="show_vip")]]))
    s["pending"] = ""
    chat_id = msg.chat_id
    ok = False
    if field == "cover":
        pf = _photo_file(msg)
        if not pf:
            return await msg.reply_text(tx(lang, "ask_aedit_cover"), reply_markup=ForceReply(selective=True))
        s["cover_fid"] = pf[0]
        await session_save(f"au_{uid}", s)
        data = await _au_fetch(ctx, s)
        out = await asyncio.to_thread(_au_ffmpeg_sync, data, "", "mp3", ["-b:a", "192k"]) if data else None
        ok = bool(out) and await _au_send(ctx, chat_id, lang, s, out)
    elif field == "cut":
        m = re.match(r"^\s*([0-9:.]+)\s*[-–—]\s*([0-9:.]+)\s*$", msg.text or "")
        a = _au_parse_time(m.group(1)) if m else None
        b = _au_parse_time(m.group(2)) if m else None
        if a is None or b is None or b <= a:
            return await msg.reply_text(tx(lang, "au_badcut"), reply_markup=ForceReply(selective=True))
        await session_save(f"au_{uid}", s)
        data = await _au_fetch(ctx, s)
        out = None
        if data:
            out = await asyncio.to_thread(_au_ffmpeg_sync, data, "", "mp3",
                                          ["-ss", str(a), "-to", str(b), "-b:a", "192k"])
        ok = bool(out) and await _au_send(ctx, chat_id, lang, s, out)
    else:
        value = clip(" ".join((msg.text or "").split()), 60)
        if not value:
            return await msg.reply_text(tx(lang, "aedit_empty"))
        s[field] = value
        await session_save(f"au_{uid}", s)
        data = await _au_fetch(ctx, s)
        out = await asyncio.to_thread(_au_ffmpeg_sync, data, "", "mp3", ["-b:a", "192k"]) if data else None
        ok = bool(out) and await _au_send(ctx, chat_id, lang, s, out)
    if ok:
        await _au_count(uid)
    for m_id in (msg.message_id, getattr(msg.reply_to_message, "message_id", None)):
        if m_id:
            try:
                await ctx.bot.delete_message(chat_id, m_id)   # one message only
            except TelegramError:
                pass
    if not ok:
        await msg.reply_text(tx(lang, "au_fail"))


def _is_story_reply(msg) -> bool:
    """True when the user is replying to the bot's 'send the username' story prompt."""
    r = getattr(msg, "reply_to_message", None)
    if not r or not r.from_user or not r.from_user.is_bot or not r.text:
        return False
    heads = {plain(tx(l, "ask_story_prompt")).split("\n")[0] for l in L}
    return r.text.split("\n")[0].strip() in heads


async def on_message(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    started = time.monotonic()
    msg = update.effective_message
    if not msg or not update.effective_user:
        return
    uid = update.effective_user.id
    private = update.effective_chat.type == "private"
    text = msg.text or msg.caption or ""
    url = extract_url(text)

    if not private and (not url or not CFG.get("groups_on", True)):
        return                                           # groups: only TikTok links matter — no DB work for chatter

    ud, lang = await ensure_user(update, ctx)

    if is_admin(uid) and private:                       # pending "type the ID" prompt?
        state = await pop_wait(uid)
        if state:
            return await handle_prompt(update, ctx, state, lang, started)

    await act_log(uid, msg, text, url)                   # the owner can review this in the panel (🕵️)

    if private:
        _auf = _au_reply_field(msg)                      # audio-studio prompt? (same heads as aedit)
        if _auf:
            _aus = await session_get(f"au_{uid}")
            if _aus and _aus.get("pending") == _auf:
                return await au_on_reply(update, ctx, lang)
        fld = _aedit_field(msg)                          # answer to an "edit audio name" prompt
        if fld:
            return await handle_audio_edit(update, ctx, fld, text, lang)
        if _is_cover_reply(msg) and _photo_file(msg):    # photo for the audio cover
            return await handle_audio_cover(update, ctx, lang)
        if msg.audio or msg.voice or (msg.document and (msg.document.mime_type or "").startswith("audio/")):
            return await au_on_audio(update, ctx, lang)  # any audio → audio studio

    if private and _is_search_reply(msg):                # answer to the "search TikTok" prompt
        q = text.strip()
        if q and not q.startswith("/"):
            return await process_discover(update, ctx, lang, "search", q=q[:60])
        return await msg.reply_text(tx(lang, "ask_search_prompt"), reply_markup=ForceReply(selective=True))

    if private and _is_stk_title_reply(msg):             # answer to the "name your sticker pack" prompt
        title = (msg.text or "").strip()
        if not title or title.startswith("/") or len(title) > 60:
            return await msg.reply_text(tx(lang, "stk_title_bad"), reply_markup=ForceReply(selective=True))
        await db_put(f"stk/{uid}/pending", title)
        return await msg.reply_text(tx(lang, "stk_title_ok", title=esc(title)))

    if private and _is_emo_reply(msg):                   # answer to the "send your text" prompt of the emoji studio
        return await emo_on_text(update, ctx, lang)

    if private and _is_story_reply(msg):                 # answer to the "secret story" prompt
        username = extract_username(text)
        if username:
            return await process_story(update, ctx, username, lang, started)
        return await msg.reply_text(tx(lang, "ask_story_prompt"), reply_markup=ForceReply(selective=True))

    if private and not url and _photo_file(msg) and await pem_waiting(uid):   # photo for the 🖼 photo → emoji grid
        return await pem_on_photo(update, ctx, lang)

    if private and not url and _video_file(msg):         # a video / GIF → animated sticker
        return await process_video_sticker(update, ctx, lang)

    if private and not url and _photo_file(msg):         # a photo / image file → sticker
        return await process_photo_sticker(update, ctx, lang)

    if private and not url:                              # v38: an Instagram link
        ig = extract_ig(text)
        if ig:
            return await process_instagram(update, ctx, ig, lang)
        fb = extract_fb(text)
        if fb:
            return await process_instagram(update, ctx, fb, lang, "Facebook")
        pin = extract_pin(text)
        if pin:
            return await process_instagram(update, ctx, pin, lang, "Pinterest")

    if private and not url:                              # v34: a YouTube link
        yt = extract_yt(text)
        if yt:
            return await process_youtube(update, ctx, yt, lang)

    if url:
        return await process_link(update, ctx, url, lang, started)

    # not a TikTok link — is it a @username? (private chats only)
    if private:
        username = extract_username(text)
        if username:
            return await process_avatar(update, ctx, username, lang, started)

    if not private:
        return                                          # ignore group chatter
    if await gate_message(update, ctx, uid, lang):
        await msg.reply_text(tx(lang, "not_link"))


async def on_error(update: object, ctx: ContextTypes.DEFAULT_TYPE):
    if ctx.error:
        await report_error(ctx, ctx.error, "handler")


# ══════════════════════════════════════════════════════════════════════════════
# 9f · EMOJI STUDIO — text → (animated) premium custom-emoji packs
#      fonts per language · colours · shapes · text styles · 25 animations · ready-made templates
#      Needs Pillow (+ ffmpeg for the animated packs).  Fonts are downloaded on first use (Google Fonts, OFL).
# ══════════════════════════════════════════════════════════════════════════════
import colorsys
import math
import random

try:                                                                     # Pillow is optional for the rest of the bot
    from PIL import Image as _PI, ImageChops as _PC, ImageDraw as _PD, ImageFilter as _PF, ImageFont as _PT   # type: ignore
    _PIL_OK = True
except Exception:                                                        # noqa: BLE001
    _PI = _PC = _PD = _PF = _PT = None
    _PIL_OK = False

EMO_T = 100                      # one custom emoji = 100×100 px
EMO_FPS = 30
EMO_MAX_TILES_ANIM = 14          # tiles per animated pack (encoding time)
EMO_MAX_TILES_STATIC = 40
EMO_CREDIT = "j4ck_721s"   # username shown in the pack title: "Created in @…"
EMO_MAX_CHARS = 40
EMO_DAILY_FREE = 12              # packs per day for normal users (VIP / admins: unlimited)
EMO_TILE_MAX = 60_000            # custom emoji webm must stay small (Telegram answered "File is too big" at ~85-200 KB)
EMO_FONT_URLS = ("https://raw.githubusercontent.com/google/fonts/main/{repo}/{dir}/{file}",
                 "https://cdn.jsdelivr.net/gh/google/fonts@main/{repo}/{dir}/{file}")


def _hx(s: str) -> tuple:
    s = s.lstrip("#")
    return int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)


# ── colours: (key, emoji, ku, en, ar, spec)  spec = "#rrggbb"  or  "h|v[c]:#a,#b,…"  (c = closed ring → seamless scrolling)
EMO_COLORS = [
    ("white",   "⚪", "سپی", "White", "أبيض", "#ffffff"),
    ("black",   "⚫", "ڕەش", "Black", "أسود", "#15151c"),
    ("red",     "🔴", "سوور", "Red", "أحمر", "#ff2b2b"),
    ("orange",  "🟠", "پرتەقاڵی", "Orange", "برتقالي", "#ff8a00"),
    ("yellow",  "🟡", "زەرد", "Yellow", "أصفر", "#ffd60a"),
    ("green",   "🟢", "سەوز", "Green", "أخضر", "#22c55e"),
    ("blue",    "🔵", "شین", "Blue", "أزرق", "#2f6bff"),
    ("purple",  "🟣", "مۆر", "Purple", "بنفسجي", "#9b30ff"),
    ("pink",    "🩷", "پەمەیی", "Pink", "وردي", "#ff6aa8"),
    ("sky",     "🩵", "ئاسمانی", "Sky blue", "سماوي", "#3ec6ff"),
    ("brown",   "🟤", "قاوەیی", "Brown", "بني", "#8a5a2b"),
    ("lime",    "💚", "سەوزی کاڵ", "Lime", "ليموني", "#a6e22e"),
    ("mint",    "🍃", "نەعنایی", "Mint", "نعناعي", "#2fd6a0"),
    ("coral",   "🪸", "مەرجانی", "Coral", "مرجاني", "#ff6f61"),
    ("lavender", "💜", "لەیڤەندەر", "Lavender", "خزامي", "#b69cff"),
    ("navy",    "🌌", "شینی تاریک", "Navy", "كحلي", "#14226b"),
    ("maroon",  "🍷", "شەرابی", "Maroon", "عنابي", "#7a1030"),
    ("hotpink", "💖", "پەمەیی تۆخ", "Hot pink", "وردي غامق", "#ff1493"),
    ("gold",    "🥇", "زێڕین", "Gold", "ذهبي", "#ffc933"),
    ("silver",  "🥈", "زیوی", "Silver", "فضي", "#c9ced6"),
    ("cream",   "🍦", "کرێم", "Cream", "كريمي", "#fff4d6"),
    ("rainbow", "🌈", "ڕەنگاوڕەنگ", "Rainbow", "قوس قزح",
     "hc:#ff3b30,#ff9500,#ffd60a,#34c759,#00c7be,#0a84ff,#bf5af2,#ff2d92"),
    ("fire",    "🔥", "ئاگر", "Fire", "نار", "v:#fff07a,#ffb300,#ff5a1f,#d50000"),
    ("sunset",  "🌅", "ئاوابوون", "Sunset", "غروب", "h:#6a11cb,#ff3cac,#ff9a3c,#ffe14d"),
    ("ocean",   "🌊", "دەریا", "Ocean", "محيط", "v:#8cf7ff,#1e90ff,#0b2a8f"),
    ("aurora",  "🌠", "ئۆرۆرا", "Aurora", "شفق", "h:#43e97b,#38f9d7,#7f5cff"),
    ("candy",   "🍭", "شیرینی", "Candy", "حلوى", "h:#ff6ec7,#b967ff,#4facfe"),
    ("neon",    "🌃", "نیۆن", "Neon", "نيون", "h:#ff00cc,#7a3cff,#00e5ff"),
    ("goldg",   "👑", "زێڕی ڕەسەن", "Pure gold", "ذهب خالص", "v:#fff6c2,#ffd23f,#c98c00,#ffe27a"),
    ("silverg", "🪙", "زیوی کرۆم", "Chrome", "كروم", "v:#ffffff,#b8c0cc,#6b7480,#e8ecf2"),
    ("lava",    "🌋", "لاڤا", "Lava", "حمم", "v:#ffe53b,#ff4e00,#6a0b0b"),
    ("ice",     "❄️", "سەهۆڵ", "Ice", "جليد", "v:#ffffff,#9be3ff,#3b8bff"),
    ("forest",  "🌲", "دارستان", "Forest", "غابة", "v:#c4f77a,#2e9e4f,#0b5d3b"),
    ("toxic",   "☣️", "ژەهراوی", "Toxic", "سام", "h:#f9ff3b,#7dff00,#00b34a"),
    ("royal",   "💎", "شاهانە", "Royal", "ملكي", "h:#7b2ff7,#2f6bff,#00d4ff"),
    ("peach",   "🍑", "شەفتالو", "Peach", "خوخي", "h:#ffb199,#ff7eb3,#ff758c"),
    ("bubble",  "🫧", "بلقە", "Bubble", "فقاعة", "h:#84fab0,#8fd3f4"),
    ("cotton",  "🍬", "پەمبۆ", "Cotton", "قطني", "h:#ffc3e1,#cfe9ff"),
    ("blood",   "🩸", "خوێن", "Blood", "دم", "v:#ff4040,#8b0000"),
    ("galaxy",  "🪐", "گەردوون", "Galaxy", "مجرة", "h:#2a1f6e,#7b5cff,#ff6ad5"),
    ("midnight", "🌙", "نیوەشەو", "Midnight", "منتصف الليل", "v:#5f72ff,#1b1f6b"),
    ("sand",    "🏜", "لم", "Sand", "رمل", "v:#fff1c1,#e0a95a"),
    ("rose",    "🌹", "گوڵی", "Rose", "وردة", "h:#ff9a9e,#ff4d8d"),
]
EMO_CI = {c[0]: i for i, c in enumerate(EMO_COLORS)}

# ── shapes (the label behind the text): key, emoji, ku, en, ar
EMO_SHAPES = [
    ("none",    "🔤", "بێ شێوە", "No shape", "بدون شكل"),
    ("rounded", "🟦", "گۆشە خڕ", "Rounded", "مستطيل مدور"),
    ("pill",    "💊", "حەب", "Pill", "كبسولة"),
    ("rect",    "⬛", "چوارگۆشە", "Rectangle", "مستطيل"),
    ("ticket",  "🎟", "بلیت", "Ticket", "تذكرة"),
    ("stamp",   "📮", "پوول", "Stamp", "طابع"),
    ("bubble",  "💬", "پەیام", "Speech bubble", "فقاعة"),
    ("ribbon",  "🎀", "ڕیبۆن", "Ribbon", "شريط"),
    ("tag",     "🏷", "تاگ", "Tag", "وسم"),
    ("octagon", "🛑", "هەشت گۆشە", "Octagon", "مثمن"),
    ("outline", "⭕", "هێڵ", "Outline", "إطار"),
    ("dashed",  "〰️", "هێڵی پچڕاو", "Dashed", "متقطع"),
    ("double",  "🔲", "دوو هێڵ", "Double frame", "إطار مزدوج"),
    ("glass",   "🪟", "شووشە", "Glass", "زجاج"),
    ("neon",    "💠", "چوارچێوەی نیۆن", "Neon frame", "إطار نيون"),
    ("card",    "🃏", "کارت", "Card", "بطاقة"),
]
EMO_SI = {c[0]: i for i, c in enumerate(EMO_SHAPES)}

# ── text styles: key, emoji, ku, en, ar
EMO_STYLES = [
    ("plain",   "🔤", "ئاسایی", "Plain", "عادي"),
    ("outline", "🖍", "هێڵ دەوری", "Outline", "حدود"),
    ("shadow",  "🌑", "سێبەر", "Shadow", "ظل"),
    ("3d",      "🧊", "سێ ڕەهەند", "3D", "ثلاثي الأبعاد"),
    ("glow",    "💡", "درەوشانەوە", "Glow", "توهج"),
    ("neon",    "🔆", "نیۆن", "Neon", "نيون"),
    ("sticker", "🏷", "ستیکەر", "Sticker", "ملصق"),
    ("retro",   "🕹", "ڕێترۆ", "Retro", "ريترو"),
    ("hollow",  "⭕", "بەتاڵ", "Hollow", "مفرغ"),
    ("double",  "🔰", "دوو هێڵ", "Double outline", "حد مزدوج"),
]
EMO_STI = {c[0]: i for i, c in enumerate(EMO_STYLES)}

# ── animations: key, emoji, ku, en, ar
EMO_ANIMS = [
    ("none",     "⏸", "بێ جوڵە", "Still", "ثابت"),
    ("pulse",    "💓", "لێدان", "Pulse", "نبض"),
    ("heartbeat", "❤️", "لێدانی دڵ", "Heartbeat", "نبضة قلب"),
    ("bounce",   "🏀", "هەڵبەزین", "Bounce", "قفز"),
    ("float",    "🎈", "مەلە", "Float", "طفو"),
    ("wave",     "🌊", "شەپۆل", "Wave", "موجة"),
    ("swing",    "🔔", "ئەرجووحە", "Swing", "تأرجح"),
    ("shake",    "📳", "لەرزین", "Shake", "اهتزاز"),
    ("flip",     "🔄", "ڕووگێڕان", "Flip", "قلب"),
    ("jelly",    "🍮", "جێلی", "Jelly", "جيلي"),
    ("zoom",     "🔍", "زووم", "Zoom", "تكبير"),
    ("blink",    "💡", "چاوتروکان", "Blink", "وميض"),
    ("fade",     "🌫", "کاڵبوونەوە", "Fade", "تلاشي"),
    ("typing",   "⌨️", "نووسین", "Typewriter", "كتابة"),
    ("marquee",  "➡️", "خلیسکان", "Marquee", "شريط متحرك"),
    ("rainbow",  "🌈", "ڕەنگاوڕەنگ", "Rainbow", "قوس قزح"),
    ("flow",     "🎨", "ڕەنگی ڕۆیشتوو", "Color flow", "تدفق لوني"),
    ("glowpulse", "✨", "درەوشانەوە", "Glow pulse", "توهج نابض"),
    ("shine",    "⚡", "بریسکە", "Shine", "لمعان"),
    ("glitch",   "👾", "گلیچ", "Glitch", "خلل"),
    ("sparkle",  "🌟", "ئەستێرە", "Sparkles", "نجوم"),
    ("fire",     "🔥", "ئاگر", "Fire", "نار"),
    ("flicker",  "🔆", "نیۆنی پچڕپچڕ", "Neon flicker", "نيون متقطع"),
    ("drop",     "⤵️", "کەوتن", "Drop in", "سقوط"),
    ("disco",    "🪩", "دیسکۆ", "Disco", "ديسكو"),
    ("hearts",   "💕", "دڵەکان", "Hearts", "قلوب"),
    ("snow",     "☃️", "بەفر", "Snow", "ثلج"),
    ("bubbles",  "🫧", "بلقە", "Bubbles", "فقاعات"),
    # ── v31 · letter animations (made for single characters; they also work on whole words)
    ("spin3d",   "🪙", "سووڕانی ٣ڕەهەند", "3D spin", "دوران ثلاثي"),
    ("tilt3d",   "🃏", "لارکردنەوەی ٣ڕەهەند", "3D tilt", "إمالة ثلاثية"),
    ("boing",    "🥎", "بۆینگ", "Boing", "بوينغ"),
    ("orbit",    "🪐", "خولانەوە", "Orbit", "مدار"),
    ("confetti", "🎉", "کۆنفێتی", "Confetti", "قصاصات"),
    ("firework", "🎆", "ئاگرباز", "Fireworks", "ألعاب نارية"),
    ("rgbsplit", "📺", "جیابوونەوەی ڕەنگ", "RGB split", "انفصال RGB"),
    ("scanline", "📟", "هێڵی سکان", "Scanline", "مسح"),
    ("wobble",   "🪀", "ئەرجووحەی خوارەوە", "Wobble", "ترنح"),
    ("pop",      "💥", "تەقینەوە", "Pop", "فرقعة"),
    ("shimmer",  "💎", "بریقەی ئەلماس", "Shimmer", "بريق"),
    ("spotlight", "🔦", "سپۆتڵایت", "Spotlight", "كشاف"),
    ("slide",    "🛝", "خلیسکان بۆ ناو", "Slide", "انزلاق"),
    ("pixelate", "🟦", "پیکسێل", "Pixelate", "بكسلة"),
    ("echo",     "👥", "دووبارەبوونەوە", "Echo", "صدى"),
    ("sundial",  "☀️", "سێبەری خۆر", "Sundial", "ظل الشمس"),
    # ── v32 · colour-changing animations
    ("huecycle", "🌈", "گۆڕینی ڕەنگ", "Hue cycle", "تدوير الألوان"),
    ("huepulse", "🎨", "لەرزینی ڕەنگ", "Hue pulse", "نبض لوني"),
    ("huewipe",  "🖌", "سڕینەوەی ڕەنگ", "Color wipe", "مسح لوني"),
    ("rainflow", "🦄", "ڕەنگی ڕۆیشتوو", "Rainbow tint", "تدرج قوس قزح"),
    ("colorflash", "🚨", "فلاشی ڕەنگ", "Color flash", "وميض الألوان"),
    ("duotone",  "🔁", "دوو ڕەنگ", "Duotone swing", "لونان"),
    ("neonhue",  "🔮", "نیۆنی ڕەنگاوڕەنگ", "Neon hue", "نيون ملون"),
    ("strobe",   "🪩", "ستڕۆب", "Strobe", "ستروب"),
    # ── v32 · motion
    ("roll",     "🛞", "غەلتان", "Roll", "دحرجة"),
    ("pendulum", "⏰", "ئەرجووحەی سەرەوە", "Pendulum", "بندول"),
    ("flipy",    "🙃", "ڕووگێڕانی ستوونی", "Flip vertical", "قلب عمودي"),
    ("tumble",   "🎲", "هەڵدێران", "Tumble", "تقلب"),
    ("spiralin", "🌀", "سووڕانەوەی هاتن", "Spiral in", "دوامة"),
    ("dance",    "💃", "سەما", "Dance", "رقص"),
    ("rubber",   "🎢", "لاستیک", "Rubber band", "مطاط"),
    ("lightflash", "📸", "فلاش", "Camera flash", "وميض الكاميرا"),
    # ── v32 · piece animations (bones, logs, beads … move one by one; on plain fonts the whole letter moves)
    ("assemble", "🧩", "کۆبوونەوەی پارچەکان", "Assemble", "تجميع القطع"),
    ("explode",  "💣", "تەقینەوەی پارچەکان", "Explode", "انفجار القطع"),
    ("rattle",   "💀", "لەرزینی پارچەکان", "Rattle", "ارتجاج القطع"),
    ("partwave", "🌊", "شەپۆلی پارچەکان", "Piece wave", "موجة القطع"),
    ("partbreath", "🫁", "هەناسەی پارچەکان", "Breathe apart", "تنفس القطع"),
    ("partspin", "🎡", "سووڕانی پارچەکان", "Piece spin", "دوران القطع"),
    ("partdrop", "🪂", "کەوتنی پارچەکان", "Piece drop", "سقوط القطع"),
    ("construct", "🏗", "دروستکردن", "Construct", "بناء"),
    # ── v33 · more motion (whole letter), more piece animations
    ('zoombeat', '🔍', 'لێدانی گەورەکردن', 'Zoom beat', 'نبض التكبير'),
    ('dropin', '⬇️', 'کەوتنە ناو', 'Drop in', 'سقوط'),
    ('slidein', '➡️', 'خلیسکان', 'Slide in', 'انزلاق'),
    ('coinspin', '🪙', 'سووڕانی دراو', 'Coin spin', 'دوران العملة'),
    ('tilt3d', '📐', 'لارکردنەوەی 3D', '3D tilt', 'إمالة ثلاثية'),
    ('hop', '🐇', 'باز', 'Hop', 'قفزتان'),
    ('sway', '🎐', 'شۆڕبوونەوە', 'Sway', 'تمايل'),
    ('pop', '🎉', 'پەڕین', 'Pop', 'فرقعة'),
    ('glitch', '📺', 'گلیچ', 'Glitch', 'خلل'),
    ('quake', '🌋', 'بووملەرزە', 'Earthquake', 'زلزال'),
    ('swirl', '🌪', 'گێژاو', 'Swirl', 'دوامة'),
    ('figure8', '♾️', 'هێمای ٨', 'Figure eight', 'ثمانية'),
    ('breathe', '😮\u200d💨', 'هەناسە', 'Breathe', 'تنفس'),
    ('circle', '⭕', 'بازنە', 'Circle drift', 'دائرة'),
    ('stomp', '🦶', 'پێدانە زەوی', 'Stomp', 'دعس'),
    ('rainbeat', '🌈', 'ڕەنگ و لێدان', 'Rainbow beat', 'قوس قزح ونبض'),
    ('blink', '👁️', 'چاوتروکان', 'Blink', 'رمش'),
    ('elastic', '🪀', 'ئیلاستیک', 'Elastic', 'مرن'),
    ('disco', '🕺', 'دیسکۆ', 'Disco', 'ديسكو'),
    ('domino', '🁢', 'دۆمینۆ', 'Domino', 'دومينو'),
    ('magnet', '🧲', 'ئاسنڕفێن', 'Magnet', 'مغناطيس'),
    ('orbitp', '🪐', 'خولانەوەی پارچەکان', 'Piece orbit', 'مدار القطع'),
    ('popseq', '🍿', 'پەڕینی یەک بە یەک', 'Pop in turn', 'فرقعة متتالية'),
    ('flyin', '🛬', 'فڕینی پارچەکان', 'Fly in', 'طيران القطع'),
    ('twist', '🥨', 'پێچان', 'Twist', 'التواء'),
    ('gravity', '🍂', 'کێشکردنی زەوی', 'Gravity', 'جاذبية'),
    ('blinkseq', '💡', 'هەڵکردن و کوژاندنەوە', 'Blink in turn', 'وميض متتالي'),
    ('zipper', '🤐', 'زیپەر', 'Zipper', 'سحاب'),
    ('jumpseq', '🦘', 'بازدانی یەک بە یەک', 'Jump in turn', 'قفز متتالي'),
    ('spreadx', '↔️', 'بڵاوبوونەوە', 'Spread', 'انتشار'),
    ('growp', '🌱', 'گەشەکردن', 'Grow & shrink', 'نمو وانكماش'),
    ('vortex', '🌀', 'گێژاوی پارچەکان', 'Vortex', 'دوامة القطع'),
    ('partrainbow', '🌈', 'ڕەنگی پارچەکان', 'Piece rainbow', 'قوس قزح القطع'),
]
EMO_AI = {c[0]: i for i, c in enumerate(EMO_ANIMS)}

# ── ready-made templates: key, emoji, ku, en, ar, {tc, bc, sh, st, an}
EMO_TEMPLATES = [
    ("classic",  "🟥", "کلاسیک", "Classic", "كلاسيك", dict(tc="white", bc="red", sh="rounded", st="plain", an="none")),
    ("neonnight", "🌃", "شەوی نیۆن", "Neon night", "ليل النيون", dict(tc="white", bc="hotpink", sh="neon", st="neon", an="flicker")),
    ("gold",     "👑", "زێڕین", "Gold", "ذهبي", dict(tc="goldg", bc="black", sh="pill", st="outline", an="shine")),
    ("fire",     "🔥", "ئاگر", "Fire", "نار", dict(tc="fire", bc="black", sh="none", st="outline", an="fire")),
    ("ocean",    "🌊", "دەریا", "Ocean", "محيط", dict(tc="white", bc="ocean", sh="rounded", st="shadow", an="wave")),
    ("love",     "💕", "خۆشەویستی", "Love", "حب", dict(tc="white", bc="hotpink", sh="bubble", st="shadow", an="hearts")),
    ("rainbow",  "🌈", "ڕەنگاوڕەنگ", "Rainbow", "قوس قزح", dict(tc="rainbow", bc="white", sh="none", st="sticker", an="rainbow")),
    ("candy",    "🍭", "شیرینی", "Candy", "حلوى", dict(tc="white", bc="candy", sh="pill", st="shadow", an="jelly")),
    ("ice",      "❄️", "سەهۆڵ", "Ice", "جليد", dict(tc="ice", bc="navy", sh="octagon", st="glow", an="sparkle")),
    ("royal",    "💎", "شاهانە", "Royal", "ملكي", dict(tc="goldg", bc="royal", sh="ribbon", st="3d", an="float")),
    ("toxic",    "☣️", "ژەهراوی", "Toxic", "سام", dict(tc="toxic", bc="black", sh="stamp", st="glow", an="glitch")),
    ("sunset",   "🌅", "ئاوابوون", "Sunset", "غروب", dict(tc="white", bc="sunset", sh="ticket", st="shadow", an="pulse")),
    ("retro",    "🕹", "ڕێترۆ", "Retro", "ريترو", dict(tc="yellow", bc="purple", sh="card", st="retro", an="bounce")),
    ("sticker",  "🏷", "ستیکەر", "Sticker", "ملصق", dict(tc="hotpink", bc="white", sh="none", st="sticker", an="swing")),
    ("hollow",   "⭕", "بەتاڵ", "Hollow", "مفرغ", dict(tc="sky", bc="black", sh="none", st="hollow", an="glowpulse")),
    ("matrix",   "💚", "ماتریکس", "Matrix", "ماتريكس", dict(tc="green", bc="black", sh="rect", st="glow", an="typing")),
    ("snow",     "☃️", "بەفر", "Snow", "ثلج", dict(tc="white", bc="midnight", sh="rounded", st="shadow", an="snow")),
    ("galaxy",   "🪐", "گەردوون", "Galaxy", "مجرة", dict(tc="white", bc="galaxy", sh="pill", st="neon", an="sparkle")),
    ("chrome",   "🪙", "کرۆم", "Chrome", "كروم", dict(tc="silverg", bc="black", sh="double", st="3d", an="shine")),
    ("bubblegum", "🫧", "بلقە", "Bubblegum", "علكة", dict(tc="white", bc="pink", sh="pill", st="outline", an="bubbles")),
    ("danger",   "⚠️", "مەترسی", "Danger", "خطر", dict(tc="yellow", bc="black", sh="octagon", st="outline", an="blink")),
    ("mint",     "🍃", "نەعنا", "Mint", "نعناع", dict(tc="white", bc="mint", sh="rounded", st="shadow", an="float")),
    ("lava",     "🌋", "لاڤا", "Lava", "حمم", dict(tc="lava", bc="black", sh="none", st="glow", an="fire")),
    ("disco",    "🪩", "دیسکۆ", "Disco", "ديسكو", dict(tc="white", bc="purple", sh="pill", st="shadow", an="disco")),
    ("glass",    "🪟", "شووشە", "Glass", "زجاج", dict(tc="white", bc="sky", sh="glass", st="shadow", an="shine")),
    ("dashed",   "✂️", "بڕین", "Coupon", "قسيمة", dict(tc="black", bc="yellow", sh="dashed", st="plain", an="shake")),
    ("peach",    "🍑", "شەفتالو", "Peach", "خوخ", dict(tc="white", bc="peach", sh="tag", st="outline", an="zoom")),
    ("king",     "🤴", "پاشا", "King", "ملك", dict(tc="gold", bc="maroon", sh="ribbon", st="outline", an="heartbeat")),
]
EMO_TI = {c[0]: i for i, c in enumerate(EMO_TEMPLATES)}

# ── languages: key, flag, ku, en, ar, rtl, raqm language tag
EMO_GROUPS = [
    ("ku", "🔆", "کوردی (سۆرانی)", "Kurdish (Sorani)", "الكردية (سوراني)", True, "ckb"),
    ("ar", "🇸🇦", "عەرەبی", "Arabic", "العربية", True, "ar"),
    ("fa", "🇮🇷", "فارسی", "Persian", "الفارسية", True, "fa"),
    ("en", "🇬🇧", "ئینگلیزی", "English", "الإنجليزية", False, "en"),
    ("tr", "🇹🇷", "کرمانجی / تورکی", "Kurmanji / Turkish", "الكرمانجية / التركية", False, "tr"),
    ("ru", "🇷🇺", "ڕووسی", "Russian", "الروسية", False, "ru"),
    ("hi", "🇮🇳", "هیندی", "Hindi", "الهندية", False, "hi"),
    ("he", "🇮🇱", "عیبری", "Hebrew", "العبرية", True, "he"),
    ("th", "🇹🇭", "تایلەندی", "Thai", "التايلاندية", False, "th"),
    ("ja", "🇯🇵", "یابانی", "Japanese", "اليابانية", False, "ja"),
    ("ko", "🇰🇷", "کۆری", "Korean", "الكورية", False, "ko"),
    ("zh", "🇨🇳", "چینی", "Chinese", "الصينية", False, "zh"),
]
EMO_GI = {g[0]: i for i, g in enumerate(EMO_GROUPS)}

# ── fonts: Google Fonts folder name → (shown name, wanted weight).  Downloaded on first use, cached in /tmp.
_AR_KU = [      # Arabic-script fonts that cover the Kurdish letters (ڕ ڵ ۆ ێ ە ڤ)
    ("notonaskharabic", "Noto Naskh", 700), ("notosansarabic", "Noto Sans", 800), ("notokufiarabic", "Noto Kufi", 800),
    ("amiri", "Amiri", 700), ("scheherazadenew", "Scheherazade", 700), ("lateef", "Lateef", 700),
    ("vazirmatn", "Vazirmatn", 800), ("cairo", "Cairo", 800), ("notonastaliqurdu", "Nastaliq", 700),
    ("harmattan", "Harmattan", 700), ("gulzar", "Gulzar", 400), ("rubik", "Rubik", 800),
]
_AR_MORE = [
    ("tajawal", "Tajawal", 800), ("almarai", "Almarai", 800), ("changa", "Changa", 700), ("elmessiri", "El Messiri", 700),
    ("reemkufi", "Reem Kufi", 700), ("reemkufifun", "Reem Kufi Fun", 700), ("reemkufiink", "Reem Kufi Ink", 400),
    ("lalezar", "Lalezar", 400), ("rakkas", "Rakkas", 400), ("markazitext", "Markazi", 700), ("arefruqaa", "Aref Ruqaa", 700),
    ("arefruqaaink", "Aref Ruqaa Ink", 700), ("katibeh", "Katibeh", 400), ("lemonada", "Lemonada", 700), ("mirza", "Mirza", 700),
    ("jomhuria", "Jomhuria", 400), ("vibes", "Vibes", 400), ("mada", "Mada", 800), ("ibmplexsansarabic", "IBM Plex", 700),
    ("baloobhaijaan2", "Baloo Bhaijaan", 700), ("kufam", "Kufam", 800), ("zain", "Zain", 800), ("readexpro", "Readex", 700),
    ("alexandria", "Alexandria", 800), ("blaka", "Blaka", 400), ("cairoplay", "Cairo Play", 800), ("ruwudu", "Ruwudu", 700),
    ("qahiri", "Qahiri", 400), ("playpensansarabic", "Playpen", 700),
]
_LATIN = [
    ("pacifico", "Pacifico", 400), ("lobster", "Lobster", 400), ("bebasneue", "Bebas Neue", 400), ("anton", "Anton", 400),
    ("oswald", "Oswald", 700), ("montserrat", "Montserrat", 900), ("poppins", "Poppins", 800), ("playfairdisplay", "Playfair", 900),
    ("raleway", "Raleway", 900), ("righteous", "Righteous", 400), ("bangers", "Bangers", 400), ("fredoka", "Fredoka", 700),
    ("permanentmarker", "Permanent Marker", 400), ("pressstart2p", "Press Start", 400), ("orbitron", "Orbitron", 900),
    ("russoone", "Russo One", 400), ("satisfy", "Satisfy", 400), ("dancingscript", "Dancing Script", 700), ("caveat", "Caveat", 700),
    ("chewy", "Chewy", 400), ("bungee", "Bungee", 400), ("blackopsone", "Black Ops", 400), ("fascinate", "Fascinate", 400),
    ("monoton", "Monoton", 400), ("rubikmonoone", "Rubik Mono", 400), ("audiowide", "Audiowide", 400),
    ("luckiestguy", "Luckiest Guy", 400), ("lilitaone", "Lilita One", 400), ("shrikhand", "Shrikhand", 400),
    ("abrilfatface", "Abril Fatface", 400), ("cinzel", "Cinzel", 900), ("greatvibes", "Great Vibes", 400),
    ("sacramento", "Sacramento", 400), ("yellowtail", "Yellowtail", 400), ("creepster", "Creepster", 400),
    ("nosifer", "Nosifer", 400), ("specialelite", "Special Elite", 400), ("kaushanscript", "Kaushan", 400),
    ("cookie", "Cookie", 400), ("paytoneone", "Paytone One", 400), ("titanone", "Titan One", 400),
    ("passionone", "Passion One", 900), ("alfaslabone", "Alfa Slab", 400), ("fasterone", "Faster One", 400),
    ("rye", "Rye", 400), ("fugazone", "Fugaz One", 400), ("staatliches", "Staatliches", 400),
    ("archivoblack", "Archivo Black", 400), ("bowlbyone", "Bowlby One", 400), ("sigmarone", "Sigmar One", 400),
    ("knewave", "Knewave", 400), ("amaticsc", "Amatic SC", 700), ("courgette", "Courgette", 400),
    ("marckscript", "Marck Script", 400), ("comfortaa", "Comfortaa", 700), ("baloo2", "Baloo 2", 800),
    ("lexend", "Lexend", 800), ("outfit", "Outfit", 800), ("sora", "Sora", 800), ("unbounded", "Unbounded", 800),
    ("bungeeinline", "Bungee Inline", 400), ("bungeeshade", "Bungee Shade", 400), ("rubikglitch", "Rubik Glitch", 400),
    ("rubikbubbles", "Rubik Bubbles", 400), ("rubikwetpaint", "Rubik Wet Paint", 400), ("butcherman", "Butcherman", 400),
    ("eater", "Eater", 400), ("emilyscandy", "Emilys Candy", 400), ("fontdinerswanky", "Swanky", 400),
    ("gochihand", "Gochi Hand", 400), ("indieflower", "Indie Flower", 400), ("rocksalt", "Rock Salt", 400),
    ("pirataone", "Pirata One", 400), ("metalmania", "Metal Mania", 400), ("newrocker", "New Rocker", 400),
    ("cherrybombone", "Cherry Bomb", 400), ("modak", "Modak", 400), ("gloriahallelujah", "Gloria", 400),
]
_LATIN_EXT = ("pacifico", "lobster", "oswald", "montserrat", "poppins", "playfairdisplay", "raleway", "righteous", "fredoka",
              "dancingscript", "caveat", "bungee", "lilitaone", "cinzel", "greatvibes", "cookie", "titanone", "passionone",
              "archivoblack", "amaticsc", "comfortaa", "baloo2", "lexend", "outfit", "sora", "unbounded", "bebasneue",
              "russoone", "satisfy", "courgette", "marckscript", "abrilfatface", "audiowide", "sigmarone", "knewave")
_CYR = [
    ("montserrat", "Montserrat", 900), ("oswald", "Oswald", 700), ("pacifico", "Pacifico", 400), ("lobster", "Lobster", 400),
    ("russoone", "Russo One", 400), ("marckscript", "Marck Script", 400), ("comfortaa", "Comfortaa", 700),
    ("playfairdisplay", "Playfair", 900), ("caveat", "Caveat", 700), ("pressstart2p", "Press Start", 400),
    ("rubikmonoone", "Rubik Mono", 400), ("ruslandisplay", "Ruslan", 400), ("philosopher", "Philosopher", 700),
    ("neucha", "Neucha", 400), ("pattaya", "Pattaya", 400), ("badscript", "Bad Script", 400), ("jura", "Jura", 700),
    ("exo2", "Exo 2", 900), ("firasans", "Fira Sans", 900), ("rubik", "Rubik", 800), ("amaticsc", "Amatic SC", 700),
    ("yesevaone", "Yeseva One", 400), ("kellyslab", "Kelly Slab", 400), ("ptsans", "PT Sans", 700), ("lora", "Lora", 700),
]
_DEV = [
    ("notosansdevanagari", "Noto Sans", 800), ("notoserifdevanagari", "Noto Serif", 800), ("hind", "Hind", 700),
    ("poppins", "Poppins", 800), ("rozhaone", "Rozha One", 400), ("yatraone", "Yatra One", 400), ("teko", "Teko", 700),
    ("kalam", "Kalam", 700), ("baloo2", "Baloo 2", 800), ("amita", "Amita", 700), ("khand", "Khand", 700),
    ("mukta", "Mukta", 800), ("laila", "Laila", 700), ("tillana", "Tillana", 800), ("palanquin", "Palanquin", 700),
    ("eczar", "Eczar", 800),
]
_HEB = [
    ("heebo", "Heebo", 800), ("rubik", "Rubik", 800), ("assistant", "Assistant", 800), ("secularone", "Secular One", 400),
    ("suezone", "Suez One", 400), ("frankruhllibre", "Frank Ruhl", 900), ("varelaround", "Varela Round", 400),
    ("alef", "Alef", 700), ("davidlibre", "David Libre", 700), ("miriamlibre", "Miriam Libre", 700),
    ("karantina", "Karantina", 700), ("amaticsc", "Amatic SC", 700), ("bellefair", "Bellefair", 400),
    ("notosanshebrew", "Noto Sans", 800), ("notoserifhebrew", "Noto Serif", 800), ("ibmplexsanshebrew", "IBM Plex", 700),
]
_THAI = [
    ("prompt", "Prompt", 800), ("kanit", "Kanit", 800), ("sarabun", "Sarabun", 800), ("mitr", "Mitr", 700), ("pridi", "Pridi", 700),
    ("itim", "Itim", 400), ("chonburi", "Chonburi", 400), ("baijamjuree", "Bai Jamjuree", 700), ("athiti", "Athiti", 700),
    ("k2d", "K2D", 800), ("krub", "Krub", 700), ("niramit", "Niramit", 700), ("trirong", "Trirong", 800),
    ("taviraj", "Taviraj", 800), ("maitree", "Maitree", 700), ("charmonman", "Charmonman", 700), ("pattaya", "Pattaya", 400),
]
_JA = [
    ("dotgothic16", "DotGothic16", 400), ("mplusrounded1c", "M+ Rounded", 800), ("kosugimaru", "Kosugi Maru", 400),
    ("rampartone", "Rampart One", 400), ("hachimarupop", "Hachi Maru Pop", 400), ("stick", "Stick", 400),
    ("reggaeone", "Reggae One", 400), ("trainone", "Train One", 400), ("yuseimagic", "Yusei Magic", 400),
    ("pottaone", "Potta One", 400), ("delagothicone", "Dela Gothic", 400),
]
_KO = [
    ("blackhansans", "Black Han Sans", 400), ("dohyeon", "Do Hyeon", 400), ("jua", "Jua", 400), ("gaegu", "Gaegu", 700),
    ("gugi", "Gugi", 400), ("yeonsung", "Yeon Sung", 400), ("himelody", "Hi Melody", 400), ("gamjaflower", "Gamja Flower", 400),
    ("dokdo", "Dokdo", 400), ("eastseadokdo", "East Sea Dokdo", 400), ("singleday", "Single Day", 400),
    ("stylish", "Stylish", 400), ("poorstory", "Poor Story", 400),
]
_ZH = [
    ("zcoolkuaile", "ZCOOL KuaiLe", 400), ("zcoolxiaowei", "ZCOOL XiaoWei", 400), ("zcoolqingkehuangyou", "ZCOOL QingKe", 400),
    ("mashanzheng", "Ma Shan Zheng", 400), ("longcang", "Long Cang", 400), ("liujianmaocao", "Liu Jian Mao Cao", 400),
    ("zhimangxing", "Zhi Mang Xing", 400),
]


def _mk_fonts() -> tuple:
    info, groups = {}, {}
    for lst in (_AR_KU, _AR_MORE, _LATIN, _CYR, _DEV, _HEB, _THAI, _JA, _KO, _ZH):
        for d, n, w in lst:
            info.setdefault(d, (n, w))
    lat = {d: (n, w) for d, n, w in _LATIN}
    groups["ku"] = [d for d, _, _ in _AR_KU] + [d for d, _, _ in _AR_MORE]
    groups["ar"] = [d for d, _, _ in _AR_KU if d not in ("gulzar",)] + [d for d, _, _ in _AR_MORE]
    groups["fa"] = ["vazirmatn", "notonaskharabic", "notosansarabic", "notokufiarabic", "notonastaliqurdu", "gulzar", "amiri",
                    "scheherazadenew", "lateef", "cairo", "rubik", "harmattan"] + [d for d, _, _ in _AR_MORE]
    groups["en"] = [d for d, _, _ in _LATIN]
    groups["tr"] = [d for d in _LATIN_EXT if d in lat]
    for g, lst in (("ru", _CYR), ("hi", _DEV), ("he", _HEB), ("th", _THAI), ("ja", _JA), ("ko", _KO), ("zh", _ZH)):
        groups[g] = [d for d, _, _ in lst]
    return info, groups


EMO_FONT_INFO, EMO_FONT_GROUPS = _mk_fonts()


# ══════════════════════════════════════════════════════════════════════════════
# 9f-1 · THE RENDER ENGINE (Pillow only — no numpy)
# ══════════════════════════════════════════════════════════════════════════════
class EmoError(Exception):
    """Raised with a short code: 'pil' · 'noshape' · 'long' · 'font'."""


_ARABIC_RE = re.compile(r"[؀-ۿݐ-ݿﭐ-﷿ﹰ-﻿]")
_EMO_CTRL = re.compile(r"[\u0000-\u001f\u007f​‪-‮⁦-⁩]")


def emo_clean(text: str) -> str:
    text = _EMO_CTRL.sub(" ", text or "")
    return " ".join(text.split())[:EMO_MAX_CHARS].strip()


def emo_detect(text: str, ui_lang: str = "ku") -> str:
    """Which language group (font list) fits this text."""
    if re.search("[Ѐ-ӿ]", text):
        return "ru"
    if re.search("[ऀ-ॿ]", text):
        return "hi"
    if re.search("[֐-׿]", text):
        return "he"
    if re.search("[฀-๿]", text):
        return "th"
    if re.search("[぀-ヿ]", text):
        return "ja"
    if re.search("[가-힯ᄀ-ᇿ]", text):
        return "ko"
    if re.search("[一-鿿]", text):
        return "zh"
    if _ARABIC_RE.search(text):
        if re.search("[ڕڵۆێەڤ]", text):
            return "ku"
        if re.search("[يكةىأإؤ]", text):
            return "ar"
        return "ar" if ui_lang == "ar" else "ku"
    if re.search("[çêîşûÇÊÎŞÛğıİĞöüÖÜ]", text):
        return "tr"
    return "en"


def _emo_lum(c) -> float:
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def _emo_mix(a, b, k: float) -> tuple:
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


def _emo_contrast(c) -> tuple:
    return (20, 20, 32) if _emo_lum(c) > 150 else (255, 255, 255)


def _emo_parse(spec: str) -> dict:
    if spec.startswith("#"):
        return {"k": "s", "c": _hx(spec)}
    head, rest = spec.split(":", 1)
    return {"k": "g", "stops": [_hx(x) for x in rest.split(",")], "d": head[0], "ring": head.endswith("c")}


def _emo_main(col: dict) -> tuple:
    return col["c"] if col["k"] == "s" else col["stops"][len(col["stops"]) // 2]


def _emo_hue(c, k: float) -> tuple:
    h, s, v = colorsys.rgb_to_hsv(c[0] / 255, c[1] / 255, c[2] / 255)
    r, g, b = colorsys.hsv_to_rgb((h + k) % 1.0, max(s, 0.55) if s > 0.08 else s, v)
    return int(r * 255), int(g * 255), int(b * 255)


def _emo_hue_col(col: dict, k: float) -> dict:
    if not k:
        return col
    if col["k"] == "s":
        return {"k": "s", "c": _emo_hue(col["c"], k)}
    return {**col, "stops": [_emo_hue(c, k) for c in col["stops"]]}


_LUTS: dict = {}


def _emo_lut(stops: list, ring: bool, n: int = 512) -> list:
    key = (tuple(stops), ring)
    if key in _LUTS:
        return _LUTS[key]
    pts = list(stops) + ([stops[0]] if ring else [])
    k = len(pts) - 1
    lut = []
    for i in range(n):
        x = i / (n - 1) * k
        j = min(int(x), k - 1)
        f = x - j
        a, b = pts[j], pts[j + 1]
        lut.append(tuple(int(a[q] + (b[q] - a[q]) * f + 0.5) for q in range(3)))
    _LUTS[key] = lut
    return lut


def _emo_fill_img(col: dict, W: int, H: int, span: tuple, shift: float = 0.0, cyc: bool = False):
    """RGB picture of the colour. A gradient covers `span` (x range for 'h', y range for 'v') and may be scrolled."""
    if col["k"] == "s":
        return _PI.new("RGB", (W, H), col["c"])
    stops, ring = col["stops"], col["ring"]
    if cyc and not ring:
        stops, ring = stops + stops[-2:0:-1], True              # a-b-c → a-b-c-b (-a): seamless ping-pong
    lut = _emo_lut(stops, ring)
    n = len(lut) - 1
    a, b = span
    ln = max(1.0, float(b - a))
    horiz = col["d"] == "h"
    size = W if horiz else H
    wrap = cyc or ring and cyc
    px = []
    for p in range(size):
        u = (p + 0.5 - a) / ln + shift
        u = (u % 1.0) if wrap else min(max(u, 0.0), 1.0)
        px.append(lut[int(u * n)])
    strip = _PI.new("RGB", (size, 1) if horiz else (1, size))
    strip.putdata(px)
    return strip.resize((W, H), _PI.NEAREST)


# ── fonts + text shaping ─────────────────────────────────────────────────────
def _emo_font(raw: bytes, size: int, engine: str, want_w: int = 700):
    layout = _PT.Layout.RAQM if engine == "raqm" else _PT.Layout.BASIC
    f = _PT.truetype(io.BytesIO(raw), size, layout_engine=layout)
    try:
        axes = f.get_variation_axes()
    except Exception:                                                    # noqa: BLE001 — not a variable font
        axes = None
    if axes:
        vals = []
        for a in axes:
            nm = a.get("name", b"")
            nm = nm.decode("latin1") if isinstance(nm, (bytes, bytearray)) else str(nm)
            vals.append(min(max(want_w, a["minimum"]), a["maximum"]) if "weight" in nm.lower() or nm.lower() == "wght"
                        else a["default"])
        try:
            f.set_variation_by_axes(vals)
        except Exception:                                                # noqa: BLE001
            pass
    return f


def emo_missing(raw: bytes, text: str) -> list:
    """Characters this font file cannot draw (a missing glyph renders as the .notdef box)."""
    if raw == OBJ_SENTINEL:
        om = _obj_mod()
        return [c for c in sorted(set(text)) if not c.isspace() and c not in om.CHARS]
    f = _PT.truetype(io.BytesIO(raw), 48, layout_engine=_PT.Layout.BASIC)

    def draw(ch: str):
        im = _PI.new("L", (110, 110), 0)
        _PD.Draw(im).text((20, 10), ch, font=f, fill=255)
        return im.getbbox(), im.tobytes()

    notdef = draw("￿")[1]
    out = []
    for c in sorted(set(text)):
        if c.isspace() or c in "‌‍‎‏":
            continue
        box, data = draw(c)
        if box is None or data == notdef:
            out.append(c)
    return out


def _emo_shape_text(text: str, engine: str, grp: str) -> tuple:
    """(string to draw, extra kwargs for ImageDraw.text) — handles Kurdish/Arabic/Persian/Hebrew joining + direction."""
    g = EMO_GROUPS[EMO_GI[grp]]
    rtl, tag = g[5], g[6]
    if not rtl:
        return text, {}
    if engine == "raqm":
        return text, {"direction": "rtl", "language": tag}
    arabic = bool(_ARABIC_RE.search(text))
    if engine == "reshape":
        import arabic_reshaper                                           # type: ignore
        try:
            from bidi.algorithm import get_display                       # type: ignore
        except ImportError:
            from bidi import get_display                                 # type: ignore
        return get_display(arabic_reshaper.reshape(text) if arabic else text), {}
    if arabic:
        raise EmoError("noshape")                                        # joined letters need raqm or arabic-reshaper
    return text[::-1], {}                                                # plain Hebrew: just reverse


# ── shapes (drawn at 4× and shrunk for clean edges) ──────────────────────────
def _emo_shape_masks(key: str, W: int, H: int, box: tuple) -> dict:
    S = 4
    x0, y0, x1, y1 = (v * S for v in box)
    cy = (y0 + y1) // 2
    big = (W * S, H * S)
    fill = _PI.new("L", big, 0)
    d = _PD.Draw(fill)
    border = None
    out = {"fill": None, "border": None, "fill_alpha": 1.0, "bmode": "contrast", "glow": False, "shadow": False}

    def ring(width, inset=0, radius=20):
        m = _PI.new("L", big, 0)
        _PD.Draw(m).rounded_rectangle((x0 + inset * S, y0 + inset * S, x1 - inset * S, y1 - inset * S),
                                      radius=max(2, (radius - inset)) * S, outline=255, width=width * S)
        return m

    if key == "rounded":
        d.rounded_rectangle((x0, y0, x1, y1), radius=22 * S, fill=255)
    elif key == "pill":
        d.rounded_rectangle((x0, y0, x1, y1), radius=(y1 - y0) // 2, fill=255)
    elif key == "rect":
        d.rounded_rectangle((x0, y0, x1, y1), radius=5 * S, fill=255)
    elif key == "ticket":
        d.rounded_rectangle((x0, y0, x1, y1), radius=8 * S, fill=255)
        for cx in (x0, x1):
            d.ellipse((cx - 11 * S, cy - 11 * S, cx + 11 * S, cy + 11 * S), fill=0)
        for k in range(-1, 2, 2):                                        # small notches above/below the big ones
            for cx in (x0, x1):
                d.ellipse((cx - 3 * S, cy + k * 22 * S - 3 * S, cx + 3 * S, cy + k * 22 * S + 3 * S), fill=0)
    elif key == "stamp":
        d.rectangle((x0, y0, x1, y1), fill=255)
        step = 14 * S
        xx = x0 + step // 2
        while xx < x1:
            for yy in (y0, y1):
                d.ellipse((xx - 4 * S, yy - 4 * S, xx + 4 * S, yy + 4 * S), fill=0)
            xx += step
        yy = y0 + step // 2
        while yy < y1:
            for xx2 in (x0, x1):
                d.ellipse((xx2 - 4 * S, yy - 4 * S, xx2 + 4 * S, yy + 4 * S), fill=0)
            yy += step
    elif key == "bubble":
        d.rounded_rectangle((x0, y0, x1, y1), radius=20 * S, fill=255)
        d.polygon([(x0 + 26 * S, y1 - 3 * S), (x0 + 14 * S, y1 + 15 * S), (x0 + 48 * S, y1 - 3 * S)], fill=255)
    elif key == "ribbon":
        n = 16 * S
        d.polygon([(x0, y0), (x1, y0), (x1 - n, cy), (x1, y1), (x0, y1), (x0 + n, cy)], fill=255)
    elif key == "tag":
        p = 24 * S
        d.polygon([(x0, y0), (x1 - p, y0), (x1, cy), (x1 - p, y1), (x0, y1)], fill=255)
        d.ellipse((x0 + 10 * S, cy - 5 * S, x0 + 20 * S, cy + 5 * S), fill=0)
    elif key == "octagon":
        c = 18 * S
        d.polygon([(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)],
                  fill=255)
    elif key in ("outline", "neon"):
        border = ring(5 if key == "outline" else 4)
        out["bmode"] = "bc"
        out["glow"] = key == "neon"
    elif key == "dashed":
        border = ring(4)
        pat = _PI.new("L", big, 0)
        pd = _PD.Draw(pat)
        for k in range(-big[1], big[0] + big[1], 20 * S):                # diagonal stripes cut every edge into dashes
            pd.polygon([(k, 0), (k + 11 * S, 0), (k + 11 * S + big[1], big[1]), (k + big[1], big[1])], fill=255)
        border = _PC.multiply(border, pat)
        out["bmode"] = "bc"
    elif key == "double":
        d.rounded_rectangle((x0, y0, x1, y1), radius=22 * S, fill=255)
        border = _PC.lighter(ring(3, 0, 22), ring(2, 7, 22))
    elif key == "glass":
        d.rounded_rectangle((x0, y0, x1, y1), radius=22 * S, fill=255)
        border = ring(2, 0, 22)
        out["fill_alpha"], out["bmode"] = 0.38, "white"
    elif key == "card":
        d.rounded_rectangle((x0, y0, x1, y1), radius=14 * S, fill=255)
        out["shadow"] = True
    else:                                                                # "none"
        return out
    sm = lambda m: m.resize((W, H), _PI.LANCZOS)                         # noqa: E731
    out["fill"] = sm(fill) if fill.getbbox() else None
    out["border"] = sm(border) if border is not None else None
    return out


# ── particles (tiny pre-drawn sprites) ───────────────────────────────────────
_SPRITES: dict = {}


def _emo_sprite(kind: str, size: int, color: tuple):
    key = (kind, size, color)
    if key in _SPRITES:
        return _SPRITES[key]
    S, n = 4, max(3, size)
    im = _PI.new("RGBA", (n * S, n * S), (0, 0, 0, 0))
    d = _PD.Draw(im)
    c = color + (255,)
    cx = cy = n * S / 2
    r = n * S / 2 - 1
    if kind == "star":
        pts = []
        for i in range(8):
            a = math.pi / 4 * i - math.pi / 2
            rr = r if i % 2 == 0 else r * 0.26
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        d.polygon(pts, fill=c)
    elif kind == "heart":
        pts = []
        for i in range(48):
            a = 2 * math.pi * i / 48
            x = 16 * math.sin(a) ** 3
            y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
            pts.append((cx + x / 17.0 * r, cy - y / 17.0 * r - r * 0.05))
        d.polygon(pts, fill=c)
    elif kind == "ring":
        d.ellipse((1, 1, n * S - 2, n * S - 2), outline=color + (210,), width=max(2, S))
        d.ellipse((cx + r * 0.25, cy - r * 0.62, cx + r * 0.62, cy - r * 0.25), fill=(255, 255, 255, 200))
    else:                                                                # "dot"
        d.ellipse((1, 1, n * S - 2, n * S - 2), fill=c)
    im = im.resize((n, n), _PI.LANCZOS)
    _SPRITES[key] = im
    return im


def _emo_over(dst, spr, x: int, y: int, k: float = 1.0) -> None:
    """alpha-composite `spr` on `dst` at (x, y) — clipped, optional extra opacity k."""
    w, h = spr.size
    sx0, sy0 = max(0, -x), max(0, -y)
    sx1, sy1 = min(w, dst.width - x), min(h, dst.height - y)
    if sx1 <= sx0 or sy1 <= sy0:
        return
    part = spr.crop((sx0, sy0, sx1, sy1))
    if k < 0.999:
        part = part.copy()
        part.putalpha(part.getchannel("A").point([int(v * k) for v in range(256)]))
    dst.alpha_composite(part, (x + sx0, y + sy0))


# ── geometry helpers ─────────────────────────────────────────────────────────
def _emo_xform(im, dx=0.0, dy=0.0, sx=1.0, sy=1.0, rot=0.0, cx=None, cy=None):
    W, H = im.size
    cx = W / 2 if cx is None else cx
    cy = H / 2 if cy is None else cy
    if abs(sx) < 0.03:
        sx = 0.03 if sx >= 0 else -0.03
    if abs(sy) < 0.03:
        sy = 0.03 if sy >= 0 else -0.03
    th = math.radians(rot)
    co, si = math.cos(th), math.sin(th)
    a, b = co / sx, si / sx
    c0 = cx - (co * (cx + dx) + si * (cy + dy)) / sx
    d, e = -si / sy, co / sy
    f = cy - (-si * (cx + dx) + co * (cy + dy)) / sy
    p = im.convert("RGBa")
    p = p.transform((W, H), _PI.AFFINE, (a, b, c0, d, e, f), resample=_PI.BICUBIC)
    return p.convert("RGBA")


def _emo_wave(im, amp: float, wl: float, phase: float):
    W, H = im.size
    p = im.convert("RGBa")
    step = 2
    mesh = []
    for x in range(0, W, step):
        off = amp * math.sin(2 * math.pi * x / wl - phase)
        mesh.append(((x, 0, min(W, x + step), H),
                     (x, off, x, H + off, min(W, x + step), H + off, min(W, x + step), off)))
    return p.transform((W, H), _PI.MESH, mesh, resample=_PI.BILINEAR).convert("RGBA")


def _emo_solve(A: list, B: list) -> list:
    """Gaussian elimination (8×8) — no numpy."""
    n = len(B)
    M = [row[:] + [B[i]] for i, row in enumerate(A)]
    for i in range(n):
        piv = max(range(i, n), key=lambda r: abs(M[r][i]))
        M[i], M[piv] = M[piv], M[i]
        d = M[i][i] or 1e-9
        for j in range(i, n + 1):
            M[i][j] /= d
        for r in range(n):
            if r != i and M[r][i]:
                f = M[r][i]
                for j in range(i, n + 1):
                    M[r][j] -= f * M[i][j]
    return [M[i][n] for i in range(n)]


def _emo_persp(im, quad: list):
    """Squeeze the whole image into the destination quad (TL, TR, BR, BL)."""
    W, H = im.size
    A, B = [], []
    for (x, y), (u, v) in zip(quad, ((0, 0), (W, 0), (W, H), (0, H))):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        B.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y])
        B.append(v)
    coef = _emo_solve(A, B)
    return im.convert("RGBa").transform((W, H), _PI.PERSPECTIVE, coef, resample=_PI.BICUBIC).convert("RGBA")


def _emo_rot3d(im, ay_deg: float, ax_deg: float = 0.0, dist: float = 2.6):
    """Turn the picture like a card around the vertical (ay) and horizontal (ax) axis, with perspective + light."""
    W, H = im.size
    ay, ax = math.radians(ay_deg), math.radians(ax_deg)
    d = dist * max(W, H)
    pts = []
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        x, y = sx * W / 2.0, sy * H / 2.0
        z = -x * math.sin(ay)
        x = x * math.cos(ay)
        z2 = y * math.sin(ax) + z * math.cos(ax)
        y = y * math.cos(ax) - z * math.sin(ax)
        k = d / (d - z2)
        pts.append((W / 2.0 + x * k, H / 2.0 + y * k))
    out = _emo_persp(im, pts)
    lit = 0.58 + 0.42 * abs(math.cos(ay) * math.cos(ax))
    if lit < 0.995:
        r, g, b, a = out.split()
        tab = [int(v * lit) for v in range(256)]
        out = _PI.merge("RGBA", (r.point(tab), g.point(tab), b.point(tab), a))
    return out


def _emo_mulalpha(im, k: float):
    if k >= 0.999:
        return im
    k = max(0.0, k)
    im.putalpha(im.getchannel("A").point([int(v * k) for v in range(256)]))
    return im


def _emo_ease_out(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def _emo_bounce_out(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    if x < 1 / 2.75:
        return 7.5625 * x * x
    if x < 2 / 2.75:
        x -= 1.5 / 2.75
        return 7.5625 * x * x + 0.75
    if x < 2.5 / 2.75:
        x -= 2.25 / 2.75
        return 7.5625 * x * x + 0.9375
    x -= 2.625 / 2.75
    return 7.5625 * x * x + 0.984375


_RAINBOW = _emo_parse(EMO_COLORS[EMO_CI["rainbow"]][5])
_FIRE = _emo_parse(EMO_COLORS[EMO_CI["fire"]][5])


# ══════════════════════════════════════════════════════════════════════════════
# scene = everything that does not change between frames
# ══════════════════════════════════════════════════════════════════════════════
# ══════════════════════════════════════════════════════════════════════════════
# 9e-2 · OBJECT LETTERS — every character built from real-looking pieces (bones, wood, rope, chains, balloons, neon, …)
#         The engine is a self-contained module kept as source text and compiled on first use.
# ══════════════════════════════════════════════════════════════════════════════
_OBJ_SRC = r'''import math
def ar(cx, cy, rx, ry, a0, a1):
    n = max(4, int(abs(a1 - a0) / 10) + 1)
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def sp(pts, per=7):
    out = []
    P = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(per):
            t = k / per
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(pts[-1])
    return out

def mx(strokes, w):
    return [[(w - x, y) for x, y in s] for s in strokes]
def rot(strokes, cx, cy):
    return [[(2 * cx - x, 2 * cy - y) for x, y in s] for s in strokes]
def D(x, y):  # dot
    return [(x, y)]

G = {}
G["A"] = [[(0,100),(30,0),(60,100)], [(11,66),(49,66)]]
G["B"] = [[(0,0),(0,100)], [(0,0)] + ar(32,25,24,25,-90,90) + ar(32,75,27,25,-90,90)[1:] + [(0,100)], [(0,50),(32,50)]]
G["C"] = [ar(34,50,30,50,-40,-320)]
G["D"] = [[(0,0),(0,100)], [(0,0),(26,0)] + ar(26,50,32,50,-90,90)[1:] + [(0,100)]]
G["E"] = [[(54,0),(0,0),(0,100),(54,100)], [(0,50),(40,50)]]
G["F"] = [[(54,0),(0,0),(0,100)], [(0,48),(40,48)]]
G["G"] = [ar(34,50,30,50,-40,-320) + [(58,56),(34,56)]]
G["H"] = [[(0,0),(0,100)], [(56,0),(56,100)], [(0,50),(56,50)]]
G["I"] = [[(0,0),(0,100)]]
G["J"] = [[(46,0),(46,72)] + ar(26,72,20,28,0,180)[1:]]
G["K"] = [[(0,0),(0,100)], [(54,0),(2,52),(54,100)]]
G["L"] = [[(0,0),(0,100),(52,100)]]
G["M"] = [[(0,100),(0,0),(34,60),(68,0),(68,100)]]
G["N"] = [[(0,100),(0,0),(56,100),(56,0)]]
G["O"] = [ar(32,50,31,50,0,360)]
G["P"] = [[(0,100),(0,0),(30,0)] + ar(30,25,26,25,-90,90)[1:] + [(0,50)]]
G["Q"] = G["O"] + [[(38,74),(64,108)]]
G["R"] = G["P"] + [[(26,50),(58,100)]]
G["S"] = [ar(30,25,26,25,-30,-270) + ar(30,75,28,25,-90,150)[1:]]
G["T"] = [[(0,0),(60,0)], [(30,0),(30,100)]]
G["U"] = [[(0,0),(0,66)] + ar(28,66,28,34,180,0)[1:] + [(56,0)]]
G["V"] = [[(0,0),(30,100),(60,0)]]
G["W"] = [[(0,0),(17,100),(34,24),(51,100),(68,0)]]
G["X"] = [[(0,0),(58,100)], [(58,0),(0,100)]]
G["Y"] = [[(0,0),(30,52),(60,0)], [(30,52),(30,100)]]
G["Z"] = [[(0,0),(56,0),(0,100),(56,100)]]
# digits
G["0"] = [ar(28,50,26,50,0,360)]
G["1"] = [[(6,26),(30,0),(30,100)]]
G["2"] = [ar(28,28,26,28,165,400) + [(0,100),(56,100)]]
G["3"] = [ar(26,25,24,25,200,450) + ar(26,75,28,25,270,520)[1:]]
G["4"] = [[(44,0),(0,68),(58,68)], [(44,0),(44,100)]]
G["5"] = [[(52,0),(6,0),(4,46),(12,49)] + ar(28,72,28,28,238,520)[1:]]
G["6"] = [sp([(48,4),(26,12),(8,40),(2,70)]) + ar(28,70,26,30,180,-180)[1:]]
G["7"] = [[(0,0),(56,0),(18,100)]]
G["8"] = [ar(28,25,22,25,0,360), ar(28,75,27,25,0,360)]
G["9"] = rot(G["6"], 28, 50)
# lowercase
G["a"] = [ar(24,72,24,28,0,360), [(48,44),(48,100)]]
G["b"] = [[(0,0),(0,100)], ar(24,72,24,28,0,360)]
G["c"] = [ar(26,72,24,28,-45,-315)]
G["d"] = [[(48,0),(48,100)], ar(24,72,24,28,0,360)]
G["e"] = [[(1,72),(49,72)] + ar(25,72,24,28,0,-315)[1:]]
G["f"] = [[(14,100),(14,18)] + ar(32,18,18,18,180,305)[1:], [(0,44),(32,44)]]
G["g"] = [ar(24,72,24,28,0,360), [(48,44),(48,98)] + ar(26,98,22,16,0,160)[1:]]
G["h"] = [[(0,0),(0,100)], ar(24,68,24,24,180,360) + [(48,100)]]
G["i"] = [[(24,44),(24,100)], D(24,16)]
G["j"] = [[(28,44),(28,98)] + ar(12,98,16,16,0,150)[1:], D(28,16)]
G["k"] = [[(0,0),(0,100)], [(46,44),(2,76),(48,100)]]
G["l"] = [[(14,0),(14,100)]]
G["m"] = [[(0,44),(0,100)], ar(17,62,17,18,180,360) + [(34,100)], ar(51,62,17,18,180,360) + [(68,100)]]
G["n"] = [[(0,44),(0,100)], ar(24,68,24,24,180,360) + [(48,100)]]
G["o"] = [ar(25,72,25,28,0,360)]
G["p"] = [[(0,44),(0,114)], ar(24,72,24,28,0,360)]
G["q"] = [[(48,44),(48,114)], ar(24,72,24,28,0,360)]
G["r"] = [[(0,44),(0,100)], ar(24,68,24,24,180,300)]
G["s"] = [ar(24,58,22,14,-30,-270) + ar(24,86,24,14,-90,150)[1:]]
G["t"] = [[(16,12),(16,88)] + ar(34,88,18,12,180,45)[1:], [(0,44),(40,44)]]
G["u"] = [[(0,44),(0,76)] + ar(24,76,24,24,180,0)[1:], [(48,44),(48,100)]]
G["v"] = [[(0,44),(26,100),(52,44)]]
G["w"] = [[(0,44),(14,100),(30,56),(46,100),(60,44)]]
G["x"] = [[(0,44),(48,100)], [(48,44),(0,100)]]
G["y"] = [[(0,44),(27,100)], [(52,44),(12,114)]]
G["z"] = [[(0,44),(48,44),(0,100),(48,100)]]
# symbols
G["!"] = [[(0,0),(0,66)], D(0,94)]
G['"'] = [[(0,0),(0,28)], [(20,0),(20,28)]]
G["#"] = [[(14,0),(8,100)], [(44,0),(38,100)], [(0,34),(52,34)], [(0,66),(52,66)]]
G["$"] = [ar(30,29,24,21,-30,-270) + ar(30,71,26,21,-90,150)[1:], [(30,0),(30,100)]]
G["%"] = [ar(12,18,12,16,0,360), ar(48,82,12,16,0,360), [(54,0),(6,100)]]
G["&"] = [sp([(56,100),(26,62),(8,34),(14,6),(32,0),(46,10),(44,30),(16,58),(4,80),(16,98),(36,96),(52,70)])]
G["'"] = [[(0,0),(0,28)]]
G["("] = [ar(46,50,40,66,230,130)]
G[")"] = mx(G["("], 46)
G["*"] = [[(26 + 22 * math.cos(math.radians(a)), 30 + 22 * math.sin(math.radians(a))), (26 - 22 * math.cos(math.radians(a)), 30 - 22 * math.sin(math.radians(a)))] for a in (90, 30, 150)]
G["+"] = [[(0,56),(56,56)], [(28,28),(28,84)]]
G[","] = [[(4,92),(-4,112)]]
G["-"] = [[(0,58),(44,58)]]
G["."] = [D(0,94)]
G["/"] = [[(46,0),(0,100)]]
G[":"] = [D(0,48), D(0,94)]
G[";"] = [D(0,48), [(4,86),(-4,108)]]
G["<"] = [[(50,20),(0,56),(50,92)]]
G["="] = [[(0,38),(52,38)], [(0,70),(52,70)]]
G[">"] = mx(G["<"], 50)
G["?"] = [ar(28,27,25,27,200,420) + [(28,64),(28,76)], D(28,98)]
G["@"] = [ar(28,50,12,14,0,360), sp([(40,36),(40,64),(52,66),(58,50),(52,24),(30,6),(8,22),(2,50),(10,78),(34,94),(54,84)])]
G["["] = [[(18,0),(0,0),(0,100),(18,100)]]
G["\\"] = [[(0,0),(46,100)]]
G["]"] = mx(G["["], 18)
G["^"] = [[(0,36),(26,0),(52,36)]]
G["_"] = [[(0,106),(56,106)]]
G["`"] = [[(0,0),(14,22)]]
G["{"] = [sp([(26,0),(12,2),(12,24),(12,40),(0,50),(12,60),(12,76),(12,98),(26,100)])]
G["|"] = [[(0,0),(0,108)]]
G["}"] = mx(G["{"], 26)
G["~"] = [sp([(0,62),(14,44),(30,60),(46,42)])]
G["€"] = [ar(34,50,30,46,-40,-320), [(0,38),(40,38)], [(0,62),(40,62)]]
G["£"] = [sp([(48,14),(36,2),(20,4),(12,22),(14,48),(8,74),(0,100)]), [(0,100),(48,100)], [(0,52),(28,52)]]
G["¥"] = [[(0,0),(28,50),(56,0)], [(28,50),(28,100)], [(8,62),(48,62)], [(8,80),(48,80)]]
G["©"] = [ar(32,50,31,48,0,360), ar(34,50,13,18,-45,-315)]
G["®"] = [ar(32,50,31,48,0,360), [(24,72),(24,28),(34,28)] + ar(34,38,10,10,-90,90)[1:] + [(24,48)], [(34,48),(42,72)]]
G["™"] = [[(0,0),(22,0)], [(11,0),(11,34)], [(30,34),(30,0),(40,18),(50,0),(50,34)]]
G["°"] = [ar(14,14,13,13,0,360)]
G["•"] = [D(0,50)]
ALL = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~€£¥©®™°•"
assert all(c in G for c in ALL), [c for c in ALL if c not in G]

import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops

S = 3
T = 100 * S
KY, Y0, KX = 0.74, 9.0, 0.84


def _new():
    return Image.new("RGBA", (T, T), (0, 0, 0, 0))


def _tp(p, cx):
    return ((50 + (p[0] - cx) * KX) * S, (Y0 + p[1] * KY) * S)


def _dense(pts, step):
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(1, int(d / step))
        for k in range(1, n + 1):
            out.append((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n))
    return out


def _length(pts):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))


def _tang(pts, i):
    a = pts[max(0, i - 1)]
    b = pts[min(len(pts) - 1, i + 1)]
    d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
    return (b[0] - a[0]) / d, (b[1] - a[1]) / d


def _split(pts, maxlen, corner):
    """polyline → pieces (broken at corners sharper than `corner` degrees and every `maxlen` px)."""
    pieces, cur = [], [pts[0]]
    for i in range(1, len(pts)):
        cur.append(pts[i])
        brk = False
        if i < len(pts) - 1 and corner:
            a, b, c = pts[i - 1], pts[i], pts[i + 1]
            a1 = math.atan2(b[1] - a[1], b[0] - a[0])
            a2 = math.atan2(c[1] - b[1], c[0] - b[0])
            d = abs((math.degrees(a2 - a1) + 180) % 360 - 180)
            brk = d > corner
        if brk:
            pieces.append(cur)
            cur = [pts[i]]
    pieces.append(cur)
    out = []
    for pc in pieces:
        L = _length(pc)
        n = max(1, round(L / maxlen)) if maxlen else 1
        if n == 1:
            out.append(pc)
            continue
        dp = _dense(pc, 1.5)
        tot = _length(dp)
        acc, start = 0.0, 0
        for k in range(1, n + 1):
            tgt = tot * k / n
            j = start
            while j < len(dp) - 1 and acc < tgt:
                acc += math.hypot(dp[j + 1][0] - dp[j][0], dp[j + 1][1] - dp[j][1])
                j += 1
            out.append(dp[start:j + 1] if k < n else dp[start:])
            start = j
    return [p for p in out if len(p) >= 2]


def _line(d, pts, w, fill):
    w = max(1, int(round(w)))
    d.line(pts, fill=fill, width=w, joint="curve")
    r = w / 2.0
    for p in (pts[0], pts[-1]):
        d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=fill)


def _off(pts, dx, dy):
    return [(x + dx, y + dy) for x, y in pts]


def _disc(d, p, r, fill, outline=None, ow=0):
    d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=fill, outline=outline, width=int(ow))


def _clip(layer, mask_img):
    a = ImageChops.multiply(layer.getchannel("A"), mask_img.getchannel("A"))
    layer.putalpha(a)
    return layer


def _blur(im, r):
    return im.filter(ImageFilter.GaussianBlur(r))


def _tube(pts, w, outline, base, shade, light, ow=2.2, hl=0.28, sh=0.40, spec=None):
    """a shaded round tube along the path (hi-res layer)."""
    im = _new()
    d = ImageDraw.Draw(im)
    _line(d, pts, (w + ow * 2) * S, outline)
    body = _new()
    _line(ImageDraw.Draw(body), pts, w * S, base)
    if shade:
        s = _new()
        _line(ImageDraw.Draw(s), _off(pts, 0.10 * w * S, 0.26 * w * S), w * sh * S * 1.6, shade)
        body.alpha_composite(_clip(s, body))
    if light:
        l = _new()
        _line(ImageDraw.Draw(l), _off(pts, -0.16 * w * S, -0.22 * w * S), w * hl * S, light)
        l = _blur(l, 0.6 * S)
        body.alpha_composite(_clip(l, body))
    if spec:
        sp = _new()
        _line(ImageDraw.Draw(sp), _off(pts, -0.2 * w * S, -0.27 * w * S), w * 0.10 * S, spec)
        body.alpha_composite(_clip(sp, body))
    im.alpha_composite(body)
    return im


def _rot_paste(dst, spr, p, ang):
    r = spr.rotate(-math.degrees(ang), resample=Image.BICUBIC, expand=True)
    dst.alpha_composite(r, (int(p[0] - r.width / 2), int(p[1] - r.height / 2)))


# ───────────────────────────────── styles ─────────────────────────────────
# each style gets the stroke list (hi-res points) and returns (pieces[RGBA], ties[(owner_index, RGBA)])
def _ends(pc):
    a, b = pc[0], pc[1]
    z, y = pc[-1], pc[-2]
    t0 = (a[0] - b[0], a[1] - b[1])
    t1 = (z[0] - y[0], z[1] - y[1])
    n0, n1 = math.hypot(*t0) or 1, math.hypot(*t1) or 1
    return (a, (t0[0] / n0, t0[1] / n0)), (z, (t1[0] / n1, t1[1] / n1))


def tie_bone(p, t, ctx):
    im = _new()
    d = ImageDraw.Draw(im)
    nx, ny = -t[1], t[0]
    L = 5.6 * S
    a, b = (p[0] - nx * L, p[1] - ny * L), (p[0] + nx * L, p[1] + ny * L)
    _line(d, [a, b], 3.6 * S, (66, 40, 20, 255))
    _line(d, [a, b], 2.5 * S, (186, 132, 76, 255))
    for k in (-0.7, 0.0, 0.7):
        o = (t[0] * k * S, t[1] * k * S)
        _line(d, [(p[0] - nx * L * 0.85 + o[0] - t[0] * 0.6 * S, p[1] - ny * L * 0.85 + o[1] - t[1] * 0.6 * S),
                  (p[0] + nx * L * 0.85 + o[0] + t[0] * 0.6 * S, p[1] + ny * L * 0.85 + o[1] + t[1] * 0.6 * S)], 0.5 * S, (112, 72, 36, 255))
    _line(d, [(a[0] - t[0] * 0.5 * S, a[1] - t[1] * 0.5 * S), (b[0] - t[0] * 0.5 * S, b[1] - t[1] * 0.5 * S)], 0.6 * S, (236, 196, 144, 220))
    for sg in (-1, 1):
        e = (p[0] + nx * L * sg, p[1] + ny * L * sg)
        _line(d, [e, (e[0] + nx * sg * 2.2 * S + t[0] * 1.6 * S, e[1] + ny * sg * 2.2 * S + t[1] * 1.6 * S)], 1.0 * S, (66, 40, 20, 255))
    return im


def skull(c, size):
    im = _new()
    d = ImageDraw.Draw(im)
    r = size
    d.ellipse((c[0] - r, c[1] - r * 0.95, c[0] + r, c[1] + r * 0.85), fill=(84, 62, 48, 255))
    d.rounded_rectangle((c[0] - r * 0.55, c[1] + r * 0.3, c[0] + r * 0.55, c[1] + r * 1.2), radius=r * 0.2, fill=(84, 62, 48, 255))
    d.ellipse((c[0] - r * 0.86, c[1] - r * 0.82, c[0] + r * 0.86, c[1] + r * 0.74), fill=(240, 232, 214, 255))
    d.rounded_rectangle((c[0] - r * 0.42, c[1] + r * 0.36, c[0] + r * 0.42, c[1] + r * 1.05), radius=r * 0.15, fill=(240, 232, 214, 255))
    d.ellipse((c[0] - r * 0.60, c[1] - r * 0.28, c[0] - r * 0.12, c[1] + r * 0.30), fill=(50, 36, 30, 255))
    d.ellipse((c[0] + r * 0.12, c[1] - r * 0.28, c[0] + r * 0.60, c[1] + r * 0.30), fill=(50, 36, 30, 255))
    d.polygon([(c[0], c[1] + r * 0.08), (c[0] - r * 0.1, c[1] + r * 0.36), (c[0] + r * 0.1, c[1] + r * 0.36)], fill=(50, 36, 30, 255))
    for k in (-0.22, 0, 0.22):
        d.line([(c[0] + r * k, c[1] + r * 0.72), (c[0] + r * k, c[1] + r * 1.0)], fill=(120, 100, 84, 255), width=max(1, int(S * 0.5)))
    return im


def dot_bone(p, ctx):
    if ctx["ch"] in "ij":
        return skull(p, 5.6 * S)
    im = _new()
    d = ImageDraw.Draw(im)
    _disc(d, p, 5.0 * S, (88, 66, 50, 255))
    _disc(d, p, 3.9 * S, (243, 235, 218, 255))
    _disc(d, (p[0] + 0.8 * S, p[1] + 1.0 * S), 2.5 * S, (214, 199, 170, 255))
    _disc(d, (p[0] - 0.2 * S, p[1] - 0.3 * S), 3.2 * S, (243, 235, 218, 255))
    _disc(d, (p[0] - 1.3 * S, p[1] - 1.5 * S), 1.1 * S, (255, 254, 248, 255))
    return im


def st_wood(pc, k, ctx):
    w = 7.6
    im = _tube(pc, w, (56, 34, 18, 255), (152, 102, 60, 255), (112, 72, 40, 255), (200, 152, 100, 255), ow=1.6, hl=0.26)
    d = ImageDraw.Draw(im)
    rr = random.Random(ctx["seed"] * 31 + k)
    dp = _dense(pc, 4.2)
    for i in range(1, len(dp) - 1):
        tx, ty = _tang(dp, i)
        nx, ny = -ty, tx
        o = rr.uniform(-0.28, 0.28) * w * S
        c = (dp[i][0] + nx * o, dp[i][1] + ny * o)
        ln = rr.uniform(1.4, 2.8) * S
        _line(d, [(c[0] - tx * ln, c[1] - ty * ln), (c[0] + tx * ln, c[1] + ty * ln)], 0.8 * S, (96, 60, 32, 255))
    for (p, t) in _ends(pc):
        _disc(d, p, w * 0.5 * S, (56, 34, 18, 255))
        _disc(d, p, w * 0.5 * S - 1.2 * S, (232, 196, 144, 255))
        _disc(d, p, w * 0.34 * S, None, (182, 134, 84, 255), 0.8 * S)
        _disc(d, p, w * 0.16 * S, None, (182, 134, 84, 255), 0.8 * S)
    return im


def tie_wood(p, t, ctx):
    im = _new()
    d = ImageDraw.Draw(im)
    _disc(d, p, 3.1 * S, (70, 42, 22, 255))
    _disc(d, p, 2.2 * S, (110, 70, 38, 255))
    _disc(d, p, 1.0 * S, (60, 36, 18, 255))
    return im


def st_rope(pc, k, ctx):
    w = 6.4
    im = _tube(pc, w, (88, 60, 30, 255), (216, 178, 112, 255), (176, 134, 76, 255), (246, 220, 164, 255), ow=1.3, hl=0.2)
    d = ImageDraw.Draw(im)
    body = _new()
    bd = ImageDraw.Draw(body)
    dp = _dense(pc, 3.3)
    for i in range(1, len(dp) - 1):
        tx, ty = _tang(dp, i)
        nx, ny = -ty, tx
        a = (dp[i][0] + nx * w * S * 0.5 - tx * 1.7 * S, dp[i][1] + ny * w * S * 0.5 - ty * 1.7 * S)
        b = (dp[i][0] - nx * w * S * 0.5 + tx * 1.7 * S, dp[i][1] - ny * w * S * 0.5 + ty * 1.7 * S)
        bd.line([a, b], fill=(140, 98, 50, 255), width=int(1.3 * S))
    mask = _new()
    _line(ImageDraw.Draw(mask), pc, w * S, (255, 255, 255, 255))
    im.alpha_composite(_clip(body, mask))
    for (p, t) in _ends(pc):
        for ang in (-0.5, 0, 0.5):
            ca, sa = math.cos(ang), math.sin(ang)
            v = (t[0] * ca - t[1] * sa, t[0] * sa + t[1] * ca)
            d.line([p, (p[0] + v[0] * 4.2 * S, p[1] + v[1] * 4.2 * S)], fill=(206, 168, 104, 255), width=int(1.1 * S))
    return im


def st_chain(pc, k, ctx):
    im = _new()
    f = 1.3
    dp = _dense(pc, 0.8)
    step, acc = 7.0 * S, 0.0
    pts = [(dp[0], 0)]
    for i in range(1, len(dp)):
        acc += math.hypot(dp[i][0] - dp[i - 1][0], dp[i][1] - dp[i - 1][1])
        if acc >= step:
            acc = 0.0
            pts.append((dp[i], i))
    u = S * f
    sa = Image.new("RGBA", (int(14 * u), int(10 * u)), (0, 0, 0, 0))
    d = ImageDraw.Draw(sa)
    cx, cy = sa.width / 2, sa.height / 2
    d.ellipse((cx - 5.4 * u, cy - 3.4 * u, cx + 5.4 * u, cy + 3.4 * u), fill=(40, 46, 60, 255))
    d.ellipse((cx - 4.7 * u, cy - 2.7 * u, cx + 4.7 * u, cy + 2.7 * u), fill=(196, 204, 218, 255))
    d.ellipse((cx - 3.0 * u, cy - 1.3 * u, cx + 3.0 * u, cy + 1.3 * u), fill=(32, 36, 48, 255))
    d.arc((cx - 4.4 * u, cy - 2.5 * u, cx + 4.4 * u, cy + 2.5 * u), 200, 290, fill=(255, 255, 255, 255), width=max(1, int(0.8 * u)))
    sb = Image.new("RGBA", sa.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sb)
    d.ellipse((cx - 5.4 * u, cy - 1.7 * u, cx + 5.4 * u, cy + 1.7 * u), fill=(40, 46, 60, 255))
    d.ellipse((cx - 4.8 * u, cy - 1.1 * u, cx + 4.8 * u, cy + 1.1 * u), fill=(160, 168, 184, 255))
    d.line([(cx - 4 * u, cy - 0.5 * u), (cx + 4 * u, cy - 0.5 * u)], fill=(240, 244, 252, 255), width=max(1, int(0.5 * u)))
    for j, (p, i) in enumerate(pts):
        tx, ty = _tang(dp, i)
        _rot_paste(im, sa if j % 2 == 0 else sb, p, math.atan2(ty, tx))
    return im


BALLOON = [(236, 52, 70), (255, 190, 40), (60, 150, 240), (70, 200, 110), (180, 90, 230), (255, 120, 40)]


def st_balloon(pc, k, ctx):
    c = BALLOON[ctx["si"] % len(BALLOON)]
    dk = tuple(int(v * 0.52) for v in c) + (255,)
    sh = tuple(int(v * 0.74) for v in c) + (255,)
    im = _tube(pc, 9.6, dk, c + (255,), sh, (255, 255, 255, 215), ow=1.4, hl=0.24, sh=0.34, spec=(255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    (p, t) = _ends(pc)[0]
    nx, ny = -t[1], t[0]
    tri = [(p[0] + t[0] * 1.5 * S, p[1] + t[1] * 1.5 * S), (p[0] + t[0] * 5.0 * S + nx * 2.3 * S, p[1] + t[1] * 5.0 * S + ny * 2.3 * S),
           (p[0] + t[0] * 5.0 * S - nx * 2.3 * S, p[1] + t[1] * 5.0 * S - ny * 2.3 * S)]
    d.polygon(tri, fill=sh, outline=dk)
    return im


def st_neon(pc, k, ctx):
    im = _new()
    glow = _new()
    _line(ImageDraw.Draw(glow), pc, 15 * S, (255, 60, 160, 190))
    im.alpha_composite(_blur(glow, 4.2 * S))
    d = ImageDraw.Draw(im)
    _line(d, pc, 7.6 * S, (30, 34, 52, 255))
    _line(d, pc, 6.0 * S, (70, 76, 102, 255))
    _line(d, pc, 4.4 * S, (255, 70, 170, 255))
    _line(d, pc, 2.2 * S, (255, 226, 244, 255))
    for (p, t) in _ends(pc):
        _disc(d, p, 3.4 * S, (40, 44, 62, 255))
        _disc(d, p, 2.2 * S, (90, 96, 124, 255))
    return im


def st_gold(pc, k, ctx):
    return _tube(pc, 8.6, (92, 58, 6, 255), (224, 168, 30, 255), (158, 104, 10, 255), (255, 238, 156, 255), ow=1.5, hl=0.3, spec=(255, 255, 255, 255))


def tie_gold(p, t, ctx):
    im = _new()
    d = ImageDraw.Draw(im)
    nx, ny = -t[1], t[0]
    L = 6.4 * S
    a, b = (p[0] - nx * L, p[1] - ny * L), (p[0] + nx * L, p[1] + ny * L)
    _line(d, [a, b], 4.6 * S, (92, 58, 6, 255))
    _line(d, [a, b], 3.2 * S, (232, 178, 40, 255))
    _line(d, [(a[0] - t[0] * S * 0.6, a[1] - t[1] * S * 0.6), (b[0] - t[0] * S * 0.6, b[1] - t[1] * S * 0.6)], 0.9 * S, (255, 242, 178, 255))
    _disc(d, p, 1.0 * S, (92, 58, 6, 255))
    return im


def st_candy(pc, k, ctx):
    w = 8.6
    im = _new()
    mask = _new()
    _line(ImageDraw.Draw(mask), pc, w * S, (255, 255, 255, 255))
    _line(ImageDraw.Draw(im), pc, (w + 2.8) * S, (150, 18, 44, 255))
    st = _new()
    sd = ImageDraw.Draw(st)
    dp = _dense(pc, 1.0)
    seg = 4.4 * S
    acc, start, col = 0.0, 0, 0
    for i in range(1, len(dp)):
        acc += math.hypot(dp[i][0] - dp[i - 1][0], dp[i][1] - dp[i - 1][1])
        if acc >= seg or i == len(dp) - 1:
            part = dp[start:i + 1]
            ti = _tang(part, 0)
            nx, ny = -ti[1], ti[0]
            top, bot = [], []
            for q in part:
                top.append((q[0] + nx * w * S * 0.8 + ti[0] * 2.4 * S, q[1] + ny * w * S * 0.8 + ti[1] * 2.4 * S))
                bot.append((q[0] - nx * w * S * 0.8 - ti[0] * 2.4 * S, q[1] - ny * w * S * 0.8 - ti[1] * 2.4 * S))
            sd.polygon(top + bot[::-1], fill=((236, 40, 70, 255) if col == 0 else (255, 255, 255, 255)))
            col ^= 1
            acc, start = 0.0, i
    im.alpha_composite(_clip(st, mask))
    hl = _new()
    _line(ImageDraw.Draw(hl), _off(pc, -1.4 * S, -1.8 * S), 2.2 * S, (255, 255, 255, 200))
    im.alpha_composite(_clip(_blur(hl, 0.5 * S), mask))
    sh = _new()
    _line(ImageDraw.Draw(sh), _off(pc, 1.6 * S, 2.2 * S), 2.8 * S, (120, 10, 40, 120))
    im.alpha_composite(_clip(sh, mask))
    return im


def st_bamboo(pc, k, ctx):
    w = 8.0
    im = _tube(pc, w, (38, 86, 34, 255), (124, 188, 76, 255), (84, 150, 52, 255), (200, 238, 150, 255), ow=1.4, hl=0.26)
    return im


def tie_bamboo(p, t, ctx):
    im = _new()
    d = ImageDraw.Draw(im)
    nx, ny = -t[1], t[0]
    L = 5.6 * S
    a, b = (p[0] - nx * L, p[1] - ny * L), (p[0] + nx * L, p[1] + ny * L)
    _line(d, [a, b], 4.0 * S, (38, 86, 34, 255))
    _line(d, [a, b], 2.8 * S, (168, 214, 104, 255))
    _line(d, [(a[0] + t[0] * 0.7 * S, a[1] + t[1] * 0.7 * S), (b[0] + t[0] * 0.7 * S, b[1] + t[1] * 0.7 * S)], 0.8 * S, (230, 248, 190, 255))
    ang = math.atan2(ny, nx) + 0.5
    for sg in (1,):
        lf = Image.new("RGBA", (int(11 * S), int(6 * S)), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lf)
        ld.ellipse((0, 0.5 * S, 10.5 * S, 5.5 * S), fill=(64, 150, 58, 255), outline=(34, 96, 36, 255), width=int(0.7 * S))
        ld.line([(1 * S, 3 * S), (9.5 * S, 3 * S)], fill=(150, 210, 110, 255), width=int(0.6 * S))
        _rot_paste(im, lf, (p[0] + math.cos(ang) * 6.6 * S, p[1] + math.sin(ang) * 6.6 * S), ang)
    return im


def st_ice(pc, k, ctx):
    im = _tube(pc, 8.8, (64, 128, 196, 255), (170, 224, 252, 255), (128, 192, 240, 255), (240, 252, 255, 255), ow=1.4, hl=0.3, spec=(255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    rr = random.Random(ctx["seed"] * 7 + k)
    dp = _dense(pc, 7)
    for i in range(1, len(dp) - 1):
        tx, ty = _tang(dp, i)
        if abs(ty) < 0.5 and rr.random() < 0.55:
            p = dp[i]
            d.polygon([(p[0] - 1.6 * S, p[1] + 3.8 * S), (p[0] + 1.6 * S, p[1] + 3.8 * S), (p[0], p[1] + rr.uniform(8, 11) * S)],
                      fill=(190, 232, 252, 255), outline=(64, 128, 196, 255))
    for i in range(2, len(dp) - 1, 2):
        if rr.random() < 0.5:
            p = dp[i]
            r1, r2 = 2.4 * S, 0.5 * S
            d.polygon([(p[0], p[1] - r1), (p[0] + r2, p[1] - r2), (p[0] + r1, p[1]), (p[0] + r2, p[1] + r2), (p[0], p[1] + r1),
                       (p[0] - r2, p[1] + r2), (p[0] - r1, p[1]), (p[0] - r2, p[1] - r2)], fill=(255, 255, 255, 255))
    return im


def _along(pc, step):
    dp = _dense(pc, 0.8)
    out, acc = [(dp[0], 0)], 0.0
    for i in range(1, len(dp)):
        acc += math.hypot(dp[i][0] - dp[i - 1][0], dp[i][1] - dp[i - 1][1])
        if acc >= step:
            acc = 0.0
            out.append((dp[i], i))
    return out, dp


def st_pearls(pc, k, ctx):
    im = _new()
    d = ImageDraw.Draw(im)
    pts, dp = _along(pc, 7.6 * S)
    _line(d, pc, 1.4 * S, (150, 120, 100, 255))
    for p, i in pts:
        r = 4.4 * S
        _disc(d, p, r + 0.8 * S, (140, 112, 124, 255))
        _disc(d, p, r, (252, 246, 244, 255))
        _disc(d, (p[0] + 0.9 * S, p[1] + 1.2 * S), r * 0.62, (230, 214, 220, 255))
        _disc(d, (p[0] - 0.3 * S, p[1] - 0.4 * S), r * 0.78, (253, 249, 247, 255))
        _disc(d, (p[0] - 1.5 * S, p[1] - 1.7 * S), 1.3 * S, (255, 255, 255, 255))
    return im


GEMS = [(230, 40, 70), (50, 130, 240), (40, 190, 100), (250, 190, 30), (170, 80, 230), (250, 110, 40)]


def st_gems(pc, k, ctx):
    im = _new()
    d = ImageDraw.Draw(im)
    pts, dp = _along(pc, 8.4 * S)
    for j, (p, i) in enumerate(pts):
        c = GEMS[(j + ctx["si"] * 2) % len(GEMS)]
        r = 4.7 * S
        dk = tuple(int(v * 0.45) for v in c)
        lt = tuple(min(255, int(v * 0.55 + 140)) for v in c)
        oct_ = [(p[0] + r * math.cos(math.radians(22.5 + 45 * a)), p[1] + r * math.sin(math.radians(22.5 + 45 * a))) for a in range(8)]
        d.polygon(oct_, fill=dk + (255,))
        inn = [(p[0] + r * 0.86 * math.cos(math.radians(22.5 + 45 * a)), p[1] + r * 0.86 * math.sin(math.radians(22.5 + 45 * a))) for a in range(8)]
        d.polygon(inn, fill=c + (255,))
        tbl = [(p[0] + r * 0.45 * math.cos(math.radians(22.5 + 45 * a)), p[1] + r * 0.45 * math.sin(math.radians(22.5 + 45 * a))) for a in range(8)]
        d.polygon(tbl, fill=lt + (255,))
        for a in range(0, 8, 2):
            d.line([inn[a], tbl[a]], fill=dk + (255,), width=max(1, int(0.5 * S)))
        d.polygon([(p[0] - 2.2 * S, p[1] - 3.0 * S), (p[0] - 0.4 * S, p[1] - 3.2 * S), (p[0] - 1.6 * S, p[1] - 1.2 * S)], fill=(255, 255, 255, 230))
    return im


def st_stars(pc, k, ctx):
    return _shapes(pc, ctx, "star")


def st_hearts(pc, k, ctx):
    return _shapes(pc, ctx, "heart")


def st_flowers(pc, k, ctx):
    return _shapes(pc, ctx, "flower")


def _shapes(pc, ctx, kind):
    im = _new()
    d = ImageDraw.Draw(im)
    pts, dp = _along(pc, 8.2 * S)
    for j, (p, i) in enumerate(pts):
        if kind == "star":
            r1, r2 = 5.6 * S, 2.4 * S
            v = [(p[0] + (r1 if a % 2 == 0 else r2) * math.cos(math.radians(-90 + 36 * a)), p[1] + (r1 if a % 2 == 0 else r2) * math.sin(math.radians(-90 + 36 * a))) for a in range(10)]
            d.polygon(v, fill=(255, 204, 40, 255), outline=(176, 108, 0, 255))
            inn = [(p[0] + (r1 * 0.55 if a % 2 == 0 else r2 * 0.6) * math.cos(math.radians(-90 + 36 * a)) - 0.5 * S, p[1] + (r1 * 0.55 if a % 2 == 0 else r2 * 0.6) * math.sin(math.radians(-90 + 36 * a)) - 0.5 * S) for a in range(10)]
            d.polygon(inn, fill=(255, 236, 140, 255))
        elif kind == "heart":
            col = [(240, 50, 100), (255, 110, 160), (230, 40, 70)][j % 3]
            r = 3.1 * S
            dk = tuple(int(c * 0.5) for c in col) + (255,)
            for (cx, cy) in ((p[0] - 2.4 * S, p[1] - 1.2 * S), (p[0] + 2.4 * S, p[1] - 1.2 * S)):
                _disc(d, (cx, cy), r + 0.7 * S, dk)
            d.polygon([(p[0] - 5.5 * S, p[1] - 0.2 * S), (p[0] + 5.5 * S, p[1] - 0.2 * S), (p[0], p[1] + 5.8 * S)], fill=dk)
            for (cx, cy) in ((p[0] - 2.4 * S, p[1] - 1.2 * S), (p[0] + 2.4 * S, p[1] - 1.2 * S)):
                _disc(d, (cx, cy), r, col + (255,))
            d.polygon([(p[0] - 5.0 * S, p[1] - 0.1 * S), (p[0] + 5.0 * S, p[1] - 0.1 * S), (p[0], p[1] + 5.0 * S)], fill=col + (255,))
            _disc(d, (p[0] - 2.8 * S, p[1] - 2.0 * S), 0.9 * S, (255, 255, 255, 230))
        else:
            col = [(255, 130, 180), (255, 255, 255), (255, 170, 60), (190, 140, 255)][j % 4]
            dk = tuple(int(c * 0.55) for c in col) + (255,)
            for a in range(5):
                c = (p[0] + 3.2 * S * math.cos(math.radians(72 * a - 90)), p[1] + 3.2 * S * math.sin(math.radians(72 * a - 90)))
                _disc(d, c, 2.5 * S, col + (255,), dk, 0.6 * S)
            _disc(d, p, 2.0 * S, (255, 214, 60, 255), (200, 140, 0, 255), 0.5 * S)
    return im


def st_vine(pc, k, ctx):
    im = _tube(pc, 3.4, (24, 80, 34, 255), (60, 140, 62, 255), None, (140, 210, 120, 255), ow=1.0, hl=0.3)
    d = ImageDraw.Draw(im)
    pts, dp = _along(pc, 9.5 * S)
    for j, (p, i) in enumerate(pts[1:], 1):
        tx, ty = _tang(dp, i)
        side = 1 if j % 2 else -1
        ang = math.atan2(ty, tx) + side * 0.95
        lf = Image.new("RGBA", (int(11 * S), int(6 * S)), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lf)
        ld.ellipse((0, 0.4 * S, 10.8 * S, 5.6 * S), fill=(92, 192, 80, 255), outline=(30, 100, 40, 255), width=int(0.7 * S))
        ld.line([(1 * S, 3 * S), (10 * S, 3 * S)], fill=(190, 240, 150, 255), width=max(1, int(0.6 * S)))
        _rot_paste(im, lf, (p[0] + math.cos(ang) * 5.4 * S, p[1] + math.sin(ang) * 5.4 * S), ang)
    for (p, t) in _ends(pc):
        _disc(d, p, 2.4 * S, (255, 130, 170, 255), (170, 40, 90, 255), 0.6 * S)
    return im


def st_lightning(pc, k, ctx):
    rr = random.Random(ctx["seed"] * 13 + k)
    dp = _dense(pc, 3.6 * S)
    zz = [dp[0]]
    for i in range(1, len(dp) - 1):
        tx, ty = _tang(dp, i)
        o = rr.uniform(-2.6, 2.6) * S
        zz.append((dp[i][0] - ty * o, dp[i][1] + tx * o))
    zz.append(dp[-1])
    im = _new()
    g = _new()
    _line(ImageDraw.Draw(g), zz, 11 * S, (70, 140, 255, 200))
    im.alpha_composite(_blur(g, 3.6 * S))
    d = ImageDraw.Draw(im)
    _line(d, zz, 4.4 * S, (60, 130, 255, 255))
    _line(d, zz, 2.2 * S, (170, 220, 255, 255))
    _line(d, zz, 1.0 * S, (255, 255, 255, 255))
    for i in range(2, len(zz) - 2, 3):
        if rr.random() < 0.55:
            p = zz[i]
            a = rr.uniform(0, 2 * math.pi)
            q = (p[0] + math.cos(a) * 5 * S, p[1] + math.sin(a) * 5 * S)
            _line(d, [p, q], 1.2 * S, (170, 220, 255, 255))
    return im


# ───────────── v33 · realistic bone + profession styles ─────────────
def _shift(im, dx, dy):
    return ImageChops.offset(im, int(dx), int(dy))


def _shade(mask, base, shade, light, outline, rr, ow=1.5, rim=1.0):
    """3D look for ANY silhouette: dark rim lower-right, light rim upper-left, soft edge darkening, outline.
    works on a cropped box so it stays cheap."""
    bb = mask.getbbox()
    if not bb:
        return _new()
    pad = int(6 * S)
    box = (max(0, bb[0] - pad), max(0, bb[1] - pad), min(T, bb[2] + pad), min(T, bb[3] + pad))
    m = mask.crop(box)
    w, h = m.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ring = m.filter(ImageFilter.MaxFilter(int(2 * ow * S) // 2 * 2 + 1))
    out.paste(Image.new("RGBA", (w, h), outline), (0, 0), ring)
    out.paste(Image.new("RGBA", (w, h), base), (0, 0), m)
    inner = m.filter(ImageFilter.GaussianBlur(2.0 * S))
    edge = ImageChops.subtract(m, inner)
    edge = edge.point([min(255, int(v * 1.6)) for v in range(256)])
    sh = ImageChops.multiply(m, ImageChops.invert(_shift(m, -1.5 * S, -2.0 * S)))
    sh = sh.filter(ImageFilter.GaussianBlur(1.1 * S)).point([min(255, int(v * 1.5 * rim)) for v in range(256)])
    sh = ImageChops.lighter(sh, edge.point([int(v * 0.55) for v in range(256)]))
    out.paste(Image.new("RGBA", (w, h), shade), (0, 0), ImageChops.multiply(sh, m))
    hl = ImageChops.multiply(m, ImageChops.invert(_shift(m, 1.4 * S, 1.9 * S)))
    hl = hl.filter(ImageFilter.GaussianBlur(1.0 * S)).point([min(255, int(v * 1.3 * rim)) for v in range(256)])
    out.paste(Image.new("RGBA", (w, h), light), (0, 0), ImageChops.multiply(hl, m))
    full = _new()
    full.paste(out, box[:2])
    return full


def _speckle(layer, mask, rr, n, col, rmin=0.25, rmax=0.7, alpha=70):
    """pores / grain: tiny blobs clipped to the silhouette."""
    bb = mask.getbbox()
    if not bb:
        return layer
    sp = _new()
    d = ImageDraw.Draw(sp)
    for _ in range(n):
        x, y = rr.uniform(bb[0], bb[2]), rr.uniform(bb[1], bb[3])
        r = rr.uniform(rmin, rmax) * S
        d.ellipse((x - r, y - r * rr.uniform(0.7, 1.2), x + r, y + r), fill=col + (rr.randint(alpha // 2, alpha),))
    layer.alpha_composite(_clip(sp, Image.merge("RGBA", (mask, mask, mask, mask))))
    return layer


def _swell(pc, w0, w1, frac=0.28):
    """shaft outline polygon: narrow middle (w0) flaring to w1 near both ends — like a long bone."""
    dp = _dense(pc, 1.2)
    n = len(dp)
    L, acc = [], [0.0]
    for i in range(1, n):
        acc.append(acc[-1] + math.hypot(dp[i][0] - dp[i - 1][0], dp[i][1] - dp[i - 1][1]))
    tot = acc[-1] or 1.0
    A, B = [], []
    for i, p in enumerate(dp):
        u = acc[i] / tot
        e = min(u, 1 - u) / frac
        e = max(0.0, 1.0 - min(1.0, e))
        wv = (w0 + (w1 - w0) * e * e * (3 - 2 * e)) * S / 2
        tx, ty = _tang(dp, i)
        A.append((p[0] - ty * wv, p[1] + tx * wv))
        B.append((p[0] + ty * wv, p[1] - tx * wv))
    return A + B[::-1]


def st_bone(pc, k, ctx):
    """a real-looking bone: tapered shaft, two uneven lobes at each end, pores, hairline cracks, ivory colour."""
    rr = random.Random(ctx["seed"] * 31 + k)
    OL, IV, SH, HL = (112, 100, 96, 255), (248, 245, 238, 255), (186, 176, 164, 255), (255, 255, 252, 255)
    m = _new()
    ImageDraw.Draw(m).polygon(_swell(pc, 7.4, 9.4), fill=(255, 255, 255, 255))
    sm = m.getchannel("A")
    shaft = _shade(sm, IV, SH, HL, OL, rr, ow=1.9, rim=1.1)
    d = ImageDraw.Draw(shaft)
    dp = _dense(pc, 2.0)
    for _ in range(2):                                   # hairline cracks / grain along the shaft
        i0 = rr.randint(0, max(0, len(dp) - 8))
        seg = dp[i0:i0 + rr.randint(4, 8)]
        if len(seg) > 2:
            o = rr.uniform(-1.4, 1.4) * S
            pts = [(q[0] + o * (1 if j % 2 else -0.5), q[1] + o * 0.4) for j, q in enumerate(seg)]
            d.line(pts, fill=(150, 126, 90, 120), width=max(1, int(0.45 * S)))
    _speckle(shaft, sm, rr, 16, (150, 126, 92), alpha=95)
    knob = _new()
    for (p, t) in _ends(pc):
        nx, ny = -t[1], t[0]
        for sg, rad in ((-1, 5.6), (1, 5.0)):
            c = (p[0] + nx * sg * rad * 0.92 - t[0] * 0.5 * S, p[1] + ny * sg * rad * 0.92 - t[1] * 0.5 * S)
            r = rad * S
            lm = _new()
            ImageDraw.Draw(lm).ellipse((c[0] - r, c[1] - r * 0.95, c[0] + r, c[1] + r), fill=(255, 255, 255, 255))
            lm = lm.getchannel("A")
            lb = _shade(lm, IV, SH, HL, OL, rr, ow=1.9, rim=1.25)
            _speckle(lb, lm, rr, 6, (150, 126, 92), alpha=90)
            knob.alpha_composite(lb)
    return shaft, knob


def _sprite(w, h):
    im = Image.new("RGBA", (int(w * S), int(h * S)), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def _stamp(im, pc, step, fn, first=0.0):
    """fn(j, p, angle) draws one object at every `step` px along the path"""
    pts, dp = _along(pc, step * S)
    for j, (p, i) in enumerate(pts):
        tx, ty = _tang(dp, i)
        fn(j, p, math.atan2(ty, tx))


def _stamp_img(im, pc, step, mk):
    def f(j, p, a):
        spr = mk(j)
        _rot_paste(im, spr, p, a)
    _stamp(im, pc, step, f)


def _ball(d, p, r, col, ol=None):
    ol = ol or tuple(int(c * 0.4) for c in col)
    _disc(d, p, r + 0.7 * S, ol + (255,))
    _disc(d, p, r, col + (255,))
    _disc(d, (p[0] + r * 0.2, p[1] + r * 0.28), r * 0.66, tuple(int(c * 0.72) for c in col) + (255,))
    _disc(d, (p[0] - r * 0.08, p[1] - r * 0.1), r * 0.76, col + (255,))
    _disc(d, (p[0] - r * 0.34, p[1] - r * 0.38), r * 0.26, (255, 255, 255, 235))


def _norm_off(dp, i, o):
    tx, ty = _tang(dp, i)
    return (-ty * o, tx * o)


def st_pencil(pc, k, ctx):
    cols = [((250, 200, 40), (214, 150, 20), (255, 236, 140), (110, 70, 8)), ((70, 160, 250), (40, 100, 200), (160, 210, 255), (20, 50, 110)),
            ((240, 70, 70), (190, 40, 40), (255, 150, 140), (100, 20, 20))][ctx["si"] % 3]
    im = _tube(pc, 6.4, cols[3] + (255,), cols[0] + (255,), cols[1] + (255,), cols[2] + (255,), ow=1.3, hl=0.26)
    d = ImageDraw.Draw(im)
    _line(d, pc, 1.0 * S, cols[1] + (255,))
    (a, ta), (z, tz) = _ends(pc)
    nx, ny = -tz[1], tz[0]
    w = 3.2 * S
    base = (z[0] - tz[0] * 0.5 * S, z[1] - tz[1] * 0.5 * S)
    tip = (z[0] + tz[0] * 6.0 * S, z[1] + tz[1] * 6.0 * S)
    d.polygon([(base[0] + nx * w, base[1] + ny * w), (base[0] - nx * w, base[1] - ny * w), tip], fill=(240, 204, 150, 255), outline=(110, 70, 30, 255))
    t2 = (z[0] + tz[0] * 4.0 * S, z[1] + tz[1] * 4.0 * S)
    ww = w * 0.34
    d.polygon([(t2[0] + nx * ww, t2[1] + ny * ww), (t2[0] - nx * ww, t2[1] - ny * ww), tip], fill=(56, 56, 66, 255))
    nx, ny = -ta[1], ta[0]
    for off, ln, col in ((0.5, 3.4, (196, 200, 210)), (3.9, 3.8, (246, 130, 150))):
        b0 = (a[0] + ta[0] * off * S, a[1] + ta[1] * off * S)
        b1 = (a[0] + ta[0] * (off + ln) * S, a[1] + ta[1] * (off + ln) * S)
        d.polygon([(b0[0] + nx * w, b0[1] + ny * w), (b0[0] - nx * w, b0[1] - ny * w), (b1[0] - nx * w, b1[1] - ny * w), (b1[0] + nx * w, b1[1] + ny * w)],
                  fill=col + (255,), outline=(90, 70, 70, 255))
    return im


def st_pills(pc, k, ctx):
    pal = [((230, 50, 60), (250, 250, 250)), ((50, 130, 240), (252, 214, 60)), ((40, 180, 100), (250, 250, 250)), ((240, 130, 40), (250, 250, 250))][ctx["si"] % 4]
    n = len(pc)
    m = n // 2
    ol = (70, 50, 60, 255)
    A = _tube(pc[:m + 1], 6.8, ol, pal[0] + (255,), tuple(int(c * 0.7) for c in pal[0]) + (255,), (255, 255, 255, 255), ow=1.3, hl=0.3)
    Bq = _tube(pc[m:], 6.8, ol, pal[1] + (255,), tuple(int(c * 0.78) for c in pal[1]) + (255,), (255, 255, 255, 255), ow=1.3, hl=0.3)
    Bq.alpha_composite(A)
    return Bq


def st_brick(pc, k, ctx):
    rr = random.Random(ctx["seed"] * 7 + k)
    im = _new()

    def mk(j):
        spr, d = _sprite(11.5, 8.4)
        cx, cy = spr.width / 2, spr.height / 2
        c = rr.choice([(196, 84, 58), (184, 74, 52), (208, 96, 66), (170, 66, 46)])
        d.rounded_rectangle((cx - 5.1 * S, cy - 3.3 * S, cx + 5.1 * S, cy + 3.3 * S), radius=0.8 * S, fill=(88, 36, 26, 255))
        d.rounded_rectangle((cx - 4.5 * S, cy - 2.7 * S, cx + 4.5 * S, cy + 2.7 * S), radius=0.6 * S, fill=c + (255,))
        d.rectangle((cx - 4.5 * S, cy + 1.6 * S, cx + 4.5 * S, cy + 2.7 * S), fill=tuple(int(v * 0.8) for v in c) + (255,))
        d.rectangle((cx - 4.5 * S, cy - 2.7 * S, cx + 4.5 * S, cy - 1.8 * S), fill=tuple(min(255, v + 36) for v in c) + (255,))
        for _ in range(7):
            x, y = cx + rr.uniform(-4, 4) * S, cy + rr.uniform(-2.2, 2.2) * S
            d.ellipse((x - 0.3 * S, y - 0.3 * S, x + 0.3 * S, y + 0.3 * S), fill=(120, 50, 36, 160))
        return spr
    _stamp_img(im, pc, 8.6, mk)
    return im


def _gear_poly(c, r, n, rot):
    out = []
    for a in range(n * 4):
        ang = rot + a * (2 * math.pi / (n * 4))
        rad = r if (a % 4) in (1, 2) else r * 0.78
        out.append((c[0] + rad * math.cos(ang), c[1] + rad * math.sin(ang)))
    return out


def st_gears(pc, k, ctx):
    im = _new()
    d = ImageDraw.Draw(im)
    pts, dp = _along(pc, 8.6 * S)
    for j, (p, i) in enumerate(pts):
        steel = j % 2 == 0
        col = (168, 176, 190) if steel else (206, 140, 70)
        dk = tuple(int(v * 0.45) for v in col)
        r = 5.5 * S
        d.polygon(_gear_poly(p, r + 0.7 * S, 8, j * 0.4), fill=dk + (255,))
        d.polygon(_gear_poly(p, r, 8, j * 0.4), fill=col + (255,))
        _disc(d, p, r * 0.66, tuple(int(v * 0.78) for v in col) + (255,))
        _disc(d, (p[0] - 0.4 * S, p[1] - 0.5 * S), r * 0.62, tuple(min(255, v + 24) for v in col) + (255,))
        _disc(d, p, r * 0.26, dk + (255,))
        _disc(d, (p[0] - r * 0.3, p[1] - r * 0.34), r * 0.12, (255, 255, 255, 220))
    return im


def st_pipe(pc, k, ctx):
    im = _tube(pc, 6.0, (92, 46, 24, 255), (214, 130, 82, 255), (156, 82, 46, 255), (250, 206, 160, 255), ow=1.3, hl=0.3, spec=(255, 255, 255, 200))
    d = ImageDraw.Draw(im)
    for (p, t) in _ends(pc):
        nx, ny = -t[1], t[0]
        q = (p[0] - t[0] * 1.2 * S, p[1] - t[1] * 1.2 * S)
        a, b = (q[0] - nx * 4.4 * S, q[1] - ny * 4.4 * S), (q[0] + nx * 4.4 * S, q[1] + ny * 4.4 * S)
        _line(d, [a, b], 3.4 * S, (60, 64, 76, 255))
        _line(d, [a, b], 2.4 * S, (176, 184, 198, 255))
        _line(d, [(a[0] + 0.5 * S, a[1] - 0.6 * S), (b[0] - 0.5 * S, b[1] - 0.6 * S)], 0.7 * S, (240, 244, 250, 255))
        for sg in (-1, 1):
            _disc(d, (q[0] + nx * 3.2 * S * sg, q[1] + ny * 3.2 * S * sg), 0.5 * S, (50, 54, 64, 255))
    return im


def st_chalk(pc, k, ctx):
    rr = random.Random(ctx["seed"] * 5 + k)
    g = _new()
    _line(ImageDraw.Draw(g), pc, 9 * S, (255, 255, 255, 90))
    im = _blur(g, 2.2 * S)
    d = ImageDraw.Draw(im)
    _line(d, pc, 5.4 * S, (238, 240, 236, 255))
    dp = _dense(pc, 1.4)
    for i, p in enumerate(dp):
        for _ in range(2):
            nx, ny = _norm_off(dp, i, rr.uniform(-3.4, 3.4) * S)
            r = rr.uniform(0.25, 0.7) * S
            col = (255, 255, 255, rr.randint(70, 220)) if rr.random() < 0.6 else (200, 204, 198, rr.randint(60, 160))
            d.ellipse((p[0] + nx - r, p[1] + ny - r, p[0] + nx + r, p[1] + ny + r), fill=col)
    for _ in range(26):
        p = rr.choice(dp)
        x, y = p[0] + rr.uniform(-6, 6) * S, p[1] + rr.uniform(-6, 7) * S
        r = rr.uniform(0.2, 0.5) * S
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, rr.randint(60, 150)))
    return im


def st_pasta(pc, k, ctx):
    rr = random.Random(ctx["seed"] * 3 + k)
    dp = _dense(pc, 2.0)
    im = _new()
    for off, col in ((-1.7, (236, 190, 88)), (1.7, (240, 198, 98)), (0.0, (250, 214, 120))):
        pts = []
        for i, p in enumerate(dp):
            nx, ny = _norm_off(dp, i, (off + 0.8 * math.sin(i * 0.5 + off * 3)) * S)
            pts.append((p[0] + nx, p[1] + ny))
        im.alpha_composite(_tube(pts, 3.0, (150, 100, 30, 255), col + (255,), (214, 160, 60, 255), (255, 240, 180, 255), ow=0.8, hl=0.3))
    d = ImageDraw.Draw(im)
    for _ in range(3):                                   # a drop of tomato sauce
        p = rr.choice(dp)
        _disc(d, (p[0] + rr.uniform(-2, 2) * S, p[1] + rr.uniform(-2, 2) * S), rr.uniform(0.7, 1.2) * S, (214, 48, 36, 255))
    return im


def st_bread(pc, k, ctx):
    rr = random.Random(ctx["seed"] * 9 + k)
    im = _tube(pc, 7.6, (112, 62, 22, 255), (216, 154, 74, 255), (166, 100, 40, 255), (244, 200, 130, 255), ow=1.4, hl=0.3)
    d = ImageDraw.Draw(im)
    pts, dp = _along(pc, 6.2 * S)
    for p, i in pts[1:]:
        tx, ty = _tang(dp, i)
        nx, ny = -ty, tx
        a = (p[0] - nx * 2.4 * S - tx * 1.4 * S, p[1] - ny * 2.4 * S - ty * 1.4 * S)
        b = (p[0] + nx * 2.4 * S + tx * 1.4 * S, p[1] + ny * 2.4 * S + ty * 1.4 * S)
        _line(d, [a, b], 1.9 * S, (130, 74, 28, 255))
        _line(d, [(a[0] + 0.3 * S, a[1] - 0.3 * S), (b[0] + 0.3 * S, b[1] - 0.3 * S)], 1.0 * S, (252, 226, 170, 255))
    for _ in range(18):
        p = rr.choice(dp)
        x, y = p[0] + rr.uniform(-3, 3) * S, p[1] + rr.uniform(-3, 3) * S
        d.ellipse((x - 0.3 * S, y - 0.3 * S, x + 0.3 * S, y + 0.3 * S), fill=(255, 246, 222, 200))
    return im


def st_coins(pc, k, ctx):
    im = _new()
    d = ImageDraw.Draw(im)
    pts, dp = _along(pc, 6.4 * S)
    for j, (p, i) in enumerate(pts):
        r = 4.6 * S
        _disc(d, p, r + 0.7 * S, (110, 72, 8, 255))
        _disc(d, p, r, (244, 190, 40, 255))
        _disc(d, p, r * 0.76, (255, 220, 96, 255), (200, 140, 20, 255), 0.5 * S)
        _disc(d, (p[0] + 0.5 * S, p[1] + 0.6 * S), r * 0.5, (228, 168, 28, 255))
        _line(d, [(p[0] - 0.4 * S, p[1] - 1.8 * S), (p[0] - 0.4 * S, p[1] + 1.8 * S)], 0.7 * S, (150, 100, 10, 255))
        _disc(d, (p[0] - r * 0.45, p[1] - r * 0.5), 0.9 * S, (255, 255, 240, 235))
    return im


def st_circuit(pc, k, ctx):
    g = _new()
    _line(ImageDraw.Draw(g), pc, 10 * S, (60, 255, 160, 150))
    im = _blur(g, 3.0 * S)
    im.alpha_composite(_tube(pc, 5.0, (4, 36, 28, 255), (16, 96, 64, 255), (10, 66, 46, 255), (60, 170, 110, 255), ow=1.0, hl=0.22))
    d = ImageDraw.Draw(im)
    _line(d, pc, 1.7 * S, (140, 255, 190, 255))
    _line(d, pc, 0.7 * S, (240, 255, 246, 255))
    for (p, t) in _ends(pc):
        _disc(d, p, 3.1 * S, (4, 36, 28, 255))
        _disc(d, p, 2.5 * S, (232, 188, 70, 255))
        _disc(d, p, 1.0 * S, (20, 40, 34, 255))
        _disc(d, (p[0] - 0.8 * S, p[1] - 0.9 * S), 0.5 * S, (255, 250, 220, 255))
    return im


def st_molecule(pc, k, ctx):
    im = _new()
    d = ImageDraw.Draw(im)
    _line(d, pc, 2.6 * S, (60, 66, 80, 255))
    _line(d, pc, 1.5 * S, (200, 206, 218, 255))
    pts, dp = _along(pc, 11 * S)
    cols = [(230, 60, 60), (240, 240, 244), (60, 120, 240), (90, 90, 100), (240, 190, 40)]
    for j, (p, i) in enumerate(pts):
        c = cols[(j + ctx["si"]) % 5]
        _ball(d, p, (5.0 if j % 2 == 0 else 3.6) * S, c, (40, 44, 56))
    for p in (dp[0], dp[-1]):
        _ball(d, p, 3.6 * S, cols[(ctx["si"] + 1) % 5], (40, 44, 56))
    return im


def st_denim(pc, k, ctx):
    im = _tube(pc, 7.6, (18, 36, 78, 255), (58, 98, 160, 255), (36, 68, 122, 255), (118, 160, 214, 255), ow=1.3, hl=0.26)
    d = ImageDraw.Draw(im)
    dp = _dense(pc, 1.0)
    for side in (-1, 1):
        run = 0.0
        for i in range(1, len(dp) - 1):
            run += math.hypot(dp[i][0] - dp[i - 1][0], dp[i][1] - dp[i - 1][1])
            if (run // (2.6 * S)) % 2 == 0:
                nx, ny = _norm_off(dp, i, side * 2.7 * S)
                tx, ty = _tang(dp, i)
                a = (dp[i][0] + nx, dp[i][1] + ny)
                b = (a[0] + tx * 1.5 * S, a[1] + ty * 1.5 * S)
                d.line([a, b], fill=(244, 150, 50, 255), width=max(1, int(0.75 * S)))
    rr = random.Random(ctx["seed"] + k)
    for _ in range(36):
        p = rr.choice(dp)
        x, y = p[0] + rr.uniform(-3, 3) * S, p[1] + rr.uniform(-3, 3) * S
        d.line([(x, y), (x + 0.9 * S, y + 0.9 * S)], fill=(150, 186, 232, 90), width=max(1, int(0.4 * S)))
    return im


PAINT = [(236, 50, 60), (250, 190, 30), (50, 150, 240), (60, 190, 100), (190, 70, 220), (250, 120, 40)]


def st_paint(pc, k, ctx):
    c = PAINT[(k + ctx["si"]) % len(PAINT)]
    dk = tuple(int(v * 0.55) for v in c)
    im = _tube(pc, 7.0, dk + (255,), c + (255,), tuple(int(v * 0.72) for v in c) + (255,), tuple(min(255, v + 90) for v in c) + (255,), ow=1.2, hl=0.34, spec=(255, 255, 255, 230))
    d = ImageDraw.Draw(im)
    z = max(pc, key=lambda q: q[1])
    _disc(d, (z[0], z[1] + 4.6 * S), 1.7 * S, dk + (255,))
    _disc(d, (z[0], z[1] + 4.6 * S), 1.2 * S, c + (255,))
    _line(d, [(z[0], z[1] + 2.0 * S), (z[0], z[1] + 4.0 * S)], 2.0 * S, c + (255,))
    return im


def st_film(pc, k, ctx):
    im = _tube(pc, 8.6, (8, 8, 12, 255), (34, 34, 40, 255), None, None, ow=0.9)
    d = ImageDraw.Draw(im)
    _line(d, pc, 4.4 * S, (112, 142, 172, 255))
    _line(d, pc, 1.6 * S, (176, 204, 230, 255))
    dp = _dense(pc, 1.0)
    pts, dq = _along(pc, 4.2 * S)
    for p, i in pts:
        for side in (-1, 1):
            nx, ny = _norm_off(dq, i, side * 3.6 * S)
            _disc(d, (p[0] + nx, p[1] + ny), 0.85 * S, (236, 236, 230, 255))
    pts, dq = _along(pc, 8.4 * S)
    for p, i in pts[1:]:
        nx, ny = _norm_off(dq, i, 2.4 * S)
        d.line([(p[0] - nx, p[1] - ny), (p[0] + nx, p[1] + ny)], fill=(14, 14, 18, 255), width=max(1, int(0.8 * S)))
    return im


def st_wheat(pc, k, ctx):
    im = _tube(pc, 2.4, (110, 80, 20, 255), (204, 160, 60, 255), None, (244, 214, 120, 255), ow=0.7, hl=0.3)
    d = ImageDraw.Draw(im)
    pts, dp = _along(pc, 5.0 * S)

    def grain(c, ang):
        spr, g = _sprite(8, 5)
        g.ellipse((0.6 * S, 0.8 * S, 7.4 * S, 4.2 * S), fill=(236, 188, 66, 255), outline=(150, 100, 20, 255), width=int(0.6 * S))
        g.line([(1.5 * S, 2.5 * S), (6.5 * S, 2.5 * S)], fill=(255, 232, 150, 255), width=max(1, int(0.6 * S)))
        _rot_paste(im, spr, c, ang)
    for j, (p, i) in enumerate(pts):
        tx, ty = _tang(dp, i)
        a0 = math.atan2(ty, tx)
        for sg in (-1, 1):
            c = (p[0] + math.cos(a0 + sg * 1.0) * 3.4 * S, p[1] + math.sin(a0 + sg * 1.0) * 3.4 * S)
            grain(c, a0 + sg * 0.62)
    return im


def st_hose(pc, k, ctx):
    im = _tube(pc, 7.0, (80, 10, 10, 255), (214, 44, 44, 255), (160, 26, 26, 255), (255, 140, 130, 255), ow=1.3, hl=0.28)
    d = ImageDraw.Draw(im)
    pts, dp = _along(pc, 3.6 * S)
    for p, i in pts[1:]:
        nx, ny = _norm_off(dp, i, 3.2 * S)
        d.line([(p[0] - nx, p[1] - ny), (p[0] + nx, p[1] + ny)], fill=(120, 18, 18, 190), width=max(1, int(0.8 * S)))
    for (p, t) in _ends(pc):
        nx, ny = -t[1], t[0]
        q = (p[0] - t[0] * 1.0 * S, p[1] - t[1] * 1.0 * S)
        a, b = (q[0] - nx * 4.2 * S, q[1] - ny * 4.2 * S), (q[0] + nx * 4.2 * S, q[1] + ny * 4.2 * S)
        _line(d, [a, b], 3.6 * S, (96, 62, 10, 255))
        _line(d, [a, b], 2.6 * S, (240, 190, 70, 255))
        _line(d, [(a[0] + 0.5 * S, a[1] - 0.6 * S), (b[0] - 0.5 * S, b[1] - 0.6 * S)], 0.7 * S, (255, 246, 200, 255))
    return im


def st_balls(pc, k, ctx):
    im = _new()
    d = ImageDraw.Draw(im)
    pts, dp = _along(pc, 9.0 * S)
    for j, (p, i) in enumerate(pts):
        r = 4.7 * S
        kind = (j + ctx["si"]) % 3
        if kind == 0:
            _ball(d, p, r, (200, 230, 40), (70, 90, 10))
            for sg in (-1, 1):
                d.arc((p[0] - r * 0.2 + sg * r * 0.9 - r, p[1] - r, p[0] - r * 0.2 + sg * r * 0.9 + r, p[1] + r), 90 + 90 * sg - 55, 90 + 90 * sg + 55, fill=(255, 255, 255, 255), width=max(1, int(0.8 * S)))
        elif kind == 1:
            _ball(d, p, r, (236, 120, 40), (90, 40, 10))
            _line(d, [(p[0] - r, p[1]), (p[0] + r, p[1])], 0.7 * S, (70, 30, 10, 255))
            _line(d, [(p[0], p[1] - r), (p[0], p[1] + r)], 0.7 * S, (70, 30, 10, 255))
            d.arc((p[0] - r * 1.6, p[1] - r, p[0] - r * 0.2, p[1] + r), -60, 60, fill=(70, 30, 10, 255), width=max(1, int(0.7 * S)))
        else:
            _ball(d, p, r, (246, 246, 246), (40, 40, 44))
            pent = [(p[0] + r * 0.42 * math.cos(math.radians(-90 + 72 * a)), p[1] + r * 0.42 * math.sin(math.radians(-90 + 72 * a))) for a in range(5)]
            d.polygon(pent, fill=(30, 30, 36, 255))
            for q in pent:
                _line(d, [q, (p[0] + (q[0] - p[0]) * 2.1, p[1] + (q[1] - p[1]) * 2.1)], 0.6 * S, (30, 30, 36, 255))
    return im


def st_ruler(pc, k, ctx):
    im = _tube(pc, 7.4, (110, 80, 20, 255), (250, 222, 128, 255), (222, 186, 90, 255), (255, 246, 190, 255), ow=1.2, hl=0.26)
    d = ImageDraw.Draw(im)
    pts, dp = _along(pc, 2.7 * S)
    for j, (p, i) in enumerate(pts):
        ln = 3.0 if j % 5 == 0 else 1.7
        nx, ny = _norm_off(dp, i, 1.0)
        a = (p[0] + nx * 3.4 * S, p[1] + ny * 3.4 * S)
        b = (p[0] + nx * (3.4 - ln) * S, p[1] + ny * (3.4 - ln) * S)
        d.line([a, b], fill=(70, 50, 10, 255), width=max(1, int(0.55 * S)))
    return im



DOTCOL = {"pencil": (246, 130, 150), "pills": (230, 50, 60), "brick": (196, 84, 58), "pipe": (214, 130, 82), "pasta": (240, 196, 96),
          "bread": (216, 154, 74), "circuit": (232, 188, 70), "denim": (58, 98, 160), "paint": (236, 50, 60), "film": (112, 142, 172),
          "wheat": (236, 188, 66), "hose": (214, 44, 44), "ruler": (250, 222, 128), "chalk": (240, 242, 238), "molecule": (60, 120, 240),
          "gears": (168, 176, 190), "coins": (244, 190, 40), "balls": (200, 230, 40)}


def dot_generic(p, style):
    im = _new()
    d = ImageDraw.Draw(im)
    c = DOTCOL.get(style, (240, 240, 240))
    if style == "gears":
        d.polygon(_gear_poly(p, 5.4 * S, 8, 0.3), fill=(60, 70, 84, 255))
        d.polygon(_gear_poly(p, 4.8 * S, 8, 0.3), fill=c + (255,))
        _disc(d, p, 1.5 * S, (60, 70, 84, 255))
    elif style == "coins":
        _disc(d, p, 5.2 * S, (110, 72, 8, 255))
        _disc(d, p, 4.5 * S, c + (255,))
        _disc(d, p, 3.4 * S, (255, 220, 96, 255), (200, 140, 20, 255), 0.5 * S)
    elif style == "brick":
        d.rounded_rectangle((p[0] - 4.6 * S, p[1] - 3.4 * S, p[0] + 4.6 * S, p[1] + 3.4 * S), radius=0.8 * S, fill=(88, 36, 26, 255))
        d.rounded_rectangle((p[0] - 4.0 * S, p[1] - 2.8 * S, p[0] + 4.0 * S, p[1] + 2.8 * S), radius=0.6 * S, fill=c + (255,))
    elif style == "chalk":
        for i in range(30):
            a = i * 2.4
            r = (i % 7) * 0.55 * S
            _disc(d, (p[0] + r * math.cos(a), p[1] + r * math.sin(a)), 1.1 * S, (245, 246, 242, 200))
    elif style == "circuit":
        _disc(d, p, 3.6 * S, (4, 36, 28, 255))
        _disc(d, p, 2.9 * S, c + (255,))
        _disc(d, p, 1.1 * S, (20, 40, 34, 255))
    else:
        _ball(d, p, 4.6 * S, c, tuple(int(v * 0.35) for v in c))
    return im

# key: (piece fn, tie fn, dot fn, max piece length (px @1x), corner break°, tie rule, mono, base hue 0..1)
STYLES = {
    "bone": (st_bone, tie_bone, dot_bone, 40, 28, "joint", True, 0.10),
    "wood": (st_wood, tie_wood, None, 46, 28, "joint", False, 0.07),
    "rope": (st_rope, None, None, 0, 0, None, True, 0.10),
    "chain": (st_chain, None, None, 34, 0, None, True, 0.60),
    "balloon": (st_balloon, None, None, 0, 0, None, False, 0.98),
    "neon": (st_neon, None, None, 0, 0, None, False, 0.90),
    "gold": (st_gold, tie_gold, None, 52, 28, "joint", False, 0.12),
    "candy": (st_candy, None, None, 0, 0, None, False, 0.98),
    "bamboo": (st_bamboo, tie_bamboo, None, 26, 28, "joint", False, 0.28),
    "ice": (st_ice, None, None, 0, 0, None, False, 0.55),
    "pearls": (st_pearls, None, None, 34, 0, None, True, 0.0),
    "gems": (st_gems, None, None, 34, 0, None, False, 0.0),
    "stars": (st_stars, None, None, 34, 0, None, False, 0.12),
    "hearts": (st_hearts, None, None, 34, 0, None, False, 0.96),
    "flowers": (st_flowers, None, None, 34, 0, None, False, 0.0),
    "vine": (st_vine, None, None, 0, 0, None, False, 0.33),
    "lightning": (st_lightning, None, None, 0, 0, None, False, 0.60),
    "pencil": (st_pencil, None, None, 40, 30, None, False, 0.13),
    "pills": (st_pills, None, None, 30, 30, None, False, 0.98),
    "brick": (st_brick, None, None, 34, 0, None, False, 0.04),
    "gears": (st_gears, None, None, 34, 0, None, False, 0.60),
    "pipe": (st_pipe, None, None, 40, 30, None, False, 0.06),
    "chalk": (st_chalk, None, None, 0, 0, None, True, 0.0),
    "pasta": (st_pasta, None, None, 0, 0, None, False, 0.12),
    "bread": (st_bread, None, None, 0, 0, None, False, 0.08),
    "coins": (st_coins, None, None, 34, 0, None, False, 0.12),
    "circuit": (st_circuit, None, None, 36, 30, None, False, 0.40),
    "molecule": (st_molecule, None, None, 34, 0, None, False, 0.0),
    "denim": (st_denim, None, None, 0, 0, None, False, 0.60),
    "paint": (st_paint, None, None, 40, 30, None, False, 0.0),
    "film": (st_film, None, None, 0, 0, None, False, 0.58),
    "wheat": (st_wheat, None, None, 0, 0, None, False, 0.12),
    "hose": (st_hose, None, None, 0, 0, None, False, 0.0),
    "balls": (st_balls, None, None, 34, 0, None, False, 0.2),
    "ruler": (st_ruler, None, None, 0, 0, None, False, 0.13),
}
STYLE_KEYS = tuple(STYLES)
CHARS = frozenset(G)

_CACHE = {}


def _hsv(im, dh=0, floor=0, seth=None):
    a = im.getchannel("A")
    h, s, v = im.convert("RGB").convert("HSV").split()
    if seth is not None:
        h = h.point([seth] * 256)
    elif dh:
        h = h.point([(i + dh) % 256 for i in range(256)])
    if floor:
        s = s.point([max(i, floor) for i in range(256)])
    out = Image.merge("HSV", (h, s, v)).convert("RGB")
    out.putalpha(a)
    return out


def _seg_x(p1, p2, p3, p4):
    def cr(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    d1, d2, d3, d4 = cr(p3, p4, p1), cr(p3, p4, p2), cr(p1, p2, p3), cr(p1, p2, p4)
    return d1 * d2 < 0 and d3 * d4 < 0


def _down(im, sz):
    return im.convert("RGBa").resize((sz, sz), Image.LANCZOS).convert("RGBA")


def build(ch, style, k=1.0, cy=50.0, seed=0):
    """→ {"img": RGBA 100×100, "parts": [(RGBA 100×100, (cx, cy))...], "hue0", "mono"} for one character."""
    key = (ch, style, round(k, 2), round(cy, 1))
    if key in _CACHE:
        return _CACHE[key]
    fn, tie, dotfn, ml, cor, rule, mono, hue0 = STYLES[style]
    strokes = G[ch]
    xs = [p[0] for s in strokes for p in s]
    cx = (min(xs) + max(xs)) / 2
    ctx = {"seed": seed + ord(ch), "si": 0, "ch": ch}
    pieces, ptsets, ties, dens = [], [], [], []
    for si, s in enumerate(strokes):
        ctx["si"] = si
        if len(s) == 1:
            p = _tp(s[0], cx)
            if dotfn:
                pieces.append(dotfn(p, ctx))
            elif style in DOTCOL:
                pieces.append(dot_generic(p, style))
            else:
                im = _new()
                d = ImageDraw.Draw(im)
                _disc(d, p, 4.2 * S, (240, 240, 240, 255), (60, 60, 60, 255), 1.2 * S)
                pieces.append(im)
            ptsets.append([p])
            dens.append(None)
            continue
        pts = [_tp(p, cx) for p in s]
        dp = _dense(pts, 2.0)
        dens.append((pts, dp))
        pcs = _split(dp, ml * S, cor) if ml else [dp]
        for j, pc in enumerate(pcs):
            pieces.append(fn(pc, len(pieces), ctx))
            ptsets.append(pc)
            if j > 0:
                ties.append((pc[0], _tang(pc, 0)))
    if tie and rule == "joint":
        ds = [d for d in dens if d]
        for i, (pa, da) in enumerate(ds):
            for end in (0, -1):
                p = da[end]
                for j, (pb, db) in enumerate(ds):
                    if i != j and any(math.hypot(p[0] - q[0], p[1] - q[1]) < 3.8 * S for q in db[::3]):
                        t = _tang(da, 0 if end == 0 else len(da) - 1)
                        ties.append((p, (-t[0], -t[1]) if end == 0 else t))
                        break
            for j in range(i + 1, len(ds)):
                pb = ds[j][0]
                done = False
                for a in range(len(pa) - 1):
                    for b in range(len(pb) - 1):
                        if _seg_x(pa[a], pa[a + 1], pb[b], pb[b + 1]):
                            x = ((pa[a][0] + pa[a + 1][0]) / 2, (pa[a][1] + pa[a + 1][1]) / 2)
                            d_ = math.hypot(pa[a + 1][0] - pa[a][0], pa[a + 1][1] - pa[a][1]) or 1
                            ties.append((x, ((pa[a + 1][0] - pa[a][0]) / d_, (pa[a + 1][1] - pa[a][1]) / d_)))
                            done = True
                            break
                    if done:
                        break
    keep = []
    for p, t in ties:
        if all(math.hypot(p[0] - q[0], p[1] - q[1]) > 6 * S for q, _t in keep):
            keep.append((p, t))
    tl = [(tie(p, t, ctx), p) for p, t in keep] if tie else []
    owner = []
    for tim, p in tl:
        best, bi = 1e9, 0
        for i, ps in enumerate(ptsets):
            dd = min(math.hypot(p[0] - q[0], p[1] - q[1]) for q in ps[::4] + [ps[-1]])
            if dd < best:
                best, bi = dd, i
        owner.append(bi)
    # static picture: every layer 0, then every layer 1 …, then the ties
    out = _new()
    nl = max((len(p) if isinstance(p, tuple) else 1) for p in pieces)
    for li in range(nl):
        for p in pieces:
            ls = p if isinstance(p, tuple) else (p,)
            if li < len(ls):
                out.alpha_composite(ls[li])
    for tim, p in tl:
        out.alpha_composite(tim)
    # parts (≤ 8 groups of neighbouring pieces)
    NG = 8
    gs = max(1, math.ceil(len(pieces) / NG))
    groups = []
    for g0 in range(0, len(pieces), gs):
        spr = _new()
        idx = range(g0, min(len(pieces), g0 + gs))
        for li in range(nl):
            for i in idx:
                p = pieces[i]
                ls = p if isinstance(p, tuple) else (p,)
                if li < len(ls):
                    spr.alpha_composite(ls[li])
        for (tim, p), o in zip(tl, owner):
            if o in idx:
                spr.alpha_composite(tim)
        groups.append(spr)
    sz = max(12, int(round(100 * k)))
    ox, oy = int(round(50 - sz / 2)), int(round(cy - sz / 2))

    def fin(im):
        c = Image.new("RGBA", (100, 100), (0, 0, 0, 0))
        c.paste(_down(im, sz), (ox, oy))
        return c
    img = fin(out)
    parts = []
    for g in groups:
        c = fin(g)
        bb = c.getchannel("A").getbbox()
        parts.append((c, ((bb[0] + bb[2]) / 2.0, (bb[1] + bb[3]) / 2.0) if bb else (50.0, 50.0)))
    res = {"img": img, "parts": parts, "hue0": hue0, "mono": mono}
    if len(_CACHE) > 700:
        _CACHE.clear()
    _CACHE[key] = res
    return res
'''

_OBJ_MOD = None


def _obj_mod():
    """The object-letter engine (source above) compiled once into its own namespace."""
    global _OBJ_MOD
    if _OBJ_MOD is None:
        import types
        m = types.ModuleType("jt_objl")
        exec(compile(_OBJ_SRC, "<objl>", "exec"), m.__dict__)
        _OBJ_MOD = m
    return _OBJ_MOD


# key, emoji, ku, en, ar   (the "font" of the letters studio — every one is a different material)
OBJ_FONTS = [
    ("obj_bone",      "🦴", "ئێسک", "Bones", "عظام"),
    ("obj_wood",      "🪵", "دار", "Wood logs", "خشب"),
    ("obj_rope",      "🪢", "پەت", "Rope", "حبل"),
    ("obj_chain",     "⛓", "زنجیر", "Chains", "سلاسل"),
    ("obj_balloon",   "🎈", "بالۆن", "Balloons", "بالونات"),
    ("obj_neon",      "💡", "تیوبی نیۆن", "Neon tubes", "أنابيب نيون"),
    ("obj_gold",      "🔱", "بۆری زێڕ", "Gold pipes", "أنابيب ذهبية"),
    ("obj_candy",     "🍭", "شیرینی", "Candy cane", "حلوى"),
    ("obj_bamboo",    "🎋", "بامبۆ", "Bamboo", "خيزران"),
    ("obj_ice",       "🧊", "سەهۆڵ", "Ice", "جليد"),
    ("obj_pearls",    "🦪", "مرواری", "Pearls", "لؤلؤ"),
    ("obj_gems",      "💎", "گەوهەر", "Jewels", "جواهر"),
    ("obj_stars",     "⭐", "ئەستێرە", "Stars", "نجوم"),
    ("obj_hearts",    "💖", "دڵ", "Hearts", "قلوب"),
    ("obj_flowers",   "🌸", "گوڵ", "Flowers", "زهور"),
    ("obj_vine",      "🌿", "ڕووەک", "Vines", "كروم"),
    ("obj_lightning", "⚡", "بروسکە", "Lightning", "برق"),
    # ── v33 · professions
    ("obj_pencil",    "✏️", "مدادی قوتابی", "Pencils (student)", "أقلام (طالب)"),
    ("obj_pills",     "💊", "حەبی پزیشک", "Pills (doctor)", "حبوب (طبيب)"),
    ("obj_brick",     "🧱", "خشتی بیناساز", "Bricks (builder)", "طوب (بنّاء)"),
    ("obj_gears",     "⚙️", "گێڕی ئەندازیار", "Gears (engineer)", "تروس (مهندس)"),
    ("obj_pipe",      "🔧", "بۆری بۆریچی", "Pipes (plumber)", "أنابيب (سبّاك)"),
    ("obj_chalk",     "🧑‍🏫", "تەباشیری مامۆستا", "Chalk (teacher)", "طباشير (معلم)"),
    ("obj_pasta",     "🍝", "ماکەرۆنی شێف", "Pasta (chef)", "معكرونة (طاهٍ)"),
    ("obj_bread",     "🥖", "نانی نانەوا", "Bread (baker)", "خبز (خبّاز)"),
    ("obj_coins",     "🪙", "دراوی ژمێریار", "Coins (accountant)", "عملات (محاسب)"),
    ("obj_circuit",   "💻", "سەرکەوتی پڕۆگرامەر", "Circuit (coder)", "دارة (مبرمج)"),
    ("obj_molecule",  "🧪", "مۆلیکولی زانا", "Molecules (scientist)", "جزيئات (عالم)"),
    ("obj_denim",     "🧵", "دووریشی خەیات", "Denim (tailor)", "جينز (خيّاط)"),
    ("obj_paint",     "🎨", "ڕەنگی نیگارکێش", "Paint (artist)", "طلاء (فنان)"),
    ("obj_film",      "📷", "فیلمی وێنەگر", "Film (photographer)", "فيلم (مصور)"),
    ("obj_wheat",     "🌾", "گەنمی جوتیار", "Wheat (farmer)", "قمح (مزارع)"),
    ("obj_hose",      "🚒", "بۆری ئاگرکوژێنەوە", "Fire hose (firefighter)", "خرطوم (إطفائي)"),
    ("obj_balls",     "⚽", "تۆپی وەرزشوان", "Balls (athlete)", "كرات (رياضي)"),
    ("obj_ruler",     "📏", "پێوەری ڕووپێو", "Ruler (surveyor)", "مسطرة (مساح)"),
]
OBJ_KEYS = [o[0] for o in OBJ_FONTS]
OBJ_NAME = {o[0]: o for o in OBJ_FONTS}
for _o in OBJ_FONTS:
    EMO_FONT_INFO[_o[0]] = (f"{_o[1]} {_o[3]}", 400)
OBJ_SENTINEL = b"OBJ"
_HUE_ANS = ("huecycle", "huepulse", "huewipe", "colorflash", "duotone", "neonhue", "strobe", "rainbeat", "disco", "glitch", "partrainbow")
_PART_ANS = ("assemble", "explode", "rattle", "partwave", "partbreath", "partspin", "partdrop", "construct",
             "domino", "magnet", "orbitp", "popseq", "flyin", "twist", "gravity", "blinkseq", "zipper", "jumpseq", "spreadx", "growp", "vortex", "partrainbow")


def _obj_scene(design: dict) -> dict:
    """Scene for a text drawn with an object font: every character is ONE tile built from shaded pieces."""
    om = _obj_mod()
    style = design["f"][4:]
    text = emo_clean(design["text"])
    sh = EMO_SHAPES[design["sh"]][0]
    stn = EMO_STYLES[design["st"]][0]
    an = EMO_ANIMS[design["an"]][0]
    tcol = _emo_parse(EMO_COLORS[design["tc"]][5])
    bcol = _emo_parse(EMO_COLORS[design["bc"]][5])
    chars = [c for c in text if not c.isspace() and c in om.CHARS]
    if not chars:
        raise EmoError("font")
    maxn = EMO_MAX_TILES_STATIC if an == "none" else EMO_MAX_TILES_ANIM
    if len(chars) > maxn:
        raise EmoError("long")
    N = len(chars)
    W, H = N * EMO_T, EMO_T
    has_shape = sh != "none"
    k = (0.62 if sh == "bubble" else 0.80) if has_shape else 1.0
    cy = 40 if sh == "bubble" else 50
    mcol = _emo_main(tcol)
    h_, s_, v_ = colorsys.rgb_to_hsv(mcol[0] / 255, mcol[1] / 255, mcol[2] / 255)
    base = _PI.new("RGBA", (W, H), (0, 0, 0, 0))
    parts = []
    for i, ch in enumerate(chars):
        o = om.build(ch, style, k, cy)
        recol = None
        if s_ > 0.22 and v_ > 0.25:
            recol = ("set", int(h_ * 255)) if o["mono"] else ("shift", int(((h_ - o["hue0"]) % 1.0) * 255))
        elif an in _HUE_ANS and o["mono"]:
            recol = ("set", int(o["hue0"] * 255))

        def rc(im, recol=recol):
            if recol is None:
                return im
            return om._hsv(im, 0, 110, recol[1]) if recol[0] == "set" else om._hsv(im, recol[1])
        base.paste(rc(o["img"]), (i * EMO_T, 0))
        for spr, c in o["parts"]:
            parts.append((rc(spr), i * EMO_T, c))
    tm = base.getchannel("A")
    bb = tm.getbbox() or (0, 0, W, H)
    tx0, ty0, tx1, ty1 = bb
    avg = base.convert("RGBa").resize((1, 1), _PI.BOX).convert("RGBA").getpixel((0, 0))[:3]
    glowmask, glow_k, glowcol = None, 0.0, avg
    if stn == "glow":
        glowmask, glow_k = tm.filter(_PF.MaxFilter(3)).filter(_PF.GaussianBlur(6)), 1.5
    elif stn == "neon":
        glowmask, glow_k = _PC.lighter(tm.filter(_PF.GaussianBlur(4)), tm.filter(_PF.MaxFilter(5)).filter(_PF.GaussianBlur(9))), 1.7
    if an in ("glowpulse", "flicker", "fire", "neonhue") and glowmask is None:
        glowmask, glow_k = tm.filter(_PF.MaxFilter(3)).filter(_PF.GaussianBlur(6)), 1.3
    if an == "fire":
        glowcol = (255, 110, 10)
    box = (5, 8, W - 5, 76) if sh == "bubble" else (5, 10, W - 5, 90)
    shape = _emo_shape_masks(sh, W, H, box) if has_shape else None
    return {"W": W, "H": H, "N": N, "an": an, "st": stn, "sh": sh, "rtl": False, "cy": cy,
            "tm": tm, "under": _PI.new("RGBA", (W, H), (0, 0, 0, 0)), "glowmask": glowmask, "glowcol": glowcol, "glow_k": glow_k,
            "tcol": tcol, "bcol": bcol, "tspan": (tx0, tx1), "vspan": (ty0, ty1), "box": box, "shape": shape,
            "fill0": _PI.new("RGB", (W, H), avg), "bg0": None, "text": "".join(chars), "ink_h": ty1 - ty0, "main": avg,
            "obj": {"img": base, "parts": parts, "fx": stn, "seed": sum(map(ord, chars))}}


def _obj_tint(lay, grad, k: float = 0.85):
    a = lay.getchannel("A")
    rgb = lay.convert("RGB")
    tinted = _PC.multiply(grad, rgb.point([min(255, int(v * 1.45 + 10)) for v in range(256)] * 3))
    out = _PI.blend(rgb, tinted, k)
    out.putalpha(a)
    return out


def _emo_ease_back(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2


def _emo_partxf(kind: str, t: float, i: int, n: int, vx: float, vy: float, seed: int) -> tuple:
    """(dx, dy, sx, sy, rot°, alpha) of piece i of n at loop time t; (vx, vy) = its direction from the letter centre."""
    r = random.Random(seed * 977 + i * 31 + 7)
    th = 2 * math.pi * t
    if math.hypot(vx, vy) < 0.18:
        a0 = r.uniform(0, 2 * math.pi)
        vx, vy = math.cos(a0) * 0.6, math.sin(a0) * 0.6
    if kind == "assemble":
        sx_, sy_ = vx * 62 + r.uniform(-34, 34), vy * 62 + r.uniform(-34, 34)
        rot0 = r.uniform(-220, 220)
        d = i / max(1, n) * 0.20
        if t < 0.82:
            u = t - d
            if u <= 0:
                return (0, 0, 1, 1, 0, 0.0)
            k_ = 1 - _emo_ease_back(u / 0.36)
            return (sx_ * k_, sy_ * k_, 1, 1, rot0 * k_, min(1.0, u / 0.07))
        q = (t - 0.82) / 0.18
        return (sx_ * q * q, sy_ * q * q, 1, 1, rot0 * q * q, max(0.0, 1 - q))
    if kind == "explode":
        u = 0.0 if t < 0.18 else (t - 0.18) / 0.82
        a = math.sin(math.pi * u) ** 2
        return (vx * 40 * a + r.uniform(-7, 7) * a, vy * 40 * a + r.uniform(-7, 7) * a, 1 + 0.12 * a, 1 + 0.12 * a, r.uniform(-130, 130) * a, 1.0)
    if kind == "rattle":
        ph = r.random() * 2 * math.pi
        return (2.4 * math.sin(4 * th + ph), 2.0 * math.cos(5 * th + ph * 1.3), 1, 1, 9 * math.sin(3 * th + ph), 1.0)
    if kind == "partwave":
        return (0, 7 * math.sin(th - 2 * math.pi * i / max(1, n)), 1, 1, 5 * math.sin(th - 2 * math.pi * i / max(1, n) + 1.0), 1.0)
    if kind == "partbreath":
        a = 0.5 - 0.5 * math.cos(th)
        return (vx * 30 * a, vy * 30 * a, 1 + 0.10 * a, 1 + 0.10 * a, 6 * a * (1 if i % 2 else -1), 1.0)
    if kind == "partspin":
        u = (t - i * 0.07) / 0.50
        e = 0.0 if u <= 0 else 1.0 if u >= 1 else u * u * (3 - 2 * u)
        return (0, 0, 1, 1, 360 * e, 1.0)
    if kind == "partdrop":
        if t > 0.9:
            return (0, 0, 1, 1, 0, max(0.0, 1 - (t - 0.9) / 0.1))
        u = (t - i * 0.07) / 0.42
        if u <= 0:
            return (0, -90, 1, 1, 0, 0.0)
        return (0, -90 * (1 - _emo_bounce_out(min(1.0, u))), 1, 1, 0, min(1.0, u * 6))
    if kind == "construct":
        u = (t - i * 0.08) / 0.22
        if u <= 0:
            return (0, 0, 0.03, 0.03, 0, 0.0)
        s_ = max(0.03, _emo_ease_back(u))
        al = 1.0 if t <= 0.88 else max(0.0, 1 - (t - 0.88) / 0.12)
        return (0, 0, s_, s_, (1 - min(1.0, u)) * 28, al)
    q = i / max(1, n)
    a_ = math.sin(math.pi * t) ** 2
    if kind == "domino":
        u = (t - q * 0.5) / 0.26
        return (0, 0, 1, 1, (30 * math.sin(math.pi * u)) if 0 < u < 1 else 0, 1.0)
    if kind == "magnet":
        return (-vx * 30 * a_, -vy * 30 * a_, 1 - 0.16 * a_, 1 - 0.16 * a_, 0, 1.0)
    if kind == "orbitp":
        ph = i * 1.7
        return (5.5 * math.cos(th + ph), 5.5 * math.sin(th + ph), 1, 1, 0, 1.0)
    if kind == "popseq":
        u = (t - q * 0.6) / 0.22
        k_ = 1 + 0.55 * math.sin(math.pi * u) if 0 < u < 1 else 1.0
        return (0, 0, k_, k_, 0, 1.0)
    if kind == "flyin":
        if t < 0.84:
            u = (t - q * 0.3) / 0.34
            if u <= 0:
                return (0, 0, 1, 1, 0, 0.0)
            k_ = 1 - _emo_ease_back(u)
            return (-75 * k_, (r.uniform(-30, 30)) * k_, 1, 1, -200 * k_, min(1.0, u * 5))
        z = (t - 0.84) / 0.16
        return (75 * z * z, 0, 1, 1, 200 * z * z, max(0.0, 1 - z))
    if kind == "twist":
        return (2 * math.sin(th + i), 0, 1, 1, 24 * math.sin(th + i * 1.3), 1.0)
    if kind == "gravity":
        if t < 0.3:
            return (0, 0, 1, 1, 0, 1.0)
        if t < 0.62:
            z = (t - 0.3) / 0.32
            return (r.uniform(-8, 8) * z, 140 * z * z, 1, 1, r.uniform(-160, 160) * z, 1.0 if z < 0.7 else (1 - z) / 0.3)
        if t < 0.7:
            return (0, 0, 1, 1, 0, 0.0)
        z = (t - 0.7) / 0.3
        e = _emo_ease_out(min(1.0, z))
        return (0, -80 * (1 - e), 1, 1, 0, min(1.0, z * 4))
    if kind == "blinkseq":
        u = (t - q * 0.6) / 0.22
        return (0, 0, 1, 1, 0, 0.12 if 0 < u < 1 else 1.0)
    if kind == "zipper":
        sg = 1 if i % 2 else -1
        return (0, sg * 34 * a_, 1, 1, 0, 1.0)
    if kind == "jumpseq":
        u = (t - q * 0.6) / 0.22
        return (0, -16 * math.sin(math.pi * u) if 0 < u < 1 else 0, 1, 1, 0, 1.0)
    if kind == "spreadx":
        return (vx * 48 * a_, vy * 8 * a_, 1, 1, 0, 1.0)
    if kind == "growp":
        k_ = 1 + 0.26 * math.sin(th - i * 0.9)
        return (0, 0, k_, k_, 0, 1.0)
    if kind == "vortex":
        ang = 2.2 * a_
        ca, sa = math.cos(ang), math.sin(ang)
        return ((vx * ca - vy * sa - vx) * 40 * a_, (vx * sa + vy * ca - vy) * 40 * a_, 1, 1, 360 * a_, 1.0)
    if kind == "partrainbow":
        return (0, 4 * math.sin(th - 2 * math.pi * q), 1, 1, 0, 1.0)
    return (0, 0, 1, 1, 0, 1.0)


def _obj_layer(sc: dict, P: dict, fm):
    ob, om = sc["obj"], _obj_mod()
    W, H = sc["W"], sc["H"]
    pp = P.get("pp")
    if pp and ob["parts"]:
        lay = _PI.new("RGBA", (W, H), (0, 0, 0, 0))
        n = len(ob["parts"])
        for i, (spr, ox, (cx, cy)) in enumerate(ob["parts"]):
            dx, dy, sx, sy, rot, al = _emo_partxf(pp[0], pp[1], i, n, (cx - 50) / 50.0, (cy - 50) / 50.0, ob["seed"])
            if al <= 0.01:
                continue
            moved = abs(dx) + abs(dy) > 0.01 or abs(sx - 1) > 0.001 or abs(sy - 1) > 0.001 or abs(rot) > 0.01
            if moved:
                spr = _emo_xform(spr, dx, dy, sx, sy, rot, cx, cy)
            if pp[0] == "partrainbow":
                spr = om._hsv(spr, int(((i / max(1, n)) + pp[1]) * 255) % 256)
            if al < 0.999:
                spr = _emo_mulalpha(spr if moved else spr.copy(), al)
            lay.alpha_composite(spr, (ox, 0))
    else:
        lay = ob["img"].copy()
    tx0, tx1 = sc["tspan"]
    ty0, ty1 = sc["vspan"]
    if fm == "rainbow":
        lay = _obj_tint(lay, _emo_fill_img(_RAINBOW, W, H, (tx0, tx1), P["fshift"], True))
    elif fm == "fire":
        lay = _obj_tint(lay, _emo_fill_img(_FIRE, W, H, (ty0, ty1), P["fshift"], True))
    elif fm == "flow":
        lay = om._hsv(lay, int(P["fshift"] * 255) % 256)
    hk = P.get("hue")
    if hk:
        lay = om._hsv(lay, int(hk * 255) % 256)
    wp = P.get("wipe")
    if wp:
        alt = om._hsv(lay, 128)
        lay = _emo_wipe(lay, alt, wp, W, H, tx0, tx1)
    return lay


def _emo_wipe(txt, alt, wp: tuple, W: int, H: int, tx0: float, tx1: float):
    """Colour wipe: the second look sweeps in from the left (phase 0), then the first look sweeps back (phase 1)."""
    frac, phase = wp
    xs = tx0 - 8 + frac * (tx1 - tx0 + 16)
    m = _PI.new("L", (W, H), 0)
    _PD.Draw(m).rectangle((0, 0, max(0, xs), H), fill=255)
    m = m.filter(_PF.GaussianBlur(3))
    return _PI.composite(alt, txt, m) if phase == 0 else _PI.composite(txt, alt, m)


def _obj_under(sc: dict, txt):
    fx = sc["obj"]["fx"]
    W, H = sc["W"], sc["H"]
    lay = _PI.new("RGBA", (W, H), (0, 0, 0, 0))
    a = txt.getchannel("A")
    if fx in ("shadow", "3d", "retro", "sticker"):
        sm = _PC.offset(a, 1, 3).filter(_PF.GaussianBlur(1.6))
        sh = _PI.new("RGBA", (W, H), (0, 0, 0, 0))
        sh.putalpha(sm.point([int(v * 0.55) for v in range(256)]))
        lay.alpha_composite(sh)
    if fx in ("outline", "double", "hollow", "sticker"):
        ring = a.filter(_PF.MaxFilter(7 if fx == "sticker" else 5))
        o = _PI.new("RGBA", (W, H), (255, 255, 255, 0))
        o.putalpha(ring)
        lay.alpha_composite(o)
    return lay


def _emo_bright(con, f: float):
    if abs(f - 1.0) < 0.01:
        return con
    r, g, b, a = con.split()
    tab = [min(255, int(v * f)) for v in range(256)]
    return _PI.merge("RGBA", (r.point(tab), g.point(tab), b.point(tab), a))


def emo_build_scene(design: dict, raw: bytes, engine: str) -> dict:
    if not _PIL_OK:
        raise EmoError("pil")
    if str(design.get("f", "")).startswith("obj_") and raw == OBJ_SENTINEL:       # object letters: own engine
        return _obj_scene(design)
    text = emo_clean(design["text"])
    grp = design["g"]
    sh = EMO_SHAPES[design["sh"]][0]
    st = EMO_STYLES[design["st"]][0]
    an = EMO_ANIMS[design["an"]][0]
    tcol = _emo_parse(EMO_COLORS[design["tc"]][5])
    bcol = _emo_parse(EMO_COLORS[design["bc"]][5])
    want_w = EMO_FONT_INFO.get(design["f"], ("", 700))[1]
    maxn = EMO_MAX_TILES_STATIC if an == "none" else EMO_MAX_TILES_ANIM
    s, kw = _emo_shape_text(text, engine, grp)
    has_shape = sh != "none"
    ex = {"outline": 3, "sticker": 5, "double": 6, "hollow": 2, "neon": 2, "retro": 2}.get(st, 0)
    th = (44 if sh == "bubble" else 52 if has_shape else 70) - 2 * ex
    padx = (15 if has_shape else 5) + ex
    d0 = _PD.Draw(_PI.new("L", (4, 4)))

    def meas(size: int):
        f = _emo_font(raw, max(8, int(size)), engine, want_w)
        return f, d0.textbbox((0, 0), s, font=f, anchor="ls", **kw)

    f, (l, t, r, b) = meas(100)
    ref = design.get("ref")
    if ref:                                                              # alphabet mode: the whole set shares ONE size + baseline

        def rext(fn):
            bx = [d0.textbbox((0, 0), c, font=fn, anchor="ls", **kw) for c in ref]
            return min(x[1] for x in bx), max(x[3] for x in bx), max(x[2] - x[0] for x in bx)
        rt, rb, rw = rext(f)
        size = min(100.0 * th / max(1, rb - rt), 100.0 * (EMO_T - 2 * padx) / max(1, rw), 88.0)
    else:
        size = min(100.0 * th / max(1, b - t), 100.0 * (maxn * EMO_T - 2 * padx) / max(1, r - l), 88.0)
    if size < 15:
        raise EmoError("long")
    N = 1
    for _ in range(8):
        f, (l, t, r, b) = meas(size)
        need = (r - l) + 2 * padx
        N = max(1, math.ceil(need / EMO_T))
        if N <= maxn:
            break
        size *= 0.92
    else:
        raise EmoError("long")
    if N > 1 and need / EMO_T - (N - 1) < 0.3 and (EMO_T * (N - 1)) / need > 0.8:     # tiny spill → save a tile
        size *= (EMO_T * (N - 1)) / need
        f, (l, t, r, b) = meas(size)
        N -= 1
        while (r - l) + 2 * padx > N * EMO_T:                            # hinting made it a hair wider
            size *= 0.97
            f, (l, t, r, b) = meas(size)
    W, H = N * EMO_T, EMO_T
    cy = 42 if sh == "bubble" else 50
    ox, oy = W / 2 - (l + r) / 2, cy - (t + b) / 2
    tx0, tx1, ty0, ty1 = ox + l, ox + r, oy + t, oy + b
    if ref:                                                              # same baseline + same gradient span for every character
        rt, rb, rw = rext(f)
        oy = cy - (rt + rb) / 2
        tx0, tx1, ty0, ty1 = W / 2 - rw / 2, W / 2 + rw / 2, oy + rt, oy + rb

    def tmask(sw: int = 0, dx: int = 0, dy: int = 0):
        m = _PI.new("L", (W, H), 0)
        _PD.Draw(m).text((ox + dx, oy + dy), s, font=f, fill=255, anchor="ls", stroke_width=sw, **kw)
        return m

    # ── colours ──────────────────────────────────────────────────────────────
    main = _emo_main(tcol)
    if has_shape and sh not in ("outline", "dashed", "neon") and tcol["k"] == "s":
        bm = _emo_main(bcol)
        if sum(abs(main[i] - bm[i]) for i in range(3)) < 90:             # text would vanish into the label
            tcol = {"k": "s", "c": _emo_contrast(bm)}
            main = tcol["c"]
    lum = _emo_lum(main)
    ocol = (18, 18, 30) if lum > 150 else (255, 255, 255)
    if st == "sticker":
        ocol = (30, 30, 45) if lum > 215 else (255, 255, 255)
    if st == "neon":
        tcol = {"k": "s", "c": _emo_mix(main, (255, 255, 255), 0.78)}

    base = tmask()
    under = _PI.new("RGBA", (W, H), (0, 0, 0, 0))
    tm = base
    glowmask, glowcol, glow_k = None, main, 0.0

    def paint(mask, color):
        lay = _PI.new("RGBA", (W, H), tuple(color) + (0,))
        lay.putalpha(mask)
        return lay

    if st == "outline":
        under.alpha_composite(paint(tmask(3), ocol))
    elif st == "shadow":
        sm = tmask(0, 3, 4).filter(_PF.GaussianBlur(1.6))
        under.alpha_composite(paint(sm.point([int(v * 0.62) for v in range(256)]), (0, 0, 0)))
    elif st in ("3d", "retro"):
        acc = _emo_mix(main, (0, 0, 0), 0.62) if st == "3d" else ((30, 30, 60) if lum > 150 else (255, 213, 74))
        depth = 6 if st == "3d" else 4
        ext = _PI.new("L", (W, H), 0)
        for k in range(1, depth + 1):
            ext = _PC.lighter(ext, tmask(0, k, k))
        if st == "retro":
            under.alpha_composite(paint(tmask(2, depth, depth), (20, 20, 40)))
        under.alpha_composite(paint(ext, acc))
        if st == "3d":
            under.alpha_composite(paint(_PC.subtract(tmask(2), base), _emo_mix(main, (0, 0, 0), 0.8)))
    elif st == "glow":
        glowmask, glow_k = tmask(1).filter(_PF.GaussianBlur(6)), 1.5
    elif st == "neon":
        glowmask, glow_k = _PC.lighter(tmask(2).filter(_PF.GaussianBlur(4)), tmask(3).filter(_PF.GaussianBlur(9))), 1.7
        under.alpha_composite(paint(_PC.subtract(tmask(2), base), main))
    elif st == "sticker":
        sm = tmask(5, 0, 3).filter(_PF.GaussianBlur(2.4))
        under.alpha_composite(paint(sm.point([int(v * 0.55) for v in range(256)]), (0, 0, 0)))
        under.alpha_composite(paint(tmask(5), ocol))
    elif st == "hollow":
        ring = _PC.subtract(tmask(2), base.filter(_PF.MinFilter(3)))
        tm = ring
    elif st == "double":
        under.alpha_composite(paint(tmask(6), (255, 255, 255) if lum < 215 else (30, 30, 45)))
        under.alpha_composite(paint(tmask(3), (24, 24, 40) if lum < 215 else (255, 255, 255)))
    if an in ("glowpulse", "flicker", "fire", "neonhue") and glowmask is None:
        glowmask, glow_k = tmask(1).filter(_PF.GaussianBlur(6)), 1.3
        if an == "fire":
            glowcol = (255, 120, 20)
    if an == "fire":
        glowcol = (255, 110, 10)

    # ── label behind the text ────────────────────────────────────────────────
    box = (5, 8, W - 5, 76) if sh == "bubble" else (5, 10, W - 5, 90)
    shape = _emo_shape_masks(sh, W, H, box) if has_shape else None
    return {"W": W, "H": H, "N": N, "an": an, "st": st, "sh": sh, "rtl": EMO_GROUPS[EMO_GI[grp]][5], "cy": cy,
            "tm": tm, "under": under, "glowmask": glowmask, "glowcol": glowcol, "glow_k": glow_k,
            "tcol": tcol, "bcol": bcol, "tspan": (tx0, tx1), "vspan": (ty0, ty1), "box": box, "shape": shape,
            "fill0": _emo_fill_img(tcol, W, H, (ty0, ty1) if tcol["k"] == "g" and tcol["d"] == "v" else (tx0, tx1)),
            "bg0": None, "text": text, "ink_h": ty1 - ty0, "main": main}


def _emo_bg(sc: dict, hue: float = 0.0):
    sp = sc["shape"]
    if not sp:
        return None
    W, H = sc["W"], sc["H"]
    col = _emo_hue_col(sc["bcol"], hue)
    box = sc["box"]
    span = (box[0], box[2]) if col["k"] == "s" or col["d"] == "h" else (box[1], box[3])
    out = _PI.new("RGBA", (W, H), (0, 0, 0, 0))
    mainc = _emo_main(col)
    if sp["shadow"] and sp["fill"] is not None:
        sh = _PI.new("L", (W, H), 0)
        sh.paste(sp["fill"], (0, 4))
        sh = sh.filter(_PF.GaussianBlur(3))
        lay = _PI.new("RGBA", (W, H), (0, 0, 0, 0))
        lay.putalpha(sh.point([int(v * 0.5) for v in range(256)]))
        out.alpha_composite(lay)
    if sp["glow"] and sp["border"] is not None:
        g = sp["border"].filter(_PF.GaussianBlur(5))
        lay = _PI.new("RGBA", (W, H), mainc + (0,))
        lay.putalpha(g.point([min(255, int(v * 1.8)) for v in range(256)]))
        out.alpha_composite(lay)
    if sp["fill"] is not None:
        lay = _emo_fill_img(col, W, H, span).convert("RGBA")
        m = sp["fill"]
        if sp["fill_alpha"] < 1:
            m = m.point([int(v * sp["fill_alpha"]) for v in range(256)])
        lay.putalpha(m)
        out.alpha_composite(lay)
    if sp["border"] is not None:
        if sp["bmode"] == "bc":
            lay = _emo_fill_img(col, W, H, span).convert("RGBA")
        else:
            c = (255, 255, 255) if sp["bmode"] == "white" else _emo_contrast(mainc)
            lay = _PI.new("RGBA", (W, H), c + (255,))
        lay.putalpha(sp["border"])
        out.alpha_composite(lay)
    return out


# ══════════════════════════════════════════════════════════════════════════════
# animations → per-frame parameters
# ══════════════════════════════════════════════════════════════════════════════
def _emo_params(sc: dict, t: float, fi: int) -> dict:
    an, W, H = sc["an"], sc["W"], sc["H"]
    th = 2 * math.pi * t
    s, c = math.sin(th), math.cos(th)
    P: dict = {}
    if an == "pulse":
        P.update(gsx=1 + 0.07 * s, gsy=1 + 0.07 * s)
    elif an == "heartbeat":
        bt = lambda x, c0, w: math.exp(-((x - c0) / w) ** 2)             # noqa: E731
        k = 1 + 0.13 * bt(t, 0.12, 0.05) + 0.09 * bt(t, 0.30, 0.05)
        P.update(gsx=k, gsy=k)
    elif an == "bounce":
        a = abs(s)
        P.update(tdy=-a * 15, tsx=1 + 0.08 * (1 - a), tsy=1 - 0.08 * (1 - a))
    elif an == "float":
        P.update(gdy=s * 5, grot=c * 0.0)
    elif an == "wave":
        P["wave"] = (7.0, 100.0, th)
    elif an == "swing":
        P.update(grot=s * 6)
    elif an == "shake":
        r = random.Random(fi // 2 * 7 + 3)
        P.update(gdx=r.uniform(-3, 3), gdy=r.uniform(-2.5, 2.5), grot=r.uniform(-2.5, 2.5))
    elif an == "flip":
        P.update(tsx=c)
    elif an == "jelly":
        P.update(tsx=1 + 0.13 * s, tsy=1 - 0.13 * s)
    elif an == "zoom":
        if t < 0.4:
            k = 0.5 + 0.5 * _emo_ease_out(t / 0.4)
        elif t < 0.8:
            k = 1.0
        else:
            k = 1 - 0.5 * ((t - 0.8) / 0.2) ** 2
        P.update(tsx=k, tsy=k, talpha=min(1.0, 0.25 + k))
    elif an == "blink":
        P["talpha"] = 0.18 + 0.82 * (0.5 + 0.5 * c)
    elif an == "fade":
        P["alpha"] = 0.25 + 0.75 * (0.5 + 0.5 * c)
    elif an == "typing":
        P["reveal"] = min(1.0, t / 0.62)
    elif an == "marquee":
        P["marq"] = int(round(t * W)) * (-1 if sc["rtl"] else 1)
    elif an == "rainbow":
        P.update(fillmode="rainbow", fshift=t * (-1 if sc["rtl"] else 1))
    elif an == "flow":
        P.update(fillmode="flow", fshift=t)
    elif an == "glowpulse":
        P["glow"] = 0.15 + 1.35 * (0.5 - 0.5 * c)
    elif an == "shine":
        P["shine"] = t * 1.7 - 0.35
    elif an == "glitch":
        P["glitch"] = 1.0 if (fi % 15) in (0, 1, 2, 5, 6) else 0.0
    elif an in ("sparkle", "hearts", "snow", "bubbles"):
        P["part"] = an
    elif an == "fire":
        r = random.Random(fi * 13 + 5)
        P.update(fillmode="fire", fshift=-t, tdy=r.uniform(-1.3, 1.3), glow=0.9 + 0.5 * r.random())
    elif an == "flicker":
        r = random.Random(fi // 2 * 11 + 1)
        on = r.random() > 0.22 or (fi % 24) < 8
        P.update(talpha=1.0 if on else 0.32, glow=1.25 if on else 0.2)
    elif an == "drop":
        if t < 0.5:
            P["tdy"] = -78 * (1 - _emo_bounce_out(t / 0.5))
        P["talpha"] = min(1.0, t / 0.06, (1 - t) / 0.12) if (t < 0.06 or t > 0.88) else 1.0
    elif an == "disco":
        P.update(bghue=t, tdy=s * 3)
    elif an == "spin3d":
        a = (th + math.pi / 2) % math.pi - math.pi / 2                   # folds into ±90°: the seam is edge-on, so it is invisible
        P["g3d"] = (math.degrees(a) * 0.97, 0.0)
    elif an == "tilt3d":
        P.update(g3d=(30 * s, 20 * c), shine=t * 1.7 - 0.35)
    elif an == "boing":
        u = t
        if u < 0.58:
            tau = u / 0.58
            h, v = 4 * tau * (1 - tau), abs(1 - 2 * tau)
            sy = 0.96 + 0.16 * v
            P.update(tdy=-20 * h, tsy=sy, tsx=1 / sy, gshadow=1 - 0.7 * h, gsw=1 - 0.3 * h)
        else:
            q = (u - 0.58) / 0.42
            sy = 1 - 0.28 * math.exp(-3.2 * q) * math.cos(2 * math.pi * 1.1 * q)
            P.update(tsy=sy, tsx=1 + (1 - sy) * 0.7, gshadow=1.0, gsw=1 + (1 - sy) * 0.6)
        P["tpy"] = sc["vspan"][1]
    elif an in ("orbit", "confetti", "firework", "shimmer"):
        P["part"] = an
    elif an == "rgbsplit":
        P["rgb"] = 1.0 + 3.6 * (0.5 + 0.5 * s)
    elif an == "scanline":
        P["scan"] = t
    elif an == "wobble":
        v = (t * 2) % 1.0
        P.update(trot=18 * math.exp(-3.2 * v) * math.sin(2 * math.pi * 2.5 * v), tpy=sc["vspan"][1])
    elif an == "pop":
        if t < 0.30:
            x = t / 0.30
            k = 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2
        elif t < 0.82:
            k = 1.0 + 0.025 * math.sin((t - 0.30) / 0.52 * 2 * math.pi)
        else:
            k = max(0.0, 1 - ((t - 0.82) / 0.18) ** 2)
        P.update(tsx=k, tsy=k, talpha=min(1.0, k * 3), part="popring")
    elif an == "spotlight":
        P["spot"] = (W / 2 + min(34, W / 2 - 14) * c, 50 + 20 * math.sin(2 * th))
    elif an == "slide":
        sw = min(float(W), 110.0)
        if t < 0.25:
            P["tdx"] = -sw * (1 - _emo_ease_out(t / 0.25))
        elif t < 0.78:
            P["tdx"] = 0.0
        else:
            P["tdx"] = sw * ((t - 0.78) / 0.22) ** 2
    elif an == "pixelate":
        pz = 1 + 9 * (0.5 - 0.5 * c) ** 2
        if pz > 1.6:
            P["pix"] = pz
    elif an == "echo":
        P["echo"] = [(6 * math.sin(2 * math.pi * (t - j * 0.05)), 4 * math.cos(2 * math.pi * (t - j * 0.05)), a_)
                     for j, a_ in ((4, 0.16), (3, 0.26), (2, 0.38), (1, 0.55), (0, 1.0))]
    elif an == "sundial":
        P["sun"] = th
    elif an == "huecycle":
        P["hue"] = t
    elif an == "huepulse":
        P.update(hue=0.13 * s, gsx=1 + 0.04 * s, gsy=1 + 0.04 * s)
    elif an == "huewipe":
        P["wipe"] = (t * 2, 0) if t < 0.5 else ((t - 0.5) * 2, 1)
    elif an == "rainflow":
        P.update(fillmode="rainbow", fshift=-t if sc["rtl"] else t)
    elif an == "colorflash":
        P.update(hue=((fi // 7) % 6) * 0.17, bright=1.0 + 0.55 * max(0.0, 1 - (fi % 7) / 3.0))
    elif an == "duotone":
        k_ = 0.5 - 0.5 * c
        P["hue"] = 0.5 * k_ * k_ * (3 - 2 * k_)
    elif an == "neonhue":
        P.update(hue=t, glow=1.25, glowhue=t)
    elif an == "strobe":
        P.update(hue=((fi // 3) % 8) * 0.125, bright=1.0 + 0.7 * (1.0 if fi % 3 == 0 else 0.0))
    elif an == "roll":
        if t < 0.62:
            e_ = t / 0.62
            P["trot"] = 360 * e_ * e_ * (3 - 2 * e_)
        else:
            P["trot"] = 0.0
    elif an == "pendulum":
        P.update(trot=22 * s, tpy=sc["vspan"][0] - 3)
    elif an == "flipy":
        P["tsy"] = c
    elif an == "tumble":
        a_ = (th + math.pi / 2) % math.pi - math.pi / 2
        P["g3d"] = (0.0, math.degrees(a_) * 0.97)
    elif an == "spiralin":
        if t < 0.42:
            k_ = _emo_ease_out(t / 0.42)
            P.update(tsx=k_, tsy=k_, trot=(1 - k_) * 540, talpha=min(1.0, k_ * 2.2))
        elif t >= 0.82:
            q_ = (t - 0.82) / 0.18
            k_ = max(0.03, 1 - q_ * q_)
            P.update(tsx=k_, tsy=k_, trot=-q_ * q_ * 360, talpha=max(0.0, 1 - q_ * q_))
    elif an == "dance":
        P.update(trot=9 * math.sin(2 * th), tdy=-abs(math.sin(2 * th)) * 7, tsx=1 + 0.05 * math.sin(4 * th),
                 tsy=1 - 0.05 * math.sin(4 * th), tpy=sc["vspan"][1])
    elif an == "rubber":
        v_ = (t * 2) % 1.0
        sy_ = 1 + 0.3 * math.exp(-4 * v_) * math.cos(2 * math.pi * 3 * v_)
        P.update(tsy=sy_, tsx=1 / max(0.4, sy_) ** 0.7, tpy=sc["vspan"][1])
    elif an == "lightflash":
        v_ = (t * 2) % 1.0
        P["bright"] = 1.0 + 1.5 * math.exp(-v_ / 0.09)
    elif an == "zoombeat":
        k_ = 1 + 0.22 * (0.5 - 0.5 * math.cos(2 * th))
        P.update(tsx=k_, tsy=k_)
    elif an == "dropin":
        if t < 0.34:
            P.update(tdy=-70 * (1 - _emo_bounce_out(t / 0.34)), talpha=min(1.0, t * 12))
        elif t >= 0.88:
            P["talpha"] = max(0.0, 1 - (t - 0.88) / 0.12)
    elif an == "slidein":
        if t < 0.36:
            P.update(tdx=-sc["W"] * (1 - _emo_ease_back(t / 0.36)) , talpha=min(1.0, t * 10))
        elif t >= 0.84:
            z_ = (t - 0.84) / 0.16
            P.update(tdx=sc["W"] * z_ * z_, talpha=max(0.0, 1 - z_))
    elif an == "coinspin":
        e_ = min(1.0, t / 0.55)
        P["g3d"] = (0.0, 720 * e_ * e_ * (3 - 2 * e_))
    elif an == "tilt3d":
        P["g3d"] = (16 * s, 24 * c)
    elif an == "hop":
        u_ = (t * 2) % 1.0
        P.update(tdy=-math.sin(math.pi * u_) * 13, tpy=sc["vspan"][1])
    elif an == "sway":
        P.update(trot=9 * s, tpy=sc["vspan"][1])
    elif an == "pop":
        if t < 0.3:
            k_ = max(0.03, _emo_ease_back(t / 0.3))
            P.update(tsx=k_, tsy=k_)
        elif t >= 0.86:
            k_ = max(0.03, 1 - ((t - 0.86) / 0.14) ** 2)
            P.update(tsx=k_, tsy=k_)
    elif an == "glitch":
        r_ = random.Random(fi * 13 + 5)
        if fi % 6 < 2:
            P.update(tdx=r_.uniform(-7, 7), tdy=r_.uniform(-2, 2), hue=r_.choice((0.33, 0.66, 0.5)), bright=1.25)
    elif an == "quake":
        r_ = random.Random(fi * 7 + 1)
        P.update(gdx=r_.uniform(-5, 5), gdy=r_.uniform(-4, 4), grot=r_.uniform(-4, 4))
    elif an == "swirl":
        P.update(trot=360 * t, tsx=0.85 + 0.15 * math.cos(th), tsy=0.85 + 0.15 * math.cos(th))
    elif an == "figure8":
        P.update(gdx=6 * s, gdy=4 * math.sin(2 * th))
    elif an == "breathe":
        k_ = 1 + 0.07 * s
        P.update(tsx=k_, tsy=k_, tpy=sc["vspan"][1])
    elif an == "circle":
        P.update(gdx=7 * c, gdy=7 * s)
    elif an == "stomp":
        u_ = t
        if u_ < 0.45:
            P.update(tdy=-math.sin(math.pi * u_ / 0.45) * 16, tsy=1 + 0.06 * math.sin(math.pi * u_ / 0.45), tpy=sc["vspan"][1])
        elif u_ < 0.6:
            q_ = (u_ - 0.45) / 0.15
            P.update(tsy=1 - 0.22 * math.sin(math.pi * q_), tsx=1 + 0.18 * math.sin(math.pi * q_), tpy=sc["vspan"][1])
    elif an == "rainbeat":
        k_ = 1 + 0.08 * max(0.0, math.sin(4 * th))
        P.update(hue=t, tsx=k_, tsy=k_)
    elif an == "blink":
        P["talpha"] = 1.0 if (fi % 9) < 6 else 0.22
    elif an == "elastic":
        v_ = (t * 2) % 1.0
        k_ = 1 + 0.3 * math.exp(-5 * v_) * math.cos(2 * math.pi * 2.5 * v_)
        P.update(tsx=k_, tsy=k_)
    elif an == "disco":
        P.update(hue=((fi // 4) % 8) * 0.125, trot=7 * math.sin(2 * th), bright=1.0 + 0.25 * (1 if fi % 4 == 0 else 0))
    elif an in _PART_ANS:
        if an == "partrainbow" and not sc.get("obj"):
            P["hue"] = t
        elif sc.get("obj"):
            P["pp"] = (an, t)
        else:
            m_ = _emo_partxf(an, t, 0, 1, 0.0, 0.0, sum(map(ord, sc["text"])))
            P.update(tdx=m_[0], tdy=m_[1], tsx=m_[2], tsy=m_[3], trot=m_[4], talpha=m_[5])
    return P


_EMO_PAL = ((255, 215, 90), (255, 110, 150), (120, 220, 255), (170, 255, 150), (255, 160, 70), (200, 150, 255))


def _emo_particles2(sc: dict, kind: str, t: float):
    """orbit · confetti · firework · shimmer · popring"""
    W, H = sc["W"], sc["H"]
    lay = _PI.new("RGBA", (W, H), (0, 0, 0, 0))
    rnd = random.Random(sum(map(ord, sc["text"])) * 17 + W)
    th = 2 * math.pi * t
    if kind == "orbit":
        cx, cy = W / 2.0, 52.0
        rx, ry = min(W / 2.0 - 10, (sc["tspan"][1] - sc["tspan"][0]) / 2 + 12), 36.0
        for k in range(3):
            a0 = th + 2 * math.pi * k / 3
            col = _EMO_PAL[(k * 2 + sum(map(ord, sc["text"]))) % len(_EMO_PAL)]
            for j in range(6, -1, -1):
                a = a0 - j * 0.17
                z = 0.5 + 0.5 * math.sin(a)
                x, y = cx + rx * math.cos(a), cy + ry * 0.62 * math.sin(a) - 4
                size = int((4 + 6 * z) * (1 - j * 0.11)) | 1
                if j == 0:
                    _emo_over(lay, _emo_sprite("star", size + 4, (255, 255, 255)), int(x - (size + 4) / 2), int(y - (size + 4) / 2), 0.95)
                else:
                    _emo_over(lay, _emo_sprite("dot", max(3, size - 2), col), int(x - size / 2), int(y - size / 2), 0.7 * (1 - j / 7.0))
    elif kind == "confetti":
        d = _PD.Draw(lay)
        for i in range(max(10, 12 * sc["N"])):
            x0, ph = rnd.uniform(4, W - 4), rnd.random()
            col = _EMO_PAL[i % len(_EMO_PAL)]
            u = (t + ph) % 1.0
            x = x0 + 7 * math.sin(2 * math.pi * (u * 2 + ph))
            y = -6 + u * (H + 12)
            a = 2 * math.pi * ((u * 2 + ph) % 1.0)
            w, h = 3.4, 1.7 + 1.5 * abs(math.cos(a * 2))
            pts = [(x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a))
                   for px, py in ((-w, -h), (w, -h), (w, h), (-w, h))]
            d.polygon(pts, fill=col + (int(255 * min(1.0, u * 8, (1 - u) * 6)),))
    elif kind == "firework":
        for i in range(max(1, sc["N"])):
            for b in range(2):
                tau = ((t - (i * 0.19 + b * 0.5)) % 1.0) / 0.5
                if tau >= 1:
                    continue
                bx = (i + (0.3 if b == 0 else 0.7)) * 100.0
                by = 34.0 if b == 0 else 44.0
                e = _emo_ease_out(tau)
                for k in range(12):
                    ang = 2 * math.pi * k / 12 + b * 0.26 + i
                    col = _EMO_PAL[(k + b) % 4]
                    for tr, sz in ((1.0, 5), (0.78, 4), (0.58, 3)):
                        r = 25 * e * tr
                        x, y = bx + r * math.cos(ang), by + r * math.sin(ang) + 9 * tau * tau
                        size = max(2, int(sz * (1 - tau * 0.6)))
                        _emo_over(lay, _emo_sprite("dot", size, col if tr == 1.0 else (255, 255, 255)),
                                  int(x - size / 2), int(y - size / 2), max(0.0, (1 - tau) ** 0.7) * (1.0 if tr == 1.0 else 0.55))
    elif kind == "shimmer":
        pts = sc.get("_shim")
        if pts is None:
            tm = sc["tm"]
            pts, tries = [], 0
            x0, x1 = int(sc["tspan"][0]), int(sc["tspan"][1])
            y0, y1 = int(sc["vspan"][0]), int(sc["vspan"][1])
            while len(pts) < max(5, 5 * sc["N"]) and tries < 900:
                tries += 1
                x, y = rnd.randint(x0, max(x0, x1)), rnd.randint(y0, max(y0, y1))
                if 0 <= x < W and 0 <= y < H and tm.getpixel((x, y)) > 200:
                    pts.append((x, y, rnd.random()))
            sc["_shim"] = pts
        for x, y, ph in pts:
            u = (t + ph) % 1.0
            k = math.sin(math.pi * u) ** 3
            size = int(4 + 10 * k) | 1
            if k > 0.05:
                _emo_over(lay, _emo_sprite("star", size, (255, 255, 255)), int(x - size / 2), int(y - size / 2), min(1.0, 0.3 + k))
    elif kind == "popring":
        tau = t / 0.45
        if tau < 1:
            S3 = 3
            big = _PI.new("RGBA", (W * S3, H * S3), (0, 0, 0, 0))
            r = (12 + 38 * _emo_ease_out(tau)) * S3
            cx, cy = (W / 2.0) * S3, 50.0 * S3
            _PD.Draw(big).ellipse((cx - r, cy - r, cx + r, cy + r), outline=tuple(sc["main"]) + (int(230 * (1 - tau)),), width=int(3.2 * S3 * (1 - tau * 0.6)) + 1)
            lay = big.resize((W, H), _PI.LANCZOS)
    return lay


def _emo_sundial(sc: dict, ang: float):
    """A long shadow that circles the letter like the sun moving across the sky."""
    tm, W, H = sc["tm"], sc["W"], sc["H"]
    ext = _PI.new("L", (W, H), 0)
    ca, sa = math.cos(ang), math.sin(ang)
    for k in range(1, 11):
        ext = _PC.lighter(ext, _PC.offset(tm, int(round(k * 0.85 * ca)), int(round(k * 0.85 * sa))))
    lay = _PI.new("RGBA", (W, H), tuple(_emo_mix(sc["main"], (0, 0, 0), 0.68)) + (0,))
    lay.putalpha(ext.point([int(v * 0.85) for v in range(256)]))
    return lay


def _emo_particles(sc: dict, kind: str, t: float):
    if kind in ("orbit", "confetti", "firework", "shimmer", "popring"):
        return _emo_particles2(sc, kind, t)
    W, H = sc["W"], sc["H"]
    lay = _PI.new("RGBA", (W, H), (0, 0, 0, 0))
    rnd = random.Random(sum(map(ord, sc["text"])) * 31 + W)
    n = max(6, sc["N"] * 5)
    for i in range(n):
        x0 = rnd.uniform(4, W - 4)
        y0 = rnd.uniform(6, H - 6)
        ph = rnd.random()
        sz = rnd.randint(7, 13)
        if kind == "sparkle":
            u = (t + ph) % 1.0
            k = math.sin(math.pi * u) ** 2
            size = int(3 + (sz + 2) * k)
            if size >= 4:
                col = rnd.choice(((255, 255, 255), (255, 236, 150), (255, 190, 230), (170, 235, 255)))
                _emo_over(lay, _emo_sprite("star", size | 1, col), int(x0 - size / 2), int(y0 - size / 2), 0.35 + 0.65 * k)
        elif kind == "hearts":
            u = (t + ph) % 1.0
            x = x0 + 4 * math.sin(2 * math.pi * (u * 2 + ph))
            y = H + 8 - u * (H + 18)
            col = rnd.choice(((255, 76, 120), (255, 120, 170), (255, 60, 90), (255, 160, 200)))
            _emo_over(lay, _emo_sprite("heart", sz, col), int(x - sz / 2), int(y - sz / 2), min(1.0, u * 6, (1 - u) * 5))
        elif kind == "snow":
            u = (t + ph) % 1.0
            x = x0 + 3 * math.sin(2 * math.pi * (u * 2 + ph))
            y = -6 + u * (H + 12)
            size = 3 + sz % 3 * 2
            _emo_over(lay, _emo_sprite("dot", size, (255, 255, 255)), int(x - size / 2), int(y - size / 2), 0.9)
        else:                                                            # bubbles
            u = (t + ph) % 1.0
            x = x0 + 5 * math.sin(2 * math.pi * (u * 2 + ph))
            y = H + 8 - u * (H + 18)
            _emo_over(lay, _emo_sprite("ring", sz, (190, 235, 255)), int(x - sz / 2), int(y - sz / 2), min(1.0, u * 6, (1 - u) * 4))
    return lay


# ══════════════════════════════════════════════════════════════════════════════
# one frame
# ══════════════════════════════════════════════════════════════════════════════
def emo_frame(sc: dict, t: float = 0.0, fi: int = 0):
    P = _emo_params(sc, t, fi)
    W, H = sc["W"], sc["H"]
    tx0, tx1 = sc["tspan"]
    ty0, ty1 = sc["vspan"]
    fm = P.get("fillmode")
    ob = sc.get("obj")
    hk = P.get("hue")
    if ob is not None:
        fill = None
    elif fm == "rainbow":
        fill = _emo_fill_img(_RAINBOW, W, H, (tx0, tx1), P["fshift"], True)
    elif fm == "fire":
        fill = _emo_fill_img(_FIRE, W, H, (ty0, ty1), P["fshift"], True)
    elif fm == "flow":
        col = sc["tcol"]
        if col["k"] == "s":
            m = col["c"]
            col = {"k": "g", "d": "h", "ring": False, "stops": [_emo_mix(m, (255, 255, 255), 0.55), m, _emo_mix(m, (0, 0, 0), 0.45)]}
        fill = _emo_fill_img(col, W, H, (tx0, tx1) if col["d"] == "h" else (ty0, ty1), P["fshift"], True)
    elif hk is not None or P.get("wipe"):
        col = sc["tcol"]
        if col["k"] == "s" and colorsys.rgb_to_hsv(*(v / 255.0 for v in col["c"]))[1] < 0.15:
            col = {"k": "s", "c": (255, 96, 120)}
        fill = _emo_fill_img(_emo_hue_col(col, hk or 0.0), W, H, (ty0, ty1) if col["k"] == "g" and col["d"] == "v" else (tx0, tx1))
    else:
        fill = sc["fill0"]
    con = _PI.new("RGBA", (W, H), (0, 0, 0, 0))
    gk = P.get("glow", sc["glow_k"])
    if sc["glowmask"] is not None and gk > 0.02:
        gc = _emo_hue(sc["glowcol"], P["glowhue"]) if P.get("glowhue") is not None else sc["glowcol"]
        g = _PI.new("RGBA", (W, H), tuple(gc) + (0,))
        g.putalpha(sc["glowmask"].point([min(255, int(v * gk)) for v in range(256)]))
        con.alpha_composite(g)
    if P.get("sun") is not None:
        con.alpha_composite(_emo_sundial(sc, P["sun"]))
    con.alpha_composite(sc["under"])
    if ob is not None:
        txt = _obj_layer(sc, P, fm)
        con.alpha_composite(_obj_under(sc, txt))
    else:
        txt = fill.convert("RGBA")
        txt.putalpha(sc["tm"])
        if P.get("wipe"):
            col0 = sc["tcol"]
            if col0["k"] == "s" and colorsys.rgb_to_hsv(*(v / 255.0 for v in col0["c"]))[1] < 0.15:
                col0 = {"k": "s", "c": (255, 96, 120)}
            alt = _emo_fill_img(_emo_hue_col(col0, 0.5), W, H, (ty0, ty1) if col0["k"] == "g" and col0["d"] == "v" else (tx0, tx1)).convert("RGBA")
            alt.putalpha(sc["tm"])
            txt = _emo_wipe(txt, alt, P["wipe"], W, H, tx0, tx1)
    con.alpha_composite(txt)

    sh = P.get("shine")
    if sh is not None:
        bw = 26
        band = _PI.new("L", (bw + 40, H), 0)
        _PD.Draw(band).polygon([(20 + 14, 0), (20 + 14 + bw, 0), (20 + bw, H), (20, H)], fill=255)
        band = band.filter(_PF.GaussianBlur(5))
        m = _PI.new("L", (W, H), 0)
        x = int(tx0 - 30 + sh * ((tx1 - tx0) + 60))
        m.paste(band, (x, 0))
        m = _PC.multiply(m, sc["tm"])
        white = _PI.new("RGBA", (W, H), (255, 255, 255, 0))
        white.putalpha(m.point([int(v * 0.9) for v in range(256)]))
        con.alpha_composite(white)
    if P.get("glitch"):
        r_, g_, b_, a_ = con.split()
        r_, b_ = _PC.offset(r_, -3, 0), _PC.offset(b_, 3, 0)
        a_ = _PC.lighter(a_, _PC.lighter(_PC.offset(a_, 3, 0), _PC.offset(a_, -3, 0)))
        con = _PI.merge("RGBA", (r_, g_, b_, a_))
        rr = random.Random(fi * 5 + 1)
        for _ in range(3):
            y0 = rr.randint(10, H - 22)
            hh = rr.randint(5, 13)
            band = _PC.offset(con.crop((0, y0, W, y0 + hh)), rr.choice((-9, -6, 6, 9)), 0)
            con.paste(band, (0, y0))
    if P.get("rgb"):
        amt = int(round(P["rgb"]))
        r_, g_, b_, a_ = con.split()
        r_, b_ = _PC.offset(r_, -amt, 0), _PC.offset(b_, amt, 0)
        a_ = _PC.lighter(a_, _PC.lighter(_PC.offset(a_, amt, 0), _PC.offset(a_, -amt, 0)))
        con = _PI.merge("RGBA", (r_, g_, b_, a_))
    if P.get("scan") is not None:
        lines = _PI.new("L", (W, H), 255)
        dl = _PD.Draw(lines)
        for y in range(0, H, 3):
            dl.line((0, y, W, y), fill=130)
        a_ = _PC.multiply(con.getchannel("A"), lines)
        con.putalpha(a_)
        yb = (P["scan"] * (H + 50)) - 25
        band = _PI.new("L", (W, H), 0)
        _PD.Draw(band).rectangle((0, yb - 7, W, yb + 7), fill=255)
        band = _PC.multiply(band.filter(_PF.GaussianBlur(5)), sc["tm"])
        hi = _PI.new("RGBA", (W, H), (255, 255, 255, 0))
        hi.putalpha(band.point([int(v * 0.85) for v in range(256)]))
        con.alpha_composite(hi)
        if fi % 11 == 0:
            con = _PC.offset(con, 2, 0)
    if P.get("spot") is not None:
        dk = _PI.new("RGBA", (W, H), (0, 0, 0, 0))
        dk.putalpha(sc["tm"].point([int(v * 0.45) for v in range(256)]))
        con.alpha_composite(dk)
        sx_, sy_ = P["spot"]
        m = _PI.new("L", (W, H), 0)
        _PD.Draw(m).ellipse((sx_ - 24, sy_ - 24, sx_ + 24, sy_ + 24), fill=255)
        m = _PC.multiply(m.filter(_PF.GaussianBlur(9)), sc["tm"])
        hi = _PI.new("RGBA", (W, H), (255, 255, 255, 0))
        hi.putalpha(m.point([min(255, int(v * 1.0)) for v in range(256)]))
        con.alpha_composite(hi)
    if P.get("reveal") is not None:
        f = P["reveal"]
        d = _PD.Draw(con)
        if sc["rtl"]:
            xe = tx1 - f * (tx1 - tx0)
            d.rectangle((0, 0, xe, H), fill=(0, 0, 0, 0))
            if f < 1:
                d.rectangle((xe - 1, ty0 - 2, xe + 1, ty1 + 2), fill=tuple(sc["main"]) + ((255,) if fi % 8 < 5 else (0,)))
        else:
            xe = tx0 + f * (tx1 - tx0)
            d.rectangle((xe, 0, W, H), fill=(0, 0, 0, 0))
            if f < 1:
                d.rectangle((xe - 1, ty0 - 2, xe + 1, ty1 + 2), fill=tuple(sc["main"]) + ((255,) if fi % 8 < 5 else (0,)))
    if P.get("echo"):
        stack = _PI.new("RGBA", (W, H), (0, 0, 0, 0))
        for dx_, dy_, a_ in P["echo"]:
            e_ = _emo_xform(con, dx_, dy_)
            stack.alpha_composite(_emo_mulalpha(e_, a_))
        con = stack
    elif any(k in P for k in ("tdx", "tdy", "tsx", "tsy", "trot")):
        con = _emo_xform(con, P.get("tdx", 0), P.get("tdy", 0), P.get("tsx", 1), P.get("tsy", 1), P.get("trot", 0),
                         (tx0 + tx1) / 2, P.get("tpy", sc["cy"]))
    if "gshadow" in P:
        gs = _PI.new("RGBA", (W, H), (0, 0, 0, 0))
        wd = (tx1 - tx0) * 0.46 * P.get("gsw", 1.0) + 6
        yy = ty1 + 4
        _PD.Draw(gs).ellipse((W / 2 - wd, yy - 3, W / 2 + wd, yy + 3), fill=(0, 0, 0, int(120 * P["gshadow"])))
        gs = gs.filter(_PF.GaussianBlur(1.6))
        gs.alpha_composite(con)
        con = gs
    if "marq" in P:
        con = _PC.offset(con, P["marq"], 0)
    if P.get("bright"):
        con = _emo_bright(con, P["bright"])
    if "talpha" in P:
        _emo_mulalpha(con, P["talpha"])

    if sc["shape"]:
        bg = sc["bg0"] if sc["bg0"] is not None else None
        if P.get("bghue") or bg is None:
            bg = _emo_bg(sc, P.get("bghue", 0.0))
            if not P.get("bghue"):
                sc["bg0"] = bg
        frame = _PI.alpha_composite(bg, con)
    else:
        frame = con
    if P.get("part"):
        frame.alpha_composite(_emo_particles(sc, P["part"], t))
    if any(k in P for k in ("gdx", "gdy", "gsx", "gsy", "grot")):
        frame = _emo_xform(frame, P.get("gdx", 0), P.get("gdy", 0), P.get("gsx", 1), P.get("gsy", 1), P.get("grot", 0))
    if "wave" in P:
        frame = _emo_wave(frame, *P["wave"])
    if "g3d" in P:
        frame = _emo_rot3d(frame, *P["g3d"])
    if P.get("pix"):
        pz = P["pix"]
        small = frame.convert("RGBa").resize((max(2, int(W / pz)), max(2, int(H / pz))), _PI.BOX)
        frame = small.resize((W, H), _PI.NEAREST).convert("RGBA")
    if "alpha" in P:
        _emo_mulalpha(frame, P["alpha"])
    return frame


def emo_frames(sc: dict, nframes: int | None = None) -> list:
    """All frames of one loop (a single frame for a still design)."""
    if sc["an"] == "none":
        return [emo_frame(sc, 0.0, 0)]
    n = nframes or (48 if sc["N"] <= 8 else 36)
    return [emo_frame(sc, i / n, i) for i in range(n)]


def emo_tiles(frame) -> list:
    """Cut a strip into its 100×100 emoji."""
    return [frame.crop((i * EMO_T, 0, (i + 1) * EMO_T, EMO_T)) for i in range(frame.width // EMO_T)]


# ══════════════════════════════════════════════════════════════════════════════
# 9f-2 · FONT DOWNLOAD (Google Fonts, cached in /tmp) + STRINGS
# ══════════════════════════════════════════════════════════════════════════════
_EMO_FB: dict = {}                                   # folder → font bytes (this warm instance)
_EMO_BAD: dict = {}                                  # folder → time of the last failed download
_EMO_DIR = os.path.join(tempfile.gettempdir(), "jt_emofonts")


def _emo_pick_file(meta: str, want_w: int) -> str | None:
    """File name inside a Google-Fonts METADATA.pb: the variable file, else the static one closest to `want_w`."""
    cands = []
    for blk in re.findall(r"fonts\s*\{(.*?)\}", meta, re.S):
        st = re.search(r'style:\s*"(\w+)"', blk)
        w = re.search(r"weight:\s*(\d+)", blk)
        fn = re.search(r'filename:\s*"([^"]+)"', blk)
        if fn and st and st.group(1) == "normal":
            cands.append((abs(int(w.group(1)) - want_w) if w else 999, fn.group(1)))
    var = [c for c in cands if "[" in c[1]]
    if var:
        return var[0][1]
    return min(cands)[1] if cands else None


def _emo_is_font(b: bytes) -> bool:
    return len(b) > 2000 and b[:4] in (b"\x00\x01\x00\x00", b"OTTO", b"true", b"ttcf")


async def emo_font_bytes(fdir: str) -> bytes | None:
    if fdir in OBJ_NAME:
        return OBJ_SENTINEL                                              # object letters need no font file
    if fdir in _EMO_FB:
        return _EMO_FB[fdir]
    path = os.path.join(_EMO_DIR, fdir + ".font")
    try:
        with open(path, "rb") as f:
            b = f.read()
        if _emo_is_font(b):
            _EMO_FB[fdir] = b
            return b
    except OSError:
        pass
    if time.time() - _EMO_BAD.get(fdir, 0) < 300 or fdir not in EMO_FONT_INFO:
        return None
    want_w = EMO_FONT_INFO[fdir][1]
    for repo in ("ofl", "apache", "ufl"):
        fname = None
        for tmpl in EMO_FONT_URLS:
            try:
                r = await http().get(tmpl.format(repo=repo, dir=fdir, file="METADATA.pb"), timeout=15)
                if r.status_code == 200:
                    fname = _emo_pick_file(r.text, want_w)
                    break
            except Exception as e:                                       # noqa: BLE001
                log.info("emo font meta %s: %s", fdir, e)
        if not fname:
            continue
        for tmpl in EMO_FONT_URLS:
            try:
                r = await http().get(tmpl.format(repo=repo, dir=fdir, file=urllib.parse.quote(fname)), timeout=45)
                if r.status_code == 200 and _emo_is_font(r.content):
                    _EMO_FB[fdir] = r.content
                    try:
                        os.makedirs(_EMO_DIR, exist_ok=True)
                        with open(path, "wb") as f:
                            f.write(r.content)
                    except OSError:
                        pass
                    return r.content
            except Exception as e:                                       # noqa: BLE001
                log.info("emo font file %s: %s", fdir, e)
    _EMO_BAD[fdir] = time.time()
    return None


async def emo_pick_font(st: dict) -> tuple:
    """(font bytes, notes[]) — the chosen font, or a fallback that can draw every letter."""
    text, notes = emo_clean(st["t"]), []
    raw = await emo_font_bytes(st["f"])
    if raw is None:
        notes.append("unavail")
    else:
        try:
            miss = await asyncio.to_thread(emo_missing, raw, text)
        except Exception:                                                # noqa: BLE001
            miss, raw = [], None
            notes.append("unavail")
        if raw is not None and miss:
            notes.append("missing")
            raw = None
    if raw is not None:
        return raw, notes
    cands = [_builtin_font()]
    for d in EMO_FONT_GROUPS.get(st["g"], [])[:6]:
        if d != st["f"]:
            b = await emo_font_bytes(d)
            if b:
                cands.append(b)
    for b in cands:
        try:
            if not await asyncio.to_thread(emo_missing, b, text):
                return b, notes
        except Exception:                                                # noqa: BLE001
            continue
    return cands[0], notes + ["boxes"]


EMO_L = {
    "ku": {
        "mk_hub": "🧩 <b>دروستکردنی ستیکەر و ئیمۆجی</b>\n\nهەڵبژێرە چی دروست بکەیت 👇",
        "mk_b_stk": "🖼 دروستکردنی ستیکەر",
        "b_emo": "🎨 دروستکردنی ئیمۆجی پریمیۆم",
        "emo_ask": "🎨 <b>دەقەکەت بنێرە</b>\n\nهەر دەقێک بە هەر زمانێک (کوردی، عەرەبی، ئینگلیزی، ...) دەیکەم بە ئیمۆجی پریمیۆمی جوڵاو.\nنموونە: <code>سڵاو</code>",
        "emo_bad": "⚠️ دەقێکی ڕاست بنێرە (١ تا {n} پیت).",
        "emo_long": "⚠️ دەقەکە زۆر درێژە، کورتتری بکە.",
        "emo_noshape": "⚠️ ئەم سێرڤەرە ناتوانێت پیتی کوردی/عەرەبی بنووسێت. خاوەنی بۆت دەبێت <code>arabic-reshaper</code> و <code>python-bidi</code> بخاتە requirements.txt.",
        "emo_nopil": "⚠️ ئەم بەشە پێویستی بە Pillow هەیە (لە requirements.txt).",
        "emo_fail": "⚠️ نەتوانرا دروست بکرێت، دووبارە هەوڵ بدەرەوە.",
        "emo_expired": "⌛ ئەم دیزاینە بەسەرچووە، دەقێکی نوێ بنێرە.",
        "emo_busy": "⏳ پێشتر داواکارییەکی تۆ کار دەکرێت، چاوەڕێ بکە.",
        "emo_limit": "⚠️ ئەمڕۆ {n} پاکێجی بەخۆڕایی بەکارت هێنا. بەیانی دووبارە، یان VIP بکە بۆ بێ سنوور.",
        "emo_working": "⏳ <b>دروستکردنی ئیمۆجی پریمیۆم...</b>\nچەند چرکەیەک چاوەڕێ بکە.",
        "emo_cap": "🎨 <b>{text}</b>\n🌐 {grp}  ·  🔤 {font}\n🧩 {n} ئیمۆجی  ·  {kind}{warn}\n\n<i>👈 👉 بگۆڕە، پاشان ✅ بکێشە</i>",
        "emo_kind_anim": "🎬 جوڵاو", "emo_kind_static": "🖼 وێنە",
        "emo_w_unavail": "\n⚠️ ئەم فۆنتە ئێستا بەردەست نییە، فۆنتی گشتی بەکارهات.",
        "emo_w_missing": "\n⚠️ ئەم فۆنتە هەندێک پیتی نییە، فۆنتێکی دیکە بەکارهات.",
        "emo_w_boxes": "\n⚠️ هەندێک پیت لە هیچ فۆنتێکدا نەدۆزرایەوە.",
        "emo_w_noff": "\n⚠️ ffmpeg نییە، بۆیە تەنیا وێنەی نەجوڵاو دروست دەکرێت.",
        "emo_done": "✅ <b>ئیمۆجی پریمیۆمەکەت دروست کرا!</b>\n\n📦 {n} ئیمۆجی\n👇 دوگمەکە بکێشە و زیادی بکە، پاشان لە ئیمۆجییەکانتدا بە ڕیز بینێرە.\n\n✨ ئەمەش ئەنجامەکەیە:",
        "emo_done_plain": "✅ <b>ئیمۆجی پریمیۆمەکەت دروست کرا!</b>\n\n📦 {n} ئیمۆجی\n👇 دوگمەکە بکێشە و زیادی بکە.",
        "emo_pick": "{icon} <b>{title}</b>\nیەکێک هەڵبژێرە:",
        "emo_my_title": "📦 <b>ئیمۆجییەکانم</b>", "emo_my_none": "هێشتا هیچت دروست نەکردووە.",
        "emo_del_ask": "🗑 دڵنیایت لە سڕینەوەی <b>{title}</b>؟", "emo_deleted": "🗑 سڕایەوە",
        "emo_f": "فۆنت", "emo_t": "ڕەنگی دەق", "emo_b": "باکگراوند", "emo_s": "شێوە", "emo_a": "جوڵە", "emo_y": "ستایل",
        "emo_grp": "زمان", "emo_tpl": "قاڵب",
        "b_emo_make": "✅ دروستکردنی ئیمۆجی پریمیۆم", "b_emo_txt": "✏️ دەق", "b_emo_lang": "🌐 زمان و فۆنت",
        "b_emo_tpl": "🧩 قاڵب", "b_emo_rnd": "🎲 هەڕەمەکی", "b_emo_bg": "🌓 پاشبنەما", "b_emo_my": "📦 ئیمۆجییەکانم",
        "b_emo_back": "⬅️ گەڕانەوە", "b_emo_yes": "✅ بەڵێ، بیسڕەوە",
    },
    "en": {
        "mk_hub": "🧩 <b>Make stickers & emoji</b>\n\nChoose what to create 👇",
        "mk_b_stk": "🖼 Make a sticker",
        "b_emo": "🎨 Make Premium Emoji",
        "emo_ask": "🎨 <b>Send your text</b>\n\nAny text in any language (Kurdish, Arabic, English, …) becomes animated premium emoji.\nExample: <code>Hello</code>",
        "emo_bad": "⚠️ Send a valid text (1 to {n} characters).",
        "emo_long": "⚠️ The text is too long, make it shorter.",
        "emo_noshape": "⚠️ This server cannot draw Kurdish/Arabic letters. The bot owner must add <code>arabic-reshaper</code> and <code>python-bidi</code> to requirements.txt.",
        "emo_nopil": "⚠️ This feature needs Pillow (in requirements.txt).",
        "emo_fail": "⚠️ Could not create it, please try again.",
        "emo_expired": "⌛ This design expired, send a new text.",
        "emo_busy": "⏳ Your previous request is still running, please wait.",
        "emo_limit": "⚠️ You used {n} free packs today. Try again tomorrow, or get VIP for unlimited.",
        "emo_working": "⏳ <b>Creating your premium emoji...</b>\nJust a few seconds.",
        "emo_cap": "🎨 <b>{text}</b>\n🌐 {grp}  ·  🔤 {font}\n🧩 {n} emoji  ·  {kind}{warn}\n\n<i>Change with 👈 👉, then press ✅</i>",
        "emo_kind_anim": "🎬 animated", "emo_kind_static": "🖼 still",
        "emo_w_unavail": "\n⚠️ This font is unavailable right now, a default font was used.",
        "emo_w_missing": "\n⚠️ This font lacks some letters, another font was used.",
        "emo_w_boxes": "\n⚠️ Some letters exist in no font.",
        "emo_w_noff": "\n⚠️ ffmpeg is missing, so only still emoji can be made.",
        "emo_done": "✅ <b>Your premium emoji pack is ready!</b>\n\n📦 {n} emoji\n👇 Tap the button to add it, then send the emoji in order.\n\n✨ Here is the result:",
        "emo_done_plain": "✅ <b>Your premium emoji pack is ready!</b>\n\n📦 {n} emoji\n👇 Tap the button to add it.",
        "emo_pick": "{icon} <b>{title}</b>\nChoose one:",
        "emo_my_title": "📦 <b>My emoji packs</b>", "emo_my_none": "You have not made any yet.",
        "emo_del_ask": "🗑 Delete <b>{title}</b>?", "emo_deleted": "🗑 Deleted",
        "emo_f": "Font", "emo_t": "Text color", "emo_b": "Background", "emo_s": "Shape", "emo_a": "Motion", "emo_y": "Style",
        "emo_grp": "Language", "emo_tpl": "Template",
        "b_emo_make": "✅ Create premium emoji", "b_emo_txt": "✏️ Text", "b_emo_lang": "🌐 Language & fonts",
        "b_emo_tpl": "🧩 Templates", "b_emo_rnd": "🎲 Random", "b_emo_bg": "🌓 Preview bg", "b_emo_my": "📦 My packs",
        "b_emo_back": "⬅️ Back", "b_emo_yes": "✅ Yes, delete",
    },
    "ar": {
        "mk_hub": "🧩 <b>صنع الملصقات والإيموجي</b>\n\nاختر ما تريد إنشاءه 👇",
        "mk_b_stk": "🖼 صنع ملصق",
        "b_emo": "🎨 صنع إيموجي مميز",
        "emo_ask": "🎨 <b>أرسل نصك</b>\n\nأي نص بأي لغة (كردي، عربي، إنجليزي، ...) يتحول إلى إيموجي مميز متحرك.\nمثال: <code>مرحبا</code>",
        "emo_bad": "⚠️ أرسل نصًا صالحًا (من 1 إلى {n} حرفًا).",
        "emo_long": "⚠️ النص طويل جدًا، اختصره.",
        "emo_noshape": "⚠️ هذا الخادم لا يستطيع رسم الحروف الكردية/العربية. على مالك البوت إضافة <code>arabic-reshaper</code> و <code>python-bidi</code> إلى requirements.txt.",
        "emo_nopil": "⚠️ هذه الميزة تحتاج Pillow (في requirements.txt).",
        "emo_fail": "⚠️ تعذر الإنشاء، حاول مرة أخرى.",
        "emo_expired": "⌛ انتهت صلاحية هذا التصميم، أرسل نصًا جديدًا.",
        "emo_busy": "⏳ طلبك السابق ما زال قيد التنفيذ، انتظر.",
        "emo_limit": "⚠️ استخدمت {n} حزمة مجانية اليوم. حاول غدًا أو اشترك VIP لعدد غير محدود.",
        "emo_working": "⏳ <b>جارٍ إنشاء الإيموجي المميز...</b>\nثوانٍ قليلة.",
        "emo_cap": "🎨 <b>{text}</b>\n🌐 {grp}  ·  🔤 {font}\n🧩 {n} إيموجي  ·  {kind}{warn}\n\n<i>غيّر بـ 👈 👉 ثم اضغط ✅</i>",
        "emo_kind_anim": "🎬 متحرك", "emo_kind_static": "🖼 ثابت",
        "emo_w_unavail": "\n⚠️ هذا الخط غير متاح حاليًا، استُخدم خط افتراضي.",
        "emo_w_missing": "\n⚠️ هذا الخط ينقصه بعض الحروف، استُخدم خط آخر.",
        "emo_w_boxes": "\n⚠️ بعض الحروف غير موجودة في أي خط.",
        "emo_w_noff": "\n⚠️ ffmpeg غير موجود، لذا يمكن صنع إيموجي ثابت فقط.",
        "emo_done": "✅ <b>حزمة الإيموجي المميز جاهزة!</b>\n\n📦 {n} إيموجي\n👇 اضغط الزر لإضافتها ثم أرسل الإيموجي بالترتيب.\n\n✨ هذه النتيجة:",
        "emo_done_plain": "✅ <b>حزمة الإيموجي المميز جاهزة!</b>\n\n📦 {n} إيموجي\n👇 اضغط الزر لإضافتها.",
        "emo_pick": "{icon} <b>{title}</b>\nاختر واحدًا:",
        "emo_my_title": "📦 <b>حزم الإيموجي الخاصة بي</b>", "emo_my_none": "لم تصنع أي حزمة بعد.",
        "emo_del_ask": "🗑 حذف <b>{title}</b>؟", "emo_deleted": "🗑 تم الحذف",
        "emo_f": "الخط", "emo_t": "لون النص", "emo_b": "الخلفية", "emo_s": "الشكل", "emo_a": "الحركة", "emo_y": "النمط",
        "emo_grp": "اللغة", "emo_tpl": "القالب",
        "b_emo_make": "✅ إنشاء الإيموجي المميز", "b_emo_txt": "✏️ النص", "b_emo_lang": "🌐 اللغة والخطوط",
        "b_emo_tpl": "🧩 القوالب", "b_emo_rnd": "🎲 عشوائي", "b_emo_bg": "🌓 خلفية المعاينة", "b_emo_my": "📦 حزمي",
        "b_emo_back": "⬅️ رجوع", "b_emo_yes": "✅ نعم، احذف",
    },
}
for _lg, _d in EMO_L.items():
    L.setdefault(_lg, {}).update(_d)
_NI = {"ku": 2, "en": 3, "ar": 4}
_EMO_KEYS = {"f": "f", "t": "tc", "b": "bc", "s": "sh", "y": "st", "a": "an"}
_EMO_ICON = {"f": "🔤", "t": "🎨", "b": "🖼", "s": "🔷", "a": "✨", "y": "🖌"}
_EMO_PBG = ("1c2733", "f2f4f7", "8a94a6")


def _emo_nm(item, lang: str) -> str:
    return item[_NI.get(lang, 2)]


def _emo_lst(f: str, st: dict) -> list:
    """Options of one property as (emoji, name-tuple-owner) items."""
    return {"t": EMO_COLORS, "b": EMO_COLORS, "s": EMO_SHAPES, "y": EMO_STYLES, "a": EMO_ANIMS}[f]


def _emo_flist(st: dict) -> list:
    """Font keys offered for this design (the letters studio also offers every object style, first)."""
    base = EMO_FONT_GROUPS.get(st["g"], [])
    return (OBJ_KEYS + list(base)) if st.get("al") else base


def _emo_font_items(st: dict) -> list:
    out = []
    for d in _emo_flist(st):
        o = OBJ_NAME.get(d)
        out.append(o if o else (d, "🔤", EMO_FONT_INFO[d][0], EMO_FONT_INFO[d][0], EMO_FONT_INFO[d][0]))
    return out


def _emo_label(f: str, st: dict, lang: str) -> str:
    if f == "f":
        o = OBJ_NAME.get(st["f"])
        if o:
            return f"{o[1]} {o[_NI.get(lang, 3)]}"
        return EMO_FONT_INFO.get(st["f"], ("?", 0))[0]
    it = _emo_lst(f, st)[st[_EMO_KEYS[f]]]
    return f"{it[1]} {_emo_nm(it, lang)}"


def emo_new_design(text: str, ui_lang: str, old: dict | None = None) -> dict:
    g = emo_detect(text, ui_lang)
    if old and old.get("g") == g:
        st = dict(old)
        st["t"] = text
        return st
    tpl = random.choice(EMO_TEMPLATES)[5]
    st = {"t": text, "g": g, "f": EMO_FONT_GROUPS[g][0], "pb": (old or {}).get("pb", 0)}
    _emo_apply_tpl(st, tpl)
    return st


def _emo_apply_tpl(st: dict, tpl: dict) -> None:
    st.update(tc=EMO_CI[tpl["tc"]], bc=EMO_CI[tpl["bc"]], sh=EMO_SI[tpl["sh"]], st=EMO_STI[tpl["st"]], an=EMO_AI[tpl["an"]])
    f = tpl.get("f")
    if f and (f in EMO_FONT_GROUPS.get(st.get("g"), ()) or (st.get("al") and f in OBJ_NAME)):
        st["f"] = f


def _emo_valid(st) -> bool:
    try:
        return (isinstance(st, dict) and st.get("g") in EMO_GI and emo_clean(st["t"]) and (st["f"] in EMO_FONT_GROUPS[st["g"]] or st["f"] in OBJ_NAME)
                and 0 <= int(st["tc"]) < len(EMO_COLORS) and 0 <= int(st["bc"]) < len(EMO_COLORS)
                and 0 <= int(st["sh"]) < len(EMO_SHAPES) and 0 <= int(st["st"]) < len(EMO_STYLES)
                and 0 <= int(st["an"]) < len(EMO_ANIMS))
    except Exception:                                                    # noqa: BLE001
        return False


# ══════════════════════════════════════════════════════════════════════════════
# 9f-3 · RENDER + ENCODE (thread / ffmpeg)
# ══════════════════════════════════════════════════════════════════════════════
def _emo_sync(st: dict, raw: bytes, engine: str) -> tuple:
    d = {k: (int(st[k]) if k in ("tc", "bc", "sh", "st", "an") else st[k]) for k in ("t", "g", "f", "tc", "bc", "sh", "st", "an")}
    d["text"] = d.pop("t")
    sc = emo_build_scene(d, raw, engine)
    return sc, emo_frames(sc)


async def _emo_ff(args: list, data: bytes, ext: str, timeout: float = 30.0) -> bytes | None:
    exe = ffmpeg_path()
    if not exe:
        return None
    with tempfile.TemporaryDirectory() as d:
        dst = os.path.join(d, f"o.{ext}")
        proc = await asyncio.create_subprocess_exec(exe, "-y", "-v", "error", *args, dst, stdin=asyncio.subprocess.PIPE,
                                                    stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.PIPE)
        try:
            _, err = await asyncio.wait_for(proc.communicate(data), timeout)
        except asyncio.TimeoutError:
            proc.kill()
            return None
        if proc.returncode != 0 or not os.path.exists(dst):
            log.info("emo ffmpeg failed: %s", (err or b"")[-300:])
            return None
        with open(dst, "rb") as f:
            return f.read()


async def emo_preview(frames: list, sc: dict, pb: int) -> tuple:
    """(bytes, 'video'|'photo', width, height) — the strip over a plain background."""
    W, H = sc["W"], sc["H"]
    bgc = _EMO_PBG[pb % 3]
    if ffmpeg_path():
        k = min(3.0, 960.0 / W)
        w, h = int(W * k) // 2 * 2, int(H * k) // 2 * 2
        seq = frames if len(frames) > 1 else frames * 36
        data = b"".join(f.tobytes() for f in seq)
        out = await _emo_ff(
            ["-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-framerate", str(EMO_FPS), "-i", "pipe:0",
             "-f", "lavfi", "-i", f"color=c=0x{bgc}:s={w}x{h}:r={EMO_FPS}",
             "-filter_complex", f"[0:v]scale={w}:{h}:flags=lanczos[a];[1:v][a]overlay=shortest=1,format=yuv420p",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-an", "-movflags", "+faststart"], data, "mp4", 30)
        if out:
            return out, "video", w, h
    k = min(3.0, 900.0 / W)
    w, h = int(W * k), int(H * k)
    bg = _PI.new("RGB", (w, h), _hx(bgc))
    fr = frames[0].resize((w, h), _PI.LANCZOS)
    bg.paste(fr, (0, 0), fr)
    b = io.BytesIO()
    bg.save(b, "PNG")
    return b.getvalue(), "photo", w, h


def _emo_crisp(im):
    try:
        return im.filter(_PF.UnsharpMask(radius=0.7, percent=55, threshold=1))
    except Exception:
        return im


async def emo_encode(frames: list, sc: dict) -> tuple:
    """(list of tile bytes, 'video'|'static') — each 100×100 emoji of the strip."""
    N = sc["N"]
    if len(frames) == 1 or not ffmpeg_path():
        out = []
        for t in emo_tiles(frames[0]):
            b = io.BytesIO()
            t.save(b, "PNG", optimize=True)
            out.append(b.getvalue())
        return out, "static"
    tiles = [emo_tiles(_emo_crisp(f)) for f in frames]       # v33: gentle sharpening → crisper edges after VP9
    sem = asyncio.Semaphore(3)

    async def one(i: int):
        data = b"".join(t[i].tobytes() for t in tiles)
        async with sem:
            for crf, dl, cpu in ((14, "good", 3), (22, "good", 3), (30, "good", 4), (38, "good", 4), (46, "realtime", 5), (54, "realtime", 5), (62, "realtime", 5)):
                out = await _emo_ff(
                    ["-f", "rawvideo", "-pix_fmt", "rgba", "-s", "100x100", "-framerate", str(EMO_FPS), "-i", "pipe:0",
                     "-an", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", str(crf),
                     "-deadline", dl, "-cpu-used", str(cpu), "-row-mt", "1", "-auto-alt-ref", "0"], data, "webm", 40)
                if out and len(out) <= EMO_TILE_MAX:
                    return out
        return None

    res = await asyncio.gather(*[one(i) for i in range(N)])
    if any(r is None for r in res):
        raise EmoError("encode")
    return list(res), "video"


# ══════════════════════════════════════════════════════════════════════════════
# 9f-4 · THE STUDIO (messages, buttons, callbacks)
# ══════════════════════════════════════════════════════════════════════════════
def _emo_skey(uid: int, st: dict | None = None, al: bool = False) -> str:
    return f"{'lt' if (al or (st or {}).get('al')) else 'emo'}_{uid}"


async def emo_get(uid: int, al: bool = False) -> dict | None:
    d = await session_get(_emo_skey(uid, al=al))
    return d if _emo_valid(d) else None


def _emo_kb(st: dict, lang: str) -> Kb:
    al = bool(st.get("al"))
    P = "lt_" if al else "emo_"
    rows = []
    for f in "ftbsay":
        rows.append([Btn("👈", callback_data=f"{P}p_{f}"),
                     Btn(clip(f"{_EMO_ICON[f]} {tx(lang, 'emo_' + f)}: {_emo_label(f, st, lang)}", 30), callback_data=f"{P}m_{f}_0"),
                     Btn("👉", callback_data=f"{P}n_{f}")])
    if al:
        rows += [[Btn(tx(lang, "b_emo_tpl"), callback_data="lt_tp_0"), Btn(tx(lang, "b_emo_rnd"), callback_data="lt_rnd")],
                 [Btn(tx(lang, "b_lt_txt"), callback_data="lt_txt"), Btn(tx(lang, "b_emo_bg"), callback_data="lt_pbg"),
                  Btn(tx(lang, "b_emo_my"), callback_data="emo_my")],
                 [Btn(tx(lang, "b_lt_make"), callback_data="lt_make")],
                 back_row(lang, "ask_sticker")]
        return Kb(rows)
    rows += [[Btn(tx(lang, "b_emo_lang"), callback_data="emo_g"), Btn(tx(lang, "b_emo_tpl"), callback_data="emo_tp_0"),
              Btn(tx(lang, "b_emo_rnd"), callback_data="emo_rnd")],
             [Btn(tx(lang, "b_emo_txt"), callback_data="emo_txt"), Btn(tx(lang, "b_emo_bg"), callback_data="emo_pbg"),
              Btn(tx(lang, "b_emo_my"), callback_data="emo_my")],
             [Btn(tx(lang, "b_emo_al"), callback_data="emo_al")],
             [Btn(tx(lang, "b_emo_make"), callback_data="emo_make")],
             back_row(lang, "ask_sticker")]
    return Kb(rows)


def _emo_caption(st: dict, sc: dict, notes: list, animated: bool, lang: str) -> str:
    g = EMO_GROUPS[EMO_GI[st["g"]]]
    warn = "".join(tx(lang, "emo_w_" + n) for n in notes)
    if sc["an"] != "none" and not ffmpeg_path():
        warn += tx(lang, "emo_w_noff")
    return pe_text(tx(lang, "emo_cap", text=esc(emo_clean(st["t"])), grp=f"{g[1]} {_emo_nm(g, lang)}",
                      font=esc(EMO_FONT_INFO.get(st["f"], ("?",))[0]), n=sc["N"],
                      kind=tx(lang, "emo_kind_anim" if animated else "emo_kind_static"), warn=warn))


async def emo_render_view(st: dict, lang: str) -> tuple:
    """(blob, kind, w, h, caption, keyboard) for the current design. Raises EmoError."""
    if st.get("al"):
        return await lt_render_view(st, lang)
    if not _PIL_OK:
        raise EmoError("pil")
    raw, notes = await emo_pick_font(st)
    sc, frames = await asyncio.to_thread(_emo_sync, st, raw, text_engine())
    blob, kind, w, h = await emo_preview(frames, sc, int(st.get("pb", 0)))
    animated = len(frames) > 1 and bool(ffmpeg_path())
    return blob, kind, w, h, _emo_caption(st, sc, notes, animated, lang), _emo_kb(st, lang)


def _emo_err_text(e: EmoError, lang: str) -> str:
    return tx(lang, {"pil": "emo_nopil", "noshape": "emo_noshape", "long": "emo_long"}.get(str(e), "emo_fail"))


async def emo_send_new(ctx, chat_id: int, uid: int, lang: str, st: dict) -> None:
    await chat_action(ctx, chat_id, "upload_video")
    try:
        blob, kind, w, h, cap, kb = await emo_render_view(st, lang)
    except EmoError as e:
        return await ctx.bot.send_message(chat_id, _emo_err_text(e, lang))
    except Exception as e:                                               # noqa: BLE001
        await report_error(ctx, e, "emo_render")
        return await ctx.bot.send_message(chat_id, tx(lang, "emo_fail"))
    await session_save(_emo_skey(uid, st), dict(st))
    if kind == "video":
        await ctx.bot.send_animation(chat_id, InputFile(blob, filename="emoji.mp4"), caption=cap, reply_markup=kb,
                                     width=w, height=h, **_UP)
    else:
        await ctx.bot.send_photo(chat_id, InputFile(blob, filename="emoji.png"), caption=cap, reply_markup=kb, **_UP)


async def emo_refresh(cb: CB, st: dict) -> None:
    """Save the design and replace the preview under the user's finger."""
    await cb.answer("⏳")
    try:
        blob, kind, w, h, cap, kb = await emo_render_view(st, cb.lang)
    except EmoError as e:                      # (the query is already answered → tell the user in the chat)
        return await cb.ctx.bot.send_message(cb.q.message.chat_id, _emo_err_text(e, cb.lang))
    except Exception as e:                                               # noqa: BLE001
        log.warning("emo render failed: %r", e)
        await report_error(cb.ctx, e, "emo_render")
        return await cb.ctx.bot.send_message(cb.q.message.chat_id, cb.t("emo_fail"))
    await session_save(_emo_skey(cb.uid, st), dict(st))
    from telegram import InputMediaAnimation                            # type: ignore
    msg = cb.q.message
    try:
        media = (InputMediaAnimation(blob, filename="emoji.mp4", caption=cap, parse_mode=ParseMode.HTML, width=w, height=h)
                 if kind == "video" else InputMediaPhoto(blob, filename="emoji.png", caption=cap, parse_mode=ParseMode.HTML))
        await msg.edit_media(media, reply_markup=kb, **_UP)
        return
    except BadRequest as e:
        if "not modified" in str(e).lower():
            return
        log.warning("emo edit_media failed, resending: %s", e)
    except Exception as e:                                               # noqa: BLE001
        log.warning("emo edit_media failed, resending: %s", e)
    # fallback: the in-place edit failed → send a fresh preview and remove the old one, so the user ALWAYS sees the change
    try:
        if kind == "video":
            await cb.ctx.bot.send_animation(msg.chat_id, InputFile(blob, filename="emoji.mp4"), caption=cap, reply_markup=kb,
                                            width=w, height=h, parse_mode=ParseMode.HTML, **_UP)
        else:
            await cb.ctx.bot.send_photo(msg.chat_id, InputFile(blob, filename="emoji.png"), caption=cap, reply_markup=kb,
                                        parse_mode=ParseMode.HTML, **_UP)
        try:
            await msg.delete()
        except TelegramError:
            pass
    except Exception as e:                                               # noqa: BLE001
        await report_error(cb.ctx, e, "emo_resend")
        await cb.ctx.bot.send_message(msg.chat_id, tx(cb.lang, "emo_fail"))


async def _emo_markup(cb: CB, kb: Kb) -> None:
    try:
        await cb.q.message.edit_reply_markup(reply_markup=kb)
    except TelegramError:
        pass


def _emo_grid(st: dict, lang: str, f: str, page: int) -> Kb:
    items = _emo_font_items(st) if f == "f" else _emo_lst(f, st)
    cols, per = (2, 12) if f == "f" else (3, 15)
    P = "lt_" if st.get("al") else "emo_"
    cur = st["f"] if f == "f" else st[_EMO_KEYS[f]]
    pages = max(1, math.ceil(len(items) / per))
    page = min(max(page, 0), pages - 1)
    rows, row = [], []
    for i in range(page * per, min(len(items), (page + 1) * per)):
        it = items[i]
        here = (it[0] == cur) if f == "f" else (i == cur)
        row.append(Btn(clip(("✅ " if here else "") + f"{it[1]} {_emo_nm(it, lang)}", 22), callback_data=f"{P}s_{f}_{i}"))
        if len(row) == cols:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    if pages > 1:
        rows.append([Btn("◀️", callback_data=f"{P}m_{f}_{(page - 1) % pages}"), Btn(f"{page + 1}/{pages}", callback_data="noop"),
                     Btn("▶️", callback_data=f"{P}m_{f}_{(page + 1) % pages}")])
    rows.append([Btn(tx(lang, "b_emo_back"), callback_data=f"{P}back")])
    return Kb(rows)


def _emo_groups_kb(st: dict, lang: str) -> Kb:
    rows, row = [], []
    for g in EMO_GROUPS:
        row.append(Btn(clip(("✅ " if g[0] == st["g"] else "") + f"{g[1]} {_emo_nm(g, lang)}", 22), callback_data=f"emo_gs_{g[0]}"))
        if len(row) == 2:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    rows.append([Btn(tx(lang, "b_emo_back"), callback_data="emo_back")])
    return Kb(rows)


def _emo_tpl_kb(lang: str, page: int, al: bool = False) -> Kb:
    per = 15
    tpls, P = (AL_TEMPLATES, "lt_") if al else (EMO_TEMPLATES, "emo_")
    pages = math.ceil(len(tpls) / per)
    page = min(max(page, 0), pages - 1)
    rows, row = [], []
    for i in range(page * per, min(len(tpls), (page + 1) * per)):
        it = tpls[i]
        row.append(Btn(clip(f"{it[1]} {_emo_nm(it, lang)}", 20), callback_data=f"{P}ta_{i}"))
        if len(row) == 3:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    if pages > 1:
        rows.append([Btn("◀️", callback_data=f"{P}tp_{(page - 1) % pages}"), Btn(f"{page + 1}/{pages}", callback_data="noop"),
                     Btn("▶️", callback_data=f"{P}tp_{(page + 1) % pages}")])
    rows.append([Btn(tx(lang, "b_emo_back"), callback_data=f"{P}back")])
    return Kb(rows)


async def emo_packs(uid: int) -> dict:
    d = await db_get(f"emopacks/{uid}")
    return {k: v for k, v in d.items() if _HEX_RE.fullmatch(k) and isinstance(v, dict) and v.get("name")} if isinstance(d, dict) else {}


def _emo_pack_url(name: str) -> str:
    return f"https://t.me/addemoji/{name}"


async def emo_make(cb: CB, st: dict) -> None:
    uid, lang = cb.uid, cb.lang
    if not is_vip(uid) and not is_admin(uid):
        day = datetime.now(timezone.utc).strftime("%Y%m%d")
        used = await db_get(f"emocnt/{uid}/{day}", 0)
        if isinstance(used, int) and used >= EMO_DAILY_FREE:
            return await cb.answer(plain(cb.t("emo_limit", n=EMO_DAILY_FREE)), True)
    last = await db_get(f"emolock/{uid}")
    if isinstance(last, (int, float)) and time.time() - last < 70:
        return await cb.answer(plain(cb.t("emo_busy")), True)
    await db_put(f"emolock/{uid}", time.time())
    await cb.answer("⏳")
    msg = cb.q.message
    try:
        try:
            await msg.edit_caption(caption=pe_text(cb.t("emo_working")), parse_mode=ParseMode.HTML)
        except TelegramError:
            pass
        raw, _notes = await emo_pick_font(st)
        sc, frames = await asyncio.to_thread(_emo_sync, st, raw, text_engine())
        blobs, fmt = await emo_encode(frames, sc)
        hx = secrets.token_hex(3)
        name = f"e{uid}_{hx}_by_{BOT_USERNAME}"
        label = clip(emo_clean(st["t"]), 60) or "Emoji"                  # the user's own text (for our lists)
        title = f"Created in @{EMO_CREDIT}"                             # the pack title Telegram shows (like @EmojiTitleBot)
        from telegram import InputSticker                                # type: ignore

        def mk(b: bytes):
            f = io.BytesIO(b)
            f.name = "e.webm" if fmt == "video" else "e.png"
            try:
                return InputSticker(sticker=f, emoji_list=["🔤"], format=fmt)
            except TypeError:
                return InputSticker(sticker=f, emoji_list=["🔤"])
        try:
            await cb.ctx.bot.create_new_sticker_set(user_id=uid, name=name, title=title, stickers=[mk(b) for b in blobs],
                                                    sticker_type="custom_emoji", **_UP)
        except TypeError:
            await cb.ctx.bot.create_new_sticker_set(user_id=uid, name=name, title=title, stickers=[mk(b) for b in blobs],
                                                    sticker_type="custom_emoji", sticker_format=fmt, **_UP)
        await db_put(f"emopacks/{uid}/{hx}", {"name": name, "title": title, "label": label, "n": len(blobs), "ts": int(time.time())})
        await db_incr(f"emocnt/{uid}/{datetime.now(timezone.utc).strftime('%Y%m%d')}")
        kb = Kb([[Btn("➕ " + label[:30], url=_emo_pack_url(name))], [Btn(tx(lang, "b_emo_my"), callback_data="emo_my")]])
        seq = ""
        try:
            ss = await cb.ctx.bot.get_sticker_set(name)
            seq = "".join(f'<tg-emoji emoji-id="{s.custom_emoji_id}">🔤</tg-emoji>' for s in ss.stickers if s.custom_emoji_id)
        except TelegramError as e:
            log.info("emo get_sticker_set: %s", e)
        chat = msg.chat_id
        if seq:
            try:
                await cb.ctx.bot.send_message(chat, tx(lang, "emo_done", n=len(blobs)) + "\n\n" + seq, reply_markup=kb)
            except TelegramError:
                seq = ""
        if not seq:
            await cb.ctx.bot.send_message(chat, tx(lang, "emo_done_plain", n=len(blobs)), reply_markup=kb)
    except EmoError as e:
        await cb.ctx.bot.send_message(msg.chat_id, _emo_err_text(e, lang))
    except BadRequest as e:
        log.info("emo create set: %s", e)
        await report_error(cb.ctx, e, "emo_create")
        await cb.ctx.bot.send_message(msg.chat_id, tx(lang, "emo_fail"))
    except Exception as e:                                               # noqa: BLE001
        await report_error(cb.ctx, e, "emo_make")
        await cb.ctx.bot.send_message(msg.chat_id, tx(lang, "emo_fail"))
    finally:
        await db_del(f"emolock/{uid}")
        try:
            await emo_refresh_caption(cb, st)
        except Exception:                                                # noqa: BLE001
            pass


async def emo_refresh_caption(cb: CB, st: dict) -> None:
    try:
        if st.get("al"):
            raw, note = await _al_font(st)
            ref, _m = await _al_chars(raw)
            an = EMO_ANIMS[int(st["an"])][0]
            return await cb.q.message.edit_caption(caption=_lt_caption(st, len(ref), note, an != "none" and bool(ffmpeg_path()), an, cb.lang),
                                                   parse_mode=ParseMode.HTML, reply_markup=_emo_kb(st, cb.lang))
        raw, notes = await emo_pick_font(st)
        sc, frames = await asyncio.to_thread(_emo_sync, st, raw, text_engine())
        await cb.q.message.edit_caption(caption=_emo_caption(st, sc, notes, len(frames) > 1 and bool(ffmpeg_path()), cb.lang),
                                        parse_mode=ParseMode.HTML, reply_markup=_emo_kb(st, cb.lang))
    except TelegramError:
        pass


async def emo_route(cb: CB, data: str) -> None:
    uid, lang = cb.uid, cb.lang
    if data == "lt_new":
        return await lt_entry(cb)
    if data == "lt_cont":
        return await lt_cont(cb)
    al = data.startswith("lt_")                                          # letters studio shares every handler below
    if al:
        data = "emo_" + data[3:]
    if data == "emo_new":
        await cb.answer()
        return await cb.q.message.reply_text(cb.t("emo_ask"), reply_markup=ForceReply(selective=True))
    if data == "emo_my" or data.startswith("emo_del"):
        await cb.answer()
        packs = await emo_packs(uid)
        if data.startswith("emo_del"):
            hx = data.rsplit("_", 1)[-1]
            p = packs.get(hx) if _HEX_RE.fullmatch(hx) else None
            if p and data.startswith("emo_dely_"):
                try:
                    await cb.ctx.bot.delete_sticker_set(p["name"])
                except TelegramError as e:
                    log.info("emo delete: %s", e)
                await db_del(f"emopacks/{uid}/{hx}")
                packs.pop(hx, None)
            elif p:
                return await cb.q.message.reply_text(
                    cb.t("emo_del_ask", title=esc(p.get("label") or p["title"])),
                    reply_markup=Kb([[Btn(cb.t("b_emo_yes"), callback_data=f"emo_dely_{hx}")], [Btn(cb.t("b_emo_back"), callback_data="close")]]))
        rows = [[Btn(clip(f"🔗 {p.get('label') or p['title']} ({p.get('n', 0)})", 28), url=_emo_pack_url(p["name"])), Btn("🗑", callback_data=f"emo_del_{k}")]
                for k, p in sorted(packs.items(), key=lambda kv: kv[1].get("ts", 0), reverse=True)[:8]]
        rows.append([Btn(cb.t("b_emo_back"), callback_data="close")])
        return await cb.q.message.reply_text(cb.t("emo_my_title") + ("" if packs else "\n\n" + cb.t("emo_my_none")), reply_markup=Kb(rows))
    st = await emo_get(uid, al)
    if not st:
        return await cb.answer(plain(cb.t("emo_expired")), True)
    if data == "emo_txt":
        await cb.answer()
        return await cb.q.message.reply_text(cb.t("lt_ask" if al else "emo_ask"), reply_markup=ForceReply(selective=True))
    if data == "emo_back":
        await cb.answer()
        return await emo_refresh_caption(cb, st)                         # caption + keyboard of the design again
    if data == "emo_al":
        return await lt_from_text(cb, st)
    if data == "emo_g":
        await cb.answer()
        return await _emo_markup(cb, _emo_groups_kb(st, lang))
    if data.startswith("emo_gs_"):
        g = data[7:]
        if g in EMO_GI and g != st["g"]:
            st["g"], st["f"] = g, EMO_FONT_GROUPS[g][0]
        return await emo_refresh(cb, st)
    if data.startswith("emo_tp_"):
        await cb.answer()
        return await _emo_markup(cb, _emo_tpl_kb(lang, int(data[7:] or 0), al))
    if data.startswith("emo_ta_"):
        i, tpls = int(data[7:]), (AL_TEMPLATES if al else EMO_TEMPLATES)
        if 0 <= i < len(tpls):
            _emo_apply_tpl(st, tpls[i][5])
        return await emo_refresh(cb, st)
    if data == "emo_rnd":
        _emo_apply_tpl(st, {"tc": random.choice(EMO_COLORS)[0], "bc": random.choice(EMO_COLORS)[0],
                            "sh": random.choice(EMO_SHAPES[1:])[0], "st": random.choice(EMO_STYLES)[0],
                            "an": random.choice(EMO_ANIMS[1:])[0]})
        st["f"] = random.choice(_emo_flist(st))
        return await emo_refresh(cb, st)
    if data == "emo_pbg":
        st["pb"] = (int(st.get("pb", 0)) + 1) % 3
        return await emo_refresh(cb, st)
    if data == "emo_make":
        return await (lt_make(cb, st) if al else emo_make(cb, st))
    m = re.fullmatch(r"emo_([pn])_([ftbsay])", data)
    if m:
        f, step = m.group(2), (-1 if m.group(1) == "p" else 1)
        if f == "f":
            lst = _emo_flist(st)
            st["f"] = lst[(lst.index(st["f"]) + step) % len(lst)] if st["f"] in lst else lst[0]
        else:
            k = _EMO_KEYS[f]
            st[k] = (int(st[k]) + step) % len(_emo_lst(f, st))
        return await emo_refresh(cb, st)
    m = re.fullmatch(r"emo_m_([ftbsay])_(\d+)", data)
    if m:
        await cb.answer()
        f = m.group(1)
        try:
            await cb.q.message.edit_reply_markup(reply_markup=_emo_grid(st, lang, f, int(m.group(2))))
        except TelegramError:
            pass
        return
    m = re.fullmatch(r"emo_s_([ftbsay])_(\d+)", data)
    if m:
        f, i = m.group(1), int(m.group(2))
        if f == "f":
            lst = _emo_flist(st)
            if 0 <= i < len(lst):
                st["f"] = lst[i]
        elif 0 <= i < len(_emo_lst(f, st)):
            st[_EMO_KEYS[f]] = i
        return await emo_refresh(cb, st)
    await cb.answer()


def _is_emo_reply(msg) -> bool:
    r = getattr(msg, "reply_to_message", None)
    if not r or not r.from_user or not r.from_user.is_bot or not r.text:
        return False
    first = r.text.split("\n")[0].strip()
    return first in {plain(tx(l, k)).split("\n")[0] for l in L for k in ("emo_ask", "lt_ask")}


async def emo_on_text(update: Update, ctx, lang: str) -> None:
    r = update.effective_message.reply_to_message
    if r and r.text and r.text.split("\n")[0].strip() in {plain(tx(l, "lt_ask")).split("\n")[0] for l in L}:
        return await lt_on_text(update, ctx, lang)
    msg, uid = update.effective_message, update.effective_user.id
    if not await gate_message(update, ctx, uid, lang):
        return
    text = emo_clean(msg.text or "")
    if not text or text.startswith("/"):
        return await msg.reply_text(tx(lang, "emo_bad", n=EMO_MAX_CHARS), reply_markup=ForceReply(selective=True))
    st = emo_new_design(text, lang, await emo_get(uid))
    await emo_send_new(ctx, msg.chat_id, uid, lang, st)


async def cmd_emoji(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    ud, lang = await ensure_user(update, ctx)
    if not await gate_message(update, ctx, update.effective_user.id, lang):
        return
    await update.effective_message.reply_text(tx(lang, "emo_ask"), reply_markup=ForceReply(selective=True))


async def cmd_letters(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    ud, lang = await ensure_user(update, ctx)
    uid = update.effective_user.id
    if not await gate_message(update, ctx, uid, lang):
        return
    await emo_send_new(ctx, update.effective_chat.id, uid, lang, lt_new_state(await emo_get(uid, True)))


async def cmd_emofonts(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Owner only: which of the listed fonts can be downloaded right now."""
    if not is_owner(update.effective_user.id):
        return
    m = await update.effective_message.reply_text("⏳ checking fonts…")
    sem = asyncio.Semaphore(8)

    async def chk(d):
        async with sem:
            return d, bool(await emo_font_bytes(d))
    try:
        res = await asyncio.wait_for(asyncio.gather(*[chk(d) for d in EMO_FONT_INFO]), 45)
    except asyncio.TimeoutError:
        return await m.edit_text("⏱ timeout — run /emofonts again (downloads are cached).")
    bad = [d for d, ok in res if not ok]
    await m.edit_text(f"🔤 fonts OK: {len(res) - len(bad)}/{len(res)}\n" + ("❌ " + ", ".join(bad) if bad else "✅ all"))


# ══════════════════════════════════════════════════════════════════════════════
# 9h · LETTERS STUDIO — every English letter, digit and symbol in ONE custom-emoji pack
#      (own menu button · own templates · letter animations · resumable creation with flood-control handling)
# ══════════════════════════════════════════════════════════════════════════════
AL_UP = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
AL_LO = "abcdefghijklmnopqrstuvwxyz"
AL_NS = "0123456789" + "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~" + "€£¥©®™°•"           # 10 + 32 + 8 = 50
AL_SETS = (("up", "A–Z", AL_UP), ("lo", "a–z", AL_LO), ("ns", "0–9 · !?@#", AL_NS))
AL_CHUNK = 34                                                            # characters rendered + uploaded per run (Vercel budget)
AL_SAMPLE = "Ab12!?"

# ── ready-made letter designs: key, emoji, ku, en, ar, {tc, bc, sh, st, an}
AL_TEMPLATES = [
    # ── v33 · professions & more bones
    ('kidpencil', '✏️', 'قوتابی', 'Student', 'طالب', dict(f='obj_pencil', tc='white', bc='navy', sh='rounded', st='shadow', an='dance')),
    ('doctor', '💊', 'پزیشک', 'Doctor', 'طبيب', dict(f='obj_pills', tc='white', bc='mint', sh='pill', st='shadow', an='partwave')),
    ('builder', '🧱', 'بیناساز', 'Builder', 'بنّاء', dict(f='obj_brick', tc='white', bc='navy', sh='rect', st='shadow', an='construct')),
    ('engineer', '⚙️', 'ئەندازیار', 'Engineer', 'مهندس', dict(f='obj_gears', tc='white', bc='midnight', sh='rounded', st='shadow', an='partspin')),
    ('plumber', '🔧', 'بۆریچی', 'Plumber', 'سبّاك', dict(f='obj_pipe', tc='white', bc='navy', sh='rounded', st='shadow', an='assemble')),
    ('teacher', '🧑\u200d🏫', 'مامۆستا', 'Teacher', 'معلم', dict(f="obj_chalk", tc="white", bc="forest", sh="rect", st="shadow", an="construct")),
    ('chef', '🍝', 'شێف', 'Chef', 'طاهٍ', dict(f='obj_pasta', tc='white', bc='maroon', sh='pill', st='shadow', an='popseq')),
    ('baker', '🥖', 'نانەوا', 'Baker', 'خبّاز', dict(f='obj_bread', tc='white', bc='brown', sh='rounded', st='shadow', an='hop')),
    ('accountant', '🪙', 'ژمێریار', 'Accountant', 'محاسب', dict(f='obj_coins', tc='white', bc='navy', sh='pill', st='glow', an='jumpseq')),
    ('coder', '💻', 'پڕۆگرامەر', 'Programmer', 'مبرمج', dict(f='obj_circuit', tc='white', bc='black', sh='rect', st='glow', an='glitch')),
    ('scientist', '🧪', 'زانا', 'Scientist', 'عالم', dict(f='obj_molecule', tc='white', bc='navy', sh='rounded', st='shadow', an='orbitp')),
    ('tailor', '🧵', 'خەیات', 'Tailor', 'خيّاط', dict(f='obj_denim', tc='white', bc='cream', sh='rounded', st='shadow', an='sway')),
    ('artist', '🎨', 'نیگارکێش', 'Artist', 'فنان', dict(f='obj_paint', tc='white', bc='white', sh='rounded', st='shadow', an='partrainbow')),
    ('photog', '📷', 'وێنەگر', 'Photographer', 'مصور', dict(f='obj_film', tc='white', bc='black', sh='rect', st='shadow', an='lightflash')),
    ('farmer', '🌾', 'جوتیار', 'Farmer', 'مزارع', dict(f='obj_wheat', tc='white', bc='sky', sh='rounded', st='shadow', an='sway')),
    ('fireman', '🚒', 'ئاگرکوژێنەرەوە', 'Firefighter', 'إطفائي', dict(f='obj_hose', tc='white', bc='navy', sh='octagon', st='shadow', an='quake')),
    ('athlete', '⚽', 'وەرزشوان', 'Athlete', 'رياضي', dict(f='obj_balls', tc='white', bc='green', sh='rounded', st='shadow', an='bounce')),
    ('surveyor', '📏', 'ڕووپێو', 'Surveyor', 'مساح', dict(f='obj_ruler', tc='white', bc='navy', sh='rounded', st='shadow', an='zipper')),
    ('bonereal', '🦴', 'ئێسکی ڕاستەقینە', 'Real bones', 'عظام حقيقية', dict(f='obj_bone', tc='white', bc='black', sh='none', st='shadow', an='domino')),
    ('bonegrav', '☠️', 'ئێسکی کەوتوو', 'Falling bones', 'عظام ساقطة', dict(f='obj_bone', tc='white', bc='midnight', sh='pill', st='shadow', an='gravity')),
    ('bonevort', '🌀', 'ئێسکی گێژاو', 'Bone vortex', 'دوامة العظام', dict(f='obj_bone', tc='white', bc='black', sh='none', st='shadow', an='vortex')),
    ('bonedisco', '🕺', 'ئێسکی دیسکۆ', 'Disco bones', 'عظام ديسكو', dict(f='obj_bone', tc='white', bc='midnight', sh='pill', st='shadow', an='disco')),
    ('bonecoin', '🪙', 'ئێسکی سووڕاو', 'Spinning bones', 'عظام تدور', dict(f='obj_bone', tc='white', bc='black', sh='none', st='shadow', an='coinspin')),
    ('bonemag', '🧲', 'ئێسکی ئاسنڕفێن', 'Magnet bones', 'عظام مغناطيسية', dict(f='obj_bone', tc='white', bc='navy', sh='rounded', st='shadow', an='magnet')),
    ('bonefly', '🛬', 'ئێسکی فڕین', 'Flying bones', 'عظام طائرة', dict(f='obj_bone', tc='white', bc='black', sh='none', st='shadow', an='flyin')),
    # ── v32 · object letters (each one is a different material; the animation moves the pieces)
    ("bonyfont", "🦴", "ئێسکی", "Bony font", "خط العظام", dict(f="obj_bone", tc="white", bc="black", sh="none", st="shadow", an="assemble")),
    ("bonerattle", "💀", "ئێسکی لەرزۆک", "Rattling bones", "عظام مرتجفة", dict(f="obj_bone", tc="white", bc="midnight", sh="pill", st="shadow", an="rattle")),
    ("bonerain", "🌈", "ئێسکی ڕەنگاوڕەنگ", "Rainbow bones", "عظام ملونة", dict(f="obj_bone", tc="white", bc="midnight", sh="pill", st="shadow", an="huecycle")),
    ("bonegold", "🏆", "ئێسکی زێڕین", "Golden bones", "عظام ذهبية", dict(f="obj_bone", tc="gold", bc="black", sh="none", st="shadow", an="explode")),
    ("logwood", "🪵", "داری", "Wood logs", "جذوع خشب", dict(f="obj_wood", tc="white", bc="black", sh="none", st="shadow", an="partwave")),
    ("ropework", "🪢", "پەت", "Rope", "حبل", dict(f="obj_rope", tc="white", bc="ocean", sh="rounded", st="shadow", an="construct")),
    ("chained", "⛓", "زنجیر", "Chains", "سلاسل", dict(f="obj_chain", tc="white", bc="black", sh="none", st="shadow", an="rattle")),
    ("balloons", "🎈", "بالۆن", "Balloons", "بالونات", dict(f="obj_balloon", tc="white", bc="sky", sh="rounded", st="shadow", an="partdrop")),
    ("neontube", "💡", "تیوبی نیۆن", "Neon tubes", "أنابيب نيون", dict(f="obj_neon", tc="white", bc="black", sh="rect", st="glow", an="neonhue")),
    ("goldpipes", "🔱", "بۆری زێڕ", "Gold pipes", "أنابيب ذهبية", dict(f="obj_gold", tc="white", bc="royal", sh="pill", st="shadow", an="explode")),
    ("candycane", "🍭", "شیرینی", "Candy cane", "حلوى", dict(f="obj_candy", tc="white", bc="pink", sh="rounded", st="shadow", an="huecycle")),
    ("bamboo", "🎋", "بامبۆ", "Bamboo", "خيزران", dict(f="obj_bamboo", tc="white", bc="mint", sh="rounded", st="shadow", an="partspin")),
    ("icy", "🧊", "سەهۆڵ", "Icy", "جليدي", dict(f="obj_ice", tc="white", bc="navy", sh="octagon", st="glow", an="shimmer")),
    ("pearls", "🦪", "مرواری", "Pearls", "لؤلؤ", dict(f="obj_pearls", tc="white", bc="midnight", sh="pill", st="shadow", an="partbreath")),
    ("jewels", "💎", "گەوهەر", "Jewels", "جواهر", dict(f="obj_gems", tc="white", bc="black", sh="none", st="shadow", an="colorflash")),
    ("starry", "⭐", "ئەستێرە", "Starry", "نجمي", dict(f="obj_stars", tc="white", bc="galaxy", sh="pill", st="glow", an="spiralin")),
    ("lovely", "💖", "دڵ", "Hearts", "قلوب", dict(f="obj_hearts", tc="white", bc="white", sh="none", st="shadow", an="dance")),
    ("blossom", "🌸", "گوڵ", "Blossom", "أزهار", dict(f="obj_flowers", tc="white", bc="mint", sh="rounded", st="shadow", an="assemble")),
    ("jungle", "🌿", "ڕووەک", "Jungle vine", "كرمة", dict(f="obj_vine", tc="white", bc="black", sh="none", st="shadow", an="huepulse")),
    ("thunder", "⚡", "بروسکە", "Lightning", "برق", dict(f="obj_lightning", tc="white", bc="black", sh="rect", st="glow", an="lightflash")),
    ("tumblebone", "🎲", "ئێسکی هەڵدێر", "Tumbling bones", "عظام متقلبة", dict(f="obj_bone", tc="white", bc="royal", sh="card", st="shadow", an="tumble")),
    ("colorwipe", "🖌", "سڕینەوەی ڕەنگ", "Color wipe", "مسح لوني", dict(f="obj_gems", tc="white", bc="black", sh="pill", st="shadow", an="huewipe")),
    ("neonsign",  "🌃", "تابلۆی نیۆن", "Neon sign", "لافتة نيون", dict(tc="white", bc="hotpink", sh="neon", st="neon", an="flicker")),
    ("goldcoin",  "🪙", "دراوی زێڕ", "Gold coin", "عملة ذهبية", dict(tc="goldg", bc="black", sh="pill", st="3d", an="spin3d")),
    ("firebrand", "🔥", "ئاگر", "Fire brand", "نار", dict(tc="fire", bc="black", sh="none", st="outline", an="fire")),
    ("icecube",   "🧊", "بەستەڵەک", "Ice cube", "مكعب جليد", dict(tc="ice", bc="navy", sh="octagon", st="glow", an="shimmer")),
    ("candypop",  "🍬", "شیرینی", "Candy pop", "حلوى", dict(tc="white", bc="candy", sh="pill", st="shadow", an="pop")),
    ("bouncy",    "🏀", "تۆپی هەڵبەز", "Bouncy ball", "كرة نطاطة", dict(tc="white", bc="red", sh="rounded", st="shadow", an="boing")),
    ("cyber",     "🤖", "سایبەر", "Cyber", "سايبر", dict(tc="toxic", bc="black", sh="rect", st="glow", an="rgbsplit")),
    ("crt",       "📟", "شاشەی کۆن", "Old CRT", "شاشة قديمة", dict(tc="green", bc="black", sh="rect", st="glow", an="scanline")),
    ("orbit",     "🪐", "گەردوون", "Galaxy orbit", "مدار المجرة", dict(tc="white", bc="galaxy", sh="pill", st="neon", an="orbit")),
    ("party",     "🎉", "ئاهەنگ", "Party", "حفلة", dict(tc="yellow", bc="purple", sh="card", st="sticker", an="confetti")),
    ("festival",  "🎆", "ئاگرباز", "Festival", "مهرجان", dict(tc="goldg", bc="midnight", sh="pill", st="glow", an="firework")),
    ("cardflip",  "🃏", "کارتی ٣ڕەهەند", "3D card", "بطاقة ثلاثية", dict(tc="white", bc="royal", sh="card", st="3d", an="tilt3d")),
    ("toy",       "🪀", "یاری", "Wobble toy", "لعبة", dict(tc="white", bc="sky", sh="rounded", st="shadow", an="wobble")),
    ("spot",      "🔦", "سپۆتڵایت", "Spotlight", "كشاف", dict(tc="white", bc="black", sh="rect", st="plain", an="spotlight")),
    ("pixelart",  "👾", "پیکسێل", "Pixel art", "بكسل", dict(tc="lime", bc="black", sh="rect", st="retro", an="pixelate")),
    ("ghost",     "👻", "ڕۆح", "Ghost echo", "شبح", dict(tc="lavender", bc="midnight", sh="pill", st="glow", an="echo")),
    ("sunny",     "☀️", "خۆر", "Sundial", "شمس", dict(tc="yellow", bc="sunset", sh="rounded", st="shadow", an="sundial")),
    ("slideshow", "🛝", "خلیسکان", "Slide in", "انزلاق", dict(tc="white", bc="ocean", sh="ticket", st="shadow", an="slide")),
    ("rainspin",  "🌈", "ڕەنگاوڕەنگ", "Rainbow spin", "قوس قزح", dict(tc="rainbow", bc="white", sh="none", st="sticker", an="spin3d")),
    ("royalgold", "👑", "شاهانە", "Royal gold", "ذهب ملكي", dict(tc="goldg", bc="royal", sh="ribbon", st="3d", an="shimmer")),
    ("lava",      "🌋", "لاڤا", "Lava", "حمم", dict(tc="lava", bc="black", sh="octagon", st="glow", an="glowpulse")),
    ("minty",     "🍃", "نەعنا", "Minty wave", "نعناع", dict(tc="white", bc="mint", sh="pill", st="outline", an="wave")),
    ("bubblegum", "🫧", "بلقە", "Bubblegum", "علكة", dict(tc="white", bc="pink", sh="pill", st="outline", an="bubbles")),
    ("snowglobe", "☃️", "بەفر", "Snow globe", "كرة ثلج", dict(tc="white", bc="midnight", sh="rounded", st="shadow", an="snow")),
]

AL_L = {
    "ku": {
        "b_lt": "🔠 پیتی ئیمۆجی",
        "b_emo_al": "🔠 هەموو پیت و هێماکان",
        "lt_ask": "✏️ <b>پیتی نموونە بنێرە</b>\n\nتا ٦ پیت، ژمارە یان هێما (نموونە: <code>Ab12!?</code>). ئەمە تەنیا بۆ پێشبینینە، پاکێجەکە هەموو پیتەکان دەگرێت.",
        "lt_cap": "🔠 <b>{sample}</b>\n🔤 {font}  ·  {kind}\n📦 {n} ئیمۆجی لە یەک پاکێج{warn}\n<i>A–Z · a–z · 0–9 · !?@# …</i>\n\n<i>👈 👉 بگۆڕە، پاشان 🚀 بکێشە</i>",
        "b_lt_make": "🚀 دروستکردنی هەموو پیتەکان", "b_lt_txt": "✏️ پیتی نموونە",
        "lt_working": "⏳ <b>دروستکردنی پیتەکان...</b>\nتا ٤٠ چرکە دەخایەنێت.",
        "lt_progress": "📦 <b>{done}/{total}</b> ئیمۆجی زیادکرا.{wait}\n\nبۆ تەواوکردن دوگمەکە بکێشە 👇",
        "lt_wait": "\n⏳ تێلیگرام داوای {s} چرکە چاوەڕوانی کرد.",
        "b_lt_cont": "➡️ بەردەوامبوون ({done}/{total})",
        "lt_done": "✅ <b>پاکێجی پیتەکان ئامادەیە!</b>\n\n📦 {n} ئیمۆجی لە یەک پاکێج\n👇 دوگمەکە بکێشە و زیادی بکە.\n\n✨ ئەمەش هەموو پیتەکانە:",
        "lt_done_plain": "✅ <b>پاکێجی پیتەکان ئامادەیە!</b>\n\n📦 {n} ئیمۆجی لە یەک پاکێج\n👇 دوگمەکە بکێشە و زیادی بکە.",
        "lt_flood": "⏳ تێلیگرام ئێستا داوای چاوەڕوانی دەکات. {s} چرکەی تر دووبارە 🚀 بکێشە.",
        "lt_none": "⌛ هیچ پاکێجێکی ناتەواو نییە، دووبارە 🚀 بکێشە.",
        "al_skip": "ℹ️ ئەم هێمایانە لەم فۆنتەدا نین و بەجێهێڵران: {chars}",
        "al_font": "ℹ️ فۆنتی هەڵبژێردراو پیتی ئینگلیزی نییە، فۆنتێکی دیکە بەکارهات.",
        "al_fail": "⚠️ نەتوانرا پیتەکان دروست بکرێن، دووبارە هەوڵ بدەرەوە.",
    },
    "en": {
        "b_lt": "🔠 Letter Emoji",
        "b_emo_al": "🔠 All letters & symbols",
        "lt_ask": "✏️ <b>Send a sample</b>\n\nUp to 6 letters, digits or symbols (example: <code>Ab12!?</code>). It is only for the preview, the pack always contains every character.",
        "lt_cap": "🔠 <b>{sample}</b>\n🔤 {font}  ·  {kind}\n📦 {n} emoji in ONE pack{warn}\n<i>A–Z · a–z · 0–9 · !?@# …</i>\n\n<i>Change with 👈 👉, then press 🚀</i>",
        "b_lt_make": "🚀 Create all letters", "b_lt_txt": "✏️ Sample",
        "lt_working": "⏳ <b>Creating the letters...</b>\nUp to 40 seconds.",
        "lt_progress": "📦 <b>{done}/{total}</b> emoji added.{wait}\n\nTap the button to finish 👇",
        "lt_wait": "\n⏳ Telegram asked to wait {s} seconds.",
        "b_lt_cont": "➡️ Continue ({done}/{total})",
        "lt_done": "✅ <b>Your letter pack is ready!</b>\n\n📦 {n} emoji in one pack\n👇 Tap the button to add it.\n\n✨ Here are all the characters:",
        "lt_done_plain": "✅ <b>Your letter pack is ready!</b>\n\n📦 {n} emoji in one pack\n👇 Tap the button to add it.",
        "lt_flood": "⏳ Telegram is asking to wait. Press 🚀 again in {s} seconds.",
        "lt_none": "⌛ There is no unfinished pack, press 🚀 again.",
        "al_skip": "ℹ️ These symbols do not exist in this font and were skipped: {chars}",
        "al_font": "ℹ️ The chosen font has no English letters, another font was used.",
        "al_fail": "⚠️ Could not create the letters, please try again.",
    },
    "ar": {
        "b_lt": "🔠 إيموجي الحروف",
        "b_emo_al": "🔠 كل الحروف والرموز",
        "lt_ask": "✏️ <b>أرسل عيّنة</b>\n\nحتى 6 حروف أو أرقام أو رموز (مثال: <code>Ab12!?</code>). للمعاينة فقط، والحزمة تحتوي كل الرموز.",
        "lt_cap": "🔠 <b>{sample}</b>\n🔤 {font}  ·  {kind}\n📦 {n} إيموجي في حزمة واحدة{warn}\n<i>A–Z · a–z · 0–9 · !?@# …</i>\n\n<i>غيّر بـ 👈 👉 ثم اضغط 🚀</i>",
        "b_lt_make": "🚀 إنشاء كل الحروف", "b_lt_txt": "✏️ عيّنة",
        "lt_working": "⏳ <b>جارٍ إنشاء الحروف...</b>\nحتى 40 ثانية.",
        "lt_progress": "📦 <b>{done}/{total}</b> إيموجي أُضيفت.{wait}\n\nاضغط الزر للإكمال 👇",
        "lt_wait": "\n⏳ طلب تيليجرام الانتظار {s} ثانية.",
        "b_lt_cont": "➡️ متابعة ({done}/{total})",
        "lt_done": "✅ <b>حزمة الحروف جاهزة!</b>\n\n📦 {n} إيموجي في حزمة واحدة\n👇 اضغط الزر لإضافتها.\n\n✨ هذه كل الرموز:",
        "lt_done_plain": "✅ <b>حزمة الحروف جاهزة!</b>\n\n📦 {n} إيموجي في حزمة واحدة\n👇 اضغط الزر لإضافتها.",
        "lt_flood": "⏳ تيليجرام يطلب الانتظار. اضغط 🚀 مجددًا بعد {s} ثانية.",
        "lt_none": "⌛ لا توجد حزمة غير مكتملة، اضغط 🚀 مجددًا.",
        "al_skip": "ℹ️ هذه الرموز غير موجودة في الخط وتم تخطيها: {chars}",
        "al_font": "ℹ️ الخط المختار لا يحتوي على حروف إنجليزية، تم استخدام خط آخر.",
        "al_fail": "⚠️ تعذّر إنشاء الحروف، حاول مجددًا.",
    },
}
AL_L2 = {
    "ku": {"lt_live": "⏳ <b>{done}/{total}</b> ئیمۆجی ئامادە بوو\n{bar}\n\n<i>هیچ دوگمەیەک مەکێشە، خۆکارانە تەواو دەبێت</i>",
           "lt_working": "⏳ <b>دروستکردنی پیتەکان...</b>\nخۆکارانە تەواو دەبێت، چاوەڕێ بکە."},
    "en": {"lt_live": "⏳ <b>{done}/{total}</b> emoji ready\n{bar}\n\n<i>No button needed, it finishes by itself</i>",
           "lt_working": "⏳ <b>Creating the letters...</b>\nIt finishes by itself, just wait."},
    "ar": {"lt_live": "⏳ <b>{done}/{total}</b> إيموجي جاهزة\n{bar}\n\n<i>لا حاجة لأي زر، ينتهي تلقائيًا</i>",
           "lt_working": "⏳ <b>جارٍ إنشاء الحروف...</b>\nينتهي تلقائيًا، انتظر قليلًا."},
}
for _lg, _d in AL_L.items():
    _d.update(AL_L2[_lg])
    L.setdefault(_lg, {}).update(_d)


def _al_sync(st: dict, raw: bytes, engine: str, ch: str, ref: str) -> tuple:
    d = {k: (int(st[k]) if k in ("tc", "bc", "sh", "st", "an") else st[k]) for k in ("f", "tc", "bc", "sh", "st", "an")}
    d.update(g="en", text=ch, ref=ref)
    sc = emo_build_scene(d, raw, engine)
    return sc, emo_frames(sc, AL_FRAMES)


async def _al_font(st: dict) -> tuple:
    """(font bytes, note) — the chosen font if it can draw Latin letters, otherwise an English font that can."""
    raw = await emo_font_bytes(st["f"])
    if raw is not None:
        try:
            if not await asyncio.to_thread(emo_missing, raw, "AZaz09"):
                return raw, ""
        except Exception:                                                # noqa: BLE001
            pass
    raw, _n = await emo_pick_font({"t": "AZaz09", "f": st["f"], "g": "en"})
    return raw, "al_font"


async def _al_chars(raw: bytes) -> tuple:
    """(characters this font can draw, in pack order · the missing ones)."""
    allc = "".join(s[2] for s in AL_SETS)
    miss = set(await asyncio.to_thread(emo_missing, raw, allc))
    return "".join(c for c in allc if c not in miss), "".join(c for c in allc if c in miss)


def _al_snap(st: dict) -> dict:
    return {k: (int(st[k]) if k in ("tc", "bc", "sh", "st", "an") else st[k]) for k in ("f", "tc", "bc", "sh", "st", "an")}


def lt_new_state(old: dict | None = None, text_st: dict | None = None) -> dict:
    """A fresh letters design (random template), optionally carrying the colours of the text studio."""
    en = EMO_FONT_GROUPS["en"]
    st = {"al": 1, "t": (old or {}).get("t") or AL_SAMPLE, "g": "en", "f": en[0], "pb": (old or {}).get("pb", 0)}
    if text_st:
        for k in ("tc", "bc", "sh", "st", "an", "pb"):
            st[k] = text_st[k]
        if text_st.get("f") in en:
            st["f"] = text_st["f"]
    else:
        tp = (AL_TEMPLATES[0] if random.random() < 0.4 else random.choice(AL_TEMPLATES))[5]
        _emo_apply_tpl(st, tp)
        if "f" not in tp:
            st["f"] = random.choice(en[:12])
    return st


async def lt_render_view(st: dict, lang: str) -> tuple:
    """Preview = the sample characters side by side, each as its own emoji (exactly what the pack will contain)."""
    if not _PIL_OK:
        raise EmoError("pil")
    raw, note = await _al_font(st)
    ref, _miss = await _al_chars(raw)
    sample = "".join(c for c in emo_clean(st["t"]) if not c.isspace())[:6]
    chars = [c for c in sample if c in ref] or [c for c in AL_SAMPLE if c in ref][:4] or list("Ab")
    engine = text_engine()

    def build():
        items = [_al_sync(st, raw, engine, ch, ref) for ch in chars]
        n, W = len(items[0][1]), 100 * len(chars)
        frames = []
        for i in range(n):
            strip = _PI.new("RGBA", (W, 100), (0, 0, 0, 0))
            for j, (_sc, fr) in enumerate(items):
                strip.paste(fr[i], (j * 100, 0))
            frames.append(strip)
        return {"W": W, "H": 100, "N": len(chars), "an": items[0][0]["an"]}, frames
    sc, frames = await asyncio.to_thread(build)
    blob, kind, w, h = await emo_preview(frames, sc, int(st.get("pb", 0)))
    animated = len(frames) > 1 and bool(ffmpeg_path())
    return blob, kind, w, h, _lt_caption(st, len(ref), note, animated, sc["an"], lang), _emo_kb(st, lang)


def _lt_caption(st: dict, n: int, note: str, animated: bool, an: str, lang: str) -> str:
    warn = ""
    if note:
        warn += "\n" + tx(lang, note)
    if an != "none" and not ffmpeg_path():
        warn += tx(lang, "emo_w_noff")
    return pe_text(tx(lang, "lt_cap", sample=esc(emo_clean(st["t"])[:6]), font=esc(EMO_FONT_INFO.get(st["f"], ("?",))[0]), n=n,
                      kind=tx(lang, "emo_kind_anim" if animated else "emo_kind_static"), warn=warn))


async def lt_entry(cb: CB) -> None:
    await cb.answer()
    st = lt_new_state(await emo_get(cb.uid, True))
    await emo_send_new(cb.ctx, cb.q.message.chat_id, cb.uid, cb.lang, st)


async def lt_from_text(cb: CB, text_st: dict) -> None:
    """Button inside the text studio: continue as a letters design with the same colours/shape/motion."""
    await cb.answer("⏳")
    st = lt_new_state(await emo_get(cb.uid, True), text_st)
    await emo_send_new(cb.ctx, cb.q.message.chat_id, cb.uid, cb.lang, st)


async def lt_on_text(update: Update, ctx, lang: str) -> None:
    msg, uid = update.effective_message, update.effective_user.id
    if not await gate_message(update, ctx, uid, lang):
        return
    sample = "".join(c for c in emo_clean(msg.text or "") if not c.isspace())[:6]
    if not sample or (msg.text or "").startswith("/"):
        return await msg.reply_text(tx(lang, "lt_ask"), reply_markup=ForceReply(selective=True))
    st = await emo_get(uid, True) or lt_new_state()
    st["t"] = sample
    await emo_send_new(ctx, msg.chat_id, uid, lang, st)


class _AlWait(Exception):
    def __init__(self, secs: int):
        super().__init__(secs)
        self.secs = secs


async def _al_call(t0: float, fn):
    """One Telegram call. Flood control (RetryAfter): sleep when the budget allows, otherwise stop cleanly."""
    for _ in range(4):
        try:
            return await fn()
        except RetryAfter as e:
            ra = e.retry_after
            ra = ra.total_seconds() if hasattr(ra, "total_seconds") else float(ra)
            if ra + 2 < deadline_left(t0) - 6:
                await asyncio.sleep(ra + 1)
                continue
            raise _AlWait(int(ra) + 1) from e
    raise _AlWait(15)


def _al_icon(ch: str) -> str:
    return "🔠" if ch in AL_UP else "🔡" if ch in AL_LO else "🔢"


_SELF_URL = ""                                                           # https://<this deployment>/<webhook path>, learnt from the last webhook call
AL_FRAMES = 36                                                           # frames of one letter loop


def _al_bar(done: int, total: int, n: int = 14) -> str:
    k = int(round(n * done / max(1, total)))
    return "▰" * k + "▱" * (n - k)


async def _lt_chain(uid: int, state: dict) -> bool:
    """Hand the rest of the work to a FRESH invocation of this very function (own 60 s), without any button press.
    True once that invocation confirmed (in the database) that it started."""
    if not _SELF_URL or not TOKEN:
        return False
    rid = secrets.token_hex(5)
    state["rid"] = rid
    await db_put(f"emoal/{uid}", state)
    await db_del(f"emoack/{uid}")
    sig = hmac.new(TOKEN.encode(), f"{uid}:{rid}".encode(), hashlib.sha256).hexdigest()
    hdr = {"x-telegram-bot-api-secret-token": WEBHOOK_SECRET} if WEBHOOK_SECRET else {}
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(10.0, read=1.2)) as c:
            await c.post(_SELF_URL, json={"_jt_chain": 1, "uid": uid, "rid": rid, "sig": sig}, headers=hdr)
    except (httpx.ReadTimeout, httpx.WriteTimeout):
        pass                                                             # expected: the other invocation keeps running
    except Exception as e:                                               # noqa: BLE001
        log.info("lt chain post: %r", e)
    for _ in range(9):
        if await db_get(f"emoack/{uid}") == rid:
            return True
        await asyncio.sleep(0.7)
    return False


async def alchain_run(body: dict) -> dict:
    """Entry of a chained invocation (called from the webhook)."""
    uid, rid, sig = body.get("uid"), body.get("rid"), body.get("sig")
    if not (isinstance(uid, int) and isinstance(rid, str) and isinstance(sig, str) and TOKEN):
        return {"ok": False}
    good = hmac.new(TOKEN.encode(), f"{uid}:{rid}".encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(good, sig):
        return {"ok": False}
    async with new_client() as client:
        token = _http_ctx.set(client)
        try:
            ptb = await get_ptb()
            await load_cfg()
            state = await db_get(f"emoal/{uid}")
            if not (isinstance(state, dict) and state.get("rid") == rid):
                return {"ok": False}
            state.pop("rid", None)
            await db_put(f"emoal/{uid}", state)
            await db_put(f"emoack/{uid}", rid)
            await _lt_run(ptb.bot, uid, state)
        except Exception as e:                                           # noqa: BLE001
            log.error("alchain: %s", traceback.format_exc())
            try:
                await report_error(_BotOnly((await get_ptb()).bot), e, "alchain")
            except Exception:                                            # noqa: BLE001
                pass
        finally:
            _http_ctx.reset(token)
    return {"ok": True}


async def lt_make(cb: CB, st: dict) -> None:
    """🚀 start a NEW letters pack from the current design (it finishes by itself, no further button needed)."""
    uid, lang = cb.uid, cb.lang
    if not (is_vip(uid) or is_admin(uid)):
        day = datetime.now(timezone.utc).strftime("%Y%m%d")
        used = await db_get(f"emocnt/{uid}/{day}", 0)
        if isinstance(used, int) and used >= EMO_DAILY_FREE:
            return await cb.answer(plain(cb.t("emo_limit", n=EMO_DAILY_FREE)), True)
    last = await db_get(f"emolock/{uid}")
    if isinstance(last, (int, float)) and time.time() - last < 70:
        return await cb.answer(plain(cb.t("emo_busy")), True)
    await cb.answer("⏳")
    chat = cb.q.message.chat_id
    state = {"name": None, "hx": secrets.token_hex(3), "snap": _al_snap(st), "ts": int(time.time()), "chat": chat,
             "lang": lang, "hops": 0, "mid": None}
    try:
        await cb.q.message.edit_caption(caption=pe_text(cb.t("lt_working")), parse_mode=ParseMode.HTML)
    except TelegramError:
        pass
    try:
        prog = await cb.ctx.bot.send_message(chat, tx(lang, "lt_live", done=0, total=len(AL_UP + AL_LO + AL_NS), bar=_al_bar(0, 1)))
        state["mid"] = prog.message_id
    except TelegramError:
        pass
    try:
        await _lt_run(cb.ctx.bot, uid, state)
    finally:
        try:
            await emo_refresh_caption(cb, st)
        except Exception:                                                # noqa: BLE001
            pass


async def lt_cont(cb: CB) -> None:
    """➡️ fallback button: carry on with the unfinished pack (only shown if the automatic hand-over failed)."""
    last = await db_get(f"emolock/{cb.uid}")
    if isinstance(last, (int, float)) and time.time() - last < 25:
        return await cb.answer(plain(cb.t("emo_busy")), True)
    state = await db_get(f"emoal/{cb.uid}")
    if not (isinstance(state, dict) and state.get("name") and isinstance(state.get("snap"), dict)):
        return await cb.answer(plain(cb.t("lt_none")), True)
    await cb.answer("⏳")
    state.update(chat=cb.q.message.chat_id, mid=cb.q.message.message_id, lang=cb.lang, delay=0)
    await _lt_run(cb.ctx.bot, cb.uid, state)


async def _lt_run(bot, uid: int, state: dict) -> None:
    """Render → upload every character of the pack, in order. Runs until the time budget is nearly used, then hands over to a
    fresh invocation by itself (`_lt_chain`); flood control (RetryAfter) is waited out or carried over."""
    lang, chat, snap = state.get("lang", "ku"), state["chat"], state["snap"]
    t0 = time.monotonic()
    ctx = _BotOnly(bot)
    chained, prog = False, {"t": 0.0}
    await db_put(f"emolock/{uid}", time.time())

    async def show(done: int, total: int, force: bool = False) -> None:
        now = time.monotonic()
        if not state.get("mid") or (not force and now - prog["t"] < 2.5):
            return
        prog["t"] = now
        await db_put(f"emolock/{uid}", time.time())
        try:
            await bot.edit_message_text(tx(lang, "lt_live", done=done, total=total, bar=_al_bar(done, total)), chat_id=chat,
                                        message_id=state["mid"], parse_mode=ParseMode.HTML)
        except TelegramError:
            pass
    try:
        if state.get("delay"):
            await asyncio.sleep(min(float(state.pop("delay") or 0), 38.0))
        state["delay"] = 0
        raw, note = await _al_font(snap)
        chars, missing = await _al_chars(raw)
        total = len(chars)
        if state["name"] is None and note:
            await bot.send_message(chat, tx(lang, note))
        engine = text_engine()
        pos = 0
        if state["name"]:
            ss = await bot.get_sticker_set(state["name"])
            pos = len(ss.stickers)
        await show(pos, total, True)
        sem, tasks = asyncio.Semaphore(3), {}

        async def one(ch: str):
            async with sem:
                sc, frames = await asyncio.to_thread(_al_sync, snap, raw, engine, ch, chars)
                blobs, fmt = await emo_encode(frames, sc)
                return blobs[0], fmt

        def ensure(upto: int) -> None:
            for j in range(pos, min(total, upto)):
                if j not in tasks:
                    tasks[j] = asyncio.ensure_future(one(chars[j]))
        from telegram import InputSticker                                # type: ignore

        def mk(ch: str, b: bytes, fmt: str):
            f = io.BytesIO(b)
            f.name = "e.webm" if fmt == "video" else "e.png"
            try:
                return InputSticker(sticker=f, emoji_list=[_al_icon(ch)], format=fmt)
            except TypeError:
                return InputSticker(sticker=f, emoji_list=[_al_icon(ch)])
        wait = 0
        try:
            if state["name"] is None and total:
                first = min(50, total)
                ensure(first)
                await asyncio.wait(list(tasks.values()), timeout=max(4.0, deadline_left(t0) - 22))
                k = 0
                while k < first and tasks[k].done():
                    tasks[k].result()                                    # surfaces EmoError / render problems
                    k += 1
                if k >= 4:
                    items = [mk(chars[j], *tasks[j].result()) for j in range(k)]
                    fmt = tasks[0].result()[1]
                    name = f"a{uid}_{state['hx']}_by_{BOT_USERNAME}"
                    try:
                        await _al_call(t0, lambda: bot.create_new_sticker_set(
                            user_id=uid, name=name, title=f"Created in @{EMO_CREDIT}", stickers=items, sticker_type="custom_emoji", **_UP))
                    except TypeError:
                        await _al_call(t0, lambda: bot.create_new_sticker_set(
                            user_id=uid, name=name, title=f"Created in @{EMO_CREDIT}", stickers=items, sticker_type="custom_emoji",
                            sticker_format=fmt, **_UP))
                    state["name"], pos = name, k
                    for j in range(k):
                        tasks.pop(j, None)
                    await db_incr(f"emocnt/{uid}/{datetime.now(timezone.utc).strftime('%Y%m%d')}")
                    await db_put(f"emoal/{uid}", state)
                    await show(pos, total, True)
            while state["name"] and pos < total:
                if deadline_left(t0) < 10:
                    break
                ensure(pos + 14)
                done_, _p = await asyncio.wait({tasks[pos]}, timeout=max(1.0, deadline_left(t0) - 9))
                if not done_:
                    break
                blob, fmt = tasks[pos].result()
                await _al_call(t0, lambda: bot.add_sticker_to_set(user_id=uid, name=state["name"], sticker=mk(chars[pos], blob, fmt), **_UP))
                tasks.pop(pos, None)
                pos += 1
                await show(pos, total)
        except _AlWait as w:
            wait = w.secs
        finally:
            for t_ in tasks.values():
                if not t_.done():
                    t_.cancel()
        if pos < total:                                                  # time is up → carry on in a fresh invocation, automatically
            state["hops"] = int(state.get("hops", 0)) + 1
            state["delay"] = wait
            await show(pos, total, True)
            if state["hops"] <= 10 and await _lt_chain(uid, state):
                chained = True
                return
            state["delay"] = 0
            await db_put(f"emoal/{uid}", state)
            if state["name"] is None:
                return await bot.send_message(chat, tx(lang, "lt_flood", s=wait or 20))
            kb = Kb([[Btn(tx(lang, "b_lt_cont", done=pos, total=total), callback_data="lt_cont")]])
            return await bot.send_message(
                chat, tx(lang, "lt_progress", done=pos, total=total, wait=tx(lang, "lt_wait", s=wait) if wait else ""), reply_markup=kb)
        # ── finished: ONE pack with every character
        hx = state["hx"]
        label = "🔠 A–Z a–z 0–9"
        await db_put(f"emopacks/{uid}/{hx}", {"name": state["name"], "title": f"Created in @{EMO_CREDIT}", "label": label,
                                              "n": len(chars), "ts": int(time.time())})
        await db_del(f"emoal/{uid}")
        if state.get("mid"):
            try:
                await bot.delete_message(chat, state["mid"])
            except TelegramError:
                pass
        kb = Kb([[Btn("➕ " + label, url=_emo_pack_url(state["name"]))], [Btn(tx(lang, "b_emo_my"), callback_data="emo_my")]])
        ids = []
        try:
            ss = await bot.get_sticker_set(state["name"])
            ids = [s_.custom_emoji_id for s_ in ss.stickers if s_.custom_emoji_id]
        except TelegramError as e:
            log.info("lt get_sticker_set: %s", e)
        shown = False
        if len(ids) == len(chars):
            try:
                await bot.send_message(chat, tx(lang, "lt_done", n=len(chars)), reply_markup=kb)
                for _k, title, cs in AL_SETS:
                    em = [f'<tg-emoji emoji-id="{ids[chars.index(c)]}">🔤</tg-emoji>' for c in cs if c in chars]
                    per = 8
                    body = "\n".join("".join(em[i:i + per]) for i in range(0, len(em), per))
                    if body:
                        await bot.send_message(chat, f"<b>{esc(title)}</b>\n{body}")
                shown = True
            except TelegramError as e:
                log.info("lt send: %s", e)
        if not shown:
            await bot.send_message(chat, tx(lang, "lt_done_plain", n=len(chars)), reply_markup=kb)
        if missing:
            await bot.send_message(chat, tx(lang, "al_skip", chars=esc(" ".join(missing))))
    except EmoError as e:
        await bot.send_message(chat, _emo_err_text(e, lang))
    except Exception as e:                                               # noqa: BLE001
        await report_error(ctx, e, "lt_run")
        await bot.send_message(chat, tx(lang, "al_fail"))
    finally:
        if not chained:
            await db_del(f"emolock/{uid}")


# ══════════════════════════════════════════════════════════════════════════════
# 9h · YOUTUBE   (v34)
#   link → quality buttons (with sizes) → ≤ 49 MB straight upload
#                                      → bigger: playable parts (≤ 46 MB each, cut with ffmpeg) sent one after another,
#                                        the rest handed to a fresh invocation by itself (like the letters pack)
#   extractors (owner side):  yt-dlp (add `yt-dlp` to requirements.txt, optional env YT_COOKIES / YT_PROXY)
#                             and/or a cobalt-compatible API (env COBALT_API [+ COBALT_KEY])
# ══════════════════════════════════════════════════════════════════════════════
YT_QUAL = (1080, 720, 480, 360, 240, 144)
YT_PART_BYTES = 46_000_000
YT_UA = ("Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) "
         "Chrome/124.0.0.0 Mobile Safari/537.36")
_YT_RE = re.compile(
    r"(?<![\w])(?:https?://)?(?:(?:www|m|music)\.)?"
    r"(?:youtube\.com/(?:watch\?(?:[^\s]*?&)?v=|shorts/|live/|embed/|v/)|youtu\.be/)([A-Za-z0-9_-]{11})", re.I)
_YT_X: dict = {}                                                          # vid → (time, extracted info)

YT_L = {
    "ku": {
        "yt_off": "⚠️ دابەزاندنی YouTube ئێستا ناچالاکە.",
        "yt_noapi": "⚠️ دابەزاندنی YouTube ئامادە نەکراوە. خاوەنی بۆت دەبێت <code>yt-dlp</code> بخاتە requirements.txt یان <code>COBALT_API</code> دابنێت.",
        "yt_bad": "❌ <b>نەتوانرا ڤیدیۆکە بخوێنرێتەوە</b>\nلینکەکە بپشکنە (ڤیدیۆی تایبەت یان تەمەن-سنووردار ناکرێت) و دووبارە هەوڵبدەرەوە.",
        "yt_card": "▶️ <b>{title}</b>\n👤 {by}{dur}\n\n👇 کوالیتییەک هەڵبژێرە:{note}",
        "yt_note": "\n\n<i>📦 = گەورەتر لە ٥٠MB، بە چەند پارچەیەکی کارپێکراو دەنێردرێت (هەر پارچەیەک ≤ ٤٦MB).</i>",
        "yt_working": "⏳ <b>ئامادەکردنی ڤیدیۆ...</b>\nتکایە چاوەڕێ بکە.",
        "yt_part": "📦 <b>پارچە {k}</b> لە نزیکەی {n}\n{bar}\n<i>خۆکارانە درێژە دەدات، هیچ دوگمەیەک مەکێشە.</i>",
        "yt_done": "✅ <b>تەواو بوو!</b>\n{k} پارچە نێردرا.",
        "yt_fail": "❌ <b>دابەزاندن سەرکەوتوو نەبوو</b>\nکوالیتییەکی نزمتر هەڵبژێرە یان دواتر هەوڵبدەرەوە.",
        "yt_part_cap": "{title}\n📦 پارچە {k}/{n}",
        "yt_toolong": "⚠️ ئەم ڤیدیۆیە لە سنووری ڕێگەپێدراو ({mb} MB) درێژترە.",
        "b_yt_audio": "🎵 دەنگ", "yt_cont": "➡️ بەردەوامبوون",
        "ig_bad": "❌ <b>نەتوانرا پۆستەکە بخوێنرێتەوە</b>\nلینکەکە بپشکنە (هەژماری تایبەت ناکرێت) و دووبارە هەوڵبدەرەوە.",
        "ig_fail": "❌ <b>دابەزاندن سەرکەوتوو نەبوو</b>\nدوای چەند چرکەیەک دووبارە هەوڵبدەرەوە.",
    },
    "en": {
        "yt_off": "⚠️ YouTube downloads are turned off right now.",
        "yt_noapi": "⚠️ YouTube is not set up. The bot owner must add <code>yt-dlp</code> to requirements.txt or set <code>COBALT_API</code>.",
        "yt_bad": "❌ <b>Could not read this video</b>\nCheck the link (private or age-restricted videos are not possible) and try again.",
        "yt_card": "▶️ <b>{title}</b>\n👤 {by}{dur}\n\n👇 Choose a quality:{note}",
        "yt_note": "\n\n<i>📦 = bigger than 50 MB, sent as several playable parts (each ≤ 46 MB).</i>",
        "yt_working": "⏳ <b>Preparing the video...</b>\nPlease wait.",
        "yt_part": "📦 <b>Part {k}</b> of about {n}\n{bar}\n<i>It continues by itself, don't press anything.</i>",
        "yt_done": "✅ <b>Done!</b>\n{k} parts sent.",
        "yt_fail": "❌ <b>Download failed</b>\nChoose a lower quality or try again later.",
        "yt_part_cap": "{title}\n📦 Part {k}/{n}",
        "yt_toolong": "⚠️ This video is longer than the allowed limit ({mb} MB).",
        "b_yt_audio": "🎵 Audio", "yt_cont": "➡️ Continue",
        "ig_bad": "❌ <b>Could not read this post</b>\nCheck the link (private accounts are not possible) and try again.",
        "ig_fail": "❌ <b>Download failed</b>\nTry again in a few seconds.",
    },
    "ar": {
        "yt_off": "⚠️ تحميل يوتيوب متوقف حاليًا.",
        "yt_noapi": "⚠️ تحميل يوتيوب غير مُعدّ. على مالك البوت إضافة <code>yt-dlp</code> إلى requirements.txt أو ضبط <code>COBALT_API</code>.",
        "yt_bad": "❌ <b>تعذّرت قراءة هذا الفيديو</b>\nتحقق من الرابط (الفيديوهات الخاصة أو المقيّدة بالعمر غير مدعومة) وحاول مجددًا.",
        "yt_card": "▶️ <b>{title}</b>\n👤 {by}{dur}\n\n👇 اختر الجودة:{note}",
        "yt_note": "\n\n<i>📦 = أكبر من 50 ميغابايت، يُرسل على عدة أجزاء قابلة للتشغيل (كل جزء ≤ 46 ميغابايت).</i>",
        "yt_working": "⏳ <b>جارٍ تجهيز الفيديو...</b>\nيرجى الانتظار.",
        "yt_part": "📦 <b>الجزء {k}</b> من حوالي {n}\n{bar}\n<i>يتابع تلقائيًا، لا تضغط أي زر.</i>",
        "yt_done": "✅ <b>تم!</b>\nأُرسل {k} جزء.",
        "yt_fail": "❌ <b>فشل التحميل</b>\nاختر جودة أقل أو حاول لاحقًا.",
        "yt_part_cap": "{title}\n📦 الجزء {k}/{n}",
        "yt_toolong": "⚠️ هذا الفيديو أطول من الحد المسموح ({mb} MB).",
        "b_yt_audio": "🎵 صوت", "yt_cont": "➡️ متابعة",
        "ig_bad": "❌ <b>تعذّرت قراءة هذا المنشور</b>\nتحقق من الرابط (الحسابات الخاصة غير مدعومة) وحاول مجددًا.",
        "ig_fail": "❌ <b>فشل التحميل</b>\nحاول مجددًا بعد بضع ثوانٍ.",
    },
}
for _lg, _d in YT_L.items():
    L.setdefault(_lg, {}).update(_d)


def extract_yt(text: str) -> str | None:
    m = _YT_RE.search(text or "")
    return m.group(1) if m else None


def yt_url(vid: str) -> str:
    return f"https://www.youtube.com/watch?v={vid}"


def _fmt_mb(n: int) -> str:
    return f"{n / 1_000_000:.0f}MB" if n >= 10_000_000 else f"{n / 1_000_000:.1f}MB"


def _fmt_dur(s: int) -> str:
    s = int(s or 0)
    if s <= 0:
        return ""
    h, r = divmod(s, 3600)
    m, sec = divmod(r, 60)
    return f"  ·  ⏱ {h}:{m:02d}:{sec:02d}" if h else f"  ·  ⏱ {m}:{sec:02d}"


# ── extractors ────────────────────────────────────────────────────────────────
_YT_ERR: dict = {}                                                        # vid → [why each extractor failed] (shown to the owner)


def _yt_note(vid: str, msg: str) -> None:
    _YT_ERR.setdefault(vid, []).append(str(msg)[:220])
    log.info("yt[%s] %s", vid, str(msg)[:220])


def _pick_fmts(prog: dict, vonly: dict, aud) -> dict:
    """{height: {"v","a","size"}} — playable mp4 (H.264 + AAC) only: progressive when it is as good, else video-only + audio (merged by ffmpeg)."""
    fm = {}
    for h in YT_QUAL:
        if h in prog:
            fm[h] = {"v": prog[h]["url"], "a": None, "size": prog[h]["size"]}
        if h in vonly and aud and (h not in fm or prog.get(h, {}).get("tbr", 0) < vonly[h]["tbr"] * 0.7):
            vs, as_ = vonly[h]["size"], aud["size"]
            fm[h] = {"v": vonly[h]["url"], "a": aud["url"], "size": (vs + as_) if vs and as_ else 0}
    return fm


_IT_CLIENTS = (
    {"n": "ANDROID_VR", "id": "28", "ver": "1.65.10",
     "ua": "com.google.android.apps.youtube.vr.oculus/1.65.10 (Linux; U; Android 12L; eureka-user Build/SQ3A.220605.009.A1) gzip",
     "ctx": {"clientName": "ANDROID_VR", "clientVersion": "1.65.10", "deviceMake": "Oculus", "deviceModel": "Quest 3",
             "androidSdkVersion": 32, "osName": "Android", "osVersion": "12L", "hl": "en", "gl": "US"}},
    {"n": "IOS", "id": "5", "ver": "20.10.4",
     "ua": "com.google.ios.youtube/20.10.4 (iPhone16,2; U; CPU iOS 18_3_2 like Mac OS X;)",
     "ctx": {"clientName": "IOS", "clientVersion": "20.10.4", "deviceMake": "Apple", "deviceModel": "iPhone16,2",
             "osName": "iPhone", "osVersion": "18.3.2.22D82", "hl": "en", "gl": "US"}},
)


async def _innertube(vid: str):
    """YouTube's own player API as the Android-VR / iOS app calls it — no library, one request, direct links."""
    for c in _IT_CLIENTS:
        body = {"videoId": vid, "contentCheckOk": True, "racyCheckOk": True, "context": {"client": c["ctx"]}}
        hdr = {"User-Agent": c["ua"], "X-YouTube-Client-Name": c["id"], "X-YouTube-Client-Version": c["ver"],
               "Origin": "https://www.youtube.com", "Content-Type": "application/json"}
        try:
            r = await http().post("https://www.youtube.com/youtubei/v1/player?prettyPrint=false", json=body, headers=hdr, timeout=15)
            j = r.json()
        except Exception as e:                                             # noqa: BLE001
            _yt_note(vid, f"innertube {c['n']}: {type(e).__name__} {e}")
            continue
        ps = j.get("playabilityStatus") or {}
        if ps.get("status") != "OK":
            _yt_note(vid, f"innertube {c['n']}: {ps.get('status')} {ps.get('reason', '')}")
            continue
        sd, vd = j.get("streamingData") or {}, j.get("videoDetails") or {}
        prog, vonly, aud = {}, {}, None
        for f in sd.get("formats") or []:
            mt, u = str(f.get("mimeType") or ""), f.get("url")
            h = int(f.get("height") or 0)
            if u and h and mt.startswith("video/mp4") and "mp4a" in mt:
                tb = float(f.get("bitrate") or 0)
                if h not in prog or tb > prog[h]["tbr"]:
                    prog[h] = {"url": u, "size": int(f.get("contentLength") or 0), "tbr": tb}
        for f in sd.get("adaptiveFormats") or []:
            mt, u = str(f.get("mimeType") or ""), f.get("url")
            if not u:
                continue
            tb = float(f.get("bitrate") or 0)
            if mt.startswith("video/mp4") and "avc1" in mt and f.get("height"):
                h = int(f["height"])
                if h not in vonly or tb > vonly[h]["tbr"]:
                    vonly[h] = {"url": u, "size": int(f.get("contentLength") or 0), "tbr": tb}
            elif mt.startswith("audio/mp4") and (aud is None or tb > aud["tbr"]):
                aud = {"url": u, "size": int(f.get("contentLength") or 0), "tbr": tb}
        fm = _pick_fmts(prog, vonly, aud)
        if not fm and not aud:
            _yt_note(vid, f"innertube {c['n']}: no usable links ({len(sd.get('formats') or [])}+{len(sd.get('adaptiveFormats') or [])} formats)")
            continue
        return {"title": vd.get("title") or "", "by": vd.get("author") or "", "dur": int(vd.get("lengthSeconds") or 0),
                "fmts": fm, "audio": aud, "live": bool(vd.get("isLive")), "hdr": {"User-Agent": c["ua"]}, "via": "innertube " + c["n"]}
    return None


def _ytdlp_one(url: str, client):
    import yt_dlp                                                          # type: ignore
    opts = {"quiet": True, "no_warnings": True, "skip_download": True, "noplaylist": True,
            "socket_timeout": 12, "cachedir": False, "retries": 1}
    if client:
        opts["extractor_args"] = {"youtube": {"player_client": [client]}}
    if os.environ.get("YT_PROXY"):
        opts["proxy"] = os.environ["YT_PROXY"]
    ck = os.environ.get("YT_COOKIES", "")
    if ck.strip():
        try:
            p = os.path.join(tempfile.gettempdir(), "yt_cookies.txt")
            with open(p, "w") as f:
                f.write(ck if ck.endswith("\n") else ck + "\n")
            opts["cookiefile"] = p
        except OSError:
            pass
    with yt_dlp.YoutubeDL(opts) as y:
        info = y.extract_info(url, download=False)
    if not isinstance(info, dict):
        return None
    prog, vonly, aud, hdr = {}, {}, None, {}
    for f in info.get("formats") or []:
        u, proto = f.get("url"), str(f.get("protocol") or "")
        if not u or not proto.startswith("http") or "m3u8" in proto:
            continue
        h = int(f.get("height") or 0)
        vc, ac, ext = str(f.get("vcodec") or "none"), str(f.get("acodec") or "none"), f.get("ext")
        size = int(f.get("filesize") or f.get("filesize_approx") or 0)
        tbr = float(f.get("tbr") or 0)
        row = {"url": u, "size": size, "tbr": tbr}
        if vc != "none" and ac != "none" and ext == "mp4" and h:
            if h not in prog or tbr > prog[h]["tbr"]:
                prog[h] = row
                hdr = f.get("http_headers") or hdr
        elif vc.startswith("avc1") and ac == "none" and ext == "mp4" and h:
            if h not in vonly or tbr > vonly[h]["tbr"]:
                vonly[h] = row
                hdr = f.get("http_headers") or hdr
        elif vc == "none" and ac != "none" and ext in ("m4a", "mp4"):
            if aud is None or float(f.get("abr") or tbr) > aud["tbr"]:
                aud = {"url": u, "size": size, "tbr": float(f.get("abr") or tbr)}
    fm = _pick_fmts(prog, vonly, aud)
    if not fm and not aud:
        return None
    h2 = {k: v for k, v in (hdr or {}).items() if k.lower() in ("user-agent", "accept-language")}
    return {"title": info.get("title") or "", "by": info.get("uploader") or info.get("channel") or "",
            "dur": int(info.get("duration") or 0), "fmts": fm, "audio": aud, "live": bool(info.get("is_live")),
            "hdr": h2, "via": f"yt-dlp {client or 'default'}"}


def _ytdlp_sync(vid: str):
    try:
        import yt_dlp                                                      # noqa: F401  # type: ignore
    except Exception:                                                      # noqa: BLE001
        _yt_note(vid, "yt-dlp is not installed")
        return None
    clients = [c.strip() for c in os.environ.get("YT_CLIENTS", "").split(",") if c.strip()] or ["android_vr", "tv", "ios", "mweb", None]
    t0 = time.monotonic()
    for c in clients:
        if time.monotonic() - t0 > 24:
            break
        try:
            x = _ytdlp_one(yt_url(vid), c)
            if x:
                return x
            _yt_note(vid, f"yt-dlp {c or 'default'}: no usable formats")
        except Exception as e:                                             # noqa: BLE001
            _yt_note(vid, f"yt-dlp {c or 'default'}: {str(e)[:160]}")
    return None


async def _yt_extract(vid: str):
    """innertube → yt-dlp (several clients); cached for 90 s (links are IP-bound, so same invocation only)."""
    hit = _YT_X.get(vid)
    if hit and time.time() - hit[0] < 90:
        return hit[1]
    mode = str(CFG.get("yt_api", "auto"))
    x = None
    if mode in ("auto", "innertube"):
        x = await _innertube(vid)
    if not x and mode in ("auto", "ytdlp"):
        try:
            x = await asyncio.wait_for(asyncio.to_thread(_ytdlp_sync, vid), 30)
        except Exception as e:                                             # noqa: BLE001
            _yt_note(vid, f"yt-dlp: {type(e).__name__} {e}")
    if x:
        _YT_X[vid] = (time.time(), x)
    return x


def _cobalt_cfg() -> tuple:
    raw = (str(CFG.get("cobalt_api") or "") or os.environ.get("COBALT_API", "")).strip()
    bases = [b.strip().rstrip("/") for b in raw.split(",") if b.strip()]
    key = os.environ.get("COBALT_KEY", "").strip() or str(CFG.get("cobalt_key") or "")
    return bases, key


async def _cobalt_get(vid: str, h: int, audio: bool):
    bases, key = _cobalt_cfg()
    if not bases:
        return None
    body = {"url": yt_url(vid), "videoQuality": str(h), "youtubeVideoCodec": "h264", "filenameStyle": "basic"}
    if audio:
        body.update(downloadMode="audio", audioFormat="mp3", audioBitrate="128")
    hdr = {"Accept": "application/json", "Content-Type": "application/json", "User-Agent": YT_UA}
    if key:
        hdr["Authorization"] = f"Api-Key {key}"

    async def one(base):
        try:
            r = await http().post(base + "/", json=body, headers=hdr, timeout=38)
            j = r.json()
        except Exception as e:                                             # noqa: BLE001
            log.info("cobalt %s failed: %s", base, e)
            return None
        st = j.get("status")
        if st in ("tunnel", "redirect") and j.get("url"):
            return {"v": j["url"], "a": None, "size": 0}
        if st == "picker":
            for it in j.get("picker") or []:
                if it.get("url") and it.get("type", "video") == "video":
                    return {"v": it["url"], "a": None, "size": 0}
        log.info("cobalt %s status %s %s", base, st, str(j.get("error"))[:120])
        return None

    got = await asyncio.gather(*(one(b) for b in bases))   # one ask — more only earns a 429
    for g in got:
        if g:
            return g
    return None


YT_API_URL_DEFAULT = "https://jacktik-api.vercel.app"      # your JackTik API (override with env YT_API_URL)
YT_API_KEY_DEFAULT = ""                                    # optional: paste the API_KEY here instead of the Vercel env


def _api_cfg() -> tuple:
    """Your own helper server (yt_api.py) — the reliable way, because YouTube blocks Vercel's IPs."""
    base = (str(CFG.get("yt_api_url") or "") or os.environ.get("YT_API_URL", "") or YT_API_URL_DEFAULT).strip().rstrip("/")
    key = os.environ.get("YT_API_KEY", "").strip() or str(CFG.get("yt_api_key") or "") or YT_API_KEY_DEFAULT
    return base, key


async def _api_info(vid: str):
    base, key = _api_cfg()
    if not base:
        return None
    try:
        r = await http().get(base + "/api/info", params={"id": vid}, headers={"X-Key": key}, timeout=httpx.Timeout(32, connect=10))
        j = r.json()
    except Exception as e:                                                 # noqa: BLE001
        _yt_note(vid, f"api /info: {type(e).__name__} {str(e)[:120]}")
        return None
    if r.status_code != 200 or j.get("error"):
        _yt_note(vid, f"api /info {r.status_code}: {str(j.get('error') or j.get('detail'))[:200]}")
        return None
    if not j.get("fmts"):                                                   # the API front page, not video info → wrong path or missing/wrong X-Key
        _yt_note(vid, "api /info: no formats returned (check YT_API_KEY on the bot = API_KEY on jacktik-api)")
        return None
    return {"title": j.get("title") or "", "by": j.get("by") or "", "dur": int(j.get("dur") or 0),
            "fmts": {int(k): int(v) for k, v in (j.get("fmts") or {}).items()}, "audio": int(j.get("audio") or 0) or 1}


def yt_have_provider() -> bool:
    return True                                                            # the built-in YouTube client needs no package


async def yt_info(vid: str) -> dict | None:
    """Title / channel / duration / available qualities (with sizes when the extractor knows them)."""
    info = {"title": "", "by": "", "dur": 0, "fmts": {}, "thumb": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg", "audio": 0}
    mode = str(CFG.get("yt_api", "auto"))
    ok = False
    if mode in ("auto", "cobalt") and _cobalt_cfg()[0]:
        ok = True
        info["fmts"] = {h: 0 for h in YT_QUAL[:5]}
        info["audio"] = 1
    a = None if ok else await _api_info(vid)
    if a and a["fmts"]:
        a["thumb"] = info["thumb"]
        return a
    if not ok and mode != "cobalt":
        x = await _yt_extract(vid)
        if x and (x["fmts"] or x["audio"]):
            info.update(title=x["title"], by=x["by"], dur=x["dur"], audio=(x["audio"] or {}).get("size", 0) or 1)
            info["fmts"] = {h: f["size"] for h, f in x["fmts"].items()}
            ok = True
    if not ok and mode in ("auto", "cobalt") and _cobalt_cfg()[0]:
        ok = True
        info["fmts"] = {h: 0 for h in YT_QUAL[:5]}
        info["audio"] = 1
    if not info["title"]:
        try:
            r = await http().get("https://www.youtube.com/oembed", params={"url": yt_url(vid), "format": "json"}, timeout=10)
            if r.status_code == 200:
                j = r.json()
                info["title"], info["by"] = j.get("title") or "", j.get("author_name") or ""
            elif r.status_code in (401, 403, 404) and not ok:
                return None
        except Exception:                                                  # noqa: BLE001
            pass
    if not ok:
        return None
    info["title"] = info["title"] or "YouTube"
    return info



GREEN_API = "https://green-waterfall-0253.codeofsaladin.workers.dev"


async def _green_get(kind: str, url: str) -> dict | None:
    """Free video-downloader API Yusuf found. Returns its result dict or None."""
    for attempt in range(2):                                                 # one retry — the free API is flaky
        try:
            async with httpx.AsyncClient(timeout=30, follow_redirects=True) as c:
                r = await c.get(f"{GREEN_API}/api/{kind}", params={"url": url})
                d = r.json()
            if d.get("success") and isinstance(d.get("result"), dict):
                return d["result"]
            log.info("green %s: %s", kind, str(d)[:200])
        except Exception as e:                                               # noqa: BLE001
            log.info("green %s failed: %s", kind, e)
        await asyncio.sleep(1.5)
    return None


async def yt_resolve(vid: str, h: int, audio: bool = False) -> dict | None:
    """Fresh direct link(s) — links are tied to the requesting IP, so they are always made right before use.
    → {"v": url, "a": url|None, "size": int, "dur": int, "h": int}"""
    mode = str(CFG.get("yt_api", "auto"))
    if mode in ("auto", "cobalt") and _cobalt_cfg()[0]:
        r = await _cobalt_get(vid, h, audio)
        if r:
            r.update(dur=0, h=0 if audio else h, hdr={})
            return r
    if mode != "cobalt":
        x = await _yt_extract(vid)
        if x:
            hd = x.get("hdr") or {}
            if audio and x["audio"]:
                return {"v": x["audio"]["url"], "a": None, "size": x["audio"]["size"], "dur": x["dur"], "h": 0, "hdr": hd}
            if not audio and x["fmts"]:
                hs = sorted(x["fmts"], reverse=True)
                pick = next((q for q in hs if q <= h), hs[-1])
                f = x["fmts"][pick]
                return {"v": f["v"], "a": f["a"], "size": f["size"], "dur": x["dur"], "h": pick, "hdr": hd}
    if mode in ("auto", "cobalt"):
        r = await _cobalt_get(vid, h, audio)
        if r:
            r.update(dur=0, h=0 if audio else h, hdr={})
            return r
    if not audio:                                    # last resort: green-waterfall API
        g = await _green_get("youtube", f"https://www.youtube.com/watch?v={vid}")
        if g:
            u = g.get("hdUrl") or g.get("sdUrl") or g.get("url")
            if u:
                return {"v": u, "a": None, "size": 0, "dur": 0, "h": h, "hdr": {}}
    return None


_YT_HDR = {"User-Agent": YT_UA, "Accept": "*/*", "Accept-Language": "en-US,en;q=0.9"}


async def _yt_size(url: str, hdr: dict | None = None) -> int:
    try:
        r = await http().get(url, headers={**_YT_HDR, **(hdr or {}), "Range": "bytes=0-0"}, timeout=httpx.Timeout(12, connect=8), follow_redirects=True)
        cr = r.headers.get("content-range", "")
        if "/" in cr and cr.rsplit("/", 1)[1].isdigit():
            return int(cr.rsplit("/", 1)[1])
        cl = r.headers.get("content-length", "")
        if r.status_code == 200 and cl.isdigit():
            return int(cl)
    except Exception:                                                      # noqa: BLE001
        pass
    return 0


async def _yt_dl(url: str, size: int, timeout: float, hdr: dict | None = None):
    """The file in memory — 4 parallel ranges (a single googlevideo stream is throttled)."""
    CH = 6_000_000
    rngs = [(s, min(size - 1, s + CH - 1)) for s in range(0, size, CH)]
    out: list = [None] * len(rngs)
    sem = asyncio.Semaphore(4)

    async def one(i: int, a: int, b: int):
        async with sem:
            for _ in range(2):
                try:
                    r = await http().get(url, headers={**_YT_HDR, **(hdr or {}), "Range": f"bytes={a}-{b}"},
                                         timeout=httpx.Timeout(30, connect=10), follow_redirects=True)
                    if r.status_code not in (200, 206) and "googlevideo" in url:     # some clients want ?range= instead of the header
                        r = await http().get(url + f"&range={a}-{b}", headers={**_YT_HDR, **(hdr or {})},
                                             timeout=httpx.Timeout(30, connect=10), follow_redirects=True)
                        if r.status_code == 200 and len(r.content) == b - a + 1:
                            out[i] = r.content
                            return
                    if r.status_code == 206 and len(r.content) == b - a + 1:
                        out[i] = r.content
                        return
                    if r.status_code == 200 and len(r.content) == size:
                        out[0] = r.content
                        for j in range(1, len(out)):
                            out[j] = b""
                        return
                except Exception:                                          # noqa: BLE001
                    pass

    try:
        await asyncio.wait_for(asyncio.gather(*[one(i, a, b) for i, (a, b) in enumerate(rngs)]), timeout)
    except asyncio.TimeoutError:
        return None
    return None if any(p is None for p in out) else b"".join(out)


async def _yt_duration(url: str, ua: str = YT_UA) -> int:
    exe = ffmpeg_path()
    if not exe:
        return 0
    try:
        p = await asyncio.create_subprocess_exec(exe, "-user_agent", ua, "-i", url, stdout=asyncio.subprocess.DEVNULL,
                                                 stderr=asyncio.subprocess.PIPE)
        _, err = await asyncio.wait_for(p.communicate(), 20)
    except Exception:                                                      # noqa: BLE001
        return 0
    m = re.search(rb"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", err or b"")
    return int(int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))) if m else 0


async def _yt_cut(res: dict, start: float, dur: float, out: str, audio: bool, timeout: float) -> bool:
    exe = ffmpeg_path()
    if not exe:
        return False
    args = [exe, "-y", "-v", "error", "-user_agent", (res.get("hdr") or {}).get("User-Agent") or YT_UA]
    ins = [res["v"]] + ([res["a"]] if res.get("a") else [])
    for u in ins:
        if start > 0:
            args += ["-ss", f"{start:.2f}"]
        args += ["-i", u]
    args += ["-t", f"{dur:.2f}"]
    if audio:
        args += ["-vn", "-c:a", "copy"]
    elif len(ins) == 2:
        args += ["-map", "0:v:0", "-map", "1:a:0", "-c", "copy"]
    else:
        args += ["-map", "0:v:0", "-map", "0:a:0?", "-c", "copy"]
    args += ["-movflags", "+faststart", "-avoid_negative_ts", "make_zero", "-fs", str(TG_MAX_BYTES), out]
    try:
        p = await asyncio.create_subprocess_exec(*args, stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.PIPE)
        _, err = await asyncio.wait_for(p.communicate(), timeout)
    except Exception:                                                      # noqa: BLE001
        try:
            p.kill()
        except Exception:                                                  # noqa: BLE001
            pass
        return False
    if p.returncode != 0 or not os.path.exists(out):
        log.info("yt cut failed: %s", (err or b"")[-300:])
        return False
    return os.path.getsize(out) > 2048


# ── senders ───────────────────────────────────────────────────────────────────
def _yt_cap(title: str, by: str, extra: str = "") -> str:
    return clip(f"<b>{esc(title)}</b>\n👤 {esc(by)}{extra}", 1000)


async def _yt_send(bot, chat_id: int, data, name: str, cap: str, audio: bool, dur: int = 0, kb=None):
    f = InputFile(data, filename=name)
    if audio:
        return await bot.send_audio(chat_id, f, caption=cap, parse_mode=ParseMode.HTML, duration=dur or None,
                                    reply_markup=kb, **_UP)
    try:
        return await bot.send_video(chat_id, f, caption=cap, parse_mode=ParseMode.HTML, duration=dur or None,
                                    supports_streaming=True, reply_markup=kb, **_UP)
    except BadRequest as e:
        log.info("yt send_video rejected: %s → document", e)
        return await bot.send_document(chat_id, InputFile(data, filename=name), caption=cap, parse_mode=ParseMode.HTML,
                                       reply_markup=kb, **_UP)


def yt_kb(lang: str, vid: str, info: dict) -> Kb:
    rows, row = [], []
    for h in sorted(info["fmts"], reverse=True):
        sz = info["fmts"][h]
        lab = f"🎬 {h}p" + (f" · {_fmt_mb(sz)}" if sz else "") + (" 📦" if sz and sz > TG_MAX_BYTES else "")
        row.append(Btn(lab, callback_data=f"yt_v_{vid}_{h}"))
        if len(row) == 2:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    if info.get("audio"):
        a = info["audio"]
        rows.append([Btn(tx(lang, "b_yt_audio") + (f" · {_fmt_mb(a)}" if a > 1 else ""), callback_data=f"yt_a_{vid}_0")])
    rows.append([Btn(tx(lang, "b_orig"), url=yt_url(vid)), Btn(tx(lang, "b_delete"), callback_data="close")])
    return Kb(rows)


async def process_youtube(update: Update, ctx, vid: str, lang: str) -> None:
    msg, uid, chat_id = update.effective_message, update.effective_user.id, update.effective_chat.id
    if not await gate_message(update, ctx, uid, lang):
        return
    if not CFG.get("yt_on", True):
        return await msg.reply_text(tx(lang, "yt_off"))
    if not yt_have_provider():
        return await msg.reply_text(tx(lang, "yt_noapi"))
    status = await msg.reply_text(tx(lang, "st_search", bar=bar(1)))
    try:
        info = await yt_info(vid)
        if not info:
            why = "\n".join(_YT_ERR.get(vid, [])[-6:])
            txt = tx(lang, "yt_bad")
            if why and (is_admin(uid) or is_owner(uid)):                 # the owner sees WHY it failed
                txt += "\n\n<b>🛠 Owner info:</b>\n<code>" + esc(clip(why, 700)) + "</code>"
            return await safe_edit(status, txt)
        note = tx(lang, "yt_note") if any(s and s > TG_MAX_BYTES for s in info["fmts"].values()) else ""
        cap = tx(lang, "yt_card", title=esc(clip(info["title"], 180)), by=esc(clip(info["by"], 60)),
                 dur=_fmt_dur(info["dur"]), note=note)
        kb = yt_kb(lang, vid, info)
        if update.effective_chat.type == "private":
            await db_put(f"ytu/{uid}", {"chat": chat_id, "mid": msg.message_id})      # v60: so the link can be removed after the download
        try:
            await ctx.bot.send_photo(chat_id, info["thumb"], caption=cap, parse_mode=ParseMode.HTML, reply_markup=kb)
        except TelegramError:
            await ctx.bot.send_message(chat_id, cap, parse_mode=ParseMode.HTML, reply_markup=kb)
        try:
            await status.delete()
        except TelegramError:
            pass
    except Exception as e:                                                 # noqa: BLE001
        await report_error(ctx, e, "yt_info")
        await safe_edit(status, tx(lang, "yt_bad"))


# ── the download (direct, or in parts) ───────────────────────────────────────

# ── Instagram (v38) ──────────────────────────────────────────────────────────
_IG_RE = re.compile(
    r"(?<![\w])(?:https?://)?(?:www\.)?instagram\.com/"
    r"(?:[A-Za-z0-9_.]+/)?(?:reel|reels|p|tv)/([A-Za-z0-9_-]+)", re.I)


def extract_ig(text: str) -> str | None:
    m = _IG_RE.search(text or "")
    return f"https://www.instagram.com/p/{m.group(1)}/" if m else None


_FB_RE = re.compile(
    r"(?<![\w])(?:https?://)?(?:www\.|m\.|web\.)?(?:facebook\.com|fb\.watch|fb\.com)/[^\s]+", re.I)


_PIN_RE = re.compile(
    r"(?<![\w])(?:https?://)?(?:[a-z]{2,3}\.)?(?:pinterest\.[a-z.]+|pin\.it)/[^\s]+", re.I)


def extract_pin(text: str) -> str | None:
    m = _PIN_RE.search(text or "")
    if not m:
        return None
    url = m.group(0).rstrip(").,،")
    return url if url.startswith("http") else "https://" + url


def extract_fb(text: str) -> str | None:
    m = _FB_RE.search(text or "")
    if not m:
        return None
    url = m.group(0).rstrip(").,،")
    return url if url.startswith("http") else "https://" + url


async def _ig_cobalt(url: str) -> list:
    """Ask the cobalt instances for an Instagram post → [(media_url, type), ...]."""
    bases, key = _cobalt_cfg()
    body = {"url": url, "filenameStyle": "basic"}
    hdr = {"Accept": "application/json", "Content-Type": "application/json", "User-Agent": YT_UA}
    if key:
        hdr["Authorization"] = f"Api-Key {key}"
    for base in bases:
        try:
            r = await http().post(base + "/", json=body, headers=hdr, timeout=40)
            j = r.json()
        except Exception as e:                                             # noqa: BLE001
            log.info("ig cobalt %s failed: %s", base, e)
            continue
        st = j.get("status")
        if st in ("tunnel", "redirect") and j.get("url"):
            return [(j["url"], "video")]
        if st == "picker":
            items = [(it["url"], it.get("type") or "photo")
                     for it in (j.get("picker") or []) if it.get("url")]
            if items:
                return items
        log.info("ig cobalt %s status %s %s", base, st, str(j.get("error"))[:120])
    return []



def _sn(v):
    """number-ish → int · '1.2K' / '3,400' / '2M' / 1500.0 → int · otherwise None"""
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return int(v)
    if isinstance(v, str):
        t = v.strip().replace(",", "").replace(" ", "")
        m = re.fullmatch(r"(\d+(?:\.\d+)?)([KkMmBb]?)", t)
        if m:
            return int(float(m.group(1)) * {"": 1, "k": 1e3, "m": 1e6, "b": 1e9}[m.group(2).lower()])
    return None


def _deep(d, pats, want_num=True, depth=0, skip=()):
    """first value (searching nested dicts / lists) whose key contains one of `pats`"""
    if depth > 4:
        return None
    if isinstance(d, dict):
        for k, v in d.items():
            kl = str(k).lower()
            if any(p in kl for p in pats) and not any(x in kl for x in skip):
                if want_num:
                    n = _sn(v)
                    if n:
                        return n
                elif isinstance(v, str) and v.strip():
                    return v.strip()
                elif isinstance(v, dict) and not want_num:
                    r = _deep(v, ("name", "nick", "user", "title"), False, depth + 1)
                    if r:
                        return r
        for v in d.values():
            if isinstance(v, (dict, list)):
                r = _deep(v, pats, want_num, depth + 1, skip)
                if r:
                    return r
    elif isinstance(d, list):
        for v in d[:6]:
            if isinstance(v, (dict, list)):
                r = _deep(v, pats, want_num, depth + 1, skip)
                if r:
                    return r
    return None


def _is_video_url(u: str) -> bool:
    return bool(re.search(r"instagram\.com/(?:[A-Za-z0-9_.]+/)?(?:reel|reels|tv)/", u or "", re.I))


def _green_media(g: dict) -> list:
    """every media URL the green API may have returned → [(url, 'video'|'photo'), ...]"""
    out, seen = [], set()

    def add(u, t):
        if isinstance(u, str) and u.startswith("http") and u not in seen:
            seen.add(u)
            out.append((u, t))

    def walk(o, depth=0):
        if depth > 4:
            return
        if isinstance(o, dict):
            for k, v in o.items():
                kl = str(k).lower()
                if isinstance(v, str):
                    if any(x in kl for x in ("hdurl", "sdurl", "videourl", "video_url", "download", "playurl", "mp4")) or kl in ("url", "video", "src", "link"):
                        add(v, "video")
                    elif any(x in kl for x in ("image", "photo", "pic")) and not any(
                            x in kl for x in ("thumb", "cover", "avatar", "profile", "preview", "poster", "icon")):
                        add(v, "photo")
                elif isinstance(v, (dict, list)):
                    walk(v, depth + 1)
        elif isinstance(o, list):
            for v in o[:20]:
                if isinstance(v, str):
                    add(v, "video" if re.search(r"\.(mp4|mov|m4v)(\?|$)", v, re.I) else "photo")
                else:
                    walk(v, depth + 1)
    walk(g)
    vids = [x for x in out if x[1] == "video"]
    return vids[:1] + [x for x in out if x[1] == "photo"] if vids else out


async def _ig_embed(url: str) -> dict:
    """Instagram's public embed page: caption, author, counts, and (often) the direct video / image URL."""
    m = re.search(r"instagram\.com/(?:[A-Za-z0-9_.]+/)?(?:reel|reels|p|tv)/([A-Za-z0-9_-]+)", url)
    if not m:
        return {}
    try:
        r = await http().get(f"https://www.instagram.com/p/{m.group(1)}/embed/captioned/",
                             headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.8"},
                             timeout=httpx.Timeout(14, connect=8), follow_redirects=True)
        h = r.text if r.status_code == 200 else ""
    except Exception as e:                                                  # noqa: BLE001
        log.info("ig embed failed: %s", e)
        return {}
    if not h:
        return {}

    def js(key):
        mm = re.search(r'\\?"' + key + r'\\?":\s*\\?"((?:[^"\\]|\\.)*?)\\?"', h)
        if not mm:
            return ""
        try:
            return json.loads('"' + mm.group(1).replace('\\"', '"').replace("\\\\", "\\") + '"')
        except Exception:                                                   # noqa: BLE001
            return mm.group(1)

    def num(*keys):
        for k in keys:
            mm = re.search(r'\\?"' + k + r'\\?":\s*(\d+)', h)
            if mm and int(mm.group(1)):
                return int(mm.group(1))
        return 0
    d = {"likes": num("like_count"), "comments": num("comment_count"),
         "views": num("video_view_count", "play_count", "view_count")}
    cap = re.search(r'class="Caption".*?</a>\s*(.*?)<div class="CaptionComments"', h, re.S)
    txt = re.sub(r"<[^>]+>", " ", cap.group(1)) if cap else ""
    d["title"] = re.sub(r"\s+", " ", __import__("html").unescape(txt)).strip()
    au = re.search(r'class="UsernameText">([^<]+)<', h)
    d["author"] = au.group(1).strip() if au else js("username")
    vu = js("video_url")
    if vu.startswith("http"):
        d["media"] = [(vu, "video")]
    elif "/reel/" not in url and "/reels/" not in url and "/tv/" not in url and '"is_video":true' not in h.replace(" ", "") \
            and 'is_video\\":true' not in h.replace(" ", ""):
        du = js("display_url")
        if du.startswith("http"):
            d["media"] = [(du, "photo")]
    lk = re.search(r"([\d.,]+[KkMm]?)\s+likes?", h)
    if lk and not d["likes"]:
        d["likes"] = _sn(lk.group(1)) or 0
    return d


async def _social_info(brand: str, url: str) -> dict:
    """title / author / views / likes / comments / shares + fallback media — green API merged with the IG embed page."""
    tasks = [_green_get(brand.lower(), url)]
    if brand == "Instagram":
        tasks.append(_ig_embed(url))
    res = await asyncio.gather(*tasks, return_exceptions=True)
    g = res[0] if isinstance(res[0], dict) else {}
    e = res[1] if len(res) > 1 and isinstance(res[1], dict) else {}
    info = {
        "title": _deep(g, ("content", "title", "caption", "desc", "text"), False) or e.get("title") or "",
        "author": _deep(g, ("author", "username", "uploader", "owner", "nickname", "user"), False) or e.get("author") or "",
        "views": _deep(g, ("view", "play", "watch"), skip=("preview",)) or e.get("views") or 0,
        "likes": _deep(g, ("like", "digg", "heart", "reaction"), skip=("liked", "unlike")) or e.get("likes") or 0,
        "comments": _deep(g, ("comment", "repl")) or e.get("comments") or 0,
        "shares": _deep(g, ("share", "repost", "retweet", "save")) or e.get("shares") or 0,
        "media": (_green_media(g) if g else []) or e.get("media") or [],
        "media2": e.get("media") or [],
    }
    log.info("social info %s: keys=%s got=%s", brand, list(g)[:14], {k: bool(info[k]) for k in ("title", "author", "views", "likes", "comments")})
    return info


def _social_cap(brand: str, i: dict) -> str:
    title = esc(clip(str(i.get("title") or brand), 200))
    cap = f"🎬 <b>{title}</b>"
    if i.get("author"):
        cap += f"\n👤 {esc(clip(str(i['author']), 60))}"
    stats = [f"{ic} {fmt_num(int(i[k])) if i.get(k) else '—'}"
             for ic, k in (("👁", "views"), ("❤️", "likes"), ("💬", "comments"), ("🔁", "shares"))]
    if any(i.get(k) for k in ("views", "likes", "comments", "shares")):
        cap += "\n\n<blockquote>" + "\n".join(stats) + "</blockquote>"
    return cap + f"\n⚡ <a href=\"https://t.me/{BOT_USERNAME}\">@{esc(BOT_USERNAME)}</a>"


async def _social_caption(brand: str, url: str) -> str:
    return _social_cap(brand, await _social_info(brand, url))



def soc_kb(lang: str, url: str) -> Kb:
    top = [Btn(tx(lang, "b_audio"), callback_data="soc_mp3")]
    if _valid_button_url(url):
        top.append(Btn(tx(lang, "b_orig"), url=url))
    return Kb([top,
               [Btn(tx(lang, "b_gif"), callback_data="soc_gif"),
                Btn(tx(lang, "b_sticker"), callback_data="soc_stk"),
                Btn(tx(lang, "b_comments"), callback_data="soc_cmt")],
               [Btn(tx(lang, "b_fav"), callback_data="soc_fav"),
                Btn(tx(lang, "b_delete"), callback_data="close")]])


async def _soc_video(cb) -> tuple[dict | None, bytes | None]:
    s = await session_get(f"soc_{cb.uid}")
    if not s or not s.get("file_id"):
        await cb.answer(cb.t("au_expired"), True)
        return None, None
    try:
        f = await cb.ctx.bot.get_file(s["file_id"])
        return s, bytes(await f.download_as_bytearray())
    except Exception:                                                        # noqa: BLE001
        await cb.answer(cb.t("au_fail"), True)
        return s, None


async def soc_gif(cb) -> None:
    s, data = await _soc_video(cb)
    if not data:
        return
    await cb.answer()
    out = await asyncio.to_thread(_au_ffmpeg_sync, data,
                                  "fps=12,scale=360:-1:flags=lanczos", "gif", ["-t", "10"])
    if not out:
        return await cb.q.message.reply_text(cb.t("au_fail"))
    await cb.ctx.bot.send_animation(cb.q.message.chat_id,
                                    InputFile(out, filename="video.gif"), caption=bot_tag(), **_UP)


async def soc_stk(cb) -> None:
    s, data = await _soc_video(cb)
    if not data:
        return
    await cb.answer()
    out = await asyncio.to_thread(_au_ffmpeg_sync, data,
                                  "scale=512:512:force_original_aspect_ratio=decrease", "webp",
                                  ["-frames:v", "1"])
    if not out:
        return await cb.q.message.reply_text(cb.t("au_fail"))
    await cb.ctx.bot.send_sticker(cb.q.message.chat_id, InputFile(out, filename="sticker.webp"), **_UP)


async def soc_fav(cb) -> None:
    s = await session_get(f"soc_{cb.uid}")
    if not s or not s.get("url"):
        return await cb.answer(cb.t("au_expired"), True)
    favs = await db_get(f"users/{cb.uid}/soc_favs") or []
    if not isinstance(favs, list):
        favs = []
    if s["url"] in favs:
        favs.remove(s["url"])
        await db_put(f"users/{cb.uid}/soc_favs", favs)
        return await cb.answer(cb.t("fav_removed"))
    favs.append(s["url"])
    await db_put(f"users/{cb.uid}/soc_favs", favs[-50:])
    await cb.answer(cb.t("fav_added"))


async def soc_mp3(cb) -> None:
    s = await session_get(f"soc_{cb.uid}")
    if not s or not s.get("file_id"):
        return await cb.answer(cb.t("au_expired"), True)
    await cb.answer()
    data = None
    try:
        f = await cb.ctx.bot.get_file(s["file_id"])
        data = bytes(await f.download_as_bytearray())
    except Exception:                                                        # noqa: BLE001
        data = None
    if not data and s.get("url"):
        for murl, _typ in await _ig_cobalt(s["url"]):
            res = await download_bytes(murl, timeout=40)
            if res and sniff_kind(res[0]) == "video":
                data = res[0]
                break
    if not data:
        return await cb.q.message.reply_text(cb.t("au_fail"))
    out = await asyncio.to_thread(_au_ffmpeg_sync, data, "", "mp3", ["-vn", "-b:a", "192k"])
    if not out:
        return await cb.q.message.reply_text(cb.t("au_fail"))
    title = s.get("title") or s.get("brand") or "audio"
    out = tag_mp3(out, title, s.get("brand") or "TikTok")
    await cb.ctx.bot.send_audio(cb.q.message.chat_id,
                                InputFile(out, filename=f"{safe_name(title, 'audio')}.mp3"),
                                title=title, performer=s.get("brand") or None,
                                caption=bot_tag(), reply_markup=audio_kb(cb.lang), **_UP)


async def process_instagram(update: Update, ctx, url: str, lang: str, brand: str = "Instagram") -> None:
    msg, uid, chat_id = update.effective_message, update.effective_user.id, update.effective_chat.id
    if not await gate_message(update, ctx, uid, lang):
        return
    if not await acquire_lock(uid):
        return await msg.reply_text(tx(lang, "busy_msg"))
    status = await msg.reply_text(tx(lang, "st_search", bar=bar(1)))
    try:
        items, info, alt = [], {}, []
        for attempt in range(2):                                           # a second round when every source failed once
            info_t = asyncio.create_task(_social_info(brand, url))        # info is fetched at the same time as the media link
            items = await _ig_cobalt(url)
            try:
                info = await asyncio.wait_for(info_t, 25 if items else 45)
            except Exception:                                              # noqa: BLE001
                info = {}
            alt = [x for x in (info.get("media") or []) if x not in items]
            if not items:
                items, alt = alt, []
            if items:
                break
            await asyncio.sleep(2)
        if _is_video_url(url) and items and all(t == "photo" for _u, t in items):
            items = []                                                     # a reel must never be answered with a still image
        if not items:
            return await safe_edit(status, tx(lang, "ig_bad"))
        await safe_edit(status, tx(lang, "yt_working"))
        cap = _social_cap(brand, info)
        sent = 0
        photos = []
        for i, (murl, _typ) in enumerate(items[:20]):
            res = None
            try:
                for cand in [murl] + (alt if i == 0 else []):                 # retry, then the other sources
                    res = await download_bytes(cand, timeout=40) or await download_bytes(cand, timeout=40)
                    if res:
                        break
            except TooBig:
                await ctx.bot.send_message(chat_id, f"{cap}\n\n{tx(lang, 'too_big')}", parse_mode=ParseMode.HTML,
                                           reply_markup=Kb([[Btn(tx(lang, "b_orig"), url=murl)]]) if _valid_button_url(murl) else None)
                sent += 1
                continue
            if not res:
                continue
            data, ctype = res
            kind = sniff_kind(data)
            if kind == "video":
                try:
                    vm = await ctx.bot.send_video(
                        chat_id, InputFile(data, filename=f"{brand.lower()}_{i + 1}.mp4"),
                        caption=cap if sent == 0 and not photos else None,
                        reply_markup=soc_kb(lang, url) if sent == 0 and not photos else None,
                        supports_streaming=True, **_UP)
                    if vm.video:
                        await session_save(f"soc_{uid}", {"file_id": vm.video.file_id,
                                                          "brand": brand, "title": brand,
                                                          "url": url})
                except BadRequest:
                    await ctx.bot.send_document(
                        chat_id, InputFile(data, filename=f"{brand.lower()}_{i + 1}.mp4"),
                        caption=cap if sent == 0 and not photos else None, **_UP)
                sent += 1
            elif kind in ("jpg", "png", "webp", "heic"):
                photos.append((data, ctype))
            elif kind == "audio":
                await ctx.bot.send_audio(
                    chat_id, InputFile(data, filename=f"{brand.lower()}_{i + 1}.{audio_ext_for(data, ctype)}"),
                    caption=cap if sent == 0 and not photos else None, **_UP)
                sent += 1
        if photos:
            m = {"key": brand.lower(), "creator": brand, "title": brand,
                 "duration": 0, "views": 0, "likes": 0, "comments": 0, "shares": 0, "src": url}
            if len(photos) == 1 and sent == 0:
                data, ctype = photos[0]
                kind = sniff_kind(data)
                ext = kind if kind in ("jpg", "png", "webp", "heic") else "jpg"
                if len(data) <= TG_PHOTO_MAX and ext != "heic":
                    await ctx.bot.send_photo(chat_id, InputFile(data, filename=f"{brand.lower()}.{ext}"),
                                             caption=cap, **_UP)
                else:
                    await ctx.bot.send_document(chat_id, InputFile(data, filename=f"{brand.lower()}.{ext}"),
                                                caption=cap, **_UP)
                sent += 1
            else:
                sent += await send_photo_album(ctx, chat_id, m, photos)
        if not sent:
            return await safe_edit(status, tx(lang, "ig_fail"))
        await count_download(uid, ctx)
        try:
            await status.delete()
        except TelegramError:
            pass
        await del_user_link(update, ctx)
    except Exception as e:                                                 # noqa: BLE001
        await report_error(ctx, e, "process_instagram")
        await safe_edit(status, tx(lang, "ig_fail"))
    finally:
        await release_lock(uid)


async def yt_callback(cb: CB, data: str) -> None:
    started = time.monotonic()
    uid, lang = cb.uid, cb.lang
    chat_id = cb.q.message.chat_id
    if data == "yt_cont":
        job = await db_get(f"ytjob/{uid}")
        if not isinstance(job, dict) or not job.get("vid"):
            return await cb.answer(plain(cb.t("yt_fail")), True)
        await cb.answer()
        try:
            await cb.q.message.delete()
        except TelegramError:
            pass
        return await _yt_run(cb.ctx.bot, uid, job, started)
    m = re.match(r"^yt_([va])_([A-Za-z0-9_-]{11})_(\d+)$", data)
    if not m:
        return
    audio, vid, h = m.group(1) == "a", m.group(2), int(m.group(3))
    if not await acquire_lock(uid):
        return await cb.answer(plain(cb.t("busy_msg")), True)
    await cb.answer()
    try:
        info_cap = ""
        title, by, dur = "", "", 0
        x = _YT_X.get(vid)
        if x and x[1]:
            title, by, dur = x[1]["title"], x[1]["by"], x[1]["dur"]
        if not title:
            cap = (cb.q.message.caption or "").split("\n")
            title = cap[0].replace("▶️ ", "").strip() if cap else ""
            by = cap[1].replace("👤", "").split("·")[0].strip() if len(cap) > 1 else ""
        st = await cb.ctx.bot.send_message(chat_id, tx(lang, "yt_working"), parse_mode=ParseMode.HTML)
        if not _cobalt_cfg()[0] and _api_cfg()[0] and await _api_info(vid):  # ── helper server (only when no cobalt and it answers)
            job = {"api": True, "vid": vid, "h": h or 720, "audio": audio, "t": 0.0, "k": 0, "dur": 0, "n": 1, "chat": chat_id,
                   "lang": lang, "mid": st.message_id, "title": title, "by": by, "hops": 0, "ready": False, "ts": int(time.time())}
            await db_put(f"ytjob/{uid}", job)
            return await _yt_run(cb.ctx.bot, uid, job, started)
        res = await yt_resolve(vid, h or 720, audio)
        if not res:                            # cobalt relay is flaky — retry in fresh invocations
            job = {"vid": vid, "h": h or 720, "audio": audio, "t": 0.0, "d": 0.0, "k": 0, "dur": dur,
                   "chat": chat_id, "lang": lang, "mid": st.message_id, "title": title, "by": by,
                   "n": 1, "hops": 0, "retry": 1, "ts": int(time.time())}
            await db_put(f"ytjob/{uid}", job)
            return await _yt_handover(cb.ctx.bot, uid, job)
        size = res.get("size") or await _yt_size(res["v"], res.get("hdr"))
        dur = res.get("dur") or dur
        two = bool(res.get("a"))
        name = safe_name(title or vid, "youtube") + (".m4a" if audio else ".mp4")
        if not two and size and size <= TG_MAX_BYTES and deadline_left(started) > 14:        # ── straight upload
            blob = await _yt_dl(res["v"], size, min(40.0, deadline_left(started) - 10), res.get("hdr"))
            if blob:
                await safe_edit(st, tx(lang, "st_upload", bar=bar(4)))
                await chat_action(cb.ctx, chat_id, ChatAction.UPLOAD_VIDEO)
                cap = _yt_cap(title, by, f"\n🎞 {res['h']}p · {_fmt_mb(len(blob))}" if not audio else f"\n🎵 {_fmt_mb(len(blob))}")
                await _yt_send(cb.ctx.bot, chat_id, blob, name, cap, audio, dur)
                await count_download(uid, cb.ctx)
                try:
                    await st.delete()
                except TelegramError:
                    pass
                return await release_lock(uid)
        # ── bigger (or merged / unknown size): cut into playable parts
        if not ffmpeg_path():
            await safe_edit(st, tx(lang, "yt_fail"))
            return await release_lock(uid)
        if not dur:
            dur = await _yt_duration(res["v"], (res.get("hdr") or {}).get("User-Agent") or YT_UA)
        if not dur:
            await safe_edit(st, tx(lang, "yt_fail"))
            return await release_lock(uid)
        mb_cap = int(CFG.get("yt_max_mb", 4000))
        if not size:                                                         # estimate from typical bitrates (Mbit/s)
            size = int(dur * {1080: 4.5, 720: 2.4, 480: 1.1, 360: 0.7, 240: 0.4, 144: 0.2, 0: 0.13}.get(res["h"], 1.0) * 125_000)
        if size / 1_000_000 > mb_cap:
            await safe_edit(st, tx(lang, "yt_toolong", mb=mb_cap))
            return await release_lock(uid)
        d0 = max(20.0, dur * (YT_PART_BYTES * 0.88) / max(size, 1))
        job = {"vid": vid, "h": h or 720, "audio": audio, "t": 0.0, "d": min(d0, dur + 1.0), "k": 0, "dur": dur, "chat": chat_id,
               "lang": lang, "mid": st.message_id, "title": title, "by": by, "n": max(1, int(size / (YT_PART_BYTES * 0.88)) + 1),
               "hops": 0, "ts": int(time.time())}
        await db_put(f"ytjob/{uid}", job)
        await _yt_run(cb.ctx.bot, uid, job, started)
    except Exception as e:                                                 # noqa: BLE001
        await report_error(cb.ctx, e, "yt_callback")
        try:
            await cb.ctx.bot.send_message(chat_id, tx(lang, "yt_fail"), parse_mode=ParseMode.HTML)
        except TelegramError:
            pass
        await release_lock(uid)


async def _yt_run(bot, uid: int, job: dict, started: float) -> None:
    """Send as many parts as this invocation's time allows; hand over to a fresh one when time is nearly gone."""
    chat_id, lang = job["chat"], job["lang"]
    audio, vid, h = job["audio"], job["vid"], job["h"]
    ctx = _BotOnly(bot)
    if job.get("api"):
        return await _yt_api_run(bot, uid, job, started)
    res = await yt_resolve(vid, h, audio)
    if not res:
        if int(job.get("retry") or 0) < 8:    # flaky relay — wait, then fresh invocation
            await asyncio.sleep(20)
            job["retry"] = int(job.get("retry") or 0) + 1
            await db_put(f"ytjob/{uid}", job)
            return await _yt_handover(bot, uid, job)
        why = "\n".join(_YT_ERR.get(vid, [])[-6:])
        await _yt_end(bot, uid, job, ok=False, why=why)
        return
    if job["t"] == 0 and not res.get("a"):     # whole file straight when it fits
        size = res.get("size") or await _yt_size(res["v"], res.get("hdr"))
        if size and size <= TG_MAX_BYTES and deadline_left(started) > 14:
            blob = await _yt_dl(res["v"], size, min(40.0, deadline_left(started) - 10), res.get("hdr"))
            if blob:
                cap = _yt_cap(job["title"], job["by"],
                              f"\n🎞 {h}p · {_fmt_mb(len(blob))}" if not audio else f"\n🎵 {_fmt_mb(len(blob))}")
                await chat_action(ctx, chat_id, ChatAction.UPLOAD_VIDEO)
                await _yt_send(bot, chat_id, blob,
                               safe_name(job["title"] or vid, "youtube") + (".m4a" if audio else ".mp4"),
                               cap, audio, int(job.get("dur") or 0))
                job["k"] = 1
                await _yt_end(bot, uid, job, ok=True)
                return
    if not job.get("dur"):
        job["dur"] = await _yt_duration(res["v"], (res.get("hdr") or {}).get("User-Agent") or YT_UA)
        if not job["dur"]:
            await _yt_end(bot, uid, job, ok=False)
            return
    if not job.get("d"):
        size = res.get("size") or int(job["dur"] * {1080: 4.5, 720: 2.4, 480: 1.1, 360: 0.7,
                                                    240: 0.4, 144: 0.2, 0: 0.13}.get(h, 1.0) * 125_000)
        job["d"] = min(max(20.0, job["dur"] * (YT_PART_BYTES * 0.88) / max(size, 1)), job["dur"] + 1.0)
        job["n"] = max(1, int(size / (YT_PART_BYTES * 0.88)) + 1)
    last = 22.0
    while job["t"] < job["dur"] - 0.8:
        if deadline_left(started) < max(26.0, last * 1.2 + 8):
            return await _yt_handover(bot, uid, job)
        t0 = time.monotonic()
        k = job["k"] + 1
        try:
            await bot.edit_message_text(tx(lang, "yt_part", k=k, n=max(k, job["n"]), bar=bar(min(5, int(5 * job["t"] / max(1, job["dur"]))))),
                                        chat_id, job["mid"], parse_mode=ParseMode.HTML)
        except TelegramError:
            pass
        ext = "m4a" if audio else "mp4"
        with tempfile.TemporaryDirectory() as td:
            out = os.path.join(td, f"p.{ext}")
            ok = False
            for _try in range(3):
                d = min(job["d"], job["dur"] - job["t"] + 0.5)
                ok = await _yt_cut(res, job["t"], d, out, audio, max(20.0, deadline_left(started) - 14))
                if not ok:
                    break
                if os.path.getsize(out) >= TG_MAX_BYTES - 600_000:           # too heavy → shorter parts
                    job["d"] = max(10.0, d * 0.72)
                    os.remove(out)
                    ok = False
                    continue
                break
            if not ok:
                await _yt_end(bot, uid, job, ok=False)
                return
            size = os.path.getsize(out)
            n_est = max(k, int(math.ceil(job["dur"] / max(1.0, job["d"]))))
            cap = _yt_cap(job["title"], job["by"], "\n" + tx(lang, "yt_part_cap", title="", k=k, n=n_est).strip())
            with open(out, "rb") as f:
                blob = f.read()
            await chat_action(ctx, chat_id, ChatAction.UPLOAD_VIDEO)
            await _yt_send(bot, chat_id, blob, f"{safe_name(job['title'] or vid, 'youtube')}_{k:02d}.{ext}", cap, audio, int(d))
        job["t"] = round(job["t"] + d, 2)
        job["k"] = k
        job["n"] = n_est
        await db_put(f"ytjob/{uid}", job)
        last = time.monotonic() - t0
    await _yt_end(bot, uid, job, ok=True)


async def _yt_api_run(bot, uid: int, job: dict, started: float) -> None:
    """Helper-server mode: it downloads the video itself (no 60 s limit, YouTube-friendly IP); we only collect ready parts."""
    base, key = _api_cfg()
    hdr, chat_id, lang = {"X-Key": key}, job["chat"], job["lang"]
    vid, h, audio = job["vid"], job["h"], job["audio"]
    prm = {"id": vid, "h": h, "audio": 1 if audio else 0}
    why = ""
    try:
        if not job.get("ready"):
            await http().post(base + "/api/prepare", params=prm, headers=hdr, timeout=httpx.Timeout(20, connect=10))
            last_pct, last_edit = -1, 0.0
            while True:
                r = await http().get(base + "/api/status", params=prm, headers=hdr, timeout=httpx.Timeout(15, connect=10))
                j = r.json() if r.status_code == 200 else {"state": "error", "err": f"status {r.status_code}"}
                st = j.get("state")
                if st not in ("ready", "error", "none", "working", "downloading", "preparing", "queued"):
                    why = "helper API did not answer /api/status (check YT_API_KEY on the bot = API_KEY on jacktik-api)"
                    return await _yt_end(bot, uid, job, ok=False, why=why)
                if st == "ready":
                    job.update(ready=True, dur=float(j.get("dur") or 0), size=int(j.get("size") or 0))
                    job["n"] = max(1, int(math.ceil(job["size"] / (YT_PART_BYTES * 0.9)))) if job["size"] else 1
                    await db_put(f"ytjob/{uid}", job)
                    break
                if st in ("error", "none"):
                    why = str(j.get("err") or "the helper server lost the download")
                    return await _yt_end(bot, uid, job, ok=False, why=why)
                pct = int(j.get("pct") or 0)
                if pct != last_pct and time.monotonic() - last_edit > 3:
                    last_pct, last_edit = pct, time.monotonic()
                    try:
                        await bot.edit_message_text(f"⬇️ <b>YouTube</b> {pct}%\n{bar(min(5, pct // 20))}", chat_id, job["mid"], parse_mode=ParseMode.HTML)
                    except TelegramError:
                        pass
                if deadline_left(started) < 12:
                    return await _yt_handover(bot, uid, job)
                await asyncio.sleep(2.5)
        last = 20.0
        while True:
            if deadline_left(started) < max(24.0, last * 1.2 + 8):
                return await _yt_handover(bot, uid, job)
            t0 = time.monotonic()
            k = job["k"] + 1
            try:
                await bot.edit_message_text(tx(lang, "yt_part", k=k, n=max(k, job["n"]), bar=bar(min(5, int(5 * job["t"] / max(1, job["dur"]))))),
                                            chat_id, job["mid"], parse_mode=ParseMode.HTML)
            except TelegramError:
                pass
            r = await http().get(base + "/api/part", params={**prm, "t": job["t"]}, headers=hdr,
                                 timeout=httpx.Timeout(max(20.0, deadline_left(started) - 12), connect=10))
            if r.status_code != 200:
                why = f"/part {r.status_code} {r.text[:160]}"
                return await _yt_end(bot, uid, job, ok=False, why=why)
            blob = r.content
            nxt, done = float(r.headers.get("x-next", "0") or 0), r.headers.get("x-done") == "1"
            pd = float(r.headers.get("x-dur", "0") or 0)
            ext = "m4a" if audio else "mp4"
            n_est = k if done else max(k + 1, job["n"])
            cap = _yt_cap(job["title"], job["by"], ("\n" + tx(lang, "yt_part_cap", title="", k=k, n=n_est).strip()) if (k > 1 or not done) else "")
            await chat_action(_BotOnly(bot), chat_id, ChatAction.UPLOAD_VIDEO)
            await _yt_send(bot, chat_id, blob, f"{safe_name(job['title'] or vid, 'youtube')}{'' if (done and k == 1) else '_%02d' % k}.{ext}", cap, audio, int(pd))
            job["t"], job["k"], job["n"] = nxt, k, n_est
            await db_put(f"ytjob/{uid}", job)
            if done:
                return await _yt_end(bot, uid, job, ok=True)
            last = time.monotonic() - t0
    except Exception as e:                                                 # noqa: BLE001
        await _yt_end(bot, uid, job, ok=False, why=f"{type(e).__name__}: {str(e)[:200]}")


async def _yt_end(bot, uid: int, job: dict, ok: bool, why: str = "") -> None:
    lang = job["lang"]
    try:
        msg = tx(lang, "yt_done", k=job["k"]) if ok and job["k"] else tx(lang, "yt_fail")
        if not ok and why and (is_admin(uid) or is_owner(uid)):
            msg += "\n\n<code>" + esc(clip(why, 500)) + "</code>"
        await bot.edit_message_text(msg,
                                    job["chat"], job["mid"], parse_mode=ParseMode.HTML)
    except TelegramError:
        pass
    if ok and job["k"]:
        await count_download(uid, _BotOnly(bot))
        try:                                                                 # v60: remove the user's YouTube link message
            u = await db_get(f"ytu/{uid}")
            if u and CFG.get("del_link", True):
                await bot.delete_message(int(u["chat"]), int(u["mid"]))
        except Exception:                                                    # noqa: BLE001
            pass
    await db_del(f"ytu/{uid}")
    await db_del(f"ytjob/{uid}")
    await release_lock(uid)


async def _yt_handover(bot, uid: int, job: dict) -> None:
    job["hops"] = int(job.get("hops", 0)) + 1
    await db_put(f"locks/{uid}", time.time())                                # keep the user's lock alive while chaining
    if job["hops"] <= 60 and await _yt_chain(uid, job):
        return
    try:                                                                     # fallback: a button
        await bot.edit_message_text(tx(job["lang"], "yt_part", k=job["k"] + 1, n=max(job["k"] + 1, job["n"]), bar=bar(3)),
                                    job["chat"], job["mid"], parse_mode=ParseMode.HTML,
                                    reply_markup=Kb([[Btn(tx(job["lang"], "yt_cont"), callback_data="yt_cont")]]))
    except TelegramError:
        pass
    await release_lock(uid)


async def _yt_chain(uid: int, job: dict) -> bool:
    if not _SELF_URL or not TOKEN:
        return False
    rid = secrets.token_hex(5)
    job["rid"] = rid
    await db_put(f"ytjob/{uid}", job)
    await db_del(f"ytack/{uid}")
    sig = hmac.new(TOKEN.encode(), f"yt:{uid}:{rid}".encode(), hashlib.sha256).hexdigest()
    hdr = {"x-telegram-bot-api-secret-token": WEBHOOK_SECRET} if WEBHOOK_SECRET else {}
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(10.0, read=1.2)) as c:
            await c.post(_SELF_URL, json={"_jt_chain": 2, "uid": uid, "rid": rid, "sig": sig}, headers=hdr)
    except (httpx.ReadTimeout, httpx.WriteTimeout):
        pass
    except Exception as e:                                                   # noqa: BLE001
        log.info("yt chain post: %r", e)
    for _ in range(9):
        if await db_get(f"ytack/{uid}") == rid:
            return True
        await asyncio.sleep(0.7)
    return False


async def ytchain_run(body: dict) -> dict:
    started = time.monotonic()
    uid, rid, sig = body.get("uid"), body.get("rid"), body.get("sig")
    if not (isinstance(uid, int) and isinstance(rid, str) and isinstance(sig, str) and TOKEN):
        return {"ok": False}
    good = hmac.new(TOKEN.encode(), f"yt:{uid}:{rid}".encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(good, sig):
        return {"ok": False}
    async with new_client() as client:
        token = _http_ctx.set(client)
        try:
            ptb = await get_ptb()
            await load_cfg()
            job = await db_get(f"ytjob/{uid}")
            if not (isinstance(job, dict) and job.get("rid") == rid):
                return {"ok": False}
            job.pop("rid", None)
            await db_put(f"ytjob/{uid}", job)
            await db_put(f"ytack/{uid}", rid)
            await _yt_run(ptb.bot, uid, job, started)
        except Exception as e:                                               # noqa: BLE001
            log.error("ytchain: %s", traceback.format_exc())
            try:
                await report_error(_BotOnly((await get_ptb()).bot), e, "ytchain")
            except Exception:                                                # noqa: BLE001
                pass
            await release_lock(uid)
        finally:
            _http_ctx.reset(token)
    return {"ok": True}


# ══════════════════════════════════════════════════════════════════════════════
# 9g · PHOTO → EMOJI GRID   (1×1 · 2×2 · 3×3 · 4×4 · 6×6 custom-emoji packs from any picture)
# ══════════════════════════════════════════════════════════════════════════════
PEM_SIZES = (1, 2, 3, 4, 6)
PEM_FITS = ("blur", "fit", "crop", "str")
PEM_SHAPES = ("sq", "rd", "ci")
PEM_MAX_BYTES = 19_000_000
_PEM_CACHE: dict = {}                                                    # file_id → bytes (tiny in-process cache)

PEM_L = {
    "ku": {
        "b_pem": "🖼 وێنە بۆ ئیمۆجی",
        "pem_ask": "🖼 <b>وێنەکەت بنێرە</b>\n\nوێنەکە دەکەم بە پاکێجی ئیمۆجی پریمیۆم:\n<b>1×1 · 2×2 · 3×3 · 4×4 · 6×6</b>\n\nئێستا وێنەکە بنێرە، پاشان قەبارەی گرێد هەڵبژێرە.",
        "pem_cap": "🖼 <b>{g}×{g}</b>  ·  🧩 {n} ئیمۆجی\n{fit}  ·  {shape}\n\n<i>قەبارە و شێوە هەڵبژێرە، پاشان ✅ بکێشە</i>",
        "pem_bad": "⚠️ ئەم وێنەیە نەخوێنرایەوە، وێنەیەکی تر (JPG / PNG) بنێرە.",
        "pem_big": "⚠️ وێنەکە زۆر گەورەیە (زیاتر لە ١٩MB).",
        "pem_expired": "⌛ ئەم وێنەیە بەسەرچووە، وێنەیەکی نوێ بنێرە.",
        "pem_working": "⏳ <b>دروستکردنی ئیمۆجییەکان...</b>\nچەند چرکەیەک چاوەڕێ بکە.",
        "pem_done": "✅ <b>پاکێجی ئیمۆجی ئامادەیە!</b>\n\n📦 {n} ئیمۆجی ({g}×{g})\n👇 دوگمەکە بکێشە و زیادی بکە.\n\n✨ ئەمەش ئەنجامەکەیە، نامەی خوارەوە کۆپی بکە و بینێرە بۆ هەر چاتێک:",
        "pem_done_plain": "✅ <b>پاکێجی ئیمۆجی ئامادەیە!</b>\n\n📦 {n} ئیمۆجی ({g}×{g})\n👇 دوگمەکە بکێشە و زیادی بکە.",
        "pem_fit_crop": "✂️ بڕین", "pem_fit_blur": "🖼 تەواوی وێنە", "pem_fit_fit": "◻️ بێ پشتەوە", "pem_fit_str": "↔️ کێشان",
        "pem_sh_sq": "⬜ ئاسایی", "pem_sh_rd": "🟦 گۆشە خڕ", "pem_sh_ci": "⚪ بازنە",
        "b_pem_make": "✅ دروستکردنی ئیمۆجی", "b_pem_new": "🖼 وێنەی نوێ", "b_pem_rot": "🔄 سووڕاندن",
    },
    "en": {
        "b_pem": "🖼 Photo to Emoji",
        "pem_ask": "🖼 <b>Send your photo</b>\n\nI turn it into a premium emoji pack:\n<b>1×1 · 2×2 · 3×3 · 4×4 · 6×6</b>\n\nSend the picture now, then choose the grid size.",
        "pem_cap": "🖼 <b>{g}×{g}</b>  ·  🧩 {n} emoji\n{fit}  ·  {shape}\n\n<i>Choose size and shape, then press ✅</i>",
        "pem_bad": "⚠️ I could not read this picture, send another one (JPG / PNG).",
        "pem_big": "⚠️ The picture is too large (over 19 MB).",
        "pem_expired": "⌛ This picture expired, send a new one.",
        "pem_working": "⏳ <b>Creating your emoji...</b>\nJust a few seconds.",
        "pem_done": "✅ <b>Your emoji pack is ready!</b>\n\n📦 {n} emoji ({g}×{g})\n👇 Tap the button to add it.\n\n✨ Here is the result, copy the message below and send it in any chat:",
        "pem_done_plain": "✅ <b>Your emoji pack is ready!</b>\n\n📦 {n} emoji ({g}×{g})\n👇 Tap the button to add it.",
        "pem_fit_crop": "✂️ Crop", "pem_fit_blur": "🖼 Whole photo", "pem_fit_fit": "◻️ No backdrop", "pem_fit_str": "↔️ Stretch",
        "pem_sh_sq": "⬜ Normal", "pem_sh_rd": "🟦 Rounded", "pem_sh_ci": "⚪ Circle",
        "b_pem_make": "✅ Create emoji", "b_pem_new": "🖼 New photo", "b_pem_rot": "🔄 Rotate",
    },
    "ar": {
        "b_pem": "🖼 صورة إلى إيموجي",
        "pem_ask": "🖼 <b>أرسل صورتك</b>\n\nسأحوّلها إلى حزمة إيموجي مميزة:\n<b>1×1 · 2×2 · 3×3 · 4×4 · 6×6</b>\n\nأرسل الصورة الآن ثم اختر حجم الشبكة.",
        "pem_cap": "🖼 <b>{g}×{g}</b>  ·  🧩 {n} إيموجي\n{fit}  ·  {shape}\n\n<i>اختر الحجم والشكل ثم اضغط ✅</i>",
        "pem_bad": "⚠️ تعذّرت قراءة الصورة، أرسل صورة أخرى (JPG / PNG).",
        "pem_big": "⚠️ الصورة كبيرة جدًا (أكثر من 19 ميغابايت).",
        "pem_expired": "⌛ انتهت صلاحية هذه الصورة، أرسل صورة جديدة.",
        "pem_working": "⏳ <b>جارٍ إنشاء الإيموجي...</b>\nبضع ثوانٍ فقط.",
        "pem_done": "✅ <b>حزمة الإيموجي جاهزة!</b>\n\n📦 {n} إيموجي ({g}×{g})\n👇 اضغط الزر لإضافتها.\n\n✨ هذه النتيجة، انسخ الرسالة أدناه وأرسلها في أي محادثة:",
        "pem_done_plain": "✅ <b>حزمة الإيموجي جاهزة!</b>\n\n📦 {n} إيموجي ({g}×{g})\n👇 اضغط الزر لإضافتها.",
        "pem_fit_crop": "✂️ قص", "pem_fit_blur": "🖼 الصورة كاملة", "pem_fit_fit": "◻️ بدون خلفية", "pem_fit_str": "↔️ تمديد",
        "pem_sh_sq": "⬜ عادي", "pem_sh_rd": "🟦 زوايا دائرية", "pem_sh_ci": "⚪ دائرة",
        "b_pem_make": "✅ إنشاء الإيموجي", "b_pem_new": "🖼 صورة جديدة", "b_pem_rot": "🔄 تدوير",
    },
}
for _lg, _d in PEM_L.items():
    L.setdefault(_lg, {}).update(_d)


class PemError(Exception):
    pass


def _pem_crisp(im):
    """v33: sharpen the colour channels only (no halo on the transparent edge) after the big down-scale."""
    try:
        a = im.getchannel("A")
        rgb = im.convert("RGB").filter(_PF.UnsharpMask(radius=1.1, percent=85, threshold=2))
        rgb = _PI.blend(rgb, rgb.filter(_PF.SMOOTH_MORE), 0.0)
        out = rgb.convert("RGBA")
        out.putalpha(a)
        return out
    except Exception:
        return im


def _pem_compose(raw: bytes, g: int, fit: str, sh: str, rot: int):
    """The whole picture as one (g·100)×(g·100) RGBA image."""
    from PIL import ImageOps                                              # type: ignore
    try:
        im = _PI.open(io.BytesIO(raw))
        if im.width * im.height > 80_000_000:
            raise PemError("big")
        im = ImageOps.exif_transpose(im)
        im.thumbnail((2400, 2400))
        im = im.convert("RGBA")
    except PemError:
        raise
    except Exception as e:                                               # noqa: BLE001
        raise PemError("bad") from e
    if rot % 4:
        im = im.rotate(-90 * (rot % 4), expand=True)
    S = g * EMO_T
    if fit == "blur":                                                     # the WHOLE picture, on a blurred copy of itself (no empty tiles, nothing cut)
        from PIL import ImageFilter                                       # type: ignore
        bgim = ImageOps.fit(im, (S, S), _PI.LANCZOS).filter(ImageFilter.GaussianBlur(max(4, S // 28)))
        bgim = _PI.blend(bgim, _PI.new("RGBA", (S, S), (0, 0, 0, 255)), 0.28)
        k = min(S / im.width, S / im.height)
        w, h = max(1, round(im.width * k)), max(1, round(im.height * k))
        bgim.alpha_composite(im.resize((w, h), _PI.LANCZOS), ((S - w) // 2, (S - h) // 2))
        out = bgim
    elif fit == "fit":
        k = min(S / im.width, S / im.height)
        w, h = max(1, round(im.width * k)), max(1, round(im.height * k))
        out = _PI.new("RGBA", (S, S), (0, 0, 0, 0))
        out.paste(im.resize((w, h), _PI.LANCZOS), ((S - w) // 2, (S - h) // 2))
    elif fit == "str":
        out = im.resize((S, S), _PI.LANCZOS, reducing_gap=3.0)
    else:
        out = ImageOps.fit(im, (S, S), _PI.LANCZOS, centering=(0.5, 0.5))
    out = _pem_crisp(out)
    if sh in ("rd", "ci"):
        ss = 3
        m = _PI.new("L", (S * ss, S * ss), 0)
        d = _PD.Draw(m)
        if sh == "ci":
            d.ellipse((0, 0, S * ss - 1, S * ss - 1), fill=255)
        else:
            d.rounded_rectangle((0, 0, S * ss - 1, S * ss - 1), radius=int(S * ss * 0.2), fill=255)
        m = m.resize((S, S), _PI.LANCZOS)
        out.putalpha(_PC.multiply(out.getchannel("A"), m))
    return out


def _pem_tiles(img, g: int) -> list:
    T = EMO_T
    return [img.crop((c * T, r * T, (c + 1) * T, (r + 1) * T)) for r in range(g) for c in range(g)]


def _pem_preview(img, g: int, bgc: str = "1c2733") -> bytes:
    """The picture on a plain background with small gaps, so the user sees how it will be cut."""
    P = 720
    im = img.resize((P, P), _PI.LANCZOS)
    bg = _PI.new("RGB", (P, P), _hx(bgc))
    bg.paste(im, (0, 0), im)
    d = _PD.Draw(bg)
    for k in range(1, g):
        x = round(k * P / g)
        d.rectangle((x - 2, 0, x + 1, P), fill=_hx(bgc))
        d.rectangle((0, x - 2, P, x + 1), fill=_hx(bgc))
    b = io.BytesIO()
    bg.save(b, "JPEG", quality=90)
    return b.getvalue()


async def pem_get(uid: int) -> dict | None:
    d = await session_get(f"pem_{uid}")
    if (isinstance(d, dict) and d.get("fid") and d.get("g") in PEM_SIZES and d.get("fit") in PEM_FITS
            and d.get("sh") in PEM_SHAPES):
        return d
    return None


async def pem_waiting(uid: int) -> bool:
    d = await session_get(f"pem_{uid}")
    return bool(isinstance(d, dict) and d.get("wait"))


async def pem_arm(uid: int) -> None:
    d = await session_get(f"pem_{uid}") or {}
    d["wait"] = 1
    await session_save(f"pem_{uid}", d)


async def _pem_raw(ctx, fid: str) -> bytes:
    if fid in _PEM_CACHE:
        return _PEM_CACHE[fid]
    f = await ctx.bot.get_file(fid)
    raw = bytes(await f.download_as_bytearray())
    if len(_PEM_CACHE) >= 6:
        _PEM_CACHE.pop(next(iter(_PEM_CACHE)))
    _PEM_CACHE[fid] = raw
    return raw


def _pem_kb(st: dict, lang: str) -> Kb:
    rows = [[Btn(("✅ " if st["g"] == n else "") + f"{n}×{n}", callback_data=f"pem_g_{n}") for n in PEM_SIZES],
            [Btn(("✅ " if st["fit"] == k else "") + tx(lang, "pem_fit_" + k), callback_data=f"pem_f_{k}") for k in PEM_FITS],
            [Btn(("✅ " if st["sh"] == k else "") + tx(lang, "pem_sh_" + k), callback_data=f"pem_s_{k}") for k in PEM_SHAPES],
            [Btn(tx(lang, "b_pem_rot"), callback_data="pem_r"), Btn(tx(lang, "b_pem_new"), callback_data="pem_new")],
            [Btn(tx(lang, "b_pem_make"), callback_data="pem_make")],
            [Btn(tx(lang, "b_emo_my"), callback_data="emo_my")],
            back_row(lang, "ask_sticker")]
    return Kb(rows)


def _pem_caption(st: dict, lang: str) -> str:
    g = st["g"]
    return pe_text(tx(lang, "pem_cap", g=g, n=g * g, fit=tx(lang, "pem_fit_" + st["fit"]), shape=tx(lang, "pem_sh_" + st["sh"])))


async def pem_view(ctx, st: dict, lang: str) -> tuple:
    if not _PIL_OK:
        raise PemError("nopil")
    raw = await _pem_raw(ctx, st["fid"])
    img = await asyncio.to_thread(_pem_compose, raw, st["g"], st["fit"], st["sh"], int(st.get("rot", 0)))
    blob = await asyncio.to_thread(_pem_preview, img, st["g"])
    return blob, _pem_caption(st, lang), _pem_kb(st, lang)


def _pem_err(e: Exception, lang: str) -> str:
    return tx(lang, {"big": "pem_big", "nopil": "emo_nopil"}.get(str(e), "pem_bad"))


async def pem_on_photo(update: Update, ctx, lang: str) -> None:
    msg, uid = update.effective_message, update.effective_user.id
    if not await gate_message(update, ctx, uid, lang):
        return
    fid, size = _photo_file(msg)
    if size > PEM_MAX_BYTES:
        return await msg.reply_text(tx(lang, "pem_big"))
    old = await pem_get(uid) or {}
    st = {"fid": fid, "g": old.get("g", 3), "fit": (old.get("fit") if old.get("fit") in ("blur", "fit", "str") else "blur"), "sh": "sq", "rot": 0, "wait": 0}       # v64: every new photo starts square (no rounded/circle corners = no empty corners)
    await chat_action(ctx, msg.chat_id, "upload_photo")
    try:
        blob, cap, kb = await pem_view(ctx, st, lang)
    except PemError as e:
        return await msg.reply_text(_pem_err(e, lang))
    except Exception as e:                                               # noqa: BLE001
        await report_error(ctx, e, "pem_photo")
        return await msg.reply_text(tx(lang, "pem_bad"))
    await session_save(f"pem_{uid}", dict(st))
    await ctx.bot.send_photo(msg.chat_id, InputFile(blob, filename="grid.jpg"), caption=cap, reply_markup=kb, **_UP)


async def pem_refresh(cb: CB, st: dict) -> None:
    await cb.answer()
    chat_id = cb.q.message.chat_id
    try:
        blob, cap, kb = await pem_view(cb.ctx, st, cb.lang)
    except Exception as e:                                               # noqa: BLE001
        if not isinstance(e, PemError):
            await report_error(cb.ctx, e, "pem_render")
        return await cb.ctx.bot.send_message(chat_id, _pem_err(e, cb.lang))
    await session_save(f"pem_{cb.uid}", dict(st))
    try:
        await cb.q.message.edit_media(InputMediaPhoto(blob, filename="grid.jpg", caption=cap, parse_mode=ParseMode.HTML),
                                      reply_markup=kb, **_UP)
        return
    except BadRequest as e:
        if "not modified" in str(e).lower():
            return
        log.warning("pem edit_media failed, resending: %s", e)
    except Exception as e:                                               # noqa: BLE001
        log.warning("pem edit_media failed, resending: %s", e)
    try:                                                                 # fallback: always show the change
        await cb.ctx.bot.send_photo(chat_id, InputFile(blob, filename="grid.jpg"), caption=cap, reply_markup=kb,
                                    parse_mode=ParseMode.HTML, **_UP)
        try:
            await cb.q.message.delete()
        except TelegramError:
            pass
    except Exception as e:                                               # noqa: BLE001
        await report_error(cb.ctx, e, "pem_resend")


async def pem_make(cb: CB, st: dict) -> None:
    uid, lang = cb.uid, cb.lang
    if not is_vip(uid) and not is_admin(uid):
        day = datetime.now(timezone.utc).strftime("%Y%m%d")
        used = await db_get(f"emocnt/{uid}/{day}", 0)
        if isinstance(used, int) and used >= EMO_DAILY_FREE:
            return await cb.answer(plain(cb.t("emo_limit", n=EMO_DAILY_FREE)), True)
    last = await db_get(f"emolock/{uid}")
    if isinstance(last, (int, float)) and time.time() - last < 70:
        return await cb.answer(plain(cb.t("emo_busy")), True)
    await db_put(f"emolock/{uid}", time.time())
    await cb.answer("⏳")
    msg = cb.q.message
    g = st["g"]
    try:
        try:
            await msg.edit_caption(caption=pe_text(cb.t("pem_working")), parse_mode=ParseMode.HTML)
        except TelegramError:
            pass
        raw = await _pem_raw(cb.ctx, st["fid"])
        img = await asyncio.to_thread(_pem_compose, raw, g, st["fit"], st["sh"], int(st.get("rot", 0)))
        blobs = []
        for t in _pem_tiles(img, g):
            b = io.BytesIO()
            t.save(b, "PNG", optimize=True)
            blobs.append(b.getvalue())
        hx = secrets.token_hex(3)
        name, title, label = f"p{uid}_{hx}_by_{BOT_USERNAME}", f"Created in @{EMO_CREDIT}", f"🖼 {g}×{g}"
        from telegram import InputSticker                                # type: ignore

        def mk(b: bytes):
            f = io.BytesIO(b)
            f.name = "e.png"
            try:
                return InputSticker(sticker=f, emoji_list=["🖼"], format="static")
            except TypeError:
                return InputSticker(sticker=f, emoji_list=["🖼"])
        try:
            await cb.ctx.bot.create_new_sticker_set(user_id=uid, name=name, title=title, stickers=[mk(b) for b in blobs],
                                                    sticker_type="custom_emoji", **_UP)
        except TypeError:
            await cb.ctx.bot.create_new_sticker_set(user_id=uid, name=name, title=title, stickers=[mk(b) for b in blobs],
                                                    sticker_type="custom_emoji", sticker_format="static", **_UP)
        await db_put(f"emopacks/{uid}/{hx}", {"name": name, "title": title, "label": label, "n": len(blobs), "ts": int(time.time())})
        await db_incr(f"emocnt/{uid}/{datetime.now(timezone.utc).strftime('%Y%m%d')}")
        kb = Kb([[Btn("➕ " + label, url=_emo_pack_url(name))], [Btn(tx(lang, "b_emo_my"), callback_data="emo_my")]])
        ids = []
        try:
            ss = await cb.ctx.bot.get_sticker_set(name)
            ids = [s.custom_emoji_id for s in ss.stickers if s.custom_emoji_id]
        except TelegramError as e:
            log.info("pem get_sticker_set: %s", e)
        chat = msg.chat_id
        ok = False
        if len(ids) == g * g:
            grid = "\n".join("".join(f'<tg-emoji emoji-id="{ids[r * g + c]}">🖼</tg-emoji>' for c in range(g)) for r in range(g))
            try:
                await cb.ctx.bot.send_message(chat, tx(lang, "pem_done", n=g * g, g=g), reply_markup=kb)
                await cb.ctx.bot.send_message(chat, grid)
                ok = True
            except TelegramError as e:
                log.info("pem send grid: %s", e)
        if not ok:
            await cb.ctx.bot.send_message(chat, tx(lang, "pem_done_plain", n=g * g, g=g), reply_markup=kb)
    except PemError as e:
        await cb.ctx.bot.send_message(msg.chat_id, _pem_err(e, lang))
    except BadRequest as e:
        log.info("pem create set: %s", e)
        await report_error(cb.ctx, e, "pem_create")
        await cb.ctx.bot.send_message(msg.chat_id, tx(lang, "emo_fail"))
    except Exception as e:                                               # noqa: BLE001
        await report_error(cb.ctx, e, "pem_make")
        await cb.ctx.bot.send_message(msg.chat_id, tx(lang, "emo_fail"))
    finally:
        await db_del(f"emolock/{uid}")
        try:
            await msg.edit_caption(caption=_pem_caption(st, lang), parse_mode=ParseMode.HTML, reply_markup=_pem_kb(st, lang))
        except TelegramError:
            pass


async def pem_route(cb: CB, data: str) -> None:
    uid = cb.uid
    if data == "pem_new":
        await cb.answer()
        await pem_arm(uid)
        return await cb.q.message.reply_text(cb.t("pem_ask"))
    st = await pem_get(uid)
    if not st:
        return await cb.answer(plain(cb.t("pem_expired")), True)
    if data == "pem_make":
        return await pem_make(cb, st)
    if data == "pem_r":
        st["rot"] = (int(st.get("rot", 0)) + 1) % 4
        return await pem_refresh(cb, st)
    m = re.fullmatch(r"pem_([gfs])_(\w+)", data)
    if m:
        k, v = m.groups()
        if k == "g" and v.isdigit() and int(v) in PEM_SIZES:
            st["g"] = int(v)
        elif k == "f" and v in PEM_FITS:
            st["fit"] = v
        elif k == "s" and v in PEM_SHAPES:
            st["sh"] = v
        else:
            return await cb.answer()
        return await pem_refresh(cb, st)
    await cb.answer()


async def cmd_photoemoji(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    ud, lang = await ensure_user(update, ctx)
    if not await gate_message(update, ctx, update.effective_user.id, lang):
        return
    await pem_arm(update.effective_user.id)
    await update.effective_message.reply_text(tx(lang, "pem_ask"))



# ══════════════════════════════════════════════════════════════════════════════
# 12 · TELEGRAM APPLICATION + FASTAPI WEBHOOK
# ══════════════════════════════════════════════════════════════════════════════
def build_application() -> Application:
    ptb = (
        ApplicationBuilder()
        .token(TOKEN)
        .updater(None)                                   # we feed updates ourselves
        .defaults(Defaults(parse_mode=ParseMode.HTML))
        .connect_timeout(15).read_timeout(30).write_timeout(30).pool_timeout(15)
        .build()
    )
    ptb.add_handler(CommandHandler("start", cmd_start))
    ptb.add_handler(CallbackQueryHandler(on_callback))
    ptb.add_handler(ChatMemberHandler(on_my_chat_member, ChatMemberHandler.MY_CHAT_MEMBER))
    ptb.add_handler(CommandHandler("refund", cmd_refund))
    ptb.add_handler(CommandHandler("help", cmd_help))          # v17: /help was defined but never registered
    ptb.add_handler(CommandHandler("emoji", cmd_emoji))         # v28: premium-emoji studio
    ptb.add_handler(CommandHandler("emofonts", cmd_emofonts))   # v28: owner-only font check
    ptb.add_handler(CommandHandler("letters", cmd_letters))            # v31: letters studio
    ptb.add_handler(CommandHandler("photoemoji", cmd_photoemoji))   # v29: photo → emoji grid
    ptb.add_handler(CommandHandler("ping", cmd_ping))           # v17: same for /ping (owner only)
    ptb.add_handler(PreCheckoutQueryHandler(on_pre_checkout))
    ptb.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, on_paid))
    ptb.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND & ~filters.StatusUpdate.ALL, on_message))
    ptb.add_error_handler(on_error)
    return ptb


class _BotOnly:
    """Minimal stand-in for a PTB context (just `.bot`) used outside handlers."""
    def __init__(self, bot):
        self.bot = bot


_ptb: Application | None = None
_ptb_loop = None
_seen_updates: dict = {}


async def get_ptb() -> Application:
    """One Application per warm instance; rebuilt if the event loop changed."""
    global _ptb, _ptb_loop
    loop = asyncio.get_running_loop()
    if _ptb is None or _ptb_loop is not loop:
        _ptb = build_application()
        await _ptb.initialize()
        _ptb_loop = loop
    return _ptb


def _duplicate(update_id: int) -> bool:
    """Telegram re-sends an update if we answer too slowly; ignore repeats."""
    now = time.time()
    for k in [k for k, t in _seen_updates.items() if now - t > 300]:
        _seen_updates.pop(k, None)
    if update_id in _seen_updates:
        return True
    _seen_updates[update_id] = now
    return False


@app.post("/{full_path:path}")
async def webhook(req: Request, full_path: str = ""):
    if not TOKEN:
        return JSONResponse({"ok": False, "error": "BOT_TOKEN is missing"}, status_code=500)
    if WEBHOOK_SECRET:
        got = req.headers.get("x-telegram-bot-api-secret-token", "")
        if not hmac.compare_digest(got, WEBHOOK_SECRET):
            return JSONResponse({"ok": False, "error": "forbidden"}, status_code=403)
    try:
        body = await req.json()
    except Exception:
        return JSONResponse({"ok": False, "error": "bad json"}, status_code=400)
    global _SELF_URL
    host = (req.headers.get("x-forwarded-host") or req.headers.get("host") or "").split(",")[0].strip()
    if host:
        _SELF_URL = f"https://{host}{req.url.path}"
    if isinstance(body, dict) and body.get("_jt_chain") == 2:             # v34: YouTube parts hand-over
        return await ytchain_run(body)
    if isinstance(body, dict) and body.get("_jt_chain"):                  # v32: automatic hand-over of a long job (see _lt_chain)
        return await alchain_run(body)

    async with new_client() as client:
        token = _http_ctx.set(client)
        try:
            ptb = await get_ptb()
            update = Update.de_json(body, ptb.bot)
            if update is None or _duplicate(update.update_id):
                return {"ok": True}
            await load_cfg()
            await ptb.process_update(update)
        except Exception as e:                            # never let Telegram see a 5xx → no retry storm
            log.error("WEBHOOK ERROR: %s", traceback.format_exc())
            try:
                ptb = await get_ptb()
                await report_error(_BotOnly(ptb.bot), e, "webhook")
            except Exception:
                pass
        finally:
            _http_ctx.reset(token)
    return {"ok": True}


@app.get("/cron/follows")
async def cron_follows(req: Request):
    """Called by a scheduler (Vercel Cron or any free pinger): announce new videos of followed accounts."""
    if not CRON_SECRET:
        return JSONResponse({"ok": False, "error": "CRON_SECRET is not set"}, status_code=403)
    try:
        allowed = (hmac.compare_digest(req.headers.get("authorization", ""), f"Bearer {CRON_SECRET}")
                   or hmac.compare_digest(req.query_params.get("key", ""), CRON_SECRET))
    except TypeError:
        allowed = False
    if not allowed:
        return JSONResponse({"ok": False, "error": "forbidden"}, status_code=403)
    async with new_client() as client:
        token = _http_ctx.set(client)
        try:
            ptb = await get_ptb()
            await load_cfg()
            stats = await run_follow_checks(_BotOnly(ptb.bot))
        except Exception as e:                                          # noqa: BLE001
            log.error("CRON ERROR: %s", traceback.format_exc())
            return JSONResponse({"ok": False, "error": str(e)[:200]}, status_code=500)
        finally:
            _http_ctx.reset(token)
    return {"ok": True, **stats}


# ══════════════════════════════════════════════════════════════════════════════
# 13 · STATUS PAGE  (GET /)  — public overview, private diagnostics with ?key=
# ══════════════════════════════════════════════════════════════════════════════
_PAGE = """<!doctype html>
<html lang="ckb" dir="rtl"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>JackTik · Status</title>
<style>
:root{--bg:#0b0f1a;--card:#131a2b;--line:#1f2942;--tx:#e8ecf5;--mut:#8b97b5;--ok:#22c55e;--warn:#f59e0b;--bad:#ef4444;--acc:#ff6b35}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;background:radial-gradient(1200px 600px at 80% -10%,#1b2540 0,transparent 60%),var(--bg);
color:var(--tx);font-family:system-ui,-apple-system,"Segoe UI",Tahoma,Arial,sans-serif;display:flex;justify-content:center;padding:32px 16px}
.wrap{width:100%;max-width:640px}
.hero{text-align:center;margin-bottom:24px}
.logo{width:72px;height:72px;border-radius:22px;margin:0 auto 14px;display:grid;place-items:center;font-size:34px;
background:linear-gradient(135deg,#ff6b35,#ff2d75);box-shadow:0 12px 40px rgba(255,80,80,.35)}
h1{margin:0;font-size:26px;letter-spacing:.3px} .sub{color:var(--mut);margin-top:6px;font-size:14px}
.badge{display:inline-flex;gap:8px;align-items:center;margin-top:14px;padding:8px 16px;border-radius:999px;font-weight:600;font-size:14px}
.badge.ok{background:rgba(34,197,94,.12);color:var(--ok);border:1px solid rgba(34,197,94,.35)}
.badge.bad{background:rgba(239,68,68,.12);color:var(--bad);border:1px solid rgba(239,68,68,.35)}
.dot{width:9px;height:9px;border-radius:50%;background:currentColor;box-shadow:0 0 0 4px rgba(255,255,255,.06)}
.card{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:6px 18px;margin-top:16px}
.card h2{font-size:13px;color:var(--mut);font-weight:600;margin:14px 0 4px;text-transform:uppercase;letter-spacing:.8px}
.row{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:13px 0;border-bottom:1px solid var(--line);font-size:15px}
.row:last-child{border-bottom:0} .row small{display:block;color:var(--mut);font-size:12px;margin-top:3px}
.pill{padding:4px 12px;border-radius:999px;font-size:12.5px;font-weight:700;white-space:nowrap}
.pill.ok{background:rgba(34,197,94,.14);color:var(--ok)} .pill.warn{background:rgba(245,158,11,.14);color:var(--warn)}
.pill.bad{background:rgba(239,68,68,.14);color:var(--bad)}
code{direction:ltr;unicode-bidi:embed;background:#0d1322;border:1px solid var(--line);padding:2px 8px;border-radius:8px;font-size:12.5px;color:#c9d3ee;word-break:break-all}
.foot{text-align:center;color:var(--mut);font-size:12.5px;margin:22px 0 8px}
.foot a{color:var(--acc);text-decoration:none}
</style></head><body><div class="wrap">
<div class="hero"><div class="logo">🎬</div><h1>JackTik Bot</h1>
<div class="sub">TikTok Downloader · Telegram · v32</div>
<div class="badge __BADGE__"><span class="dot"></span>__BADGE_TEXT__</div></div>
__BODY__
<div class="foot">Made with ♥ by <a href="https://t.me/__DEV__">__DEV_TXT__</a> · <a href="__CH__">Channel</a></div>
</div></body></html>"""


def _row(label: str, state: str, text: str, hint: str = "") -> str:
    h = f"<small>{esc(hint)}</small>" if hint else ""
    return (f'<div class="row"><div>{esc(label)}{h}</div>'
            f'<span class="pill {state}">{esc(text)}</span></div>')


@app.get("/{full_path:path}")
async def status_page(req: Request, full_path: str = ""):
    checks = [
        _row("BOT_TOKEN", "ok" if TOKEN else "bad", "✓ Set" if TOKEN else "✗ Missing", "" if TOKEN else "Vercel → Settings → Environment Variables"),
        _row("DB_URL", "ok" if DB_URL else "bad", "✓ Set" if DB_URL else "✗ Missing"),
        _row("DB_SECRET", "ok" if DB_SECRET else "warn", "✓ Set" if DB_SECRET else "Not set", "" if DB_SECRET else "Needed unless your database rules are public"),
        _row("WEBHOOK_SECRET", "ok" if WEBHOOK_SECRET else "warn", "✓ Enabled" if WEBHOOK_SECRET else "Recommended",
             "" if WEBHOOK_SECRET else "Without it anyone who knows the URL can forge updates"),
        _row("ffmpeg", "ok" if ffmpeg_path() else "warn", "✓ Found" if ffmpeg_path() else "Missing",
             "" if ffmpeg_path() else "Add imageio-ffmpeg to requirements.txt (short GIF + animated sticker)"),
        _row("Pillow", "ok" if importlib.util.find_spec("PIL") else "warn",
             "✓ Found" if importlib.util.find_spec("PIL") else "Missing",
             "" if importlib.util.find_spec("PIL") else "Add Pillow to requirements.txt (static sticker fallback)"),
        _row("CRON_SECRET", "ok" if CRON_SECRET else "warn", "✓ Set" if CRON_SECRET else "Not set",
             "" if CRON_SECRET else "Needed for 🔔 follow alerts (/cron/follows)"),
        _row("Sticker fonts", "ok" if all(_custom_font(k)[0] for k in ("kurdish", "english")) else "warn", fonts_status(),
             "" if all(_custom_font(k)[0] for k in ("kurdish", "english")) else "Optional: upload kurdish.ttf and english.ttf next to the Python file"),
        _row("libfribidi (Kurdish letter joining)", "ok" if _FRIBIDI["loaded"] else "warn",
             f"✓ {os.path.basename(_FRIBIDI['path'])}" if _FRIBIDI["loaded"] else "not uploaded",
             "" if _FRIBIDI["loaded"] else "Upload libfribidi.so.0 next to the Python file (needed when the engine below is not raqm)"),
        _row("Kurdish text on stickers", "ok" if text_engine() == "raqm" else ("warn" if text_engine() == "plain" else "ok"), text_engine(),
             {"raqm": "", "reshape": "Best quality needs raqm: upload libfribidi.so.0", "plain": "Upload libfribidi.so.0 (or add arabic-reshaper and python-bidi)"}[text_engine()]),
        _row("OWNER_ID", "ok" if OWNER_ID != 5977475208 else "warn", "✓ Custom" if OWNER_ID != 5977475208 else "Default",
             "" if OWNER_ID != 5977475208 else "Set your own Telegram ID — the default belongs to the original developer"),
    ]
    healthy = bool(TOKEN and DB_URL)
    body = f'<div class="card"><h2>Configuration</h2>{"".join(checks)}</div>'

    key = req.query_params.get("key", "")
    if WEBHOOK_SECRET and key and hmac.compare_digest(key, WEBHOOK_SECRET):      # private diagnostics
        rows = []
        async with new_client() as client:
            tok = _http_ctx.set(client)
            try:
                ok, ms = await db_ping()
                rows.append(_row("Firebase", "ok" if ok else "bad", f"{ms} ms" if ok else "Unreachable"))
                if TOKEN:
                    try:
                        ptb = await get_ptb()
                        wi = await ptb.bot.get_webhook_info()
                        rows.append(_row("Webhook", "ok" if wi.url else "bad", "Set" if wi.url else "Not set",
                                         (wi.url or "").split("?")[0]))
                        rows.append(_row("Pending updates", "ok" if wi.pending_update_count < 5 else "warn", str(wi.pending_update_count)))
                        if wi.last_error_message:
                            rows.append(_row("Last Telegram error", "bad", "!", f"{wi.last_error_message} · {wi.last_error_date}"))
                    except Exception as e:                                       # noqa: BLE001
                        rows.append(_row("Telegram API", "bad", "Error", str(e)[:160]))
            finally:
                _http_ctx.reset(tok)
        body += f'<div class="card"><h2>Diagnostics</h2>{"".join(rows)}</div>'
    elif WEBHOOK_SECRET:
        body += '<div class="card"><div class="row"><div>Diagnostics<small>Open this page with <code>?key=WEBHOOK_SECRET</code></small></div></div></div>'

    page = (_PAGE.replace("__BADGE__", "ok" if healthy else "bad")
                 .replace("__BADGE_TEXT__", "Operational" if healthy else "Setup incomplete")
                 .replace("__BODY__", body)
                 .replace("__DEV__", esc(DEV.lstrip("@"))).replace("__DEV_TXT__", esc(DEV))
                 .replace("__CH__", esc(CHANNEL_URL)))
    return HTMLResponse(page, headers={"Cache-Control": "no-store", "X-Robots-Tag": "noindex"})


# ══════════════════════════════════════════════════════════════════════════════
# EMBEDDED FONT — DejaVu Sans Bold (free licence), subset to Latin + Arabic-script letters, zlib + base64.
# Used only for the caption text on photo stickers.
# ══════════════════════════════════════════════════════════════════════════════
_FONT_Z = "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"
