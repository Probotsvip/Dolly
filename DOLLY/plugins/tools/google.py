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

import logging

from googlesearch import search
from pyrogram import filters

from DOLLY import app
from SafoneAPI import SafoneAPI


@app.on_message(filters.command(["google", "gle"]))
async def google(bot, message):
    if len(message.command) < 2 and not message.reply_to_message:
        await message.reply_text("Example:\n\n/google lord ram")
        return

    if message.reply_to_message and message.reply_to_message.text:
        user_input = message.reply_to_message.text
    else:
        user_input = " ".join(message.command[1:])
    b = await message.reply_text("🔍 <b>sᴇᴀʀᴄʜɪɴɢ ᴏɴ ɢᴏᴏɢʟᴇ...</b>")
    try:
        a = search(user_input, advanced=True, num_results=5)
        txt = f"<blockquote>🔍 <b>ɢᴏᴏɢʟᴇ sᴇᴀʀᴄʜ:</b> <code>{user_input}</code>\n\n"
        count = 0
        for result in a:
            if count >= 5:
                break
            txt += f"• <a href='{result.url}'><b>{result.title}</b></a>\n<i>{result.description}</i>\n\n"
            count += 1
        if count == 0:
            txt += "<i>ɴᴏ ʀᴇsᴜʟᴛs ғᴏᴜɴᴅ.</i>\n\n"
        txt += "❖ <b>ᴘᴏᴡᴇʀᴇᴅ ʙʏ</b> » @Notty_Bots</blockquote>"
        await b.edit(
            txt,
            disable_web_page_preview=True,
        )
    except Exception as e:
        await b.edit(f"<blockquote>❌ <b>sᴇᴀʀᴄʜ ᴇʀʀᴏʀ:</b> {e}</blockquote>")
        logging.exception(e)


@app.on_message(filters.command(["app", "apps"]))
async def playstore_app_search(bot, message):
    if len(message.command) < 2 and not message.reply_to_message:
        await message.reply_text("<b>💡 ᴇxᴀᴍᴘʟᴇ:</b>\n\n<code>/app Telegram</code>")
        return

    if message.reply_to_message and message.reply_to_message.text:
        user_input = message.reply_to_message.text
    else:
        user_input = " ".join(message.command[1:])
    cbb = await message.reply_text("🔍 <b>sᴇᴀʀᴄʜɪɴɢ ᴏɴ ᴘʟᴀʏ sᴛᴏʀᴇ...</b>")
    try:
        a = await SafoneAPI().apps(user_input, 1)
        if not a or not a.get("results"):
            return await cbb.edit("<blockquote>❌ <b>ɴᴏ ᴀᴘᴘ ғᴏᴜɴᴅ ᴏɴ ᴘʟᴀʏ sᴛᴏʀᴇ.</b></blockquote>")
        b = a["results"][0]
        icon = b.get("icon", "")
        id = b.get("id", "")
        link = b.get("link", "")
        ca = b.get("description", "")[:400]
        title = b.get("title", "App")
        dev = b.get("developer", "Unknown")
        info = (
            f"<blockquote>📱 <b><a href='{link}'>{title}</a></b>\n\n"
            f"<b>ɪᴅ :</b> <code>{id}</code>\n"
            f"<b>ᴅᴇᴠᴇʟᴏᴘᴇʀ :</b> {dev}\n"
            f"<b>ᴅᴇsᴄʀɪᴘᴛɪᴏɴ :</b> {ca}...\n\n"
            f"❖ <b>ᴘᴏᴡᴇʀᴇᴅ ʙʏ</b> » @Notty_Bots</blockquote>"
        )
        if icon:
            await message.reply_photo(icon, caption=info)
            await cbb.delete()
        else:
            await cbb.edit(info, disable_web_page_preview=True)
    except Exception as e:
        await cbb.edit(f"<blockquote>❌ <b>ᴇʀʀᴏʀ:</b> {e}</blockquote>")


__MODULE__ = "Gᴏᴏɢʟᴇ"
__HELP__ = """/google [ǫᴜᴇʀʏ] - ᴛᴏ sᴇᴀʀᴄʜ ᴏɴ ɢᴏᴏɢʟᴇ ᴀɴᴅ ɢᴇᴛ ʀᴇsᴜʟᴛs
/app | /apps [ᴀᴘᴘ ɴᴀᴍᴇ] - ᴛᴏ ɢᴇᴛ ᴀᴘᴘ ɪɴғᴏ ᴛʜᴀᴛ ᴀᴠᴀɪʟᴀʙʟᴇ ᴏɴ ᴘʟᴀʏsᴛᴏʀᴇ"""

# ============================================================================
# End of file | © 2026 Jay (@INNOCENT_FUCKER) | Notty Bots (@Notty_Bots)
# Unauthorized copying, rebranding or removal of credits is prohibited.
# https://t.me/Notty_Bots
# ============================================================================
