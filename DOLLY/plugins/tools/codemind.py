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
import html
import time
from typing import Optional
from pyrogram import filters
from pyrogram.enums import ButtonStyle, ChatType
from pyrogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    LinkPreviewOptions,
    Message,
)

import config
from DOLLY import LOGGER, app
from DOLLY.misc import SUDOERS
from DOLLY.mongo.codemind_db import (
    get_codemind_chat_leaderboard,
    get_codemind_global_leaderboard,
    get_codemind_user_stats,
    init_codemind_indexes,
)
from DOLLY.utils.admin_check import admin_check
from DOLLY.utils.codemind_game import (
    CODEMIND_SCORING,
    CodeMindGame,
    codemind_manager,
    validate_guess,
)

NO_PREVIEW = LinkPreviewOptions(is_disabled=True)


def get_join_battle_keyboard(chat_id: int, game_id: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    "🎮 ᴊᴏɪɴ ʙᴀᴛᴛʟᴇ",
                    callback_data=f"cm_join_{game_id}",
                    style=ButtonStyle.SUCCESS,
                ),
                InlineKeyboardButton(
                    "❌ ᴄᴀɴᴄᴇʟ",
                    callback_data=f"cm_cancel_{game_id}",
                    style=ButtonStyle.DANGER,
                ),
            ],
            [
                InlineKeyboardButton(
                    "❓ ʀᴜʟᴇs & sᴄᴏʀɪɴɢ",
                    callback_data="cm_help",
                    style=ButtonStyle.PRIMARY,
                ),
            ],
        ]
    )


def get_active_battle_keyboard(chat_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    "📊 sᴛᴀᴛᴜs",
                    callback_data=f"cm_status_{chat_id}",
                    style=ButtonStyle.PRIMARY,
                ),
                InlineKeyboardButton(
                    "🏆 ʟᴇᴀᴅᴇʀʙᴏᴀʀᴅ",
                    callback_data=f"cm_lb_{chat_id}",
                    style=ButtonStyle.PRIMARY,
                ),
            ],
            [
                InlineKeyboardButton(
                    "❓ ʀᴜʟᴇs & sᴄᴏʀɪɴɢ",
                    callback_data="cm_help",
                    style=ButtonStyle.PRIMARY,
                ),
            ],
        ]
    )


def get_solo_keyboard(user_id: int) -> InlineKeyboardMarkup:
    bot_username = getattr(app, "username", None) or "dollymusicbot"
    add_link = f"https://t.me/{bot_username}?startgroup=s&admin=delete_messages+manage_video_chats+pin_messages+invite_users"
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    "👤 ᴍʏ sᴛᴀᴛs",
                    callback_data="cm_mystats",
                    style=ButtonStyle.PRIMARY,
                ),
                InlineKeyboardButton(
                    "🏆 ɢʟᴏʙᴀʟ ʟʙ",
                    callback_data="cm_globallb",
                    style=ButtonStyle.PRIMARY,
                ),
            ],
            [
                InlineKeyboardButton(
                    "➕ ᴀᴅᴅ ᴍᴇ ᴛᴏ ʏᴏᴜʀ ɢʀᴏᴜᴘ",
                    url=add_link,
                    style=ButtonStyle.SUCCESS,
                ),
            ],
            [
                InlineKeyboardButton(
                    "❓ ʀᴜʟᴇs & ɢᴜɪᴅᴇ",
                    callback_data="cm_help",
                    style=ButtonStyle.PRIMARY,
                ),
            ],
        ]
    )


def get_game_finished_keyboard(chat_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    "🏆 ɢʀᴏᴜᴘ ʟᴇᴀᴅᴇʀʙᴏᴀʀᴅ",
                    callback_data=f"cm_lb_{chat_id}",
                    style=ButtonStyle.PRIMARY,
                ),
                InlineKeyboardButton(
                    "🌐 ɢʟᴏʙᴀʟ ʟʙ",
                    callback_data="cm_globallb",
                    style=ButtonStyle.PRIMARY,
                ),
            ]
        ]
    )


# =========================================================================
# Event Callbacks (Join Countdown Timeout & Game Deadline Timeout)
# =========================================================================

async def send_join_timeout_notification(game: CodeMindGame, cancelled: bool):
    """Called when the 15-second join phase timer completes."""
    if cancelled:
        try:
            await app.send_message(
                chat_id=game.chat_id,
                text=(
                    "<blockquote>❌ <b>ᴄᴏᴅᴇᴍɪɴᴅ ʙᴀᴛᴛʟᴇ ᴄᴀɴᴄᴇʟʟᴇᴅ</b></blockquote>\n"
                    "<blockquote><i>No players joined the battle within 15 seconds. The session has ended.</i></blockquote>"
                ),
                link_preview_options=NO_PREVIEW,
            )
        except Exception:
            pass
        return

    # Battle activated with registered participants
    player_lines = []
    for idx, p in enumerate(game.participants.values(), 1):
        safe_name = html.escape(p.user_name or "Player")
        player_lines.append(f"<blockquote>{idx}. <a href=\"tg://user?id={p.user_id}\">{safe_name}</a></blockquote>")

    participants_text = "\n".join(player_lines)
    announcement = f"""<blockquote>🚀 <b>ᴄᴏᴅᴇᴍɪɴᴅ ʙᴀᴛᴛʟᴇ sᴛᴀʀᴛᴇᴅ!</b> 🚀</blockquote>

<blockquote>👥 <b>ʀᴇɢɪsᴛᴇʀᴇᴅ ᴄᴏᴅᴇ-ʙʀᴇᴀᴋᴇʀs ({len(game.participants)})</b></blockquote>
{participants_text}

<blockquote>🔢 <b>sᴇᴄʀᴇᴛ ᴄᴏᴅᴇ</b> » <b>4 ᴜɴɪǫᴜᴇ ᴅɪɢɪᴛs (0–9)</b>
🎮 <b>ᴀᴛᴛᴇᴍᴘᴛs</b> » <b>8 ᴘᴇʀ ᴘʟᴀʏᴇʀ</b>
⏱️ <b>ᴛɪᴍᴇ ʟɪᴍɪᴛ</b> » <b>10 ᴍɪɴᴜᴛᴇs</b></blockquote>

<blockquote>💡 <b>ʜᴏᴡ ᴛᴏ sᴜʙᴍɪᴛ ɢᴜᴇss</b>
Send your 4-digit code directly in this chat (e.g. <code>1234</code>) or use <code>/c &lt;digits&gt;</code>.
Feedback will show <b>Correct Digits</b> and <b>Correct Positions</b>!</blockquote>
<blockquote>❖ <b>ᴘᴏᴡᴇʀᴇᴅ ʙʏ</b> » <a href="https://t.me/Notty_Bots">ɴᴏᴛᴛʏ ʙᴏᴛs</a></blockquote>"""

    try:
        await app.send_message(
            chat_id=game.chat_id,
            text=announcement,
            reply_markup=get_active_battle_keyboard(game.chat_id),
            link_preview_options=NO_PREVIEW,
        )
    except Exception:
        pass


