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
import random
import re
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

NO_PREVIEW = LinkPreviewOptions(is_disabled=True)
from DOLLY.mongo.guess_db import (
    get_chat_leaderboard,
    get_global_leaderboard,
    get_user_stats,
    init_guess_indexes,
)
from DOLLY.utils.admin_check import admin_check
from DOLLY.utils.guess_game import (
    GuessGame,
    calculate_points,
    guess_manager,
)


def get_game_keyboard(chat_id: int):
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    text="📊 sᴛᴀᴛᴜs",
                    callback_data=f"guess_status_{chat_id}",
                ),
                InlineKeyboardButton(
                    text="🏆 ʟᴇᴀᴅᴇʀʙᴏᴀʀᴅ",
                    callback_data=f"guess_lb_{chat_id}",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="❓ ʀᴜʟᴇs & sᴄᴏʀɪɴɢ",
                    callback_data=f"guess_help_{chat_id}",
                ),
            ],
        ]
    )


async def send_game_timeout_announcement(game: GuessGame):
    """
    Called by GuessGameManager when game deadline expires.
    Reveals the secret number and celebrates the winners.
    """
    mins = game.duration // 60
    winners_count = len(game.winners)

    winners_text = ""
    if winners_count > 0:
        for idx, w in enumerate(game.winners, 1):
            name = html.escape(w.user_name or "Player")
            winners_text += f"<blockquote><b>{idx}.</b> <a href=\"tg://user?id={w.user_id}\">{name}</a> — <b>+{w.points_awarded} ᴘᴛs</b> (Attempt {w.attempts_used})</blockquote>\n"
    else:
        winners_text = "<blockquote><i>No player was able to guess the secret number in this round!</i></blockquote>\n"

    if game.is_event:
        header = "<blockquote>🏁 ✨ <b>sᴜʀᴘʀɪsᴇ ᴇᴠᴇɴᴛ ᴄʜᴀʟʟᴇɴɢᴇ ᴇɴᴅᴇᴅ</b> ✨ 🏁</blockquote>"
        event_tag = f"<blockquote>🎁 <b>ᴇᴠᴇɴᴛ</b> » <b>{game.event_name or 'Surprise Jackpot'} ({game.reward_multiplier}x Boost)</b></blockquote>\n"
    else:
        header = "<blockquote>🏁 <b>ɴᴜᴍʙᴇʀ ɢᴜᴇssɪɴɢ ᴄʜᴀʟʟᴇɴɢᴇ ᴇɴᴅᴇᴅ</b> 🏁</blockquote>"
        event_tag = ""

    announcement = f"""{header}

<blockquote>🎯 <b>ᴛʜᴇ sᴇᴄʀᴇᴛ ɴᴜᴍʙᴇʀ ᴡᴀs</b> » <code>{game.secret_number}</code></blockquote>
{event_tag}<blockquote>🔢 <b>ʀᴀɴɢᴇ</b> » <b>{game.min_range} – {game.max_range}</b>
⏱️ <b>ᴅᴜʀᴀᴛɪᴏɴ</b> » <b>{mins} ᴍɪɴᴜᴛᴇs</b>
👥 <b>ᴛᴏᴛᴀʟ ᴘʟᴀʏᴇʀs</b> » <b>{len(game.players)}</b></blockquote>

<blockquote>🏆 <b>ᴡɪɴɴᴇʀs & sᴄᴏʀᴇs</b></blockquote>
{winners_text}
<blockquote>❖ <b>ᴘᴏᴡᴇʀᴇᴅ ʙʏ</b> » <a href="https://t.me/Notty_Bots">ɴᴏᴛᴛʏ ʙᴏᴛs</a></blockquote>"""

    try:
        await app.send_message(
            chat_id=game.chat_id,
            text=announcement,
            link_preview_options=NO_PREVIEW,
            reply_markup=InlineKeyboardMarkup(
                [
                    [
                        InlineKeyboardButton(
                            text="🏆 ɢʀᴏᴜᴘ ʟᴇᴀᴅᴇʀʙᴏᴀʀᴅ",
                            callback_data=f"guess_lb_{game.chat_id}",
                        ),
                    ]
                ]
            ),
        )
    except Exception:
        pass


