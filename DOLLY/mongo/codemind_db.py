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

from datetime import datetime
from typing import Dict, List, Optional
from DOLLY.core.mongo import mongodb

games_col = mongodb.codemind_games
leaderboard_col = mongodb.codemind_leaderboard


async def init_codemind_indexes():
    """Ensure essential indexes for game history and leaderboard."""
    try:
        await leaderboard_col.create_index([("chat_id", 1), ("total_points", -1)])
        await leaderboard_col.create_index([("user_id", 1), ("chat_id", 1)], unique=True)
        await leaderboard_col.create_index([("total_points", -1)])
        await games_col.create_index([("chat_id", 1), ("status", 1)])
        await games_col.create_index([("game_id", 1)], unique=True)
        await games_col.create_index([("user_id", 1), ("status", 1)])
    except Exception:
        pass


async def save_codemind_game(game_data: dict) -> bool:
    """Save or update game history in MongoDB."""
    try:
        await games_col.update_one(
            {"game_id": game_data["game_id"]},
            {"$set": game_data},
            upsert=True,
        )
        return True
    except Exception:
        return False


async def get_codemind_game(game_id: str) -> Optional[dict]:
    """Fetch game record by game_id."""
    try:
        return await games_col.find_one({"game_id": game_id})
    except Exception:
        return None


async def record_codemind_win(
    user_id: int,
    chat_id: int,
    user_name: str,
    points: int,
    attempts_used: int,
    is_solo: bool = False,
) -> bool:
    """
    Atomically record a player's win in the leaderboard.
    Prevents duplicate score awards via atomic operators and upsert.
    """
    try:
        now = datetime.utcnow()
        # For leaderboard aggregation, record under chat_id and global
        await leaderboard_col.update_one(
            {"user_id": user_id, "chat_id": chat_id},
            {
                "$inc": {
                    "total_points": points,
                    "games_won": 1,
                    "games_played": 1,
                },
                "$max": {"best_score": points},
                "$set": {
                    "user_name": user_name,
                    "last_played": now,
                    "is_solo": is_solo,
                },
            },
            upsert=True,
        )
        return True
    except Exception:
        return False


async def record_codemind_loss(
    user_id: int,
    chat_id: int,
    user_name: str,
    is_solo: bool = False,
) -> bool:
    """
    Atomically record a player's finished game without a solve.
    """
    try:
        now = datetime.utcnow()
        await leaderboard_col.update_one(
            {"user_id": user_id, "chat_id": chat_id},
            {
                "$inc": {"games_played": 1},
                "$set": {
                    "user_name": user_name,
                    "last_played": now,
                    "is_solo": is_solo,
                },
                "$setOnInsert": {
                    "total_points": 0,
                    "games_won": 0,
                    "best_score": 0,
                },
            },
            upsert=True,
        )
        return True
    except Exception:
        return False


async def get_codemind_chat_leaderboard(chat_id: int, limit: int = 10) -> List[dict]:
    """Get top scoring players in a specific group chat."""
    try:
        cursor = leaderboard_col.find(
            {"chat_id": chat_id, "total_points": {"$gt": 0}}
        ).sort("total_points", -1).limit(limit)
        return await cursor.to_list(length=limit)
    except Exception:
        return []


async def get_codemind_global_leaderboard(limit: int = 10) -> List[dict]:
    """Get top scoring players globally across all chats."""
    try:
        pipeline = [
            {
                "$group": {
                    "_id": "$user_id",
                    "user_name": {"$last": "$user_name"},
                    "total_points": {"$sum": "$total_points"},
                    "games_won": {"$sum": "$games_won"},
                    "games_played": {"$sum": "$games_played"},
                    "best_score": {"$max": "$best_score"},
                }
            },
            {"$match": {"total_points": {"$gt": 0}}},
            {"$sort": {"total_points": -1}},
            {"$limit": limit},
        ]
        return await leaderboard_col.aggregate(pipeline).to_list(length=limit)
    except Exception:
        return []


async def get_codemind_user_stats(user_id: int, chat_id: Optional[int] = None) -> Optional[dict]:
    """Get personal statistics for a user."""
    try:
        if chat_id:
            record = await leaderboard_col.find_one({"user_id": user_id, "chat_id": chat_id})
            if record:
                return record

        # Global aggregate stats
        pipeline = [
            {"$match": {"user_id": user_id}},
            {
                "$group": {
                    "_id": "$user_id",
                    "user_name": {"$last": "$user_name"},
                    "total_points": {"$sum": "$total_points"},
                    "games_won": {"$sum": "$games_won"},
                    "games_played": {"$sum": "$games_played"},
                    "best_score": {"$max": "$best_score"},
                }
            },
        ]
        res = await leaderboard_col.aggregate(pipeline).to_list(length=1)
        if res:
            return res[0]
        return None
    except Exception:
        return None


async def get_active_games_from_db() -> List[dict]:
    """Retrieve games marked ACTIVE or WAITING in database for recovery."""
    try:
        cursor = games_col.find({"status": {"$in": ["ACTIVE", "WAITING"]}})
        return await cursor.to_list(length=100)
    except Exception:
        return []

# ============================================================================
# End of file | © 2026 Jay (@INNOCENT_FUCKER) | Notty Bots (@Notty_Bots)
# Unauthorized copying, rebranding or removal of credits is prohibited.
# https://t.me/Notty_Bots
# ============================================================================
