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