@app.on_message(filters.command(["guess", "gstart"]) & ~filters.private)
async def start_guess_game_handler(client, message: Message):
    chat_id = message.chat.id
    user = message.from_user
    if not user:
        return

    # Initialize indexes once
    await init_guess_indexes()

    # Parse optional custom range (e.g. /guess 100 or /guess 1-100)
    min_range = 1
    max_range = 50
    max_attempts = 5
    duration = 300  # 5 minutes

    args = message.command[1:] if len(message.command) > 1 else []
    if args:
        arg_str = args[0].strip()
        if "-" in arg_str:
            parts = arg_str.split("-")
            if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
                low, high = int(parts[0]), int(parts[1])
                if 1 <= low < high <= 1000:
                    min_range, max_range = low, high
        elif arg_str.isdigit():
            val = int(arg_str)
            if 10 <= val <= 1000:
                max_range = val

    # Dynamic attempts scaling if range > 50
    if max_range - min_range > 100:
        max_attempts = 7
    elif max_range - min_range > 50:
        max_attempts = 6

    starter_name = user.first_name or "Player"
    success, game, err_msg = await guess_manager.create_game(
        chat_id=chat_id,
        starter_id=user.id,
        starter_name=starter_name,
        min_range=min_range,
        max_range=max_range,
        max_attempts=max_attempts,
        duration=duration,
        on_timeout_cb=send_game_timeout_announcement,
    )

    if not success:
        return await message.reply_text(
            f"<blockquote>⚠️ <b>ᴄʜᴀʟʟᴇɴɢᴇ ᴀʟʀᴇᴀᴅʏ ᴀᴄᴛɪᴠᴇ</b></blockquote>\n"
            f"<blockquote>{err_msg}</blockquote>\n\n"
            f"<blockquote>👉 <i>Use /guessstatus to check status or /guesscancel to abort.</i></blockquote>"
        )

    duration_mins = duration // 60
    safe_name = html.escape(starter_name)
    announcement = f"""<blockquote>🎯 <b>ɴᴜᴍʙᴇʀ ɢᴜᴇssɪɴɢ ᴄʜᴀʟʟᴇɴɢᴇ sᴛᴀʀᴛᴇᴅ</b></blockquote>

<blockquote>🔢 <b>ʀᴀɴɢᴇ</b> » <b>{min_range} – {max_range}</b>
🎮 <b>ᴀᴛᴛᴇᴍᴘᴛs ᴘᴇʀ ᴘʟᴀʏᴇʀ</b> » <b>{max_attempts}</b>
⏱️ <b>ᴛɪᴍᴇ ʟɪᴍɪᴛ</b> » <b>{duration_mins} ᴍɪɴᴜᴛᴇs</b>
👑 <b>sᴛᴀʀᴛᴇᴅ ʙʏ</b> » <a href="tg://user?id={user.id}">{safe_name}</a></blockquote>

<blockquote>💡 <b>ʜᴏᴡ ᴛᴏ ᴘʟᴀʏ</b>
Send any number (e.g. <code>27</code>) or use <code>/g &lt;number&gt;</code> in this chat.
Each player has <b>{max_attempts} independent tries</b> to guess the secret number.
Higher / Lower hints will guide you!</blockquote>

<blockquote>🏆 <b>sᴄᴏʀɪɴɢ</b>
1st Try: <b>100 pts</b> • 2nd: <b>80 pts</b> • 3rd: <b>60 pts</b> • 4th: <b>40 pts</b> • 5th: <b>20 pts</b></blockquote>"""

    await message.reply_text(
        text=announcement,
        reply_markup=get_game_keyboard(chat_id),
        link_preview_options=NO_PREVIEW,
    )


@app.on_message(filters.command(["g", "num"]) & ~filters.private)
async def explicit_guess_command_handler(client, message: Message):
    """Explicit guess command: /g <number> or /num <number>."""
    if len(message.command) < 2:
        return await message.reply_text("<blockquote>💡 <b>Usage:</b> <code>/g &lt;number&gt;</code> (e.g. <code>/g 27</code>)</blockquote>")

    raw_val = message.command[1].strip()
    if not raw_val.isdigit():
        return await message.reply_text("<blockquote>❌ Please enter a valid integer number!</blockquote>")

    guess_val = int(raw_val)
    await handle_guess_input(message, guess_val)


@app.on_message(filters.regex(r"^\s*([0-9]{1,4})\s*$") & ~filters.private & ~filters.bot)
async def regex_guess_input_handler(client, message: Message):
    """
    Listens for plain numbers (e.g. '27') sent in groups.
    Only triggers if there is an ACTIVE game in this group.
    """
    chat_id = message.chat.id
    game = guess_manager.get_game(chat_id)
    if not game or not game.is_active():
        return  # Ignore completely when no game is active

    text = message.text.strip()
    if not text.isdigit():
        return

    guess_val = int(text)
    # Check if number falls into current range
    if guess_val < game.min_range or guess_val > game.max_range:
        return  # Ignore numbers out of range without spamming chat

    await handle_guess_input(message, guess_val)


