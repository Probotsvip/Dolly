#
# Copyright (C) 2026 Notty-Bots <https://t.me/Notty_Bots>
# Coded by: INNOCENT FUCKER <https://t.me/INNOCENT_FUCKER>
# All rights reserved.
#

from pyrogram.enums import ButtonStyle
from pyrogram.types import InlineKeyboardButton


class BUTTONS(object):
    MBUTTON = [
        # Row 1: Green (SUCCESS)
        [
            InlineKeyboardButton("ᴄʜᴀᴛ-ɢᴘᴛ", callback_data="mplus HELP_ChatGPT", style=ButtonStyle.SUCCESS),
            InlineKeyboardButton("ǫᴜᴏᴛʟʏ", callback_data="mplus HELP_Q", style=ButtonStyle.SUCCESS),
            InlineKeyboardButton("sᴛɪᴄᴋᴇʀs", callback_data="mplus HELP_Sticker", style=ButtonStyle.SUCCESS),
        ],
        # Row 2: Red (DANGER)
        [
            InlineKeyboardButton("ᴛᴀɢ-ᴀʟʟ", callback_data="mplus HELP_TagAll", style=ButtonStyle.DANGER),
            InlineKeyboardButton("ɢɪᴛʜᴜʙ", callback_data="mplus HELP_Github", style=ButtonStyle.DANGER),
            InlineKeyboardButton("ᴇxᴛʀᴀ", callback_data="mplus HELP_Extra", style=ButtonStyle.DANGER),
        ],
        # Row 3: Blue (PRIMARY)
        [
            InlineKeyboardButton("ᴀᴄᴛɪᴏɴ", callback_data="mplus HELP_Action", style=ButtonStyle.PRIMARY),
            InlineKeyboardButton("sᴇᴀʀᴄʜ", callback_data="mplus HELP_Search", style=ButtonStyle.PRIMARY),
        ],
        # Row 4: Green (SUCCESS)
        [
            InlineKeyboardButton("ғᴏɴᴛ", callback_data="mplus HELP_Font", style=ButtonStyle.SUCCESS),
            InlineKeyboardButton("ᴄᴏᴜᴘʟᴇs", callback_data="mplus HELP_Couples", style=ButtonStyle.SUCCESS),
            InlineKeyboardButton("Ⓣ-ɢʀᴀᴘʜ", callback_data="mplus HELP_TG", style=ButtonStyle.SUCCESS),
        ],
        # Row 5: Navigation (PRIMARY)
        [
            InlineKeyboardButton("◀ ʙᴀᴄᴋ", callback_data="settings_back_helper", style=ButtonStyle.PRIMARY),
            InlineKeyboardButton("▶ ɴᴇxᴛ", callback_data="managebot123 settings_back_helper", style=ButtonStyle.PRIMARY),
        ],
    ]