async def send_game_timeout_notification(game: CodeMindGame):
    """
    Called when CodeMind game concludes (all done or deadline reached).
    Reveals the secret code and publishes full rankings.
    """
    # Sort participants by points descending, then attempts used ascending
    sorted_players = sorted(
        game.participants.values(),
        key=lambda p: (-p.points_awarded, p.attempts_used),
    )

    medals = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣"]
    rankings_lines = []
    for idx, p in enumerate(sorted_players):
        medal = medals[idx] if idx < len(medals) else f"<b>{idx+1}.</b>"
        safe_name = html.escape(p.user_name or "Player")
        mention = f"<a href=\"tg://user?id={p.user_id}\">{safe_name}</a>"
        if p.has_solved:
            rankings_lines.append(
                f"<blockquote>{medal} {mention} — <b>{p.points_awarded} ᴘᴛs</b> (Solved in {p.attempts_used} tries)</blockquote>"
            )
        else:
            rankings_lines.append(
                f"<blockquote>{medal} {mention} — <b>0 ᴘᴛs</b> (Eliminated / {p.attempts_used} tries)</blockquote>"
            )

    rankings_text = "\n".join(rankings_lines) if rankings_lines else "<blockquote><i>No attempts recorded.</i></blockquote>"
    elapsed = int(time.time() - game.created_at)
    mins, secs = divmod(elapsed, 60)

    final_msg = f"""<blockquote>🏁 <b>ᴄᴏᴅᴇᴍɪɴᴅ — ʀᴏᴜɴᴅ ᴄᴏᴍᴘʟᴇᴛᴇ</b> 🏁</blockquote>

<blockquote>🔐 <b>ᴛʜᴇ sᴇᴄʀᴇᴛ ᴄᴏᴅᴇ ᴡᴀs</b> » <code>{game.secret_code}</code></blockquote>
<blockquote>⏱️ <b>ᴛɪᴍᴇ ᴛᴀᴋᴇɴ</b> » <b>{mins}m {secs}s</b>
👥 <b>ᴛᴏᴛᴀʟ ᴘʟᴀʏᴇʀs</b> » <b>{len(game.participants)}</b>
🏆 <b>sᴏʟᴠᴇʀs</b> » <b>{len(game.winners)}</b></blockquote>

<blockquote>📊 <b>ғɪɴᴀʟ ʀᴀɴᴋɪɴɢs & sᴄᴏʀᴇs</b></blockquote>
{rankings_text}
<blockquote>❖ <b>ᴘᴏᴡᴇʀᴇᴅ ʙʏ</b> » <a href="https://t.me/Notty_Bots">ɴᴏᴛᴛʏ ʙᴏᴛs</a></blockquote>"""

    try:
        await app.send_message(
            chat_id=game.chat_id,
            text=final_msg,
            reply_markup=get_game_finished_keyboard(game.chat_id),
            link_preview_options=NO_PREVIEW,
        )
    except Exception:
        pass


# =========================================================================
# Solo Challenge Helper
# =========================================================================

async def start_solo_challenge(client, message: Message):
    user = message.from_user
    if not user:
        return

    safe_name = html.escape(user.first_name or "Player")
    mention = f"<a href=\"tg://user?id={user.id}\">{safe_name}</a>"

    success, game, err_msg = await codemind_manager.create_solo_game(
        user_id=user.id,
        user_name=user.first_name or "Player",
        user_mention=mention,
    )

    if not success:
        return await message.reply_text(
            f"<blockquote>⚠️ <b>sᴏʟᴏ ᴄʜᴀʟʟᴇɴɢᴇ ᴀʟʀᴇᴀᴅʏ ᴀᴄᴛɪᴠᴇ</b></blockquote>\n"
            f"<blockquote>{err_msg}</blockquote>\n\n"
            f"<blockquote>💡 <i>Send your 4-digit guess directly here (e.g. <code>1234</code>) or use /codemind cancel to abort.</i></blockquote>",
            link_preview_options=NO_PREVIEW,
        )

    announcement = f"""<blockquote>🔐 <b>ᴄᴏᴅᴇᴍɪɴᴅ — sᴏʟᴏ ᴄʜᴀʟʟᴇɴɢᴇ</b> 🔐</blockquote>

<blockquote>👤 <b>ᴘʟᴀʏᴇʀ</b> » {mention}
🔢 <b>sᴇᴄʀᴇᴛ ᴄᴏᴅᴇ</b> » <b>4 ᴜɴɪǫᴜᴇ ᴅɪɢɪᴛs (0–9)</b>
🎮 <b>ᴀᴛᴛᴇᴍᴘᴛs</b> » <b>8 ᴍᴀxɪᴍᴜᴍ ᴛʀɪᴇs</b>
⏱️ <b>ᴛɪᴍᴇ ʟɪᴍɪᴛ</b> » <b>10 ᴍɪɴᴜᴛᴇs</b></blockquote>

<blockquote>💡 <b>ʜᴏᴡ ᴛᴏ ᴘʟᴀʏ</b>
Send any 4 distinct decimal digits directly here (e.g. <code>1234</code> or <code>0836</code>).
Feedback will tell you:
• <b>Correct Digits:</b> Number of digits present in the secret code.
• <b>Correct Positions:</b> Digits in the exact right position.</blockquote>

<blockquote>🏆 <b>sᴄᴏʀɪɴɢ sᴄʜᴇᴅᴜʟᴇ</b>
1st: <b>100</b> • 2nd: <b>90</b> • 3rd: <b>80</b> • 4th: <b>70</b> • 5th: <b>60</b> • 6th: <b>50</b> • 7th: <b>40</b> • 8th: <b>30</b></blockquote>
<blockquote>❖ <b>ᴘᴏᴡᴇʀᴇᴅ ʙʏ</b> » <a href="https://t.me/Notty_Bots">ɴᴏᴛᴛʏ ʙᴏᴛs</a></blockquote>"""

    await message.reply_text(
        text=announcement,
        reply_markup=get_solo_keyboard(user.id),
        link_preview_options=NO_PREVIEW,
    )


# =========================================================================
# Group Battle Helper
# =========================================================================