async def handle_guess_input(message: Message, guess_val: int):
    chat_id = message.chat.id
    user = message.from_user
    if not user:
        return

    safe_name = html.escape(user.first_name or "Player")
    mention = f"<a href=\"tg://user?id={user.id}\">{safe_name}</a>"

    result, details = await guess_manager.process_guess(
        chat_id=chat_id,
        user_id=user.id,
        user_name=user.first_name or "Player",
        user_mention=mention,
        guess_value=guess_val,
        message_id=message.id,
    )

    if result == "DUPLICATE_UPDATE":
        return

    if result == "GAME_NOT_ACTIVE":
        return

    if result == "OUT_OF_RANGE":
        return await message.reply_text(
            f"<blockquote>⚠️ <b>{mention}</b>, <code>{guess_val}</code> is out of range!</blockquote>\n"
            f"<blockquote>Valid Range: <b>{details['min']} – {details['max']}</b> (Attempt not consumed)</blockquote>"
        )

    if result == "COOLDOWN":
        return await message.reply_text(
            f"<blockquote>⏳ <b>{mention}</b>, please wait <b>{details['wait']}s</b> before guessing again!</blockquote>"
        )

    if result == "ALREADY_WON":
        return await message.reply_text(
            f"<blockquote>🎉 <b>{mention}</b>, you have already guessed correctly and won <b>+{details['points']} ᴘᴛs</b>!</blockquote>\n"
            f"<blockquote><i>Please wait for the challenge to finish!</i></blockquote>"
        )

    if result == "ALREADY_EXHAUSTED":
        return await message.reply_text(
            f"<blockquote>❌ <b>{mention}</b>, you have used all your attempts in this challenge!</blockquote>\n"
            f"<blockquote><i>Other players are still competing!</i></blockquote>"
        )

    if result == "CORRECT":
        # CRITICAL: Acknowledge win WITHOUT revealing the secret number!
        if details.get("is_event"):
            return await message.reply_text(
                f"<blockquote>🎉 ✨ <b>ʙɪɴɢᴏ! ᴇᴠᴇɴᴛ ᴊᴀᴄᴋᴘᴏᴛ ᴡɪɴɴᴇʀ!</b> ✨ 🎯</blockquote>\n"
                f"<blockquote>👤 <b>ᴘʟᴀʏᴇʀ</b> » {mention}\n"
                f"🎁 <b>ᴇᴠᴇɴᴛ ʙᴏᴏsᴛ</b> » <b>{details.get('multiplier', 2)}x Double Points!</b>\n"
                f"🏆 <b>ᴘᴏɪɴᴛs ᴇᴀʀɴᴇᴅ</b> » <b>+{details['points']} ᴘᴛs</b>\n"
                f"🎯 <b>ᴀᴛᴛᴇᴍᴘᴛ</b> » <b>{details['attempts_used']}/{details['max_attempts']}</b></blockquote>\n"
                f"<blockquote>⚡ <i>The event continues for other players until the timer expires!</i></blockquote>"
            )
        return await message.reply_text(
            f"<blockquote>🎉 <b>ʙɪɴɢᴏ! ᴄᴏʀʀᴇᴄᴛ ɢᴜᴇss!</b> 🎯</blockquote>\n"
            f"<blockquote>👤 <b>ᴘʟᴀʏᴇʀ</b> » {mention}\n"
            f"🏆 <b>ᴘᴏɪɴᴛs ᴇᴀʀɴᴇᴅ</b> » <b>+{details['points']} ᴘᴛs</b>\n"
            f"🎯 <b>ᴀᴛᴛᴇᴍᴘᴛ</b> » <b>{details['attempts_used']}/{details['max_attempts']}</b></blockquote>\n"
            f"<blockquote>⚡ <i>The challenge continues for other players until the timer expires!</i></blockquote>"
        )

    if result == "EXHAUSTED":
        # CRITICAL: Player is eliminated, but NEVER reveal the secret number!
        return await message.reply_text(
            f"<blockquote>❌ <b>ɴᴏ ᴀᴛᴛᴇᴍᴘᴛs ʀᴇᴍᴀɪɴɪɴɢ</b></blockquote>\n"
            f"<blockquote>👤 <b>ᴘʟᴀʏᴇʀ</b> » {mention}\n"
            f"🚪 <i>Your participation in this challenge has ended.</i></blockquote>\n"
            f"<blockquote>⚡ <i>Other players are still competing. The challenge continues!</i></blockquote>"
        )

    if result == "HIGHER":
        return await message.reply_text(
            f"<blockquote>📉 <b>ᴛᴏᴏ ʟᴏᴡ!</b> (Aim <b>ʜɪɢʜᴇʀ ⬆️</b>)</blockquote>\n"
            f"<blockquote>👤 <b>ᴘʟᴀʏᴇʀ</b> » {mention}\n"
            f"🔢 <b>ʏᴏᴜʀ ɢᴜᴇss</b> » <code>{guess_val}</code>\n"
            f"🎯 <b>ᴀᴛᴛᴇᴍᴘᴛs ʟᴇғᴛ</b> » <b>{details['attempts_left']}</b></blockquote>"
        )

    if result == "LOWER":
        return await message.reply_text(
            f"<blockquote>📈 <b>ᴛᴏᴏ ʜɪɢʜ!</b> (Aim <b>ʟᴏᴡᴇʀ ⬇️</b>)</blockquote>\n"
            f"<blockquote>👤 <b>ᴘʟᴀʏᴇʀ</b> » {mention}\n"
            f"🔢 <b>ʏᴏᴜʀ ɢᴜᴇss</b> » <code>{guess_val}</code>\n"
            f"🎯 <b>ᴀᴛᴛᴇᴍᴘᴛs ʟᴇғᴛ</b> » <b>{details['attempts_left']}</b></blockquote>"
        )


