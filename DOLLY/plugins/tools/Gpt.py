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
from config import BANNED_USERS
from pyrogram import filters
from pyrogram.enums import ChatAction
from PurviAPI import api
from DOLLY import app


@app.on_message(filters.command(["chatgpt", "ai", "ask"]) & ~BANNED_USERS)
async def chatgpt_chat(bot, message):
    if len(message.command) < 2 and not message.reply_to_message:
        await message.reply_text(
            "Example:\n\n`/ai write simple website code using html css, js?`"
        )
        return

    if message.reply_to_message and message.reply_to_message.text:
        user_input = message.reply_to_message.text
    else:
        user_input = " ".join(message.command[1:])

    await bot.send_chat_action(message.chat.id, ChatAction.TYPING)
    try:
        response = await asyncio.to_thread(api.chatgpt, user_input)
        if isinstance(response, dict):
            reply_text = response.get("results") or response.get("response") or str(response)
        else:
            reply_text = str(response)
        await message.reply_text(f"<blockquote>{reply_text}</blockquote>")
    except Exception as e:
        await message.reply_text(f"<blockquote>❖ ғᴀɪʟᴇᴅ ᴛᴏ ɢᴇᴛ ʀᴇsᴘᴏɴsᴇ: {e}</blockquote>")


@app.on_message(filters.command(["advice"]) & ~BANNED_USERS)
async def advice_handler(bot, message):
    import requests
    await bot.send_chat_action(message.chat.id, ChatAction.TYPING)
    try:
        res = await asyncio.to_thread(lambda: requests.get("https://api.adviceslip.com/advice", timeout=5).json())
        advice = res.get("slip", {}).get("advice", "Always believe in yourself!")
        await message.reply_text(
            f"<blockquote>💡 <b>ʀᴀɴᴅᴏᴍ ᴀᴅᴠɪᴄᴇ</b>\n\n<i>\"{advice}\"</i>\n\n❖ <b>ᴘᴏᴡᴇʀᴇᴅ ʙʏ</b> » @Notty_Bots</blockquote>"
        )
    except Exception as e:
        await message.reply_text("<blockquote>Never give up, great things take time!</blockquote>")


__MODULE__ = "CʜᴀᴛGᴘᴛ"
__HELP__ = """
/advice - ɢᴇᴛ ʀᴀɴᴅᴏᴍ ᴀᴅᴠɪᴄᴇ ʙʏ ʙᴏᴛ
/ai [ǫᴜᴇʀʏ] - ᴀsᴋ ʏᴏᴜʀ ǫᴜᴇsᴛɪᴏɴ ᴡɪᴛʜ ᴄʜᴀᴛɢᴘᴛ's ᴀɪ
/gemini [ǫᴜᴇʀʏ] - ᴀsᴋ ʏᴏᴜʀ ǫᴜᴇsᴛɪᴏɴ ᴡɪᴛʜ ɢᴏᴏɢʟᴇ's ɢᴇᴍɪɴɪ ᴀɪ"""

# ============================================================================
# End of file | © 2026 Jay (@INNOCENT_FUCKER) | Notty Bots (@Notty_Bots)
# Unauthorized copying, rebranding or removal of credits is prohibited.
# https://t.me/Notty_Bots
# ============================================================================
