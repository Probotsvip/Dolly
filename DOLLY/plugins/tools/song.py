# ============================================================================
# Copyright © 2026 Jay (@INNOCENT_FUCKER)
# Brand / Network: Notty Bots (@Notty_Bots)
#
# Created & Developed by: Jay | https://t.me/INNOCENT_FUCKER
# Official Channel: https://t.me/Notty_Bots
#
# This source code is proprietary and made publicly visible for viewing
# and learning purposes only. All rights reserved.
#
# You may NOT, without prior written permission from the author:
#   - Copy, redistribute, republish, or resell this code (in whole or part)
#   - Rebrand it or present it as your own work
#   - Remove, edit, hide, or replace these author/brand credits
#   - Use it in any commercial or public bot/service
#
# Any permitted use or modification must retain this notice and the
# original author/brand credits in every file.
#
# Violation may result in DMCA takedown and legal action.
#
# Created by Jay | @INNOCENT_FUCKER
# Powered by Notty Bots | @Notty_Bots
# ============================================================================

import asyncio
import os
import aiohttp
import yt_dlp
from pyrogram import filters
from pyrogram.enums import ButtonStyle
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message
from youtube_search import YoutubeSearch

import config
from DOLLY import app
from DOLLY.platforms.Youtube import get_local_media_path, _video_source
from DOLLY.utils.formatters import safe_delete


def time_to_seconds(time_str: str) -> int:
    try:
        parts = str(time_str).split(":")
        return sum(int(x) * 60**i for i, x in enumerate(reversed(parts)))
    except Exception:
        return 0


