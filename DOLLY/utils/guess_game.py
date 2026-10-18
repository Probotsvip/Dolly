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
import secrets
import time
import uuid
from collections import OrderedDict, defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from typing import Callable, Dict, List, Optional, Set, Tuple

from DOLLY.logging import LOGGER
from DOLLY.mongo.guess_db import (
    record_player_loss,
    record_player_win,
    save_game_record,
)


def calculate_points(attempts_used: int, max_attempts: int = 5) -> int:
    """
    Standard Fair Scoring Formula:
    1st attempt: 100 pts
    2nd attempt: 80 pts
    3rd attempt: 60 pts
    4th attempt: 40 pts
    5th attempt: 20 pts
    """
    scoring_map = {1: 100, 2: 80, 3: 60, 4: 40, 5: 20}
    if attempts_used in scoring_map:
        return scoring_map[attempts_used]
    # Fallback for dynamic attempt configurations:
    score = 100 - (attempts_used - 1) * 20
    return max(10, score)


@dataclass
class PlayerState:
    user_id: int
    user_name: str
    user_mention: str
    attempts_used: int = 0
    attempts_left: int = 5
    guesses: List[int] = field(default_factory=list)
    has_won: bool = False
    is_exhausted: bool = False
    points_awarded: int = 0
    first_correct_attempt: Optional[int] = None
    last_guess_time: float = 0.0

    def to_dict(self) -> dict:
        return {
            "user_id": self.user_id,
            "user_name": self.user_name,
            "attempts_used": self.attempts_used,
            "attempts_left": self.attempts_left,
            "guesses": self.guesses,
            "has_won": self.has_won,
            "is_exhausted": self.is_exhausted,
            "points_awarded": self.points_awarded,
            "first_correct_attempt": self.first_correct_attempt,
        }


class GuessGame:
    def __init__(
        self,
        chat_id: int,
        starter_id: int,
        starter_name: str,
        min_range: int = 1,
        max_range: int = 50,
        max_attempts: int = 5,
        duration: int = 300,
        on_timeout_cb: Optional[Callable] = None,
        is_event: bool = False,
        reward_multiplier: int = 1,
        event_name: str = "",
    ):
        self.game_id: str = uuid.uuid4().hex[:10]
        self.chat_id: int = chat_id
        self.starter_id: int = starter_id
        self.starter_name: str = starter_name
        self.min_range: int = min_range
        self.max_range: int = max_range
        self.max_attempts: int = max_attempts
        self.duration: int = duration
        self.on_timeout_cb = on_timeout_cb
        self.is_event: bool = is_event
        self.reward_multiplier: int = reward_multiplier
        self.event_name: str = event_name

        # Cryptographically secure and uniform secret number generation
        range_span = (max_range - min_range) + 1
        self.secret_number: int = min_range + secrets.randbelow(range_span)

        self.status: str = "ACTIVE"  # "ACTIVE", "FINISHED", "CANCELLED"
        self.created_at: float = time.time()
        self.expires_at: float = self.created_at + duration
        self.finished_at: Optional[float] = None
        self.cancellation_reason: Optional[str] = None

        self.players: Dict[int, PlayerState] = {}
        self.winners: List[PlayerState] = []
        self.timer_task: Optional[asyncio.Task] = None
        self.finalized_lock = asyncio.Lock()
        self.is_finalized = False

    @property
    def remaining_seconds(self) -> int:
        remaining = int(self.expires_at - time.time())
        return max(0, remaining)

    def is_active(self) -> bool:
        return self.status == "ACTIVE" and time.time() < self.expires_at

    def to_summary_dict(self) -> dict:
        """
        Public summary dictionary.
        CRITICAL: NEVER exposes secret_number while game is ACTIVE!
        """
        data = {
            "game_id": self.game_id,
            "chat_id": self.chat_id,
            "min_range": self.min_range,
            "max_range": self.max_range,
            "max_attempts": self.max_attempts,
            "duration": self.duration,
            "remaining_seconds": self.remaining_seconds,
            "status": self.status,
            "starter_id": self.starter_id,
            "starter_name": self.starter_name,
            "is_event": self.is_event,
            "reward_multiplier": self.reward_multiplier,
            "event_name": self.event_name,
            "total_players": len(self.players),
            "total_winners": len(self.winners),
            "created_at": self.created_at,
            "expires_at": self.expires_at,
        }
        if self.status in ["FINISHED", "CANCELLED"]:
            data["secret_number"] = self.secret_number
            data["finished_at"] = self.finished_at
            data["winners"] = [w.to_dict() for w in self.winners]
            data["players"] = {uid: p.to_dict() for uid, p in self.players.items()}
        return data


