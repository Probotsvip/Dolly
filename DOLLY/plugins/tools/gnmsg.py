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

import re
from pyrogram import filters
import random
from DOLLY import app


@app.on_message(filters.command(["gn","n","oodnight","ood Night","ood night"], prefixes=["/","g","G"]))
async def goodnight_command_handler(_, message):
    sender = message.from_user.mention if message.from_user else "Friend"
    send_sticker = random.choice([True, False])
    if send_sticker:
        sticker_id = get_random_sticker()
        try:
            await app.send_sticker(message.chat.id, sticker_id)
        except Exception:
            pass
        await message.reply_text(f"<blockquote>🌙 <b>ɢᴏᴏᴅɴɪɢʜᴛ, {sender}! sʟᴇᴇᴘ ᴛɪɢʜᴛ. ✨</b>\n\n❖ <b>ᴘᴏᴡᴇʀᴇᴅ ʙʏ</b> » @Notty_Bots</blockquote>")
    else:
        emoji = get_random_emoji()
        await message.reply_text(f"<blockquote>{emoji} <b>ɢᴏᴏᴅɴɪɢʜᴛ, {sender}! sʟᴇᴇᴘ ᴛɪɢʜᴛ. ✨</b>\n\n❖ <b>ᴘᴏᴡᴇʀᴇᴅ ʙʏ</b> » @Notty_Bots</blockquote>")


def get_random_sticker():
    stickers = [
        "CAACAgQAAx0Ce9_hCAACaEVlwn7HeZhgwyVfKHc3WUGC_447IAACLgwAAkQwKVPtub8VAR018x4E", # Sticker 1
        "CAACAgIAAx0Ce9_hCAACaEplwn7dvj7G0-a1v3wlbN281RMX2QACUgwAAligOUoi7DhLVTsNsh4E", # Sticker 2
        "CAACAgIAAx0Ce9_hCAACaFBlwn8AAZNB9mOUvz5oAyM7CT-5pjAAAtEKAALa7NhLvbTGyDLbe1IeBA", # Sticker 3
        "CAACAgUAAx0CcmOuMwACldVlwn9ZHHF2-S-CuMSYabwwtVGC3AACOAkAAoqR2VYDjyK6OOr_Px4E",
        "CAACAgIAAx0Ce9_hCAACaFVlwn-fG58GKoEmmZpVovxEj4PodAACfwwAAqozQUrt2xSTf5Ac4h4E",
    ]
    return random.choice(stickers)


def get_random_emoji():
    emojis = [
        "😴",
        "😪",
        "💤",
    ]
    return random.choice(emojis)

# ============================================================================
# End of file | © 2026 Jay (@INNOCENT_FUCKER) | Notty Bots (@Notty_Bots)
# Unauthorized copying, rebranding or removal of credits is prohibited.
# https://t.me/Notty_Bots
# ============================================================================
