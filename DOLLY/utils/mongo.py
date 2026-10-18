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

from typing import Dict, Union

from motor.motor_asyncio import AsyncIOMotorClient as MongoCli

from config import MONGO_DB_URI

mongo = MongoCli(MONGO_DB_URI)
db = mongo.DOLLY

coupledb = db.couple
afkdb = db.afk


async def _get_lovers(cid: int):
    lovers = await coupledb.find_one({"chat_id": cid})
    if lovers:
        lovers = lovers["couple"]
    else:
        lovers = {}
    return lovers

async def _get_image(cid: int):
    lovers = await coupledb.find_one({"chat_id": cid})
    if lovers:
        lovers = lovers["img"]
    else:
        lovers = {}
    return lovers

async def get_couple(cid: int, date: str):
    lovers = await _get_lovers(cid)
    if date in lovers:
        return lovers[date]
    else:
        return False


async def save_couple(cid: int, date: str, couple: dict, img: str):
    lovers = await _get_lovers(cid)
    lovers[date] = couple
    await coupledb.update_one(
        {"chat_id": cid},
        {"$set": {"couple": lovers, "img": img}},
        upsert=True,
    )

# ============================================================================
# End of file | © 2026 Jay (@INNOCENT_FUCKER) | Notty Bots (@Notty_Bots)
# Unauthorized copying, rebranding or removal of credits is prohibited.
# https://t.me/Notty_Bots
# ============================================================================