async def start_battle_challenge(client, message: Message):
    user = message.from_user
    if not user:
        return await message.reply_text(
            "<blockquote>⚠️ <b>Anonymous Admin detected!</b> Please disable 'Remain Anonymous' or speak as your user profile to participate in CodeMind games.</blockquote>",
            link_preview_options=NO_PREVIEW,
        )

    chat_id = message.chat.id
    safe_name = html.escape(user.first_name or "Player")
    mention = f"<a href=\"tg://user?id={user.id}\">{safe_name}</a>"

    # Create Group Battle
    success, game, err_msg = await codemind_manager.create_battle_game(
        chat_id=chat_id,
        starter_id=user.id,
        starter_name=user.first_name or "Player",
        starter_mention=mention,
        join_duration=15,
        game_duration=600,
        on_join_timeout_cb=send_join_timeout_notification,
        on_game_timeout_cb=send_game_timeout_notification,
    )

    if not success:
        return await message.reply_text(
            f"<blockquote>⚠️ <b>ʙᴀᴛᴛʟᴇ ᴀʟʀᴇᴀᴅʏ ɪɴ ᴘʀᴏɢʀᴇss</b></blockquote>\n"
            f"<blockquote>{err_msg}</blockquote>\n"
            f"<blockquote>👉 Use /cm status to check or /cm cancel to abort.</blockquote>",
            link_preview_options=NO_PREVIEW,
        )

    announcement = f"""<blockquote>🔐 <b>ᴄᴏᴅᴇᴍɪɴᴅ — ɢʀᴏᴜᴘ ʙᴀᴛᴛʟᴇ</b> 🔐</blockquote>

<blockquote>A new multiplayer CodeMind challenge has been created!</blockquote>

<blockquote>🔢 <b>sᴇᴄʀᴇᴛ ᴄᴏᴅᴇ</b> » <b>4 ᴜɴɪǫᴜᴇ ᴅɪɢɪᴛs (0–9)</b>
🎮 <b>ᴀᴛᴛᴇᴍᴘᴛs</b> » <b>8 ᴘᴇʀ ᴘʟᴀʏᴇʀ</b>
⏱️ <b>ᴊᴏɪɴ ᴡɪɴᴅᴏᴡ</b> » <b>15 sᴇᴄᴏɴᴅs</b>
👑 <b>ᴄʀᴇᴀᴛᴇᴅ ʙʏ</b> » {mention}</blockquote>

<blockquote>⏳ <i>Tap the button below or type /cm join to participate before the countdown ends!</i></blockquote>
<blockquote>❖ <b>ᴘᴏᴡᴇʀᴇᴅ ʙʏ</b> » <a href="https://t.me/Notty_Bots">ɴᴏᴛᴛʏ ʙᴏᴛs</a></blockquote>"""

    return await message.reply_text(
        text=announcement,
        reply_markup=get_join_battle_keyboard(chat_id, game.game_id),
        link_preview_options=NO_PREVIEW,
    )


# =========================================================================
# Main Command Handler: /codemind and /cm
# =========================================================================

