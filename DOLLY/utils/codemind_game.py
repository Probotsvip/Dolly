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
import secrets
import time
import uuid
from collections import OrderedDict, defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from typing import Callable, Dict, List, Optional, Tuple

from DOLLY.logging import LOGGER
from DOLLY.mongo.codemind_db import (
    get_active_games_from_db,
    record_codemind_loss,
    record_codemind_win,
    save_codemind_game,
)


CODEMIND_SCORING = {
    1: 100,
    2: 90,
    3: 80,
    4: 70,
    5: 60,
    6: 50,
    7: 40,
    8: 30,
}


def calculate_codemind_points(attempts_used: int) -> int:
    """Standard CodeMind scoring: 100 for 1st try down to 30 for 8th try."""
    return CODEMIND_SCORING.get(attempts_used, 0)


def generate_secret_code() -> str:
    """
    Cryptographically secure and uniform generation of 4 distinct decimal digits.
    Leading zeroes are allowed and strictly maintained as a string (e.g. '0836').
    """
    digits = list("0123456789")
    rng = secrets.SystemRandom()
    chosen = rng.sample(digits, 4)
    return "".join(chosen)


def validate_guess(guess: str) -> Tuple[bool, str, str]:
    """
    Validates user input as a CodeMind guess.
    Rules:
      - Exactly 4 characters
      - All characters must be decimal digits (0–9)
      - All 4 digits must be distinct (no repetitions)
    Returns: (is_valid, cleaned_guess, error_reason)
    """
    cleaned = guess.strip()
    if len(cleaned) != 4:
        return False, cleaned, "Guess must contain exactly 4 digits."
    if not cleaned.isdigit():
        return False, cleaned, "Guess must contain decimal digits only (0–9)."
    if len(set(cleaned)) != 4:
        return False, cleaned, "All 4 digits must be distinct (no repeating digits)."
    return True, cleaned, ""


def evaluate_guess(secret: str, guess: str) -> Tuple[int, int]:
    """
    Evaluates a valid guess against the secret code.
    Returns: (correct_digits, correct_positions)
    - correct_digits: total digits in guess that appear anywhere in secret
    - correct_positions: digits in guess that match secret at the exact same index
    Note: correct-position digits are included in correct_digits.
    """
    correct_digits = len(set(guess) & set(secret))
    correct_positions = sum(1 for g, s in zip(guess, secret) if g == s)
    return correct_digits, correct_positions


@dataclass
class CodeMindPlayerState:
    user_id: int
    user_name: str
    user_mention: str
    attempts_used: int = 0
    attempts_left: int = 8
    guesses: List[dict] = field(default_factory=list)
    has_solved: bool = False
    is_eliminated: bool = False
    points_awarded: int = 0
    solved_at_attempt: Optional[int] = None
    last_guess_time: float = 0.0

    def to_dict(self) -> dict:
        return {
            "user_id": self.user_id,
            "user_name": self.user_name,
            "attempts_used": self.attempts_used,
            "attempts_left": self.attempts_left,
            "guesses": self.guesses,
            "has_solved": self.has_solved,
            "is_eliminated": self.is_eliminated,
            "points_awarded": self.points_awarded,
            "solved_at_attempt": self.solved_at_attempt,
        }


