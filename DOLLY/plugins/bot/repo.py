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

from pyrogram import filters
from pyrogram.enums import ButtonStyle
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

import config
from DOLLY import app

repo_text = """<blockquote><b>⚡ ᴅᴏʟʟʏ ᴍᴜsɪᴄ ʙᴏᴛ</b>

<b>👑 ᴅᴇᴠᴇʟᴏᴘᴇʀ :</b> <a href="https://t.me/INNOCENT_FUCKER">ᴊᴀʏ</a> (@INNOCENT_FUCKER)
<b>📢 ᴜᴘᴅᴀᴛᴇs :</b> <a href="https://t.me/Notty_Bots">ᴊᴏɪɴ ᴄʜᴀɴɴᴇʟ</a>
<b>💬 sᴜᴘᴘᴏʀᴛ :</b> <a href="https://t.me/NottyBotsSupport">sᴜᴘᴘᴏʀᴛ ɢʀᴏᴜᴘ</a>

<b>✨ ғᴇᴀᴛᴜʀᴇs :</b>
• <code>24x7</code> ʟᴀɢ-ғʀᴇᴇ ʜǫ ᴍᴜsɪᴄ sᴛʀᴇᴀᴍɪɴɢ
• ɪɴsᴛᴀɴᴛ sᴜʙ-sᴇᴄᴏɴᴅ ᴠᴏɪᴄᴇ ᴄʜᴀᴛ ᴊᴏɪɴ
• sᴜᴘᴘᴏʀᴛs ʏᴏᴜᴛᴜʙᴇ, sᴘᴏᴛɪғʏ & ᴛᴇʟᴇɢʀᴀᴍ
• sᴍᴀʀᴛ ǫᴜᴇᴜᴇ & ᴀᴅᴍɪɴ ᴄᴏɴᴛʀᴏʟs</blockquote>

<b>📢 <a href="https://t.me/Notty_Bots">ɴᴏᴛᴛʏ ʙᴏᴛs</a> • 💬 <a href="https://t.me/NottyBotsSupport">sᴜᴘᴘᴏʀᴛ</a></b>
❖ <b>ᴘᴏᴡᴇʀᴇᴅ ʙʏ</b> » @Notty_Bots"""


@app.on_message(filters.command(["repo", "about"]))
async def repo_command(_, msg):
    buttons = [
        [
            InlineKeyboardButton(
                "➕ ᴀᴅᴅ ᴍᴇ ᴛᴏ ʏᴏᴜʀ ɢʀᴏᴜᴘ",
                url=f"https://t.me/{app.username}?startgroup=true",
                style=ButtonStyle.SUCCESS,
            ),
        ],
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
                "👑 ᴅᴇᴠᴇʟᴏᴘᴇʀ",
                url="https://t.me/INNOCENT_FUCKER",
                style=ButtonStyle.PRIMARY,
            ),
            InlineKeyboardButton(
                "🗑 ᴄʟᴏsᴇ",
                callback_data="close",
                style=ButtonStyle.DANGER,
            ),
        ],
    ]

    await msg.reply_photo(
        photo="https://files.catbox.moe/c1ghwm.jpg",
        caption=repo_text,
        reply_markup=InlineKeyboardMarkup(buttons),
    )

# ============================================================================
# End of file | © 2026 Jay (@INNOCENT_FUCKER) | Notty Bots (@Notty_Bots)
# Unauthorized copying, rebranding or removal of credits is prohibited.
# https://t.me/Notty_Bots
# ============================================================================