@app.on_message(filters.command(["codemind", "cm", "cmstart", "codemindstart"], prefixes=["/", "!", "."]))
async def codemind_command_handler(client, message: Message):
    user = message.from_user
    if not user:
        return await message.reply_text(
            "<blockquote>⚠️ <b>Anonymous Admin detected!</b> Please disable 'Remain Anonymous' or speak as your user profile to participate in CodeMind games.</blockquote>",
            link_preview_options=NO_PREVIEW,
        )

    await init_codemind_indexes()
    args = message.command[1:] if len(message.command) > 1 else []
    sub = args[0].lower() if args else ""

    # Direct 4-digit guess support via /cm <digits> (e.g. /cm 1234)
    if sub.isdigit() and len(sub) == 4:
        return await handle_codemind_guess(message, sub)

    chat_id = message.chat.id
    is_private = (message.chat.type == ChatType.PRIVATE)
    safe_name = html.escape(user.first_name or "Player")
    mention = f"<a href=\"tg://user?id={user.id}\">{safe_name}</a>"

    # --- SUBCOMMAND: solo ---
    if sub == "solo":
        if is_private:
            return await start_solo_challenge(client, message)
        else:
            bot_username = getattr(app, "username", None) or "dollymusicbot"
            solo_url = f"https://t.me/{bot_username}?start=codemind_solo"
            return await message.reply_text(
                f"<blockquote>🔐 <b>sᴏʟᴏ ᴄʜᴀʟʟᴇɴɢᴇ</b></blockquote>\n"
                f"<blockquote>Solo CodeMind challenges are played privately in DM to keep your secret code confidential!</blockquote>\n"
                f"<blockquote>👉 Tap below to start your private solo game:</blockquote>",
                reply_markup=InlineKeyboardMarkup(
                    [[InlineKeyboardButton("🔐 sᴛᴀʀᴛ sᴏʟᴏ ɪɴ ᴘʀɪᴠᴀᴛᴇ", url=solo_url, style=ButtonStyle.SUCCESS)]]
                ),
                link_preview_options=NO_PREVIEW,
            )

    # --- SUBCOMMAND: battle ---
    if sub == "battle":
        if is_private:
            bot_username = getattr(app, "username", None) or "dollymusicbot"
            add_url = f"https://t.me/{bot_username}?startgroup=s&admin=delete_messages+manage_video_chats+pin_messages+invite_users"
            return await message.reply_text(
                f"<blockquote>👥 <b>ɢʀᴏᴜᴘ ʙᴀᴛᴛʟᴇ ᴍᴏᴅᴇ</b></blockquote>\n"
                f"<blockquote>Group Battles are multiplayer rounds played in Telegram groups!</blockquote>\n"
                f"<blockquote>👉 Add me to a group to battle with your friends:</blockquote>",
                reply_markup=InlineKeyboardMarkup(
                    [[InlineKeyboardButton("➕ ᴀᴅᴅ ᴍᴇ ᴛᴏ ʏᴏᴜʀ ɢʀᴏᴜᴘ", url=add_url, style=ButtonStyle.SUCCESS)]]
                ),
                link_preview_options=NO_PREVIEW,
            )

        return await start_battle_challenge(client, message)

    # --- SUBCOMMAND: join ---
    if sub == "join":
        if is_private:
            return await message.reply_text("<blockquote>ℹ️ Joining battles is only available in groups! Start a solo game with /codemind solo.</blockquote>")

        success, msg, p_count = await codemind_manager.join_battle(
            chat_id=chat_id,
            user_id=user.id,
            user_name=user.first_name or "Player",
            user_mention=mention,
        )
        if success:
            return await message.reply_text(
                f"<blockquote>✅ <b>{mention}</b> joined the CodeMind Battle! Total players: <b>{p_count}</b>.</blockquote>\n"
                f"<blockquote><i>Battle will begin when the 15-second countdown ends.</i></blockquote>",
                link_preview_options=NO_PREVIEW,
            )
        else:
            return await message.reply_text(f"<blockquote>⚠️ {msg}</blockquote>", link_preview_options=NO_PREVIEW)

    # --- SUBCOMMAND: status ---
    if sub == "status":
        game = codemind_manager.get_solo(user.id) if is_private else codemind_manager.get_battle(chat_id)
        if not game or game.status in ["FINISHED", "CANCELLED"]:
            return await message.reply_text("<blockquote>ℹ️ No active CodeMind game in this chat right now! Start one with /codemind.</blockquote>")

        mins, secs = divmod(game.remaining_game_seconds, 60)
        state_str = "⏳ Joining Phase (15s)" if game.status == "WAITING" else f"🔥 Active ({mins}m {secs}s left)"

        winners_text = ""
        if game.winners:
            for idx, w in enumerate(game.winners, 1):
                name = html.escape(w.user_name or "Player")
                winners_text += f"<blockquote>• {idx}. <a href=\"tg://user?id={w.user_id}\">{name}</a> (+{w.points_awarded} pts)</blockquote>\n"
        else:
            winners_text = "<blockquote>• <i>No solvers yet!</i></blockquote>\n"

        status_msg = f"""<blockquote>📊 <b>ᴄᴏᴅᴇᴍɪɴᴅ sᴛᴀᴛᴜs</b></blockquote>

<blockquote>🏷️ <b>ᴍᴏᴅᴇ</b> » <b>{game.mode}</b>
⚡ <b>sᴛᴀᴛᴜs</b> » <b>{state_str}</b>
👥 <b>ᴘᴀʀᴛɪᴄɪᴘᴀɴᴛs</b> » <b>{len(game.participants)}</b>
🎯 <b>ᴀᴛᴛᴇᴍᴘᴛs ʟɪᴍɪᴛ</b> » <b>{game.max_attempts}</b></blockquote>

<blockquote>🏆 <b>sᴏʟᴠᴇʀs sᴏ ғᴀʀ</b></blockquote>
{winners_text}
<blockquote>💡 <i>Send your 4-digit guess directly in the chat to play!</i></blockquote>"""

        kb = get_solo_keyboard(user.id) if is_private else get_active_battle_keyboard(chat_id)
        return await message.reply_text(text=status_msg, reply_markup=kb, link_preview_options=NO_PREVIEW)

    # --- SUBCOMMAND: me ---
    if sub == "me":
        # Check active game first
        game = codemind_manager.get_solo(user.id) if is_private else codemind_manager.get_battle(chat_id)
        if game and (game.is_active() or game.is_waiting()):
            player = game.participants.get(user.id)
            if player:
                guesses_summary = []
                for g in player.guesses:
                    guesses_summary.append(f"<code>{g['guess']}</code> (Digits: {g['correct_digits']}, Pos: {g['correct_positions']})")
                g_str = "\n".join(guesses_summary) if guesses_summary else "<i>None yet</i>"

                status_label = "🏆 Solved (+{} pts)".format(player.points_awarded) if player.has_solved else ("❌ Eliminated" if player.is_eliminated else "🎮 Competing")

                return await message.reply_text(
                    f"<blockquote>👤 <b>ʏᴏᴜʀ ᴄᴜʀʀᴇɴᴛ ɢᴀᴍᴇ</b></blockquote>\n"
                    f"<blockquote>👤 <b>ᴘʟᴀʏᴇʀ</b> » {mention}\n"
                    f"🎯 <b>ᴀᴛᴛᴇᴍᴘᴛs ᴜsᴇᴅ</b> » <b>{player.attempts_used}/{game.max_attempts}</b>\n"
                    f"⏳ <b>ᴀᴛᴛᴇᴍᴘᴛs ʟᴇғᴛ</b> » <b>{player.attempts_left}</b>\n"
                    f"🏷️ <b>sᴛᴀᴛᴜs</b> » <b>{status_label}</b></blockquote>\n\n"
                    f"<blockquote>📝 <b>ʏᴏᴜʀ ɢᴜᴇssᴇs:</b>\n{g_str}</blockquote>",
                    link_preview_options=NO_PREVIEW,
                )

        # All-time statistics
        stats = await get_codemind_user_stats(user.id, chat_id if not is_private else None)
        if not stats:
            return await message.reply_text(
                f"<blockquote>👤 <b>{mention}</b>, you haven't played any CodeMind games yet!</blockquote>\n"
                f"<blockquote><i>Start with /codemind solo or /codemind battle!</i></blockquote>",
                link_preview_options=NO_PREVIEW,
            )

        points = stats.get("total_points", 0)
        played = stats.get("games_played", 0)
        won = stats.get("games_won", 0)
        best = stats.get("best_score", 0)
        win_rate = round((won / played) * 100, 1) if played > 0 else 0.0

        return await message.reply_text(
            f"<blockquote>👤 <b>ʏᴏᴜʀ ᴄᴏᴅᴇᴍɪɴᴅ sᴛᴀᴛs</b></blockquote>\n"
            f"<blockquote>👤 <b>ᴘʟᴀʏᴇʀ</b> » {mention}\n"
            f"🏆 <b>ᴛᴏᴛᴀʟ ᴘᴏɪɴᴛs</b> » <b>{points} ᴘᴛs</b>\n"
            f"🎮 <b>ɢᴀᴍᴇs ᴘʟᴀʏᴇᴅ</b> » <b>{played}</b>\n"
            f"🥇 <b>ɢᴀᴍᴇs sᴏʟᴠᴇᴅ</b> » <b>{won}</b>\n"
            f"📈 <b>sᴏʟᴠᴇ ʀᴀᴛᴇ</b> » <b>{win_rate}%</b>\n"
            f"🌟 <b>ʙᴇsᴛ sᴄᴏʀᴇ</b> » <b>{best} ᴘᴛs</b></blockquote>",
            link_preview_options=NO_PREVIEW,
        )

    # --- SUBCOMMAND: leaderboard / lb ---
    if sub in ["leaderboard", "lb", "glb"]:
        is_global = (len(args) > 1 and args[1].lower() in ["global", "all"]) or is_private or (sub == "glb")
        if is_global:
            top_players = await get_codemind_global_leaderboard(limit=10)
            title = "🌐 <b>ɢʟᴏʙᴀʟ ᴄᴏᴅᴇᴍɪɴᴅ ʟᴇᴀᴅᴇʀʙᴏᴀʀᴅ</b>"
        else:
            top_players = await get_codemind_chat_leaderboard(chat_id, limit=10)
            title = "🏆 <b>ɢʀᴏᴜᴘ ᴄᴏᴅᴇᴍɪɴᴅ ʟᴇᴀᴅᴇʀʙᴏᴀʀᴅ</b>"

        if not top_players:
            return await message.reply_text("<blockquote>ℹ️ No player scores recorded yet! Start playing with <code>/codemind</code>.</blockquote>")

        medals = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]
        rows = []
        for idx, p in enumerate(top_players):
            medal = medals[idx] if idx < len(medals) else f"<b>{idx+1}.</b>"
            name = html.escape(p.get("user_name") or "Player")
            uid = p.get("user_id") or p.get("_id")
            pts = p.get("total_points", 0)
            won = p.get("games_won", 0)
            rows.append(f"<blockquote>{medal} <a href=\"tg://user?id={uid}\">{name}</a> — <b>{pts} ᴘᴛs</b> ({won} solved)</blockquote>")

        lb_text = f"<blockquote>{title}</blockquote>\n" + "\n".join(rows) + "\n\n<blockquote>❖ <b>ᴘᴏᴡᴇʀᴇᴅ ʙʏ</b> » <a href=\"https://t.me/Notty_Bots\">ɴᴏᴛᴛʏ ʙᴏᴛs</a></blockquote>"
        return await message.reply_text(text=lb_text, link_preview_options=NO_PREVIEW)

    # --- SUBCOMMAND: cancel ---
    if sub == "cancel":
        game = codemind_manager.get_solo(user.id) if is_private else codemind_manager.get_battle(chat_id)
        if not game or game.status in ["FINISHED", "CANCELLED"]:
            return await message.reply_text("<blockquote>ℹ️ No active CodeMind game to cancel.</blockquote>")

        is_starter = (game.starter_id == user.id)
        is_admin = await admin_check(message) if not is_private else True
        is_sudo = user.id in SUDOERS

        if not (is_starter or is_admin or is_sudo):
            return await message.reply_text("<blockquote>❌ Only the game creator, group admin, or bot owners can cancel the game!</blockquote>")

        success, cancelled_game, msg = await codemind_manager.cancel_game(
            chat_id_or_user_id=user.id if is_private else chat_id,
            cancelled_by_id=user.id,
            cancelled_by_name=safe_name,
            is_admin_or_sudo=(is_admin or is_sudo),
            is_solo=is_private,
        )

        if success and cancelled_game:
            return await message.reply_text(
                f"<blockquote>🚫 <b>ᴄᴏᴅᴇᴍɪɴᴅ ᴄᴀɴᴄᴇʟʟᴇᴅ</b></blockquote>\n"
                f"<blockquote>👤 <b>ᴄᴀɴᴄᴇʟʟᴇᴅ ʙʏ</b> » {mention}\n"
                f"🔐 <b>ᴛʜᴇ sᴇᴄʀᴇᴛ ᴄᴏᴅᴇ ᴡᴀs</b> » <code>{cancelled_game.secret_code}</code>\n"
                f"ℹ️ <i>No points were awarded for this cancelled session.</i></blockquote>",
                link_preview_options=NO_PREVIEW,
            )
        else:
            return await message.reply_text(f"<blockquote>⚠️ {msg}</blockquote>", link_preview_options=NO_PREVIEW)

    # --- SUBCOMMAND: help ---
    if sub in ["help", "rules"]:
        return await send_codemind_help(message, is_private)

    # --- DEFAULT (/codemind with no args) ---
    if is_private:
        # Show interactive solo launcher
        menu_text = """<blockquote>🔐 <b>ᴄᴏᴅᴇᴍɪɴᴅ — ɴᴜᴍʙᴇʀ ᴄᴏᴅᴇ ᴅᴇᴅᴜᴄᴛɪᴏɴ</b> 🔐</blockquote>

<blockquote>Break the secret 4-digit code using pure logic and deductive reasoning!</blockquote>

<blockquote>🎮 <b>ɢᴀᴍᴇ ᴍᴏᴅᴇs</b>
• <b>Solo Challenge:</b> Private 8-attempt challenge against the bot.
• <b>Group Battle:</b> Multiplayer battle with your group friends.</blockquote>

<blockquote>🔢 <b>ᴄᴏᴅᴇ sᴘᴇᴄɪғɪᴄᴀᴛɪᴏɴs</b>
• Exactly <b>4 distinct digits (0–9)</b>.
• Leading zeroes allowed (e.g. <code>0836</code>).
• Feedback shows <b>Correct Digits</b> & <b>Correct Positions</b>.</blockquote>

<blockquote>🏆 <b>sᴄᴏʀɪɴɢ (ᴍᴀx 8 ᴛʀɪᴇs)</b>
1st: <b>100</b> • 2nd: <b>90</b> • 3rd: <b>80</b> • 4th: <b>70</b> • 5th: <b>60</b> • 6th: <b>50</b> • 7th: <b>40</b> • 8th: <b>30</b></blockquote>
<blockquote>❖ <b>ᴘᴏᴡᴇʀᴇᴅ ʙʏ</b> » <a href="https://t.me/Notty_Bots">ɴᴏᴛᴛʏ ʙᴏᴛs</a></blockquote>"""

        bot_username = getattr(app, "username", None) or "dollymusicbot"
        add_url = f"https://t.me/{bot_username}?startgroup=s&admin=delete_messages+manage_video_chats+pin_messages+invite_users"
        kb = InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("🔐 sᴛᴀʀᴛ sᴏʟᴏ", callback_data="cm_solo_start", style=ButtonStyle.SUCCESS),
                    InlineKeyboardButton("🏆 ɢʟᴏʙᴀʟ ʟʙ", callback_data="cm_globallb", style=ButtonStyle.PRIMARY),
                ],
                [
                    InlineKeyboardButton("➕ ᴀᴅᴅ ᴍᴇ ᴛᴏ ʏᴏᴜʀ ɢʀᴏᴜᴘ", url=add_url, style=ButtonStyle.SUCCESS),
                ],
                [
                    InlineKeyboardButton("❓ ʀᴜʟᴇs & ɢᴜɪᴅᴇ", callback_data="cm_help", style=ButtonStyle.PRIMARY),
                ],
            ]
        )
        return await message.reply_text(text=menu_text, reply_markup=kb, link_preview_options=NO_PREVIEW)
    else:
        # In Group: check if battle exists
        existing = codemind_manager.get_battle(chat_id)
        if existing and existing.is_waiting():
            return await message.reply_text(
                f"<blockquote>⏳ <b>ʙᴀᴛᴛʟᴇ ᴊᴏɪɴɪɴɢ ᴘʜᴀsᴇ ᴀᴄᴛɪᴠᴇ</b></blockquote>\n"
                f"<blockquote>{existing.remaining_join_seconds}s remaining to join!</blockquote>",
                reply_markup=get_join_battle_keyboard(chat_id, existing.game_id),
                link_preview_options=NO_PREVIEW,
            )
        elif existing and existing.is_active():
            mins, secs = divmod(existing.remaining_game_seconds, 60)
            return await message.reply_text(
                f"<blockquote>🔥 <b>ʙᴀᴛᴛʟᴇ ɪɴ ᴘʀᴏɢʀᴇss</b></blockquote>\n"
                f"<blockquote>Remaining time: <b>{mins}m {secs}s</b> | Players: <b>{len(existing.participants)}</b></blockquote>\n"
                f"<blockquote>Send your 4-digit guess directly in chat!</blockquote>",
                reply_markup=get_active_battle_keyboard(chat_id),
                link_preview_options=NO_PREVIEW,
            )
        else:
            # Group has no active battle -> Start a new battle directly!
            return await start_battle_challenge(client, message)


