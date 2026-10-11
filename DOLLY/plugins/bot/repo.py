#
# Copyright (C) 2026 Notty-Bots <https://t.me/Notty_Bots>
# Coded by: INNOCENT FUCKER <https://t.me/INNOCENT_FUCKER>
# All rights reserved.
#

from pyrogram import filters
from pyrogram.enums import ButtonStyle
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

import config
from DOLLY import app

repo_text = """<blockquote><b>⚡ ᴅᴏʟʟʏ ᴍᴜsɪᴄ ʙᴏᴛ</b>

<b>👑 ᴅᴇᴠᴇʟᴏᴘᴇʀ :</b> <a href="https://t.me/Notty_Bots">ɴᴏᴛᴛʏ ʙᴏᴛs</a>
<b>📢 ᴜᴘᴅᴀᴛᴇs :</b> <a href="https://t.me/Notty_Bots">ᴊᴏɪɴ ᴄʜᴀɴɴᴇʟ</a>
<b>💬 sᴜᴘᴘᴏʀᴛ :</b> <a href="https://t.me/NottyBotsSupport">sᴜᴘᴘᴏʀᴛ ɢʀᴏᴜᴘ</a>

<b>✨ ғᴇᴀᴛᴜʀᴇs :</b>
• <code>24x7</code> ʟᴀɢ-ғʀᴇᴇ ʜǫ ᴍᴜsɪᴄ sᴛʀᴇᴀᴍɪɴɢ
• ɪɴsᴛᴀɴᴛ sᴜʙ-sᴇᴄᴏɴᴅ ᴠᴏɪᴄᴇ ᴄʜᴀᴛ ᴊᴏɪɴ
• sᴜᴘᴘᴏʀᴛs ʏᴏᴜᴛᴜʙᴇ, sᴘᴏᴛɪғʏ & ᴛᴇʟᴇɢʀᴀᴍ
• sᴍᴀʀᴛ ǫᴜᴇᴜᴇ & ᴀᴅᴍɪɴ ᴄᴏɴᴛʀᴏʟs</blockquote>

<b>📢 <a href="https://t.me/Notty_Bots">ɴᴏᴛᴛʏ ʙᴏᴛs</a> • 💬 <a href="https://t.me/NottyBotsSupport">sᴜᴘᴘᴏʀᴛ</a></b>"""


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
                "👑 ᴏᴡɴᴇʀ",
                user_id=config.OWNER_ID,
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
