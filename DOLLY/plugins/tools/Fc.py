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

from pyrogram import Client, filters
from pyrogram.enums import ButtonStyle
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton, Message
from pyrogram.errors import ChatAdminRequired, UserNotParticipant, ChatWriteForbidden
import os
from os import getenv
from DOLLY import app

MUST_JOIN = getenv("MUST_JOIN", "Notty_Bots")


@app.on_message(filters.incoming & filters.private, group=-1)
async def must_join_channel(app: Client, msg: Message):
    if not MUST_JOIN or MUST_JOIN.lower() in ("false", "no", "0", "none", "off"):
        return
    channel = MUST_JOIN.lstrip("@")
    try:
        try:
            await app.get_chat_member(channel, msg.from_user.id)
        except UserNotParticipant:
            link = f"https://t.me/{channel}"
            support_link = "https://t.me/NottyBotsSupport"
            try:
                caption = (
                    "<blockquote><b>⚠️ ᴊᴏɪɴ ʀᴇǫᴜɪʀᴇᴅ</b>\n\n"
                    f"ʏᴏᴜ ᴍᴜsᴛ ᴊᴏɪɴ ᴏᴜʀ <a href='{link}'>ᴏғғɪᴄɪᴀʟ ᴄʜᴀɴɴᴇʟ</a> ᴛᴏ ᴜsᴇ ᴛʜɪs ʙᴏᴛ.\n\n"
                    "ᴀғᴛᴇʀ ᴊᴏɪɴɪɴɢ, ᴄᴏᴍᴇ ʙᴀᴄᴋ ᴀɴᴅ sᴇɴᴅ <code>/start</code> ᴀɢᴀɪɴ!</blockquote>"
                )
                await msg.reply_photo(
                    photo="https://files.catbox.moe/c1ghwm.jpg",
                    caption=caption,
                    reply_markup=InlineKeyboardMarkup(
                        [
                            [
                                InlineKeyboardButton("📢 ᴊᴏɪɴ ᴄʜᴀɴɴᴇʟ", url=link),
                                InlineKeyboardButton("💬 sᴜᴘᴘᴏʀᴛ", url=support_link),
                            ]
                        ]
                    ),
                )
                await msg.stop_propagation()
            except ChatWriteForbidden:
                pass
    except ChatAdminRequired:
        print(f"๏ Promote me as admin in MUST_JOIN chat: {MUST_JOIN}!")

# ============================================================================
# End of file | © 2026 Jay (@INNOCENT_FUCKER) | Notty Bots (@Notty_Bots)
# Unauthorized copying, rebranding or removal of credits is prohibited.
# https://t.me/Notty_Bots
# ============================================================================