# =========================================================================
# Standalone Command Aliases (/cmjoin, /cmstatus, /cmme, /cmlb, /cmcancel, /cmhelp)
# =========================================================================

@app.on_message(filters.command(["cmjoin", "codemindjoin"], prefixes=["/", "!", "."]))
async def cmjoin_alias_handler(client, message: Message):
    message.command = ["cm", "join"]
    await codemind_command_handler(client, message)


@app.on_message(filters.command(["cmstatus", "codemindstatus"], prefixes=["/", "!", "."]))
async def cmstatus_alias_handler(client, message: Message):
    message.command = ["cm", "status"]
    await codemind_command_handler(client, message)


@app.on_message(filters.command(["cmme", "codemindme"], prefixes=["/", "!", "."]))
async def cmme_alias_handler(client, message: Message):
    message.command = ["cm", "me"]
    await codemind_command_handler(client, message)


@app.on_message(filters.command(["cmlb", "codemindlb"], prefixes=["/", "!", "."]))
async def cmlb_alias_handler(client, message: Message):
    message.command = ["cm", "lb"]
    await codemind_command_handler(client, message)


@app.on_message(filters.command(["cmcancel", "codemindcancel"], prefixes=["/", "!", "."]))
async def cmcancel_alias_handler(client, message: Message):
    message.command = ["cm", "cancel"]
    await codemind_command_handler(client, message)