class CodeMindGame:
    def __init__(
        self,
        game_id: str,
        chat_id: int,
        mode: str,  # "SOLO" or "BATTLE"
        starter_id: int,
        starter_name: str,
        starter_mention: str,
        secret_code: Optional[str] = None,
        max_attempts: int = 8,
        join_duration: int = 15,
        game_duration: int = 600,  # 10 minutes default
        on_join_timeout_cb: Optional[Callable] = None,
        on_game_timeout_cb: Optional[Callable] = None,
    ):
        self.game_id: str = game_id or uuid.uuid4().hex[:10]
        self.chat_id: int = chat_id
        self.mode: str = mode
        self.starter_id: int = starter_id
        self.starter_name: str = starter_name
        self.starter_mention: str = starter_mention
        self.max_attempts: int = max_attempts
        self.join_duration: int = join_duration
        self.game_duration: int = game_duration
        self.on_join_timeout_cb = on_join_timeout_cb
        self.on_game_timeout_cb = on_game_timeout_cb

        # Cryptographically secure secret code (kept as string!)
        self.secret_code: str = secret_code or generate_secret_code()

        self.status: str = "WAITING" if mode == "BATTLE" else "ACTIVE"
        self.created_at: float = time.time()
        self.join_expires_at: float = self.created_at + join_duration
        self.game_expires_at: float = self.created_at + game_duration
        self.finished_at: Optional[float] = None
        self.cancellation_reason: Optional[str] = None

        self.participants: Dict[int, CodeMindPlayerState] = {}
        self.winners: List[CodeMindPlayerState] = []
        self.is_finalized: bool = False

        self.join_timer_task: Optional[asyncio.Task] = None
        self.game_timer_task: Optional[asyncio.Task] = None

    @property
    def remaining_join_seconds(self) -> int:
        remaining = int(self.join_expires_at - time.time())
        return max(0, remaining)

    @property
    def remaining_game_seconds(self) -> int:
        remaining = int(self.game_expires_at - time.time())
        return max(0, remaining)

    def is_waiting(self) -> bool:
        return self.status == "WAITING" and time.time() < self.join_expires_at

    def is_active(self) -> bool:
        return self.status == "ACTIVE" and time.time() < self.game_expires_at

    def all_participants_done(self) -> bool:
        if not self.participants:
            return False
        return all(p.has_solved or p.is_eliminated for p in self.participants.values())

    def to_summary_dict(self) -> dict:
        """
        Public summary dictionary.
        CRITICAL: NEVER exposes secret_code while game is WAITING or ACTIVE!
        """
        data = {
            "game_id": self.game_id,
            "chat_id": self.chat_id,
            "mode": self.mode,
            "status": self.status,
            "starter_id": self.starter_id,
            "starter_name": self.starter_name,
            "max_attempts": self.max_attempts,
            "total_participants": len(self.participants),
            "total_winners": len(self.winners),
            "remaining_seconds": self.remaining_game_seconds,
            "created_at": self.created_at,
        }
        if self.status in ["FINISHED", "CANCELLED"]:
            data["secret_code"] = self.secret_code
            data["finished_at"] = self.finished_at
            data["cancellation_reason"] = self.cancellation_reason
            data["winners"] = [w.to_dict() for w in self.winners]
            data["participants"] = {str(uid): p.to_dict() for uid, p in self.participants.items()}
        return data


class BoundedUpdateCache:
    """Bounded LRU cache for Telegram update IDs to prevent duplicate processing."""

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