@app.on_message(filters.command(["song", "music"]) & ~config.BANNED_USERS)
async def song_download(client, message: Message):
    if len(message.command) < 2:
        return await message.reply_text(
            "<blockquote><b>💡 ᴜsᴀɢᴇ :</b> <code>/song [sᴏɴɢ ɴᴀᴍᴇ ᴏʀ ʏᴏᴜᴛᴜʙᴇ ᴜʀʟ]</code></blockquote>\n\n"
            "<b>📢 <a href=\"https://t.me/Notty_Bots\">ɴᴏᴛᴛʏ ʙᴏᴛs</a> • 💬 <a href=\"https://t.me/NottyBotsSupport\">sᴜᴘᴘᴏʀᴛ</a></b>",
            disable_web_page_preview=True,
        )

    try:
        asyncio.create_task(safe_delete(message))
    except Exception:
        pass

    query = " ".join(message.command[1:]).strip()
    mystic = await message.reply_text("<b>🔍 sᴇᴀʀᴄʜɪɴɢ... ᴘʟᴇᴀsᴇ ᴡᴀɪᴛ</b>")

    try:
        # Check if direct url/id
        vid = _video_source(query)
        if not (vid and len(vid) == 11):
            search_results = await asyncio.to_thread(
                lambda: YoutubeSearch(query, max_results=1).to_dict()
            )
            if not search_results:
                return await mystic.edit_text(
                    "<blockquote><b>❌ ɴᴏ ʀᴇsᴜʟᴛs ғᴏᴜɴᴅ</b>\n\nᴘʟᴇᴀsᴇ ᴄʜᴇᴄᴋ ᴛʜᴇ sᴏɴɢ ɴᴀᴍᴇ ᴏʀ ʟɪɴᴋ ᴀɴᴅ ᴛʀʏ ᴀɢᴀɪɴ.</blockquote>",
                    disable_web_page_preview=True,
                )
            result = search_results[0]
            link = f"https://youtube.com{result['url_suffix']}"
            title = result.get("title", "Song")[:60]
            thumbnail = result.get("thumbnails", [""])[0]
            duration = result.get("duration", "04:00")
            vid = _video_source(link)
        else:
            link = f"https://www.youtube.com/watch?v={vid}"
            title = f"Track {vid}"
            thumbnail = f"https://img.youtube.com/vi/{vid}/hqdefault.jpg"
            duration = "04:00"

        await mystic.edit_text("<b>📥 ᴅᴏᴡɴʟᴏᴀᴅɪɴɢ ᴀᴜᴅɪᴏ...</b>")

        # 1. Check local cache
        local_file = get_local_media_path(vid, "audio")
        audio_file = local_file
        cleanup_audio = False

        if not audio_file:
            dl_dir = getattr(config, "DOWNLOAD_DIR", "downloads")
            try:
                os.makedirs(dl_dir, exist_ok=True)
            except Exception:
                dl_dir = "downloads"
                os.makedirs(dl_dir, exist_ok=True)

            ydl_opts = {
                "format": "bestaudio[ext=m4a]/bestaudio/best",
                "outtmpl": os.path.join(dl_dir, f"{vid}.%(ext)s"),
                "quiet": True,
                "no_warnings": True,
            }
            def _extract():
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(link, download=True)
                    return ydl.prepare_filename(info), info.get("title", title), info.get("duration", 0)

            audio_file, dl_title, dl_duration = await asyncio.to_thread(_extract)
            if dl_title:
                title = dl_title
            if dl_duration:
                sec = int(dl_duration)
                duration = f"{sec // 60}:{sec % 60:02d}"

        thumb_path = f"cache/thumb_{vid}.jpg"
        if not os.path.exists(thumb_path) and thumbnail:
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.get(thumbnail, timeout=aiohttp.ClientTimeout(total=5)) as resp:
                        if resp.status == 200:
                            with open(thumb_path, "wb") as f:
                                f.write(await resp.read())
            except Exception:
                thumb_path = None
        elif not os.path.exists(thumb_path):
            thumb_path = None

        caption = (
            f"<blockquote><b>🎧 ᴛɪᴛʟᴇ :</b> <code>{title}</code>\n"
            f"<b>⏱️ ᴅᴜʀᴀᴛɪᴏɴ :</b> <code>{duration}</code>\n"
            f"<b>👤 ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ :</b> {message.from_user.mention}</blockquote>\n\n"
            "<b>📢 <a href=\"https://t.me/Notty_Bots\">ɴᴏᴛᴛʏ ʙᴏᴛs</a> • 💬 <a href=\"https://t.me/NottyBotsSupport\">sᴜᴘᴘᴏʀᴛ</a></b>"
        )

        buttons = InlineKeyboardMarkup([
            [
                InlineKeyboardButton(
                    "📢 ᴜᴘᴅᴀᴛᴇs",
                    url="https://t.me/Notty_Bots",
                    style=ButtonStyle.PRIMARY,
                ),
                InlineKeyboardButton(
                    "💬 sᴜᴘᴘᴏʀᴛ",
                    url="https://t.me/NottyBotsSupport",
                    style=ButtonStyle.PRIMARY,
                ),
            ],
            [
                InlineKeyboardButton(
                    "🗑 ᴄʟᴏsᴇ",
                    callback_data="close",
                    style=ButtonStyle.DANGER,
                ),
            ],
        ])

        await mystic.edit_text("<b>📤 ᴜᴘʟᴏᴀᴅɪɴɢ ᴛᴏ ᴛᴇʟᴇɢʀᴀᴍ...</b>")
        dur_sec = time_to_seconds(duration)

        await message.reply_audio(
            audio=audio_file,
            caption=caption,
            duration=dur_sec,
            performer=app.name,
            title=title,
            thumb=thumb_path if thumb_path and os.path.exists(thumb_path) else None,
            reply_markup=buttons,
        )
        await mystic.delete()

    except Exception as e:
        await mystic.edit_text(
            f"<blockquote><b>❌ ᴅᴏᴡɴʟᴏᴀᴅ ᴇʀʀᴏʀ</b>\n\n<code>{type(e).__name__}: {e}</code></blockquote>\n\n"
            "<b>📢 <a href=\"https://t.me/Notty_Bots\">ɴᴏᴛᴛʏ ʙᴏᴛs</a> • 💬 <a href=\"https://t.me/NottyBotsSupport\">sᴜᴘᴘᴏʀᴛ</a></b>",
            disable_web_page_preview=True,
        )

# ============================================================================
# End of file | © 2026 Jay (@INNOCENT_FUCKER) | Notty Bots (@Notty_Bots)
# Unauthorized copying, rebranding or removal of credits is prohibited.
# https://t.me/Notty_Bots
# ============================================================================