@app.on_message(filters.command(["cmhelp", "codemindhelp"], prefixes=["/", "!", "."]))
async def cmhelp_alias_handler(client, message: Message):
    message.command = ["cm", "help"]
    await codemind_command_handler(client, message)


async def send_codemind_help(message: Message, is_private: bool):
    help_text = """<blockquote>🔐 <b>ᴄᴏᴅᴇᴍɪɴᴅ — ʀᴜʟᴇs & ᴅᴇᴅᴜᴄᴛɪᴏɴ ɢᴜɪᴅᴇ</b> 🔐</blockquote>

<blockquote>🎯 <b>ᴏʙᴊᴇᴄᴛɪᴠᴇ</b>
Guess the secret 4-digit code in 8 attempts or fewer using logical deduction.</blockquote>

<blockquote>🔢 <b>ᴄᴏᴅᴇ ʀᴜʟᴇs</b>
• Exactly <b>4 decimal digits (0–9)</b>.
• All 4 digits are <b>distinct (unique)</b> — no repeating digits.
• Leading zeroes are valid (e.g. <code>0836</code>, <code>4271</code>).
• Invalid guesses (repeats or non-digits) <b>do not consume attempts</b>.</blockquote>

<blockquote>🔍 <b>ʜᴏᴡ ғᴇᴇᴅʙᴀᴄᴋ ᴡᴏʀᴋs</b>
For every valid guess, the bot provides 2 clues:
1. <b>ᴄᴏʀʀᴇᴄᴛ ᴅɪɢɪᴛs:</b> Total digits from your guess that exist anywhere in the code.
2. <b>ᴄᴏʀʀᴇᴄᴛ ᴘᴏsɪᴛɪᴏɴs:</b> Digits in your guess that are in the exact correct slot.

<i>Example:</i>
• Secret: <code>4271</code>
• Your Guess: <code>1234</code>
• Feedback: <b>Correct Digits: 3</b> ('1', '2', '4'), <b>Correct Positions: 1</b> ('2' is in slot 2).</blockquote>

<blockquote>🏆 <b>sᴄᴏʀɪɴɢ sᴄʜᴇᴅᴜʟᴇ (ᴍᴀx 8 ᴛʀɪᴇs)</b>
• 1sᴛ: <b>100 ᴘᴛs</b> • 2ɴᴅ: <b>90 ᴘᴛs</b> • 3ʀᴅ: <b>80 ᴘᴛs</b> • 4ᴛʜ: <b>70 ᴘᴛs</b>
• 5ᴛʜ: <b>60 ᴘᴛs</b> • 6ᴛʜ: <b>50 ᴘᴛs</b> • 7ᴛʜ: <b>40 ᴘᴛs</b> • 8ᴛʜ: <b>30 ᴘᴛs</b></blockquote>

<blockquote>⌨️ <b>ᴄᴏᴍᴍᴀɴᴅs</b>
❍ <code>/cm</code> — Open CodeMind menu
❍ <code>/cm solo</code> — Start a solo private game
❍ <code>/cm battle</code> — Start a group battle
❍ <code>/cm join</code> — Join the 15-second lobby
❍ <code>/c &lt;digits&gt;</code> — Submit a 4-digit guess
❍ <code>/cm status</code> — View game status
❍ <code>/cm me</code> — View your personal stats & guesses
❍ <code>/cm lb</code> — Group leaderboard (/cm lb global)
❍ <code>/cm cancel</code> — Cancel active session</blockquote>
<blockquote>❖ <b>ᴘᴏᴡᴇʀᴇᴅ ʙʏ</b> » <a href="https://t.me/Notty_Bots">ɴᴏᴛᴛʏ ʙᴏᴛs</a></blockquote>"""

    kb = get_solo_keyboard(message.from_user.id) if is_private else get_active_battle_keyboard(message.chat.id)
    await message.reply_text(text=help_text, reply_markup=kb, link_preview_options=NO_PREVIEW)


# =========================================================================
# Guess Processing Logic
# =========================================================================

