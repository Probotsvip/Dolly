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

FROM nikolaik/python-nodejs:python3.11-nodejs19

RUN rm -f /etc/apt/sources.list.d/yarn.list && \
    sed -i 's|http://deb.debian.org/debian|http://archive.debian.org/debian|g' /etc/apt/sources.list && \
    sed -i '/security.debian.org/d' /etc/apt/sources.list && \
    apt-get -o Acquire::Check-Valid-Until=false update && \
    apt-get install -y --no-install-recommends aria2 ca-certificates wget xz-utils && \
    wget -q https://johnvansickle.com/ffmpeg/old-releases/ffmpeg-6.0.1-amd64-static.tar.xz -O /tmp/ffmpeg.tar.xz && \
    mkdir -p /opt/ffmpeg && \
    tar -xJf /tmp/ffmpeg.tar.xz -C /opt/ffmpeg --strip-components=1 && \
    ln -sf /opt/ffmpeg/ffmpeg /usr/local/bin/ffmpeg && \
    ln -sf /opt/ffmpeg/ffprobe /usr/local/bin/ffprobe && \
    rm -f /tmp/ffmpeg.tar.xz && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

COPY . /app/
WORKDIR /app/

RUN python -m pip install --no-cache-dir --upgrade pip
RUN pip3 install --no-cache-dir --upgrade --requirement requirements.txt
RUN python3 -c "import pytgcalls.mtproto.pyrogram_client as p; path = p.__file__; c = open(path).read().replace('chat_id = self.chat_id(data2[update.chat_id])', 'chat_id = self.chat_id(update.peer) if hasattr(update, \"peer\") else self.chat_id(data2[update.chat_id])'); open(path, 'w').write(c)" || true

CMD ["bash", "start"]

# ============================================================================
# End of file | © 2026 Jay (@INNOCENT_FUCKER) | Notty Bots (@Notty_Bots)
# Unauthorized copying, rebranding or removal of credits is prohibited.
# https://t.me/Notty_Bots
# ============================================================================
