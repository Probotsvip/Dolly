#
# Copyright (C) 2026 Notty-Bots <https://t.me/Notty_Bots>
# Coded by: INNOCENT FUCKER <https://t.me/INNOCENT_FUCKER>
# All rights reserved.
#

from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup
import random
import requests
from DOLLY import app 

SUPPORT_CHAT = "NottyBotsSupport"
OFFICIAL_CHANNEL = "Notty_Bots"

BUTTON = [
    [
        InlineKeyboardButton("📢 ᴄʜᴀɴɴᴇʟ", url=f"https://t.me/{OFFICIAL_CHANNEL}"),
        InlineKeyboardButton("💬 sᴜᴘᴘᴏʀᴛ", url=f"https://t.me/{SUPPORT_CHAT}"),
    ]
]


@app.on_message(filters.command("wish"))
async def wish(_, m):
    if len(m.command) < 2:
        await m.reply("<blockquote><b>💡 ᴜsᴀɢᴇ:</b> <code>/wish [ʏᴏᴜʀ ᴡɪsʜ]</code></blockquote>")
        return 

    try:
        api = requests.get("https://nekos.best/api/v2/happy", timeout=5).json()
        url = api["results"][0]['url']
    except Exception:
        url = "https://64.media.tumblr.com/d701f53eb5681e87a957a547980371d2/tumblr_nbjmdrQyje1qa94xto1_500.gif"

    text = m.text.split(None, 1)[1]
    wish_count = random.randint(1, 100)
    caption = (
        f"<blockquote>✨ <b>ᴡɪsʜ ᴀɴᴀʟʏᴢᴇʀ</b>\n\n"
        f"👤 <b>ᴜsᴇʀ :</b> {m.from_user.mention}\n"
        f"💭 <b>ᴡɪsʜ :</b> {text}\n"
        f"🔮 <b>ᴘᴏssɪʙɪʟɪᴛʏ :</b> <code>{wish_count}%</code></blockquote>"
    )
    
    await app.send_animation(
        chat_id=m.chat.id,
        animation=url,
        caption=caption,
        reply_markup=InlineKeyboardMarkup(BUTTON),
    )


@app.on_message(filters.command("cute"))
async def cute(_, message):
    if not message.reply_to_message:
        user = message.from_user
    else:
        user = message.reply_to_message.from_user

    mm = random.randint(1, 100)
    caption = (
        f"<blockquote>💖 <b>ᴄᴜᴛᴇɴᴇss ᴍᴇᴛᴇʀ</b>\n\n"
        f"👤 <b>ᴜsᴇʀ :</b> {user.mention}\n"
        f"✨ <b>sᴄᴏʀᴇ :</b> <code>{mm}%</code> ᴄᴜᴛᴇ!</blockquote>"
    )

    CUTIE = "https://64.media.tumblr.com/d701f53eb5681e87a957a547980371d2/tumblr_nbjmdrQyje1qa94xto1_500.gif"
    await app.send_document(
        chat_id=message.chat.id,
        document=CUTIE,
        caption=caption,
        reply_markup=InlineKeyboardMarkup(BUTTON),
        reply_to_message_id=message.reply_to_message.message_id if message.reply_to_message else None,
    )