class CodeMindManager:
    def __init__(self):
        self.active_battles: Dict[int, CodeMindGame] = {}  # chat_id -> game
        self.active_solos: Dict[int, CodeMindGame] = {}    # user_id -> game
        self.locks: Dict[int, asyncio.Lock] = defaultdict(asyncio.Lock)
        self.update_cache = BoundedUpdateCache(maxsize=10000)

    def get_lock(self, key_id: int) -> asyncio.Lock:
        return self.locks[key_id]

    async def create_solo_game(
        self,
        user_id: int,
        user_name: str,
        user_mention: str,
        game_duration: int = 600,
    ) -> Tuple[bool, Optional[CodeMindGame], str]:
        """Create a private solo challenge for a single player."""
        async with self.get_lock(user_id):
            existing = self.active_solos.get(user_id)
            if existing and existing.is_active():
                mins, secs = divmod(existing.remaining_game_seconds, 60)
                return (
                    False,
                    existing,
                    f"You already have an active solo challenge! Time remaining: {mins}m {secs}s.",
                )

            game_id = uuid.uuid4().hex[:10]
            game = CodeMindGame(
                game_id=game_id,
                chat_id=user_id,  # in solo, chat_id is user_id
                mode="SOLO",
                starter_id=user_id,
                starter_name=user_name,
                starter_mention=user_mention,
                game_duration=game_duration,
            )

            # Auto-register the solo player
            game.participants[user_id] = CodeMindPlayerState(
                user_id=user_id,
                user_name=user_name,
                user_mention=user_mention,
                attempts_used=0,
                attempts_left=game.max_attempts,
            )

            self.active_solos[user_id] = game

            # Persist to Mongo
            await save_codemind_game(
                {
                    "game_id": game.game_id,
                    "chat_id": user_id,
                    "mode": "SOLO",
                    "user_id": user_id,
                    "starter_name": user_name,
                    "status": "ACTIVE",
                    "secret_code": game.secret_code,
                    "created_at": datetime.utcnow(),
                    "expires_at": datetime.utcfromtimestamp(game.game_expires_at),
                }
            )

            return True, game, "Success"

    async def create_battle_game(
        self,
        chat_id: int,
        starter_id: int,
        starter_name: str,
        starter_mention: str,
        join_duration: int = 15,
        game_duration: int = 600,
        on_join_timeout_cb: Optional[Callable] = None,
        on_game_timeout_cb: Optional[Callable] = None,
    ) -> Tuple[bool, Optional[CodeMindGame], str]:
        """
        Create a multiplayer Group Battle.
        Starts with a 15-second WAITING join phase.
        """
        async with self.get_lock(chat_id):
            existing = self.active_battles.get(chat_id)
            if existing and (existing.is_waiting() or existing.is_active()):
                mins, secs = divmod(existing.remaining_game_seconds, 60)
                state_desc = "Join phase" if existing.status == "WAITING" else "Active battle"
                return (
                    False,
                    existing,
                    f"A battle is already in progress ({state_desc})! Remaining: {mins}m {secs}s.",
                )

            # Clean up old timer tasks if any
            if existing:
                if existing.join_timer_task and not existing.join_timer_task.done():
                    existing.join_timer_task.cancel()
                if existing.game_timer_task and not existing.game_timer_task.done():
                    existing.game_timer_task.cancel()

            game_id = uuid.uuid4().hex[:10]
            game = CodeMindGame(
                game_id=game_id,
                chat_id=chat_id,
                mode="BATTLE",
                starter_id=starter_id,
                starter_name=starter_name,
                starter_mention=starter_mention,
                join_duration=join_duration,
                game_duration=game_duration,
                on_join_timeout_cb=on_join_timeout_cb,
                on_game_timeout_cb=on_game_timeout_cb,
            )

            # Auto-register starter as first participant
            game.participants[starter_id] = CodeMindPlayerState(
                user_id=starter_id,
                user_name=starter_name,
                user_mention=starter_mention,
                attempts_used=0,
                attempts_left=game.max_attempts,
            )

            # Schedule join deadline timer (15 seconds)
            game.join_timer_task = asyncio.create_task(
                self._run_join_timer(chat_id, game.game_id, join_duration)
            )

            self.active_battles[chat_id] = game

            # Persist to Mongo
            await save_codemind_game(
                {
                    "game_id": game.game_id,
                    "chat_id": chat_id,
                    "mode": "BATTLE",
                    "starter_id": starter_id,
                    "starter_name": starter_name,
                    "status": "WAITING",
                    "secret_code": game.secret_code,
                    "join_duration": join_duration,
                    "game_duration": game_duration,
                    "created_at": datetime.utcnow(),
                    "participants": [starter_id],
                }
            )

            return True, game, "Success"

    async def _run_join_timer(self, chat_id: int, game_id: str, duration: int):
        """Asynchronous timer that ends the join phase after duration (15s)."""
        try:
            await asyncio.sleep(duration)
            async with self.get_lock(chat_id):
                game = self.active_battles.get(chat_id)
                if game and game.game_id == game_id and game.status == "WAITING":
                    # Check participant count
                    if len(game.participants) == 0:
                        # Empty session -> cancel without points
                        game.status = "CANCELLED"
                        game.cancellation_reason = "No players joined."
                        game.finished_at = time.time()
                        await save_codemind_game(
                            {
                                "game_id": game.game_id,
                                "chat_id": game.chat_id,
                                "status": "CANCELLED",
                                "cancellation_reason": game.cancellation_reason,
                                "finished_at": datetime.utcnow(),
                            }
                        )
                        del self.active_battles[chat_id]
                        if game.on_join_timeout_cb:
                            try:
                                await game.on_join_timeout_cb(game, cancelled=True)
                            except Exception as ex:
                                LOGGER(__name__).error(f"Error in on_join_timeout_cb (cancelled): {ex}")
                        return

                    # Participants joined -> activate battle!
                    game.status = "ACTIVE"
                    game.game_expires_at = time.time() + game.game_duration

                    # Schedule main battle deadline timer
                    game.game_timer_task = asyncio.create_task(
                        self._run_game_timer(chat_id, game.game_id, game.game_duration)
                    )

                    await save_codemind_game(
                        {
                            "game_id": game.game_id,
                            "chat_id": game.chat_id,
                            "status": "ACTIVE",
                            "started_at": datetime.utcnow(),
                            "participants": list(game.participants.keys()),
                        }
                    )

                    if game.on_join_timeout_cb:
                        try:
                            await game.on_join_timeout_cb(game, cancelled=False)
                        except Exception as ex:
                            LOGGER(__name__).error(f"Error in on_join_timeout_cb (activated): {ex}")
        except asyncio.CancelledError:
            pass
        except Exception as ex:
            LOGGER(__name__).error(f"Error in join timer: {ex}")

    async def _run_game_timer(self, chat_id: int, game_id: str, duration: int):
        """Asynchronous timer that finalizes active battle at deadline (10m)."""
        try:
            await asyncio.sleep(duration)
            async with self.get_lock(chat_id):
                game = self.active_battles.get(chat_id)
                if game and game.game_id == game_id and game.status == "ACTIVE":
                    await self._finalize_game_internal(game, reason="DEADLINE")
                    if game.on_game_timeout_cb:
                        try:
                            await game.on_game_timeout_cb(game)
                        except Exception as ex:
                            LOGGER(__name__).error(f"Error in on_game_timeout_cb: {ex}")
        except asyncio.CancelledError:
            pass
        except Exception as ex:
            LOGGER(__name__).error(f"Error in game timer: {ex}")

    async def join_battle(
        self,
        chat_id: int,
        user_id: int,
        user_name: str,
        user_mention: str,
    ) -> Tuple[bool, str, int]:
        """
        Join the waiting battle before join countdown expires.
        Returns: (success, message, current_participant_count)
        """
        async with self.get_lock(chat_id):
            game = self.active_battles.get(chat_id)
            if not game:
                return False, "No battle is currently in the joining phase in this group.", 0

            if game.status != "WAITING":
                return False, "The joining phase has already ended! You cannot join after the battle starts.", len(game.participants)

            if user_id in game.participants:
                return False, "You have already joined this battle!", len(game.participants)

            game.participants[user_id] = CodeMindPlayerState(
                user_id=user_id,
                user_name=user_name,
                user_mention=user_mention,
                attempts_used=0,
                attempts_left=game.max_attempts,
            )

            await save_codemind_game(
                {
                    "game_id": game.game_id,
                    "chat_id": chat_id,
                    "participants": list(game.participants.keys()),
                }
            )

            return True, "Joined successfully!", len(game.participants)

    def get_battle(self, chat_id: int) -> Optional[CodeMindGame]:
        return self.active_battles.get(chat_id)

    def get_solo(self, user_id: int) -> Optional[CodeMindGame]:
        return self.active_solos.get(user_id)

    async def process_guess(
        self,
        chat_id_or_user_id: int,
        user_id: int,
        user_name: str,
        user_mention: str,
        raw_guess: str,
        message_id: Optional[int] = None,
        is_solo: bool = False,
    ) -> Tuple[str, dict]:
        """
        Process a player's guess under session lock.
        Returns: (status, details)
        Statuses:
          - "SOLVED": Correct 4-digit code! Points awarded.
          - "ANALYSIS": Valid incorrect guess. Correct digits & positions calculated.
          - "ELIMINATED": Exhausted all 8 attempts without solving.
          - "INVALID_INPUT": Bad format (not 4 distinct digits). No attempt consumed.
          - "COOLDOWN": Guessing too fast (<1.0s). No attempt consumed.
          - "NOT_REGISTERED": User is not in battle participant list.
          - "ALREADY_SOLVED": Player already solved this round.
          - "ALREADY_ELIMINATED": Player already used all 8 attempts.
          - "DUPLICATE_UPDATE": Update deduplication.
          - "GAME_NOT_ACTIVE": No game active.
          - "GAME_IN_JOIN_PHASE": Battle still in 15s join countdown.
        """
        # Deduplicate Telegram updates
        if message_id and self.update_cache.has_and_add(message_id):
            return "DUPLICATE_UPDATE", {}

        async with self.get_lock(chat_id_or_user_id):
            game = self.active_solos.get(user_id) if is_solo else self.active_battles.get(chat_id_or_user_id)
            if not game:
                return "GAME_NOT_ACTIVE", {}

            if game.status == "WAITING":
                return "GAME_IN_JOIN_PHASE", {"remaining": game.remaining_join_seconds}

            if not game.is_active():
                return "GAME_NOT_ACTIVE", {}

            # In Group Battle, verify registration
            if game.mode == "BATTLE" and user_id not in game.participants:
                return "NOT_REGISTERED", {}

            player = game.participants[user_id]
            player.user_name = user_name
            player.user_mention = user_mention

            # Already solved check
            if player.has_solved:
                return "ALREADY_SOLVED", {
                    "points": player.points_awarded,
                    "attempts_used": player.attempts_used,
                }

            # Already eliminated check
            if player.is_eliminated or player.attempts_left <= 0:
                return "ALREADY_ELIMINATED", {
                    "attempts_used": player.attempts_used,
                }

            # Rate-limiting cooldown (1.0s)
            now = time.time()
            if (now - player.last_guess_time) < 1.0:
                wait_time = round(1.0 - (now - player.last_guess_time), 1)
                return "COOLDOWN", {"wait": max(0.1, wait_time)}

            # Validate guess string
            is_valid, clean_guess, err_reason = validate_guess(raw_guess)
            if not is_valid:
                # Invalid guesses do NOT consume an attempt!
                return "INVALID_INPUT", {"error": err_reason, "guess": raw_guess}

            # Valid guess: consume attempt
            player.attempts_used += 1
            player.attempts_left = game.max_attempts - player.attempts_used
            player.last_guess_time = now

            # Evaluate against secret code
            correct_digits, correct_positions = evaluate_guess(game.secret_code, clean_guess)
            player.guesses.append(
                {
                    "guess": clean_guess,
                    "correct_digits": correct_digits,
                    "correct_positions": correct_positions,
                    "attempt": player.attempts_used,
                    "time": now,
                }
            )

            # Check if solved
            if clean_guess == game.secret_code:
                player.has_solved = True
                player.solved_at_attempt = player.attempts_used
                points = calculate_codemind_points(player.attempts_used)
                player.points_awarded = points
                game.winners.append(player)

                # Atomically record win in MongoDB
                await record_codemind_win(
                    user_id=user_id,
                    chat_id=game.chat_id,
                    user_name=user_name,
                    points=points,
                    attempts_used=player.attempts_used,
                    is_solo=(game.mode == "SOLO"),
                )

                # Check if entire game should finalize now
                should_finalize = (game.mode == "SOLO") or game.all_participants_done()
                if should_finalize:
                    await self._finalize_game_internal(game, reason="ALL_DONE")

                return "SOLVED", {
                    "guess": clean_guess,
                    "points": points,
                    "attempts_used": player.attempts_used,
                    "max_attempts": game.max_attempts,
                    "is_solo": (game.mode == "SOLO"),
                    "all_done": should_finalize,
                    "secret_code": game.secret_code if should_finalize else None,
                    "user_mention": user_mention,
                    "user_name": user_name,
                }

            # Incorrect guess: check if eliminated
            if player.attempts_left <= 0:
                player.is_eliminated = True
                # Record loss in MongoDB
                await record_codemind_loss(
                    user_id=user_id,
                    chat_id=game.chat_id,
                    user_name=user_name,
                    is_solo=(game.mode == "SOLO"),
                )

                should_finalize = (game.mode == "SOLO") or game.all_participants_done()
                if should_finalize:
                    await self._finalize_game_internal(game, reason="ALL_DONE")

                return "ELIMINATED", {
                    "guess": clean_guess,
                    "correct_digits": correct_digits,
                    "correct_positions": correct_positions,
                    "attempts_used": player.attempts_used,
                    "max_attempts": game.max_attempts,
                    "is_solo": (game.mode == "SOLO"),
                    "all_done": should_finalize,
                    "secret_code": game.secret_code if should_finalize else None,
                    "user_mention": user_mention,
                    "user_name": user_name,
                }

            # Incorrect guess with attempts remaining
            return "ANALYSIS", {
                "guess": clean_guess,
                "correct_digits": correct_digits,
                "correct_positions": correct_positions,
                "attempts_used": player.attempts_used,
                "attempts_left": player.attempts_left,
                "max_attempts": game.max_attempts,
                "user_mention": user_mention,
                "user_name": user_name,
            }

    async def cancel_game(
        self,
        chat_id_or_user_id: int,
        cancelled_by_id: int,
        cancelled_by_name: str,
        is_admin_or_sudo: bool = False,
        is_solo: bool = False,
    ) -> Tuple[bool, Optional[CodeMindGame], str]:
        """Cancel an active or waiting CodeMind session."""
        async with self.get_lock(chat_id_or_user_id):
            game = self.active_solos.get(chat_id_or_user_id) if is_solo else self.active_battles.get(chat_id_or_user_id)
            if not game or game.status in ["FINISHED", "CANCELLED"]:
                return False, None, "No active game to cancel."

            # Authorization check
            is_starter = (game.starter_id == cancelled_by_id)
            if not (is_starter or is_admin_or_sudo):
                return False, None, "Only the game creator, group admin, or bot owner can cancel the game."

            # Cancel timers
            if game.join_timer_task and not game.join_timer_task.done():
                game.join_timer_task.cancel()
            if game.game_timer_task and not game.game_timer_task.done():
                game.game_timer_task.cancel()

            game.status = "CANCELLED"
            game.finished_at = time.time()
            game.cancellation_reason = f"Cancelled by {cancelled_by_name} ({cancelled_by_id})"

            await save_codemind_game(
                {
                    "game_id": game.game_id,
                    "chat_id": game.chat_id,
                    "status": "CANCELLED",
                    "cancellation_reason": game.cancellation_reason,
                    "finished_at": datetime.utcnow(),
                    "secret_code": game.secret_code,
                }
            )

            if is_solo:
                if chat_id_or_user_id in self.active_solos:
                    del self.active_solos[chat_id_or_user_id]
            else:
                if chat_id_or_user_id in self.active_battles:
                    del self.active_battles[chat_id_or_user_id]

            return True, game, "Game cancelled successfully."

    async def finalize_game(self, game: CodeMindGame, reason: str = "MANUAL") -> CodeMindGame:
        """Explicit external finalization."""
        key_id = game.starter_id if game.mode == "SOLO" else game.chat_id
        async with self.get_lock(key_id):
            return await self._finalize_game_internal(game, reason=reason)

    async def _finalize_game_internal(self, game: CodeMindGame, reason: str = "ALL_DONE") -> CodeMindGame:
        """Internal helper to finalize a game while caller holds the lock."""
        if game.is_finalized:
            return game

        game.is_finalized = True
        game.status = "FINISHED"
        game.finished_at = time.time()

        if game.join_timer_task and not game.join_timer_task.done():
            game.join_timer_task.cancel()
        if game.game_timer_task and not game.game_timer_task.done():
            game.game_timer_task.cancel()

        # Save complete game results to MongoDB
        await save_codemind_game(
            {
                "game_id": game.game_id,
                "chat_id": game.chat_id,
                "mode": game.mode,
                "starter_id": game.starter_id,
                "starter_name": game.starter_name,
                "status": "FINISHED",
                "secret_code": game.secret_code,
                "finalization_reason": reason,
                "finished_at": datetime.utcnow(),
                "total_participants": len(game.participants),
                "total_winners": len(game.winners),
                "winners": [w.to_dict() for w in game.winners],
                "participants": {str(uid): p.to_dict() for uid, p in game.participants.items()},
            }
        )

        if game.mode == "SOLO":
            if game.starter_id in self.active_solos:
                del self.active_solos[game.starter_id]
        else:
            if game.chat_id in self.active_battles:
                del self.active_battles[game.chat_id]

        return game

    async def recover_active_games(self):
        """
        Recovers or gracefully cleans up active games on bot restart.
        Ensures games that expired during downtime are finalized without leaking.
        """
        try:
            records = await get_active_games_from_db()
            now = time.time()
            for rec in records:
                game_id = rec.get("game_id")
                chat_id = rec.get("chat_id")
                mode = rec.get("mode", "BATTLE")
                created_at = rec.get("created_at")
                if not game_id or not chat_id:
                    continue

                # If game was created more than 10 minutes ago, mark finalized/expired
                await save_codemind_game(
                    {
                        "game_id": game_id,
                        "chat_id": chat_id,
                        "status": "FINISHED",
                        "finalization_reason": "RESTART_CLEANUP",
                        "finished_at": datetime.utcnow(),
                    }
                )
            LOGGER("CodeMind").info(f"CodeMind startup recovery completed. Handled {len(records)} previous session(s).")
        except Exception as ex:
            LOGGER("CodeMind").error(f"Error during CodeMind recovery: {ex}")


# Global Singleton
codemind_manager = CodeMindManager()

# ============================================================================
# End of file | © 2026 Jay (@INNOCENT_FUCKER) | Notty Bots (@Notty_Bots)
# Unauthorized copying, rebranding or removal of credits is prohibited.
# https://t.me/Notty_Bots
# ============================================================================
