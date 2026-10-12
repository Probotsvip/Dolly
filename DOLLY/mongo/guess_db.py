#
# Copyright (C) 2026 Notty-Bots <https://t.me/Notty_Bots>
# Coded by: INNOCENT FUCKER <https://t.me/INNOCENT_FUCKER>
# All rights reserved.
#

from datetime import datetime
from typing import Dict, List, Optional
from DOLLY.core.mongo import mongodb

games_col = mongodb.guess_games
leaderboard_col = mongodb.guess_leaderboard


async def init_guess_indexes():
    """Ensure essential indexes for game history and leaderboard."""
    try:
        await leaderboard_col.create_index([("chat_id", 1), ("total_points", -1)])
        await leaderboard_col.create_index([("user_id", 1), ("chat_id", 1)], unique=True)
        await leaderboard_col.create_index([("total_points", -1)])
        await games_col.create_index([("chat_id", 1), ("status", 1)])
        await games_col.create_index([("game_id", 1)], unique=True)
    except Exception:
        pass


async def save_game_record(game_data: dict) -> bool:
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


async def record_player_win(
    user_id: int,
    chat_id: int,
    user_name: str,
    points: int,
    attempts_used: int,
) -> bool:
    """
    Atomically record a player's win in the leaderboard.
    Prevents duplicate updates via atomic operators.
    """
    try:
        now = datetime.utcnow()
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
                },
            },
            upsert=True,
        )
        return True
    except Exception:
        return False


async def record_player_loss(
    user_id: int,
    chat_id: int,
    user_name: str,
) -> bool:
    """
    Atomically record a player's completed participation without a win.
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


async def get_chat_leaderboard(chat_id: int, limit: int = 10) -> List[Dict]:
    """Retrieve the top players for a specific group chat."""
    try:
        cursor = leaderboard_col.find({"chat_id": chat_id}).sort(
            [("total_points", -1), ("games_won", -1)]
        ).limit(limit)
        results = await cursor.to_list(length=limit)
        return results
    except Exception:
        return []


async def get_global_leaderboard(limit: int = 10) -> List[Dict]:
    """
    Retrieve global top players aggregated across all groups.
    """
    try:
        pipeline = [
            {
                "$group": {
                    "_id": "$user_id",
                    "user_name": {"$first": "$user_name"},
                    "total_points": {"$sum": "$total_points"},
                    "games_won": {"$sum": "$games_won"},
                    "games_played": {"$sum": "$games_played"},
                    "best_score": {"$max": "$best_score"},
                }
            },
            {"$sort": {"total_points": -1, "games_won": -1}},
            {"$limit": limit},
        ]
        results = await leaderboard_col.aggregate(pipeline).to_list(length=limit)
        return results
    except Exception:
        return []


async def get_user_stats(user_id: int, chat_id: Optional[int] = None) -> Optional[Dict]:
    """Retrieve detailed stats for a specific user in a chat or globally."""
    try:
        if chat_id:
            record = await leaderboard_col.find_one({"user_id": user_id, "chat_id": chat_id})
            return record
        else:
            pipeline = [
                {"$match": {"user_id": user_id}},
                {
                    "$group": {
                        "_id": "$user_id",
                        "user_name": {"$first": "$user_name"},
                        "total_points": {"$sum": "$total_points"},
                        "games_won": {"$sum": "$games_won"},
                        "games_played": {"$sum": "$games_played"},
                        "best_score": {"$max": "$best_score"},
                    }
                },
            ]
            res = await leaderboard_col.aggregate(pipeline).to_list(length=1)
            return res[0] if res else None
    except Exception:
        return None