@app.on_message(filters.command(["guessstatus", "gstatus"]) & ~filters.private)
async def guess_status_handler(client, message: Message):
    chat_id = message.chat.id
    game = guess_manager.get_game(chat_id)
    if not game or not game.is_active():
        return await message.reply_text("<blockquote>ℹ️ No active guessing challenge in this group right now! Start one with <code>/guess</code>.</blockquote>")

    mins, secs = divmod(game.remaining_seconds, 60)
    summary = game.to_summary_dict()

    winners_list = ""
    if game.winners:
        for idx, w in enumerate(game.winners, 1):
            name = html.escape(w.user_name or "Player")
            winners_list += f"<blockquote>• {idx}. <a href=\"tg://user?id={w.user_id}\">{name}</a> (+{w.points_awarded} pts)</blockquote>\n"
    else:
        winners_list = "<blockquote>• <i>No winners yet!</i></blockquote>\n"

    event_line = f"<blockquote>🎁 <b>ᴇᴠᴇɴᴛ</b> » <b>{game.event_name or 'Surprise Jackpot'} ({game.reward_multiplier}x Boost)</b></blockquote>\n" if game.is_event else ""
    status_msg = f"""<blockquote>📊 <b>ᴀᴄᴛɪᴠᴇ ɢᴜᴇssɪɴɢ sᴛᴀᴛᴜs</b></blockquote>

{event_line}<blockquote>🔢 <b>ʀᴀɴɢᴇ</b> » <b>{game.min_range} – {game.max_range}</b>
⏳ <b>ᴛɪᴍᴇ ʟᴇғᴛ</b> » <b>{mins}m {secs}s</b>
👥 <b>ᴀᴄᴛɪᴠᴇ ᴘʟᴀʏᴇʀs</b> » <b>{summary['total_players']}</b>
🎯 <b>ᴀᴛᴛᴇᴍᴘᴛs ʟɪᴍɪᴛ</b> » <b>{game.max_attempts}</b></blockquote>

<blockquote>🏆 <b>ᴡɪɴɴᴇʀs sᴏ ғᴀʀ</b></blockquote>
{winners_list}
<blockquote>⚡ <i>Send your guess directly in the chat to play!</i></blockquote>"""

    await message.reply_text(
        text=status_msg,
        reply_markup=get_game_keyboard(chat_id),
        link_preview_options=NO_PREVIEW,
    )


@app.on_message(filters.command(["guessme", "gme"]))
async def guess_me_handler(client, message: Message):
    user = message.from_user
    if not user:
        return

    chat_id = message.chat.id
    safe_name = html.escape(user.first_name or "Player")
    mention = f"<a href=\"tg://user?id={user.id}\">{safe_name}</a>"

    # Check active game in chat first
    game = guess_manager.get_game(chat_id)
    if game and game.is_active():
        player = game.players.get(user.id)
        if player:
            guesses_str = ", ".join(map(str, player.guesses)) if player.guesses else "None"
            status_tag = "🏆 Won (+{} pts)".format(player.points_awarded) if player.has_won else ("❌ Eliminated" if player.is_exhausted else "🎮 Competing")
            return await message.reply_text(
                f"<blockquote>👤 <b>ʏᴏᴜʀ ᴄᴜʀʀᴇɴᴛ ɢᴀᴍᴇ sᴛᴀᴛs</b></blockquote>\n"
                f"<blockquote>👤 <b>ᴘʟᴀʏᴇʀ</b> » {mention}\n"
                f"🎯 <b>ᴀᴛᴛᴇᴍᴘᴛs ᴜsᴇᴅ</b> » <b>{player.attempts_used}/{game.max_attempts}</b>\n"
                f"⏳ <b>ᴀᴛᴛᴇᴍᴘᴛs ʟᴇғᴛ</b> » <b>{player.attempts_left}</b>\n"
                f"🔢 <b>ʏᴏᴜʀ ɢᴜᴇssᴇs</b> » <code>{guesses_str}</code>\n"
                f"🏷️ <b>sᴛᴀᴛᴜs</b> » <b>{status_tag}</b></blockquote>"
            )

    # If no active game or not joined, show user's all-time statistics
    stats = await get_user_stats(user.id, chat_id if message.chat.type != ChatType.PRIVATE else None)
    if not stats:
        return await message.reply_text(
            f"<blockquote>👤 <b>{mention}</b>, you haven't participated in any Number Guessing games yet!</blockquote>\n"
            f"<blockquote><i>Join an active game by typing a number when a challenge starts!</i></blockquote>"
        )

    points = stats.get("total_points", 0)
    played = stats.get("games_played", 0)
    won = stats.get("games_won", 0)
    best = stats.get("best_score", 0)
    win_rate = round((won / played) * 100, 1) if played > 0 else 0.0

    await message.reply_text(
        f"<blockquote>👤 <b>ʏᴏᴜʀ ᴀʟʟ-ᴛɪᴍᴇ ɢᴜᴇssɪɴɢ sᴛᴀᴛs</b></blockquote>\n"
        f"<blockquote>👤 <b>ᴘʟᴀʏᴇʀ</b> » {mention}\n"
        f"🏆 <b>ᴛᴏᴛᴀʟ ᴘᴏɪɴᴛs</b> » <b>{points} ᴘᴛs</b>\n"
        f"🎮 <b>ɢᴀᴍᴇs ᴘʟᴀʏᴇᴅ</b> » <b>{played}</b>\n"
        f"🥇 <b>ɢᴀᴍᴇs ᴡᴏɴ</b> » <b>{won}</b>\n"
        f"📈 <b>ᴡɪɴ ʀᴀᴛᴇ</b> » <b>{win_rate}%</b>\n"
        f"🌟 <b>ʙᴇsᴛ sᴄᴏʀᴇ</b> » <b>{best} ᴘᴛs</b></blockquote>"
    )


