#
# Copyright (C) 2026 Notty-Bots <https://t.me/Notty_Bots>
# Coded by: INNOCENT FUCKER <https://t.me/INNOCENT_FUCKER>
# All rights reserved.
#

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
