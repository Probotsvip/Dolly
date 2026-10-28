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

from ..logging import LOGGER


def dirr():
    import time
    for file in os.listdir():
        if file.endswith((".jpg", ".jpeg", ".png")):
            try:
                os.remove(file)
            except Exception:
                pass

    for folder in ("downloads", "cache"):
        if not os.path.exists(folder):
            os.mkdir(folder)
        else:
            # Clean up temporary files older than 24 hours to keep bot lightweight
            now = time.time()
            for f in os.listdir(folder):
                f_path = os.path.join(folder, f)
                try:
                    if os.path.isfile(f_path) and not f.startswith(".") and (now - os.path.getmtime(f_path) > 86400):
                        os.remove(f_path)
                except Exception:
                    pass

    LOGGER(__name__).info("Directories Updated.")

# ============================================================================
# End of file | © 2026 Jay (@INNOCENT_FUCKER) | Notty Bots (@Notty_Bots)
# Unauthorized copying, rebranding or removal of credits is prohibited.
# https://t.me/Notty_Bots
# ============================================================================