@app.on_message(filters.command(["guessleaderboard", "guesslb", "glb"]))
async def guess_leaderboard_handler(client, message: Message):
    chat_id = message.chat.id
    is_global = len(message.command) > 1 and message.command[1].lower() in ["global", "all"]

    if is_global or message.chat.type == ChatType.PRIVATE:
        top_players = await get_global_leaderboard(limit=10)
        title = "🌐 <b>ɢʟᴏʙᴀʟ ɢᴜᴇssɪɴɢ ʟᴇᴀᴅᴇʀʙᴏᴀʀᴅ</b>"
    else:
        top_players = await get_chat_leaderboard(chat_id, limit=10)
        title = f"🏆 <b>ɢʀᴏᴜᴘ ɢᴜᴇssɪɴɢ ʟᴇᴀᴅᴇʀʙᴏᴀʀᴅ</b>"

    if not top_players:
        return await message.reply_text("<blockquote>ℹ️ No player scores recorded on the leaderboard yet! Start playing with <code>/guess</code>.</blockquote>")

    medals = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]
    rows = []
    for idx, p in enumerate(top_players):
        medal = medals[idx] if idx < len(medals) else f"<b>{idx+1}.</b>"
        name = html.escape(p.get("user_name") or "Player")
        uid = p.get("user_id") or p.get("_id")
        points = p.get("total_points", 0)
        won = p.get("games_won", 0)
        rows.append(f"<blockquote>{medal} <a href=\"tg://user?id={uid}\">{name}</a> — <b>{points} ᴘᴛs</b> ({won} wins)</blockquote>")

    lb_text = f"<blockquote>{title}</blockquote>\n" + "\n".join(rows) + "\n\n<blockquote>❖ <b>ᴘᴏᴡᴇʀᴇᴅ ʙʏ</b> » <a href=\"https://t.me/Notty_Bots\">ɴᴏᴛᴛʏ ʙᴏᴛs</a></blockquote>"

    await message.reply_text(
        text=lb_text,
        link_preview_options=NO_PREVIEW,
    )


@app.on_message(filters.command(["guesscancel", "gcancel"]) & ~filters.private)
async def guess_cancel_handler(client, message: Message):
    chat_id = message.chat.id
    user = message.from_user
    if not user:
        return

    game = guess_manager.get_game(chat_id)
    if not game or not game.is_active():
        return await message.reply_text("<blockquote>ℹ️ No active guessing challenge to cancel in this group.</blockquote>")

    # Permission check: starter, group admin, or sudo
    is_starter = (game.starter_id == user.id)
    is_admin = await admin_check(message)
    is_sudo = user.id in SUDOERS

    if not (is_starter or is_admin or is_sudo):
        return await message.reply_text("<blockquote>❌ Only the game creator, group administrators, or bot owners can cancel the challenge!</blockquote>")

    cancelled_by_name = html.escape(user.first_name or "Admin")
    success, cancelled_game, msg = await guess_manager.cancel_game(
        chat_id=chat_id,
        cancelled_by_id=user.id,
        cancelled_by_name=cancelled_by_name,
    )

    if success and cancelled_game:
        await message.reply_text(
            f"<blockquote>🚫 <b>ᴄʜᴀʟʟᴇɴɢᴇ ᴄᴀɴᴄᴇʟʟᴇᴅ</b></blockquote>\n"
            f"<blockquote>👤 <b>ᴄᴀɴᴄᴇʟʟᴇᴅ ʙʏ</b> » <a href=\"tg://user?id={user.id}\">{cancelled_by_name}</a>\n"
            f"🎯 <b>ᴛʜᴇ sᴇᴄʀᴇᴛ ɴᴜᴍʙᴇʀ ᴡᴀs</b> » <code>{cancelled_game.secret_number}</code>\n"
            f"ℹ️ <i>No points were awarded for this cancelled session.</i></blockquote>"
        )
    else:
        await message.reply_text(f"<blockquote>⚠️ {msg}</blockquote>")


def get_guess_help_keyboard(is_private: bool, chat_id: int = 0):
    bot_username = getattr(app, "username", None) or "dollymusicbot"
    add_bot_url = f"https://t.me/{bot_username}?startgroup=s&admin=delete_messages+manage_video_chats+pin_messages+invite_users"
    if is_private:
        return InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton(
                        text="➕ ᴀᴅᴅ ᴍᴇ ᴛᴏ ʏᴏᴜʀ ɢʀᴏᴜᴘ",
                        url=add_bot_url,
                        style=ButtonStyle.SUCCESS,
                    ),
                ],
                [
                    InlineKeyboardButton(
                        text="🏆 ɢʟᴏʙᴀʟ ʟᴇᴀᴅᴇʀʙᴏᴀʀᴅ",
                        callback_data="guess_help_global_lb",
                        style=ButtonStyle.PRIMARY,
                    ),
                    InlineKeyboardButton(
                        text="👤 ᴍʏ sᴛᴀᴛs",
                        callback_data="guess_help_mystats",
                        style=ButtonStyle.PRIMARY,
                    ),
                ],
                [
                    InlineKeyboardButton(
                        text="📢 ᴜᴘᴅᴀᴛᴇs",
                        url=config.SUPPORT_CHANNEL,
                        style=ButtonStyle.PRIMARY,
                    ),
                    InlineKeyboardButton(
                        text="💬 sᴜᴘᴘᴏʀᴛ",
                        url=config.SUPPORT_CHAT,
                        style=ButtonStyle.PRIMARY,
                    ),
                ],
            ]
        )
    else:
        return InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton(
                        text="📊 sᴛᴀᴛᴜs",
                        callback_data=f"guess_status_{chat_id}",
                        style=ButtonStyle.PRIMARY,
                    ),
                    InlineKeyboardButton(
                        text="🏆 ɢʀᴏᴜᴘ ʟʙ",
                        callback_data=f"guess_lb_{chat_id}",
                        style=ButtonStyle.PRIMARY,
                    ),
                ],
                [
                    InlineKeyboardButton(
                        text="🌐 ɢʟᴏʙᴀʟ ʟʙ",
                        callback_data="guess_help_global_lb",
                        style=ButtonStyle.PRIMARY,
                    ),
                    InlineKeyboardButton(
                        text="👤 ᴍʏ sᴛᴀᴛs",
                        callback_data="guess_help_mystats",
                        style=ButtonStyle.PRIMARY,
                    ),
                ],
                [
                    InlineKeyboardButton(
                        text="➕ ᴀᴅᴅ ᴍᴇ ᴛᴏ ʏᴏᴜʀ ɢʀᴏᴜᴘ",
                        url=add_bot_url,
                        style=ButtonStyle.SUCCESS,
                    ),
                ],
                [
                    InlineKeyboardButton(
                        text="📢 ᴜᴘᴅᴀᴛᴇs",
                        url=config.SUPPORT_CHANNEL,
                        style=ButtonStyle.PRIMARY,
                    ),
                    InlineKeyboardButton(
                        text="💬 sᴜᴘᴘᴏʀᴛ",
                        url=config.SUPPORT_CHAT,
                        style=ButtonStyle.PRIMARY,
                    ),
                ],
            ]
        )


