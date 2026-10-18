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

import asyncio, os, time, aiohttp
import aiohttp
from pyrogram import filters
from DOLLY import app
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup


####

@app.on_message(filters.command(["github", "git"]))
async def github(_, message):
    if len(message.command) != 2:
        return await message.reply_text("<blockquote><b>💡 ᴜsᴀɢᴇ:</b> <code>/git [ɢɪᴛʜᴜʙ_ᴜsᴇʀɴᴀᴍᴇ]</code>\n<b>ᴇ.ɢ. :</b> <code>/git NottyBots</code></blockquote>")

    username = message.text.split(None, 1)[1].strip()
    URL = f'https://api.github.com/users/{username}'

    async with aiohttp.ClientSession() as session:
        async with session.get(URL) as request:
            if request.status == 404:
                return await message.reply_text(f"<blockquote>❌ <b>ɢɪᴛʜᴜʙ ᴜsᴇʀ '{username}' ɴᴏᴛ ғᴏᴜɴᴅ.</b></blockquote>")
            if request.status != 200:
                return await message.reply_text(f"<blockquote>❌ <b>ɢɪᴛʜᴜʙ ᴀᴘɪ ᴇʀʀᴏʀ: {request.status}</b></blockquote>")

            result = await request.json()

    url = result.get('html_url', f"https://github.com/{username}")
    name = result.get('name') or username
    company = result.get('company') or "None"
    bio = result.get('bio') or "No bio available"
    created_at = result.get('created_at', 'Unknown')
    avatar_url = result.get('avatar_url')
    blog = result.get('blog') or "None"
    location = result.get('location') or "None"
    repositories = result.get('public_repos', 0)
    followers = result.get('followers', 0)
    following = result.get('following', 0)

    caption = f"""<blockquote><b>⚡ ɢɪᴛʜᴜʙ ɪɴғᴏ : {name}</b>

<b>👤 ᴜsᴇʀɴᴀᴍᴇ :</b> <code>{username}</code>
<b>📝 ʙɪᴏ :</b> {bio}
<b>🔗 ᴘʀᴏғɪʟᴇ :</b> <a href="{url}">[ ᴛᴀᴘ ʜᴇʀᴇ ]</a>
<b>🏢 ᴄᴏᴍᴘᴀɴʏ :</b> {company}
<b>📅 ᴄʀᴇᴀᴛᴇᴅ ᴏɴ :</b> <code>{created_at}</code>
<b>📦 ʀᴇᴘᴏsɪᴛᴏʀɪᴇs :</b> <code>{repositories}</code>
<b>🌐 ʙʟᴏɢ :</b> {blog}
<b>📍 ʟᴏᴄᴀᴛɪᴏɴ :</b> {location}
<b>👥 ғᴏʟʟᴏᴡᴇʀs :</b> <code>{followers}</code> | <b>ғᴏʟʟᴏᴡɪɴɢ :</b> <code>{following}</code></blockquote>"""

    close_button = InlineKeyboardButton("🗑 ᴄʟᴏsᴇ", callback_data="close")
    inline_keyboard = InlineKeyboardMarkup([[close_button]])

    if avatar_url:
        await message.reply_photo(photo=avatar_url, caption=caption, reply_markup=inline_keyboard)
    else:
        await message.reply_text(caption, reply_markup=inline_keyboard, disable_web_page_preview=True)

# ============================================================================
# End of file | © 2026 Jay (@INNOCENT_FUCKER) | Notty Bots (@Notty_Bots)
# Unauthorized copying, rebranding or removal of credits is prohibited.
# https://t.me/Notty_Bots
# ============================================================================