async def handle_codemind_guess(message: Message, guess_str: str):
    user = message.from_user
    if not user:
        return

    chat_id = message.chat.id
    is_private = (message.chat.type == ChatType.PRIVATE)
    safe_name = html.escape(user.first_name or "Player")
    mention = f"<a href=\"tg://user?id={user.id}\">{safe_name}</a>"

    status, details = await codemind_manager.process_guess(
        chat_id_or_user_id=user.id if is_private else chat_id,
        user_id=user.id,
        user_name=user.first_name or "Player",
        user_mention=mention,
        raw_guess=guess_str,
        message_id=message.id,
        is_solo=is_private,
    )

    if status in ["DUPLICATE_UPDATE", "GAME_NOT_ACTIVE"]:
        return

    if status == "GAME_IN_JOIN_PHASE":
        return await message.reply_text(
            f"<blockquote>⏳ <b>{mention}</b>, the battle is still in the 15s join phase!</blockquote>\n"
            f"<blockquote><i>Guesses will be accepted once the battle activates ({details['remaining']}s left).</i></blockquote>",
            link_preview_options=NO_PREVIEW,
        )

    if status == "NOT_REGISTERED":
        return await message.reply_text(
            f"<blockquote>🔒 <b>{mention}</b>, you are not registered in this battle!</blockquote>\n"
            f"<blockquote><i>Only players who joined during the 15s lobby can guess. Wait for the next round!</i></blockquote>",
            link_preview_options=NO_PREVIEW,
        )

    if status == "COOLDOWN":
        return await message.reply_text(
            f"<blockquote>⏳ <b>{mention}</b>, please wait <b>{details['wait']}s</b> before guessing again!</blockquote>",
            link_preview_options=NO_PREVIEW,
        )

    if status == "INVALID_INPUT":
        return await message.reply_text(
            f"<blockquote>⚠️ <b>{mention}</b>, invalid guess (<code>{details['guess']}</code>)!</blockquote>\n"
            f"<blockquote><i>{details['error']} (Attempt not consumed)</i></blockquote>",
            link_preview_options=NO_PREVIEW,
        )

    if status == "ALREADY_SOLVED":
        return await message.reply_text(
            f"<blockquote>🎉 <b>{mention}</b>, you already cracked the code in this challenge (+{details['points']} pts)!</blockquote>\n"
            f"<blockquote><i>Please wait for the round to finish!</i></blockquote>",
            link_preview_options=NO_PREVIEW,
        )

    if status == "ALREADY_ELIMINATED":
        return await message.reply_text(
            f"<blockquote>❌ <b>{mention}</b>, you have used all your 8 attempts in this challenge!</blockquote>\n"
            f"<blockquote><i>Other players are still competing!</i></blockquote>",
            link_preview_options=NO_PREVIEW,
        )

    if status == "ANALYSIS":
        return await message.reply_text(
            f"<blockquote>🔍 <b>ᴄᴏᴅᴇᴍɪɴᴅ ᴀɴᴀʟʏsɪs</b></blockquote>\n"
            f"<blockquote>👤 <b>ᴘʟᴀʏᴇʀ</b> » {mention}\n"
            f"🔢 <b>ʏᴏᴜʀ ɢᴜᴇss</b> » <code>{details['guess']}</code>\n"
            f"🎯 <b>ᴄᴏʀʀᴇᴄᴛ ᴅɪɢɪᴛs</b> » <b>{details['correct_digits']}</b>\n"
            f"📍 <b>ᴄᴏʀʀᴇᴄᴛ ᴘᴏsɪᴛɪᴏɴs</b> » <b>{details['correct_positions']}</b>\n"
            f"⏳ <b>ᴀᴛᴛᴇᴍᴘᴛs ʟᴇғᴛ</b> » <b>{details['attempts_left']}/{details['max_attempts']}</b></blockquote>\n"
            f"<blockquote>💡 <i>Keep deducing!</i></blockquote>",
            link_preview_options=NO_PREVIEW,
        )

    if status == "ELIMINATED":
        msg = (
            f"<blockquote>❌ <b>ᴄʜᴀʟʟᴇɴɢᴇ ᴏᴠᴇʀ ғᴏʀ ʏᴏᴜ</b></blockquote>\n"
            f"<blockquote>👤 <b>ᴘʟᴀʏᴇʀ</b> » {mention}\n"
            f"🚪 <i>You have used all {details['max_attempts']} attempts!</i></blockquote>\n"
        )
        if details.get("is_solo"):
            msg += (
                f"<blockquote>🔐 <b>ᴛʜᴇ sᴇᴄʀᴇᴛ ᴄᴏᴅᴇ ᴡᴀs</b> » <code>{details['secret_code']}</code>\n"
                f"Better luck next time! Start another round with /codemind solo.</blockquote>"
            )
        else:
            msg += (
                f"<blockquote>⚡ <i>Other players are still competing. The secret code remains hidden until the round finishes!</i></blockquote>"
            )

        await message.reply_text(text=msg, link_preview_options=NO_PREVIEW)

        # If all participants in battle are done, trigger final announcement
        if details.get("all_done") and not details.get("is_solo"):
            game = codemind_manager.get_battle(chat_id)
            if game:
                await send_game_timeout_notification(game)
        return

    if status == "SOLVED":
        if details.get("is_solo"):
            msg = (
                f"<blockquote>🎉 ✨ <b>ᴄᴏᴅᴇ ᴄʀᴀᴄᴋᴇᴅ!</b> ✨ 🔐</blockquote>\n"
                f"<blockquote>👤 <b>ᴘʟᴀʏᴇʀ</b> » {mention}\n"
                f"🔐 <b>sᴇᴄʀᴇᴛ ᴄᴏᴅᴇ</b> » <code>{details['secret_code']}</code>\n"
                f"🎯 <b>sᴏʟᴠᴇᴅ ɪɴ</b> » <b>{details['attempts_used']}/{details['max_attempts']} attempts</b>\n"
                f"🏆 <b>ᴘᴏɪɴᴛs ᴇᴀʀɴᴇᴅ</b> » <b>+{details['points']} ᴘᴛs</b></blockquote>\n"
                f"<blockquote>🌟 <i>Master deduction! Start another challenge with /codemind solo.</i></blockquote>"
            )
            return await message.reply_text(text=msg, link_preview_options=NO_PREVIEW)
        else:
            # CRITICAL PRIVACY: In Group Battle, NEVER print the secret code here!
            msg = (
                f"<blockquote>🎉 ✨ <b>ᴄᴏᴅᴇ ᴄʀᴀᴄᴋᴇᴅ!</b> ✨ 🔐</blockquote>\n"
                f"<blockquote>👤 <b>ᴘʟᴀʏᴇʀ</b> » {mention}\n"
                f"🎯 <b>sᴏʟᴠᴇᴅ ɪɴ</b> » <b>{details['attempts_used']}/{details['max_attempts']} attempts</b>\n"
                f"🏆 <b>ᴘᴏɪɴᴛs ᴇᴀʀɴᴇᴅ</b> » <b>+{details['points']} ᴘᴛs</b></blockquote>\n"
                f"<blockquote>⚡ <i>The secret code remains hidden! The challenge continues for other players!</i></blockquote>"
            )
            await message.reply_text(text=msg, link_preview_options=NO_PREVIEW)

            # If all participants are done, trigger final announcement
            if details.get("all_done"):
                game = codemind_manager.get_battle(chat_id)
                if game:
                    await send_game_timeout_notification(game)
            return


# =========================================================================
# Guess Listeners: /c <digits> and plain 4-digit regex
# =========================================================================

@app.on_message(filters.command(["c", "code"], prefixes=["/", "!", "."]) & ~filters.bot)
async def explicit_codemind_guess_handler(client, message: Message):
    if len(message.command) < 2:
        return await message.reply_text(
            "<blockquote>💡 <b>Usage:</b> <code>/c &lt;4-digits&gt;</code> (e.g. <code>/c 1234</code>)</blockquote>",
            link_preview_options=NO_PREVIEW,
        )
    guess_val = message.command[1].strip()
    await handle_codemind_guess(message, guess_val)


@app.on_message(filters.regex(r"^\s*([0-9]{4})\s*$") & ~filters.bot)
async def regex_codemind_guess_handler(client, message: Message):
    """Listens for plain 4-digit strings sent by active players."""
    user = message.from_user
    if not user:
        return

    chat_id = message.chat.id
    is_private = (message.chat.type == ChatType.PRIVATE)

    if is_private:
        game = codemind_manager.get_solo(user.id)
        if not game or not game.is_active():
            return
    else:
        game = codemind_manager.get_battle(chat_id)
        if not game or not game.is_active():
            return
        if user.id not in game.participants:
            return

    guess_val = message.text.strip()
    await handle_codemind_guess(message, guess_val)


# =========================================================================
# Inline Callback Handlers
# =========================================================================