@app.on_message(filters.command(["guesshelp", "ghelp", "gamehelp"]))
async def guess_help_handler(client, message: Message):
    is_private = (message.chat.type == ChatType.PRIVATE)
    help_text = """<blockquote>🎯 <b>ɴᴜᴍʙᴇʀ ɢᴜᴇssɪɴɢ ᴄʜᴀʟʟᴇɴɢᴇ — ᴄᴏᴍᴘʟᴇᴛᴇ ɢᴜɪᴅᴇ</b> 🎯</blockquote>

<blockquote>🎮 <b>ᴀʙᴏᴜᴛ ᴛʜᴇ ɢᴀᴍᴇ</b>
A multiplayer guessing game where group members race to find a secret number using independent attempts and Higher / Lower hints!</blockquote>

<blockquote>💡 <b>ʜᴏᴡ ᴛᴏ ᴘʟᴀʏ</b>
1. Start a game in any group with <code>/guess</code> (or custom range: <code>/guess 100</code>).
2. Secret number is picked between <b>1 and 50</b>.
3. Every group member gets <b>5 independent tries</b>.
4. Send numbers directly (e.g. <code>27</code>) or use <code>/g 27</code>.
5. Bot hints: <b>Aim HIGHER ⬆️</b> or <b>Aim LOWER ⬇️</b>.
6. If your tries end, you are eliminated, but the secret number stays hidden until time ends!</blockquote>

<blockquote>🏆 <b>sᴄᴏʀɪɴɢ sʏsᴛᴇᴍ</b>
• <b>1sᴛ ᴛʀʏ</b> » <b>100 ᴘᴛs</b>
• <b>2ɴᴅ ᴛʀʏ</b> » <b>80 ᴘᴛs</b>
• <b>3ʀᴅ ᴛʀʏ</b> » <b>60 ᴘᴛs</b>
• <b>4ᴛʜ ᴛʀʏ</b> » <b>40 ᴘᴛs</b>
• <b>5ᴛʜ ᴛʀʏ</b> » <b>20 ᴘᴛs</b></blockquote>

<blockquote>✨ <b>sᴜʀᴘʀɪsᴇ ᴊᴀᴄᴋᴘᴏᴛ ᴇᴠᴇɴᴛs</b>
Bot periodically spawns random surprise events in active groups with <b>2x Double Points (Up to 200 ᴘᴛs)</b> & a 30-minute timer!</blockquote>

<blockquote>⌨️ <b>ᴀᴠᴀɪʟᴀʙʟᴇ ᴄᴏᴍᴍᴀɴᴅs</b>
❍ <code>/guess</code> — Start challenge in group
❍ <code>/g &lt;num&gt;</code> — Submit your guess
❍ <code>/guessstatus</code> — Check live game status
❍ <code>/guessme</code> — View your personal stats & tries
❍ <code>/guesslb</code> — Group rankings
❍ <code>/guesslb global</code> — Global world rankings
❍ <code>/ghelp</code> — Show this guide & help menu
❍ <code>/guesscancel</code> — Cancel active challenge (Admins)
❍ <code>/dropevent</code> — Trigger surprise event (Sudo)</blockquote>
<blockquote>❖ <b>ᴘᴏᴡᴇʀᴇᴅ ʙʏ</b> » <a href="https://t.me/Notty_Bots">ɴᴏᴛᴛʏ ʙᴏᴛs</a></blockquote>"""

    keyboard = get_guess_help_keyboard(is_private=is_private, chat_id=message.chat.id)
    await message.reply_text(
        text=help_text,
        reply_markup=keyboard,
        link_preview_options=NO_PREVIEW,
    )


# ==========================================
# Callback Query Handlers
# ==========================================

