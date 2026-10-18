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

import random
from pyrogram import Client, filters
from pyrogram.types import Message, InlineKeyboardButton, InlineKeyboardMarkup
from config import LOGGER_ID as LOG_GROUP_ID
from DOLLY import app 
from pyrogram.errors import RPCError
from typing import Union, Optional
from PIL import Image, ImageDraw, ImageFont
import asyncio, os, aiohttp
from pathlib import Path
from pyrogram.enums import ParseMode

photo = [
    "https://telegra.ph/file/1949480f01355b4e87d26.jpg",
    "https://telegra.ph/file/3ef2cc0ad2bc548bafb30.jpg",
    "https://telegra.ph/file/a7d663cd2de689b811729.jpg",
    "https://telegra.ph/file/6f19dc23847f5b005e922.jpg",
    "https://telegra.ph/file/2973150dd62fd27a3a6ba.jpg",
]

@app.on_message(filters.new_chat_members, group=2)
async def join_watcher(_, message):    
    for member in message.new_chat_members:
        if member.id == app.id:
            chat = message.chat
            link = None
            if chat.username:
                link = f"https://t.me/{chat.username}"
            else:
                try:
                    link = await app.export_chat_invite_link(chat.id)
                except Exception:
                    link = None

            try:
                count = await app.get_chat_members_count(chat.id)
            except Exception:
                count = "Unknown"

            added_by = message.from_user.mention if message.from_user else "Unknown User"
            username = f"@{chat.username}" if chat.username else "Private Group"
            chat_link_str = f"[ᴄʟɪᴄᴋ]({link})" if link else "ɴᴏᴛ ᴀᴠᴀɪʟᴀʙʟᴇ"

            msg = (
                f"📝 <b>ᴍᴜsɪᴄ ʙᴏᴛ ᴀᴅᴅᴇᴅ ɪɴ ᴀ ɴᴇᴡ ɢʀᴏᴜᴘ</b>\n\n"
                f"📌 <b>ᴄʜᴀᴛ ɴᴀᴍᴇ :</b> {chat.title}\n"
                f"🍂 <b>ᴄʜᴀᴛ ɪᴅ :</b> <code>{chat.id}</code>\n"
                f"🔐 <b>ᴄʜᴀᴛ ᴜsᴇʀɴᴀᴍᴇ :</b> {username}\n"
                f"🛰 <b>ᴄʜᴀᴛ ʟɪɴᴋ :</b> {chat_link_str}\n"
                f"📈 <b>ɢʀᴏᴜᴘ ᴍᴇᴍʙᴇʀs :</b> <code>{count}</code>\n"
                f"👤 <b>ᴀᴅᴅᴇᴅ ʙʏ :</b> {added_by}\n\n"
                f"❖ <b>ᴘᴏᴡᴇʀᴇᴅ ʙʏ</b> » @Notty_Bots"
            )
            buttons = []
            if link:
                buttons.append([InlineKeyboardButton("sᴇᴇ ɢʀᴏᴜᴘ 👀", url=link)])
            reply_markup = InlineKeyboardMarkup(buttons) if buttons else None

            try:
                await app.send_photo(LOG_GROUP_ID, photo=random.choice(photo), caption=msg, reply_markup=reply_markup)
            except Exception:
                pass

@app.on_message(filters.left_chat_member)
async def on_left_chat_member(_, message: Message):
    if (await app.get_me()).id == message.left_chat_member.id:
        remove_by = message.from_user.mention if message.from_user else "𝐔ɴᴋɴᴏᴡɴ 𝐔sᴇʀ"
        title = message.chat.title
        username = f"@{message.chat.username}" if message.chat.username else "𝐏ʀɪᴠᴀᴛᴇ 𝐂ʜᴀᴛ"
        chat_id = message.chat.id
        left = f"✫ <b><u>#𝐋ᴇғᴛ_𝐆ʀᴏᴜᴘ</u></b> ✫\n\n𝐂ʜᴀᴛ 𝐓ɪᴛʟᴇ : {title}\n\n𝐂ʜᴀᴛ 𝐈ᴅ : {chat_id}\n\n𝐑ᴇᴍᴏᴠᴇᴅ 𝐁ʏ : {remove_by}\n\n𝐁ᴏᴛ : @{app.username}"
        await app.send_photo(LOG_GROUP_ID, photo=random.choice(photo), caption=left)
        

# ============================================================================
# End of file | © 2026 Jay (@INNOCENT_FUCKER) | Notty Bots (@Notty_Bots)
# Unauthorized copying, rebranding or removal of credits is prohibited.
# https://t.me/Notty_Bots
# ============================================================================
