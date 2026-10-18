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
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message

import config
from DOLLY import LOGGER, app
from DOLLY.misc import SUDOERS

PROMO_TEXT = """<blockquote>❖ <b>ᴍᴇᴇᴛ ᴅᴏʟʟʏ ᴍᴜsɪᴄ ʙᴏᴛ</b> 🎵</blockquote>
<blockquote>⚡ <b>ᴛʜᴇ ᴍᴏsᴛ ᴘᴏᴡᴇʀғᴜʟ & ᴜʟᴛʀᴀ-ғᴀsᴛ ᴍᴜsɪᴄ ʙᴏᴛ ғᴏʀ ʏᴏᴜʀ ɢʀᴏᴜᴘs</b></blockquote>

<blockquote>❍ <b>ᴜʟᴛʀᴀ ʟᴏᴡ-ʟᴀᴛᴇɴᴄʏ sᴛʀᴇᴀᴍɪɴɢ</b> (&lt;1s)
❍ <b>𝟹𝟸𝟶ᴋʙᴘs ᴄʀʏsᴛᴀʟ ᴄʟᴇᴀʀ ʜǫ ᴀᴜᴅɪᴏ</b>
❍ <b>24/7 ɴᴏɴ-sᴛᴏᴘ ᴠᴏɪᴄᴇ ᴄʜᴀᴛ sᴛʀᴇᴀᴍɪɴɢ</b>
❍ <b>ʏᴏᴜᴛᴜʙᴇ • sᴘᴏᴛɪғʏ • ᴀᴘᴘʟᴇ ᴍᴜsɪᴄ sᴜᴘᴘᴏʀᴛ</b>
❍ <b>ɪɴᴛᴇʀᴀᴄᴛɪᴠᴇ ɪɴʟɪɴᴇ ᴘʟᴀʏᴇʀ ᴄᴏɴᴛʀᴏʟs</b>
❍ <b>ᴢᴇʀᴏ ʟᴀɢ & ɴᴏ ғʀᴇᴇᴢɪɴɢ ɢᴜᴀʀᴀɴᴛᴇᴇ</b></blockquote>

<blockquote>❖ <b>ᴄᴏᴅᴇᴅ ʙʏ</b> » <a href="https://t.me/INNOCENT_FUCKER"><b>ɪɴɴᴏᴄᴇɴᴛ ғᴜᴄᴋᴇʀ</b></a>
❖ <b>ᴘᴏᴡᴇʀᴇᴅ ʙʏ</b> » <a href="https://t.me/Notty_Bots"><b>ɴᴏᴛᴛʏ ʙᴏᴛs</b></a></blockquote>"""

BUTTON_149_TEXT = """˹ᴅᴏʟʟʏ ᴍᴜꜱɪᴄ˼ ♫

▸ ɪɴꜱᴛᴀɴᴛ ᴘʟᴀʏ • ɴᴏ ʙᴜꜰꜰᴇʀ
▸ ᴄʀʏꜱᴛᴀʟ ꜱᴏᴜɴᴅ • ꜱᴍᴏᴏᴛʜ ꜰʟᴏᴡ
▸ ɢʀᴏᴜᴘꜱ • ᴄʜᴀɴɴᴇʟꜱ • 𝟸𝟺/𝟽

🎶 ᴛᴀᴘ • ᴘʟᴀʏ • ʀᴇᴘᴇᴀᴛ 🎶

✨ ᴍᴜꜱɪᴄ ᴛʜᴀᴛ ꜰᴇᴇʟꜱ ʀɪɢʜᴛ ✨
👉 @DollyMusicBot"""

MARKUP_149 = InlineKeyboardMarkup(
    [
        [
            InlineKeyboardButton(
                text="ᴀᴅᴅ ᴍᴇ",
                url="https://t.me/dollymusicbot?startgroup=s&admin=delete_messages+manage_video_chats+pin_messages+invite_users",
                style=ButtonStyle.SUCCESS,
            )
        ]
    ]
)