@app.on_callback_query(filters.regex(r"^guess_(status|lb|help)_(-?\d+)$"))
async def guess_callback_handler(client, query: CallbackQuery):
    action, chat_id_str = query.matches[0].group(1), query.matches[0].group(2)
    chat_id = int(chat_id_str)

    if action == "status":
        game = guess_manager.get_game(chat_id)
        if not game or not game.is_active():
            return await query.answer("ℹ️ No active game in this chat right now!", show_alert=True)

        mins, secs = divmod(game.remaining_seconds, 60)
        p_count = len(game.players)
        w_count = len(game.winners)
        text = f"📊 Active Game Status:\n\n• Range: {game.min_range} - {game.max_range}\n• Time left: {mins}m {secs}s\n• Players joined: {p_count}\n• Winners: {w_count}\n\nType your guess in chat to play!"
        return await query.answer(text, show_alert=True)

    elif action == "lb":
        top = await get_chat_leaderboard(chat_id, limit=5)
        if not top:
            return await query.answer("ℹ️ No scores recorded on the leaderboard yet!", show_alert=True)

        lines = ["🏆 Top 5 Players:"]
        for idx, p in enumerate(top, 1):
            lines.append(f"{idx}. {p.get('user_name', 'Player')} — {p.get('total_points', 0)} pts ({p.get('games_won', 0)} wins)")
        return await query.answer("\n".join(lines), show_alert=True)

    elif action == "help":
        text = "🎯 Rules Summary:\n\n• Guess the secret number in 5 tries.\n• Bot gives HIGHER / LOWER hints.\n• 1st try = 100 pts, 2nd = 80 pts, etc.\n• Answer is revealed when time ends!"
        return await query.answer(text, show_alert=True)


@app.on_callback_query(filters.regex(r"^guess_help_(global_lb|mystats|rules)$"))
async def guess_help_button_callback(client, query: CallbackQuery):
    action = query.matches[0].group(1)
    if action == "global_lb":
        top = await get_global_leaderboard(limit=5)
        if not top:
            return await query.answer("ℹ️ No scores recorded on the global leaderboard yet!", show_alert=True)
        lines = ["🌐 Global Top 5 Guesses:"]
        for idx, p in enumerate(top, 1):
            lines.append(f"{idx}. {p.get('user_name', 'Player')} — {p.get('total_points', 0)} pts ({p.get('games_won', 0)} wins)")
        return await query.answer("\n".join(lines), show_alert=True)

    elif action == "mystats":
        stats = await get_user_stats(query.from_user.id)
        if not stats:
            return await query.answer("ℹ️ You haven't played any Number Guessing games yet! Start in a group with /guess.", show_alert=True)
        points = stats.get("total_points", 0)
        played = stats.get("games_played", 0)
        won = stats.get("games_won", 0)
        win_rate = round((won / played) * 100, 1) if played > 0 else 0.0
        text = f"👤 Your Stats:\n\n• Points: {points} pts\n• Played: {played}\n• Won: {won}\n• Win Rate: {win_rate}%\n• Best: {stats.get('best_score', 0)} pts"
        return await query.answer(text, show_alert=True)

    elif action == "rules":
        text = "🎯 Rules Summary:\n\n• Guess the secret number in 5 tries.\n• Bot gives HIGHER / LOWER hints.\n• 1st try = 100 pts, 2nd = 80 pts, etc.\n• Answer is revealed when time ends!"
        return await query.answer(text, show_alert=True)


# ==========================================
# Surprise Event System & Auto-Spawner
# ==========================================