@app.on_callback_query(filters.regex(r"^cm_join_([a-zA-Z0-9]+)$"))
async def cm_join_callback_handler(client, query: CallbackQuery):
    chat_id = query.message.chat.id
    user = query.from_user
    safe_name = html.escape(user.first_name or "Player")
    mention = f"<a href=\"tg://user?id={user.id}\">{safe_name}</a>"

    success, msg, p_count = await codemind_manager.join_battle(
        chat_id=chat_id,
        user_id=user.id,
        user_name=user.first_name or "Player",
        user_mention=mention,
    )
    if success:
        await query.answer(f"✅ You joined the CodeMind Battle! Total players: {p_count}", show_alert=True)
    else:
        await query.answer(f"⚠️ {msg}", show_alert=True)


@app.on_callback_query(filters.regex(r"^cm_cancel_([a-zA-Z0-9]+)$"))
async def cm_cancel_callback_handler(client, query: CallbackQuery):
    chat_id = query.message.chat.id
    user = query.from_user
    safe_name = html.escape(user.first_name or "Player")

    is_admin = False
    try:
        member = await client.get_chat_member(chat_id, user.id)
        if member.status in ["administrator", "owner"]:
            is_admin = True
    except Exception:
        pass
    is_sudo = user.id in SUDOERS

    success, cancelled_game, msg = await codemind_manager.cancel_game(
        chat_id_or_user_id=chat_id,
        cancelled_by_id=user.id,
        cancelled_by_name=safe_name,
        is_admin_or_sudo=(is_admin or is_sudo),
        is_solo=False,
    )
    if success and cancelled_game:
        await query.answer("🚫 Battle cancelled successfully!", show_alert=True)
        try:
            await query.message.edit_text(
                f"<blockquote>🚫 <b>ᴄᴏᴅᴇᴍɪɴᴅ ʙᴀᴛᴛʟᴇ ᴄᴀɴᴄᴇʟʟᴇᴅ</b></blockquote>\n"
                f"<blockquote>👤 <b>ᴄᴀɴᴄᴇʟʟᴇᴅ ʙʏ</b> » <a href=\"tg://user?id={user.id}\">{safe_name}</a>\n"
                f"🔐 <b>ᴛʜᴇ sᴇᴄʀᴇᴛ ᴄᴏᴅᴇ ᴡᴀs</b> » <code>{cancelled_game.secret_code}</code></blockquote>",
                link_preview_options=NO_PREVIEW,
            )
        except Exception:
            pass
    else:
        await query.answer(f"❌ {msg}", show_alert=True)


@app.on_callback_query(filters.regex(r"^cm_status_(-?\d+)$"))
async def cm_status_callback_handler(client, query: CallbackQuery):
    chat_id = int(query.matches[0].group(1))
    game = codemind_manager.get_battle(chat_id)
    if not game or game.status in ["FINISHED", "CANCELLED"]:
        return await query.answer("ℹ️ No active battle in this group right now!", show_alert=True)

    mins, secs = divmod(game.remaining_game_seconds, 60)
    p_count = len(game.participants)
    w_count = len(game.winners)
    text = (
        f"📊 CodeMind Battle Status:\n\n"
        f"• Status: {game.status}\n"
        f"• Time left: {mins}m {secs}s\n"
        f"• Players: {p_count}\n"
        f"• Solved: {w_count}\n\n"
        f"Type your 4-digit guess in chat to play!"
    )
    await query.answer(text, show_alert=True)


@app.on_callback_query(filters.regex(r"^cm_lb_(-?\d+)$"))
async def cm_lb_callback_handler(client, query: CallbackQuery):
    chat_id = int(query.matches[0].group(1))
    top = await get_codemind_chat_leaderboard(chat_id, limit=5)
    if not top:
        return await query.answer("ℹ️ No scores recorded on this group's leaderboard yet!", show_alert=True)

    lines = ["🏆 CodeMind Group Top 5:"]
    for idx, p in enumerate(top, 1):
        lines.append(f"{idx}. {p.get('user_name', 'Player')} — {p.get('total_points', 0)} pts ({p.get('games_won', 0)} solved)")
    await query.answer("\n".join(lines), show_alert=True)


@app.on_callback_query(filters.regex(r"^cm_globallb$"))
async def cm_globallb_callback_handler(client, query: CallbackQuery):
    top = await get_codemind_global_leaderboard(limit=5)
    if not top:
        return await query.answer("ℹ️ No global CodeMind scores recorded yet!", show_alert=True)

    lines = ["🌐 CodeMind Global Top 5:"]
    for idx, p in enumerate(top, 1):
        lines.append(f"{idx}. {p.get('user_name', 'Player')} — {p.get('total_points', 0)} pts ({p.get('games_won', 0)} solved)")
    await query.answer("\n".join(lines), show_alert=True)


@app.on_callback_query(filters.regex(r"^cm_mystats$"))
async def cm_mystats_callback_handler(client, query: CallbackQuery):
    stats = await get_codemind_user_stats(query.from_user.id)
    if not stats:
        return await query.answer("ℹ️ You haven't played any CodeMind games yet! Start with /cm solo or in a group.", show_alert=True)

    pts = stats.get("total_points", 0)
    played = stats.get("games_played", 0)
    won = stats.get("games_won", 0)
    win_rate = round((won / played) * 100, 1) if played > 0 else 0.0
    text = f"👤 Your Stats:\n\n• Points: {pts} pts\n• Played: {played}\n• Solved: {won}\n• Solve Rate: {win_rate}%\n• Best: {stats.get('best_score', 0)} pts"
    await query.answer(text, show_alert=True)


@app.on_callback_query(filters.regex(r"^cm_solo_start$"))
async def cm_solo_start_callback(client, query: CallbackQuery):
    await query.answer()
    mock_msg = query.message
    mock_msg.from_user = query.from_user
    await start_solo_challenge(client, mock_msg)


@app.on_callback_query(filters.regex(r"^cm_help$"))
async def cm_help_callback(client, query: CallbackQuery):
    text = (
        "🔐 CodeMind Rules:\n\n"
        "• Secret code has 4 distinct digits (0–9).\n"
        "• Feedback gives:\n"
        "  1. Correct Digits: count of digits present in code.\n"
        "  2. Correct Positions: digits in exact slot.\n"
        "• Max 8 attempts. 1st try=100 pts, 2nd=90... 8th=30.\n"
        "• Code stays secret until the round ends!"
    )
    await query.answer(text, show_alert=True)


# =========================================================================
# Startup Initialization & Recovery
# =========================================================================

async def _init_codemind_startup():
    await init_codemind_indexes()
    await codemind_manager.recover_active_games()

try:
    _loop = asyncio.get_running_loop()
    if _loop and _loop.is_running():
        _loop.create_task(_init_codemind_startup())
except RuntimeError:
    pass

# ============================================================================
# End of file | © 2026 Jay (@INNOCENT_FUCKER) | Notty Bots (@Notty_Bots)
# Unauthorized copying, rebranding or removal of credits is prohibited.
# https://t.me/Notty_Bots
# ============================================================================