def get_promo_markup():
    bot_username = app.username or "DollyMusicBot"
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    text="➕ ᴀᴅᴅ ᴅᴏʟʟʏ ᴛᴏ ʏᴏᴜʀ ɢʀᴏᴜᴘ",
                    url=f"https://t.me/{bot_username}?startgroup=true",
                )
            ],
            [
                InlineKeyboardButton(
                    text="📢 ᴜᴘᴅᴀᴛᴇs ᴄʜᴀɴɴᴇʟ",
                    url="https://t.me/Notty_Bots",
                ),
                InlineKeyboardButton(
                    text="💬 sᴜᴘᴘᴏʀᴛ ɢʀᴏᴜᴘ",
                    url="https://t.me/NottyBotsSupport",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="👨‍💻 ᴅᴇᴠᴇʟᴏᴘᴇʀ",
                    url="https://t.me/INNOCENT_FUCKER",
                ),
            ],
        ]
    )

@app.on_message(filters.command(["promo", "postpromo"]) & SUDOERS)
async def send_promo_handler(client, message: Message):
    target = "Notty_Bots"
    status_msg = await message.reply_text("⏳ <i>Sending promo message to @Notty_Bots...</i>")
    try:
        markup = get_promo_markup()
        img = config.START_IMG_URL or "https://iili.io/nMDWjoX.jpg"
        await app.send_photo(
            chat_id=target,
            photo=img,
            caption=PROMO_TEXT,
            reply_markup=markup,
        )
        await status_msg.edit_text("✅ <b>Promo message successfully posted to @Notty_Bots!</b>")
    except Exception as e:
        await status_msg.edit_text(
            f"❌ <b>Failed to post promo to @Notty_Bots</b>\n\n<code>{e}</code>\n\n"
            "⚠️ <i>Please ensure @DollyMusicBot is added as an Admin in @Notty_Bots with 'Post Messages' rights!</i>"
        )

@app.on_message(filters.command(["addbutton", "post149", "edit149"]) & SUDOERS)
async def addbutton_handler(client, message: Message):
    target = "Notty_Bots"
    status_msg = await message.reply_text("⏳ <i>Processing button for @Notty_Bots/149...</i>")
    
    # 1. Attempt to edit the existing message 149
    try:
        await app.edit_message_reply_markup(
            chat_id=target,
            message_id=149,
            reply_markup=MARKUP_149,
        )
        return await status_msg.edit_text("✅ <b>Successfully updated button on message 149 in @Notty_Bots!</b>")
    except Exception as edit_err:
        LOGGER(__name__).warning(f"Could not edit message 149 directly: {edit_err}")
    
    # 2. If editing existing post is restricted by Telegram, send fresh post with the button
    try:
        sent = await app.send_message(
            chat_id=target,
            text=BUTTON_149_TEXT,
            reply_markup=MARKUP_149,
        )
        await status_msg.edit_text(
            f"✅ <b>Post with green <code>ᴀᴅᴅ ᴍᴇ</code> button successfully sent to @Notty_Bots!</b>\n\n"
            f"🔗 Link: https://t.me/{target}/{sent.id}\n\n"
            f"<i>(Note: Telegram API does not permit bots to retroactively attach inline buttons to messages sent manually by users/channels, so a brand new post has been published!)</i>"
        )
    except Exception as send_err:
        await status_msg.edit_text(
            f"❌ <b>Error:</b> <code>{send_err}</code>\n\n"
            f"⚠️ <i>Please ensure @{app.username} is added as an Admin in @Notty_Bots with 'Post Messages' rights!</i>"
        )

# ============================================================================
# End of file | © 2026 Jay (@INNOCENT_FUCKER) | Notty Bots (@Notty_Bots)
# Unauthorized copying, rebranding or removal of credits is prohibited.
# https://t.me/Notty_Bots
# ============================================================================
