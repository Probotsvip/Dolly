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

from typing import Union
from pyrogram import filters, types
from pyrogram.enums import ButtonStyle
from pyrogram.types import InlineKeyboardMarkup, Message, InlineKeyboardButton
from DOLLY import app
from DOLLY.utils import help_pannel
from DOLLY.utils.database import get_lang
from DOLLY.utils.decorators.language import LanguageStart, languageCB
from DOLLY.utils.inline.help import help_back_markup, private_help_panel
from DOLLY.utils.effects import get_random_effect
from config import BANNED_USERS, START_IMG_URL, SUPPORT_CHAT
from strings import get_string, helpers
from DOLLY.utils.stuffs.buttons import BUTTONS
from DOLLY.utils.stuffs.helper import Helper


@app.on_message(filters.command(["help"]) & filters.private & ~BANNED_USERS)
@app.on_callback_query(filters.regex("settings_back_helper") & ~BANNED_USERS)
async def helper_private(
    client: app, update: Union[types.Message, types.CallbackQuery]
):
    is_callback = isinstance(update, types.CallbackQuery)
    if is_callback:
        try:
            await update.answer()
        except:
            pass
        chat_id = update.message.chat.id
        language = await get_lang(chat_id)
        _ = get_string(language)
        keyboard = help_pannel(_, True)
        await update.edit_message_text(
            _["help_1"].format(SUPPORT_CHAT), reply_markup=keyboard
        )
    else:
        try:
            await update.delete()
        except:
            pass
        language = await get_lang(update.chat.id)
        _ = get_string(language)
        keyboard = help_pannel(_)
        try:
            await update.reply_photo(
                photo=START_IMG_URL,
                caption=_["help_1"].format(SUPPORT_CHAT),
                reply_markup=keyboard,
                effect_id=get_random_effect(),
            )
        except Exception:
            await update.reply_photo(
                photo=START_IMG_URL,
                caption=_["help_1"].format(SUPPORT_CHAT),
                reply_markup=keyboard,
            )


@app.on_message(filters.command(["help"]) & filters.group & ~BANNED_USERS)
@LanguageStart
async def help_com_group(client, message: Message, _):
    keyboard = private_help_panel(_)
    try:
        m = await message.reply_text(
            _["help_2"],
            reply_markup=InlineKeyboardMarkup(keyboard),
        )
        try:
            await m.react("✨")
        except Exception:
            pass
    except Exception:
        pass


@app.on_callback_query(filters.regex("help_callback") & ~BANNED_USERS)
@languageCB
async def helper_cb(client, CallbackQuery, _):
    callback_data = CallbackQuery.data.strip()
    cb = callback_data.split(None, 1)[1]
    keyboard = help_back_markup(_)
    text = getattr(helpers, f"HELP_{cb[2:]}", None)
    if text:
        await CallbackQuery.edit_message_text(text, reply_markup=keyboard)


@app.on_callback_query(filters.regex("mbot_cb") & ~BANNED_USERS)
async def helper_mbot(client, CallbackQuery):
    try:
        await CallbackQuery.answer()
    except:
        pass
    await CallbackQuery.edit_message_text(
        Helper.HELP_M, reply_markup=InlineKeyboardMarkup(BUTTONS.MBUTTON)
    )


@app.on_callback_query(filters.regex("help_page_3") & ~BANNED_USERS)
async def helper_page_3(client, CallbackQuery):
    try:
        await CallbackQuery.answer()
    except:
        pass
    await CallbackQuery.edit_message_text(
        Helper.HELP_PAGE_3, reply_markup=InlineKeyboardMarkup(BUTTONS.P3BUTTON)
    )


@app.on_callback_query(filters.regex('managebot123'))
async def on_back_button(client, CallbackQuery):
    try:
        await CallbackQuery.answer()
    except:
        pass
    callback_data = CallbackQuery.data.strip()
    cb = callback_data.split(None, 1)[1]
    chat_id = CallbackQuery.message.chat.id
    language = await get_lang(chat_id)
    _ = get_string(language)
    keyboard = help_pannel(_, True)
    if cb == "settings_back_helper":
        await CallbackQuery.edit_message_text(
            _["help_1"].format(SUPPORT_CHAT), reply_markup=keyboard
        )


@app.on_callback_query(filters.regex('mplus'))
async def mb_plugin_button(client, CallbackQuery):
    try:
        await CallbackQuery.answer()
    except:
        pass
    callback_data = CallbackQuery.data.strip()
    cb = callback_data.split(None, 1)[1]
    back_target = "help_page_3" if cb in ["HELP_GuessGame", "HELP_CodeMind"] else "mbot_cb"
    keyboard = InlineKeyboardMarkup(
        [[InlineKeyboardButton("ʙᴀᴄᴋ", callback_data=back_target, style=ButtonStyle.PRIMARY)]]
    )
    if cb == "Okieeeeee":
        await CallbackQuery.edit_message_text("`something errors`", reply_markup=keyboard)
    else:
        text = getattr(Helper, cb, Helper.HELP_M)
        await CallbackQuery.edit_message_text(text, reply_markup=keyboard)

# ============================================================================
# End of file | © 2026 Jay (@INNOCENT_FUCKER) | Notty Bots (@Notty_Bots)
# Unauthorized copying, rebranding or removal of credits is prohibited.
# https://t.me/Notty_Bots
# ============================================================================
