#
# Copyright (C) 2026 Notty-Bots <https://t.me/Notty_Bots>
# Coded by: INNOCENT FUCKER <https://t.me/INNOCENT_FUCKER>
# All rights reserved.
#

from pyrogram import Client, filters
from pyrogram.enums import ButtonStyle
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton, Message
from pyrogram.errors import ChatAdminRequired, UserNotParticipant, ChatWriteForbidden
from DOLLY import app

MUST_JOIN = "Notty_Bots"


@app.on_message(filters.incoming & filters.private, group=-1)
async def must_join_channel(app: Client, msg: Message):
    if not MUST_JOIN:
        return
    try:
        try:
            await app.get_chat_member(MUST_JOIN, msg.from_user.id)
        except UserNotParticipant:
            link = f"https://t.me/{MUST_JOIN}"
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