class BoundedUpdateCache:
    """Bounded LRU cache for Telegram update/message IDs to prevent duplicates."""

    def __init__(self, maxsize: int = 5000):
        self._maxsize = maxsize
        self._cache = OrderedDict()

    def has_and_add(self, item_id: int) -> bool:
        if item_id in self._cache:
            return True
        self._cache[item_id] = True
        if len(self._cache) > self._maxsize:
            self._cache.popitem(last=False)
        return False


class GuessGameManager:
    def __init__(self):
        self.active_games: Dict[int, GuessGame] = {}
        self.chat_locks: Dict[int, asyncio.Lock] = defaultdict(asyncio.Lock)
        self.update_cache = BoundedUpdateCache(maxsize=10000)

    def get_lock(self, chat_id: int) -> asyncio.Lock:
        return self.chat_locks[chat_id]

    async def create_game(
        self,
        chat_id: int,
        starter_id: int,
        starter_name: str,
        min_range: int = 1,
        max_range: int = 50,
        max_attempts: int = 5,
        duration: int = 300,
        on_timeout_cb: Optional[Callable] = None,
        is_event: bool = False,
        reward_multiplier: int = 1,
        event_name: str = "",
    ) -> Tuple[bool, Optional[GuessGame], str]:
        """
        Creates and registers an active game for the chat.
        Ensures strictly one active game per chat.
        """
        async with self.get_lock(chat_id):
            existing = self.active_games.get(chat_id)
            if existing and existing.is_active():
                mins, secs = divmod(existing.remaining_seconds, 60)
                event_tag = " (Surprise Event)" if existing.is_event else ""
                return (
                    False,
                    existing,
                    f"A game{event_tag} is already active in this group! Remaining: {mins}m {secs}s.",
                )

            # Clean up previous finished game if any
            if existing and existing.timer_task and not existing.timer_task.done():
                existing.timer_task.cancel()

            game = GuessGame(
                chat_id=chat_id,
                starter_id=starter_id,
                starter_name=starter_name,
                min_range=min_range,
                max_range=max_range,
                max_attempts=max_attempts,
                duration=duration,
                on_timeout_cb=on_timeout_cb,
                is_event=is_event,
                reward_multiplier=reward_multiplier,
                event_name=event_name,
            )

            # Schedule asynchronous deadline timer
            game.timer_task = asyncio.create_task(
                self._run_game_timer(chat_id, game.game_id, duration)
            )

            self.active_games[chat_id] = game

            # Record initial state in Mongo
            await save_game_record(
                {
                    "game_id": game.game_id,
                    "chat_id": game.chat_id,
                    "starter_id": starter_id,
                    "starter_name": starter_name,
                    "min_range": min_range,
                    "max_range": max_range,
                    "max_attempts": max_attempts,
                    "duration": duration,
                    "status": "ACTIVE",
                    "is_event": is_event,
                    "reward_multiplier": reward_multiplier,
                    "event_name": event_name,
                    "created_at": datetime.utcnow(),
                    "secret_number": game.secret_number,
                }
            )

            return True, game, "Success"

    async def _run_game_timer(self, chat_id: int, game_id: str, duration: int):
        """Asynchronous timer that finalizes game exactly once at deadline."""
        try:
            await asyncio.sleep(duration)
            async with self.get_lock(chat_id):
                game = self.active_games.get(chat_id)
                if game and game.game_id == game_id and game.status == "ACTIVE":
                    await self._finalize_game_internal(game, reason="DEADLINE")
                    if game.on_timeout_cb:
                        try:
                            await game.on_timeout_cb(game)
                        except Exception as e:
                            LOGGER(__name__).error(f"Error in on_timeout_cb: {e}")
        except asyncio.CancelledError:
            pass
        except Exception as ex:
            LOGGER(__name__).error(f"Error in game timer: {ex}")

    def get_game(self, chat_id: int) -> Optional[GuessGame]:
        return self.active_games.get(chat_id)

    async def process_guess(
        self,
        chat_id: int,
        user_id: int,
        user_name: str,
        user_mention: str,
        guess_value: int,
        message_id: Optional[int] = None,
    ) -> Tuple[str, dict]:
        """
        Process a user guess under chat lock.
        Returns (result_status, details_dict).
        Result statuses:
          - "CORRECT": User guessed secret number!
          - "HIGHER": Secret is higher than guess (guess was too low).
          - "LOWER": Secret is lower than guess (guess was too high).
          - "EXHAUSTED": Guess was wrong and user has 0 attempts left.
          - "ALREADY_WON": User already won this game.
          - "ALREADY_EXHAUSTED": User has no attempts left.
          - "OUT_OF_RANGE": Guess not in [min_range, max_range]. Does NOT consume attempt.
          - "COOLDOWN": User guessing too fast (<1.0s). Does NOT consume attempt.
          - "DUPLICATE_UPDATE": Telegram duplicate message. Ignored.
          - "GAME_NOT_ACTIVE": No active game in this chat.
        """
        # Deduplicate updates
        if message_id and self.update_cache.has_and_add(message_id):
            return "DUPLICATE_UPDATE", {}

        async with self.get_lock(chat_id):
            game = self.active_games.get(chat_id)
            if not game or not game.is_active():
                return "GAME_NOT_ACTIVE", {}

            # Range check without consuming attempt
            if guess_value < game.min_range or guess_value > game.max_range:
                return "OUT_OF_RANGE", {
                    "min": game.min_range,
                    "max": game.max_range,
                    "value": guess_value,
                }

            now = time.time()

            # Initialize or fetch player state
            if user_id not in game.players:
                game.players[user_id] = PlayerState(
                    user_id=user_id,
                    user_name=user_name,
                    user_mention=user_mention,
                    attempts_used=0,
                    attempts_left=game.max_attempts,
                )

            player = game.players[user_id]
            player.user_name = user_name
            player.user_mention = user_mention

            # Check if player already won
            if player.has_won:
                return "ALREADY_WON", {
                    "points": player.points_awarded,
                    "attempts_used": player.attempts_used,
                }

            # Check if player is already exhausted
            if player.is_exhausted or player.attempts_left <= 0:
                return "ALREADY_EXHAUSTED", {
                    "attempts_used": player.attempts_used,
                }

            # Check rate-limit cooldown (1.0s)
            if (now - player.last_guess_time) < 1.0:
                return "COOLDOWN", {"wait": round(1.0 - (now - player.last_guess_time), 1)}

            # Consume attempt
            player.attempts_used += 1
            player.attempts_left = game.max_attempts - player.attempts_used
            player.last_guess_time = now
            player.guesses.append(guess_value)

            # Evaluation
            if guess_value == game.secret_number:
                # Correct guess!
                player.has_won = True
                player.first_correct_attempt = player.attempts_used
                base_points = calculate_points(player.attempts_used, game.max_attempts)
                points = base_points * game.reward_multiplier
                player.points_awarded = points
                game.winners.append(player)

                # Atomically record win in leaderboard immediately
                await record_player_win(
                    user_id=user_id,
                    chat_id=chat_id,
                    user_name=user_name,
                    points=points,
                    attempts_used=player.attempts_used,
                )

                return "CORRECT", {
                    "points": points,
                    "base_points": base_points,
                    "multiplier": game.reward_multiplier,
                    "is_event": game.is_event,
                    "event_name": game.event_name,
                    "attempts_used": player.attempts_used,
                    "max_attempts": game.max_attempts,
                    "user_mention": user_mention,
                    "user_name": user_name,
                }

            # Incorrect guess: check if exhausted
            if player.attempts_left <= 0:
                player.is_exhausted = True
                # Record loss in leaderboard
                await record_player_loss(user_id=user_id, chat_id=chat_id, user_name=user_name)

                # Return hint + exhausted state (CRITICAL: NEVER exposes answer!)
                hint = "HIGHER" if guess_value < game.secret_number else "LOWER"
                return "EXHAUSTED", {
                    "hint": hint,
                    "attempts_used": player.attempts_used,
                    "max_attempts": game.max_attempts,
                    "user_mention": user_mention,
                    "user_name": user_name,
                }

            # Incorrect guess with attempts remaining
            if guess_value < game.secret_number:
                return "HIGHER", {
                    "guess": guess_value,
                    "attempts_left": player.attempts_left,
                    "attempts_used": player.attempts_used,
                    "user_mention": user_mention,
                }
            else:
                return "LOWER", {
                    "guess": guess_value,
                    "attempts_left": player.attempts_left,
                    "attempts_used": player.attempts_used,
                    "user_mention": user_mention,
                }

    async def cancel_game(
        self,
        chat_id: int,
        cancelled_by_id: int,
        cancelled_by_name: str,
    ) -> Tuple[bool, Optional[GuessGame], str]:
        """Cancel the active game explicitly."""
        async with self.get_lock(chat_id):
            game = self.active_games.get(chat_id)
            if not game or not game.is_active():
                return False, None, "No active game to cancel in this chat."

            if game.timer_task and not game.timer_task.done():
                game.timer_task.cancel()

            game.status = "CANCELLED"
            game.finished_at = time.time()
            game.cancellation_reason = f"Cancelled by {cancelled_by_name} ({cancelled_by_id})"

            # Persist cancelled state
            await save_game_record(
                {
                    "game_id": game.game_id,
                    "chat_id": game.chat_id,
                    "status": "CANCELLED",
                    "cancellation_reason": game.cancellation_reason,
                    "finished_at": datetime.utcnow(),
                    "secret_number": game.secret_number,
                }
            )

            del self.active_games[chat_id]
            return True, game, "Game cancelled successfully."

    async def finalize_game(self, chat_id: int, reason: str = "MANUAL") -> Optional[GuessGame]:
        """Finalize game and reveal answer."""
        async with self.get_lock(chat_id):
            game = self.active_games.get(chat_id)
            if not game or game.status != "ACTIVE":
                return None
            return await self._finalize_game_internal(game, reason=reason)

    async def _finalize_game_internal(self, game: GuessGame, reason: str = "TIMEOUT") -> GuessGame:
        """Internal helper to finalize a game while caller holds chat lock."""
        if game.is_finalized:
            return game

        game.is_finalized = True
        game.status = "FINISHED"
        game.finished_at = time.time()

        if game.timer_task and not game.timer_task.done():
            game.timer_task.cancel()

        # Save complete game results to MongoDB
        await save_game_record(
            {
                "game_id": game.game_id,
                "chat_id": game.chat_id,
                "starter_id": game.starter_id,
                "starter_name": game.starter_name,
                "min_range": game.min_range,
                "max_range": game.max_range,
                "max_attempts": game.max_attempts,
                "duration": game.duration,
                "status": "FINISHED",
                "is_event": game.is_event,
                "reward_multiplier": game.reward_multiplier,
                "event_name": game.event_name,
                "secret_number": game.secret_number,
                "finished_at": datetime.utcnow(),
                "total_players": len(game.players),
                "total_winners": len(game.winners),
                "winners": [w.to_dict() for w in game.winners],
                "players": {str(uid): p.to_dict() for uid, p in game.players.items()},
            }
        )

        if game.chat_id in self.active_games:
            del self.active_games[game.chat_id]

        return game

    def get_player_state(self, chat_id: int, user_id: int) -> Optional[PlayerState]:
        game = self.active_games.get(chat_id)
        if game:
            return game.players.get(user_id)
        return None


# Global Singleton instance
guess_manager = GuessGameManager()

# ============================================================================
# End of file | © 2026 Jay (@INNOCENT_FUCKER) | Notty Bots (@Notty_Bots)
# Unauthorized copying, rebranding or removal of credits is prohibited.
# https://t.me/Notty_Bots
# ============================================================================