async def drop_surprise_event(chat_id: int = None) -> tuple:
    """
    Spawns a surprise boosted Number Guessing challenge in a group.
    If chat_id is None, picks a random active group from served chats.
    """
    from DOLLY.utils.database import get_served_chats

    target_chat_id = chat_id
    if not target_chat_id:
        served_chats = await get_served_chats()
        if not served_chats:
            return False, "No served chats found in database."

        candidate_ids = [
            c["chat_id"]
            for c in served_chats
            if isinstance(c, dict)
            and "chat_id" in c
            and c["chat_id"] not in guess_manager.active_games
        ]
        if not candidate_ids:
            return False, "All served chats already have an active game."

        random.shuffle(candidate_ids)
        for cid in candidate_ids:
            try:
                c_obj = await app.get_chat(cid)
                if c_obj and c_obj.type in [ChatType.SUPERGROUP, ChatType.GROUP]:
                    target_chat_id = cid
                    break
            except Exception:
                continue

    if not target_chat_id:
        return False, "Could not find an accessible group chat to drop the event."

    # Surprise event params: 30 minutes, 1-50 (5 tries) or 1-100 (6 tries)
    is_large = random.choice([False, True])
    min_range = 1
    max_range = 100 if is_large else 50
    max_attempts = 6 if is_large else 5
    duration = 1800  # 30 minutes
    reward_multiplier = 2
    event_name = "✨ ɢᴏʟᴅᴇɴ ᴊᴀᴄᴋᴘᴏᴛ ᴇᴠᴇɴᴛ ✨"

    success, game, err_msg = await guess_manager.create_game(
        chat_id=target_chat_id,
        starter_id=0,
        starter_name="Dolly Music Event",
        min_range=min_range,
        max_range=max_range,
        max_attempts=max_attempts,
        duration=duration,
        on_timeout_cb=send_game_timeout_announcement,
        is_event=True,
        reward_multiplier=reward_multiplier,
        event_name=event_name,
    )

    if not success:
        return False, err_msg

    announcement = f"""<blockquote>✨ 🔥 <b>sᴜʀᴘʀɪsᴇ ᴇᴠᴇɴᴛ ᴅʀᴏᴘᴘᴇᴅ!</b> 🔥 ✨</blockquote>

<blockquote>🎉 <i>A surprise Number Guessing Event has started in this group!</i></blockquote>

<blockquote>🎁 <b>ᴇᴠᴇɴᴛ</b> » <b>{event_name}</b>
💰 <b>ʀᴇᴡᴀʀᴅ ʙᴏᴏsᴛ</b> » <b>2x Double Points (Up to 200 ᴘᴛs)</b>
🔢 <b>ʀᴀɴɢᴇ</b> » <b>{min_range} – {max_range}</b>
🎮 <b>ᴀᴛᴛᴇᴍᴘᴛs</b> » <b>{max_attempts} tries per player</b>
⏱️ <b>ᴇᴠᴇɴᴛ ᴠᴀʟɪᴅɪᴛʏ</b> » <b>30 ᴍɪɴᴜᴛᴇs</b></blockquote>

<blockquote>💡 <b>ʜᴏᴡ ᴛᴏ ᴘʟᴀʏ & ᴡɪɴ</b>
Send any number directly in this group (e.g. <code>27</code>) or <code>/g &lt;number&gt;</code>.
Higher ⬆️ and Lower ⬇️ hints will guide you.
First players to guess correctly win double points!</blockquote>

<blockquote>🏆 <b>ʙᴏᴏsᴛᴇᴅ sᴄᴏʀɪɴɢ</b>
• 1st Try: <b>200 pts</b> • 2nd: <b>160 pts</b> • 3rd: <b>120 pts</b> • 4th: <b>80 pts</b> • 5th: <b>40 pts</b></blockquote>
<blockquote>❖ <b>ᴘᴏᴡᴇʀᴇᴅ ʙʏ</b> » <a href="https://t.me/Notty_Bots">ɴᴏᴛᴛʏ ʙᴏᴛs</a></blockquote>"""

    try:
        await app.send_message(
            chat_id=target_chat_id,
            text=announcement,
            reply_markup=get_game_keyboard(target_chat_id),
            link_preview_options=NO_PREVIEW,
        )
        return True, f"Surprise event dropped successfully in chat <code>{target_chat_id}</code>!"
    except Exception as e:
        await guess_manager.cancel_game(target_chat_id, 0, "Bot Error")
        return False, f"Failed to send event message: {e}"


async def surprise_event_cron():
    """
    Background loop that drops a surprise guessing event into a random group periodically.
    """
    await asyncio.sleep(180)  # Wait 3 minutes after startup
    while True:
        try:
            success, msg = await drop_surprise_event()
            if success:
                LOGGER("SurpriseEvent").info(f"Surprise Event auto-dropped: {msg}")
            else:
                LOGGER("SurpriseEvent").warning(f"Surprise Event auto-drop skipped: {msg}")
        except Exception as e:
            LOGGER("SurpriseEvent").error(f"Error in surprise event cron: {e}")

        # Sleep between 2 to 4 hours (7200 to 14400 seconds)
        sleep_secs = random.randint(7200, 14400)
        await asyncio.sleep(sleep_secs)


@app.on_message(filters.command(["dropevent", "spawnevent"]))
async def drop_event_cmd_handler(client, message: Message):
    user = message.from_user
    if not user or user.id not in SUDOERS:
        return await message.reply_text("<blockquote>❌ Only Bot Sudoers can manually drop surprise events!</blockquote>")

    args = message.command[1:] if len(message.command) > 1 else []
    target_chat_id = None

    if args:
        arg_val = args[0].strip()
        if arg_val.lower() == "random":
            target_chat_id = None
        else:
            try:
                target_chat_id = int(arg_val)
            except ValueError:
                return await message.reply_text("<blockquote>⚠️ Usage: <code>/dropevent</code> (in group) or <code>/dropevent &lt;chat_id&gt;</code> or <code>/dropevent random</code></blockquote>")
    else:
        if message.chat.type in [ChatType.SUPERGROUP, ChatType.GROUP]:
            target_chat_id = message.chat.id
        else:
            return await message.reply_text("<blockquote>⚠️ Please specify a chat ID or run <code>/dropevent random</code> in private!</blockquote>")

    status_msg = await message.reply_text("<blockquote>⏳ Spawning surprise event...</blockquote>")
    success, res_msg = await drop_surprise_event(chat_id=target_chat_id)
    if success:
        await status_msg.edit_text(f"<blockquote>✨ <b>sᴜʀᴘʀɪsᴇ ᴇᴠᴇɴᴛ sᴘᴀᴡɴᴇᴅ</b></blockquote>\n<blockquote>{res_msg}</blockquote>")
    else:
        await status_msg.edit_text(f"<blockquote>❌ <b>ғᴀɪʟᴇᴅ ᴛᴏ sᴘᴀᴡɴ ᴇᴠᴇɴᴛ</b></blockquote>\n<blockquote>{res_msg}</blockquote>")


# Launch the surprise event cron loop in the background if event loop is running
try:
    _loop = asyncio.get_running_loop()
    if _loop and _loop.is_running():
        _loop.create_task(surprise_event_cron())
except RuntimeError:
    pass

# ============================================================================
# End of file | © 2026 Jay (@INNOCENT_FUCKER) | Notty Bots (@Notty_Bots)
# Unauthorized copying, rebranding or removal of credits is prohibited.
# https://t.me/Notty_Bots
# ============================================================================
