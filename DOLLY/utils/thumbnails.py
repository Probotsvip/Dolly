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

import os
from typing import Optional
from config import YOUTUBE_IMG_URL


async def get_thumb(
    videoid: str,
    title: str = None,
    duration: str = None,
    artist: str = None,
    user: str = None,
) -> str:
    """Return raw high-quality YouTube thumbnail URL instantly without local PIL rendering."""
    if videoid:
        try:
            from DOLLY.platforms.Youtube import _TRACK_CACHE
            if videoid in _TRACK_CACHE and _TRACK_CACHE[videoid].get("thumb"):
                return _TRACK_CACHE[videoid]["thumb"]
        except Exception:
            pass
        return f"https://img.youtube.com/vi/{videoid}/hqdefault.jpg"
    return YOUTUBE_IMG_URL

# ============================================================================
# End of file | © 2026 Jay (@INNOCENT_FUCKER) | Notty Bots (@Notty_Bots)
# Unauthorized copying, rebranding or removal of credits is prohibited.
# https://t.me/Notty_Bots
# ============================================================================
