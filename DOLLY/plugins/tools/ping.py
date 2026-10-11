#
# Copyright (C) 2026 Notty-Bots <https://t.me/Notty_Bots>
# Coded by: INNOCENT FUCKER <https://t.me/INNOCENT_FUCKER>
# All rights reserved.
#

from datetime import datetime
from pyrogram import filters
from pyrogram.enums import ButtonStyle
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message

import config
from DOLLY import app
from DOLLY.core.call import NOTTY
from DOLLY.utils import bot_sys_stats
from DOLLY.utils.decorators.language import language


@app.on_message(filters.command(["ping", "alive"]) & ~config.BANNED_USERS)
@language
async def ping_com(client, message: Message, _):
    response = await message.reply_photo(
        photo=config.PING_IMG_URL,
        caption=_["ping_1"].format(app.mention),
    )
    start = datetime.now()
    pytgping = await NOTTY.ping()
    UP, CPU, RAM, DISK = await bot_sys_stats()
    resp = (datetime.now() - start).microseconds / 1000

    buttons = InlineKeyboardMarkup([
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
                "🗑 ᴄʟᴏsᴇ",
                callback_data="close",
                style=ButtonStyle.DANGER,
            ),
        ],
    ])

    await response.edit_caption(
        caption=_["ping_2"].format(
            resp,
            app.mention,
            UP,
            RAM,
            CPU,
            DISK,
            pytgping,
        ),
        reply_markup=buttons,
    )
