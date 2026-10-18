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

from pyrogram.enums import ButtonStyle
from pyrogram.types import InlineKeyboardButton


class BUTTONS(object):
    # Page 2: Tools & Extra Management (5 rows of 3 buttons + Navigation row)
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
        # Row 3: Blue (PRIMARY) - exactly 3 buttons!
        [
            InlineKeyboardButton("ᴀᴄᴛɪᴏɴ", callback_data="mplus HELP_Action", style=ButtonStyle.PRIMARY),
            InlineKeyboardButton("sᴇᴀʀᴄʜ", callback_data="mplus HELP_Search", style=ButtonStyle.PRIMARY),
            InlineKeyboardButton("ɢʀᴏᴜᴘ", callback_data="mplus HELP_Group", style=ButtonStyle.PRIMARY),
        ],
        # Row 4: Green (SUCCESS)
        [
            InlineKeyboardButton("ғᴏɴᴛ", callback_data="mplus HELP_Font", style=ButtonStyle.SUCCESS),
            InlineKeyboardButton("ᴄᴏᴜᴘʟᴇs", callback_data="mplus HELP_Couples", style=ButtonStyle.SUCCESS),
            InlineKeyboardButton("Ⓣ-ɢʀᴀᴘʜ", callback_data="mplus HELP_TG", style=ButtonStyle.SUCCESS),
        ],
        # Row 5: Red (DANGER)
        [
            InlineKeyboardButton("sᴏɴɢ", callback_data="mplus HELP_Song", style=ButtonStyle.DANGER),
            InlineKeyboardButton("sᴘᴇᴇᴅ", callback_data="mplus HELP_Speed", style=ButtonStyle.DANGER),
            InlineKeyboardButton("ᴀғᴋ", callback_data="mplus HELP_Afk", style=ButtonStyle.DANGER),
        ],
        # Row 6: Navigation (PRIMARY)
        [
            InlineKeyboardButton("◀ ʙᴀᴄᴋ", callback_data="settings_back_helper", style=ButtonStyle.PRIMARY),
            InlineKeyboardButton("🏠 ʜᴏᴍᴇ", callback_data="settings_back_helper", style=ButtonStyle.PRIMARY),
            InlineKeyboardButton("▶ ɴᴇxᴛ", callback_data="help_page_3", style=ButtonStyle.PRIMARY),
        ],
    ]

    # Page 3: New Features, Games & Updates
    P3BUTTON = [
        # Row 1: Green (SUCCESS)
        [
            InlineKeyboardButton("🎯 ɴᴜᴍʙᴇʀ ɢᴜᴇss", callback_data="mplus HELP_GuessGame", style=ButtonStyle.SUCCESS),
            InlineKeyboardButton("🔐 ᴄᴏᴅᴇᴍɪɴᴅ", callback_data="mplus HELP_CodeMind", style=ButtonStyle.SUCCESS),
        ],
        # Row 2: Navigation (PRIMARY)
        [
            InlineKeyboardButton("◀ ʙᴀᴄᴋ", callback_data="mbot_cb", style=ButtonStyle.PRIMARY),
            InlineKeyboardButton("🏠 ʜᴏᴍᴇ", callback_data="settings_back_helper", style=ButtonStyle.PRIMARY),
            InlineKeyboardButton("▶ ɴᴇxᴛ", callback_data="settings_back_helper", style=ButtonStyle.PRIMARY),
        ],
    ]

# ============================================================================
# End of file | © 2026 Jay (@INNOCENT_FUCKER) | Notty Bots (@Notty_Bots)
# Unauthorized copying, rebranding or removal of credits is prohibited.
# https://t.me/Notty_Bots
# ============================================================================
