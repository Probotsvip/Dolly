<div align="center">

# 🎵 𝐃𝐎𝐋𝐋𝐘 𝐌𝐔𝐒𝐈𝐂 𝐁𝐎𝐓 🎵
### *Ultra-Fast, High-Fidelity Telegram Voice Chat Music & Video Streaming Bot*

[![Version](https://img.shields.io/badge/Version-2.5.0--Pro-blueviolet?style=for-the-badge&logo=rocket)](https://github.com/NottyBots/dollymusic)
[![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.11-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Pyrogram](https://img.shields.io/badge/Pyrogram-v2.0-2CA5E0?style=for-the-badge&logo=telegram&logoColor=white)](https://docs.pyrogram.org/)
[![PyTgCalls](https://img.shields.io/badge/PyTgCalls-Client-FF4500?style=for-the-badge&logo=webrtc&logoColor=white)](https://pytgcalls.github.io/)
[![License](https://img.shields.io/badge/License-All%20Rights%20Reserved-red?style=for-the-badge&logo=lock&logoColor=white)](./LICENSE)
[![Channel](https://img.shields.io/badge/Updates-Notty%20Bots-0088cc?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/Notty_Bots)

<br/>

<a href="https://t.me/Notty_Bots">
  <img src="https://iili.io/nMDWjoX.jpg" alt="Dolly Music Banner" width="750" style="border-radius: 20px; box-shadow: 0px 8px 30px rgba(0, 0, 0, 0.4);"/>
</a>

<br/><br/>

### 🌐 Quick Navigation
[⚡ Key Features](#-key-features) • [🚀 Instant Deploy](#-instant-deployment) • [💻 VPS Setup](#-vps--manual-deployment) • [🐳 Docker](#-docker-deployment) • [⚙️ Configuration](#-configuration--environment-variables) • [🎮 Commands](#-available-commands) • [👑 Credits](#-credits--author)

---

</div>

## 🌟 Overview

**Dolly Music** is a state-of-the-art, ultra-optimized Telegram Music Player bot designed for high concurrency, crystal-clear 320kbps audio output, and lightning-fast streaming into Telegram Voice & Video Chats.

Engineered from the ground up with **Pyrogram v2** and **PyTgCalls**, Dolly Music incorporates custom caching mechanisms, zero-latency local disk streaming, dynamic thumbnail rendering, and aesthetic inline control panels.

---

## ✨ Key Features

<table>
  <tr>
    <td width="50%">
      <h3>⚡ Instant Stream Pipeline</h3>
      <p>Instantaneous audio stream initialization under 1 second with local disk caching and direct high-speed audio relays.</p>
    </td>
    <td width="50%">
      <h3>🎛️ Interactive Inline Controller</h3>
      <p>Modern Telegram UI with live pause, resume, skip, mute, loop, volume, and playback seeker directly from group messages.</p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <h3>🌍 Multi-Platform Audio Feeds</h3>
      <p>Seamlessly stream from YouTube, Spotify (Tracks/Playlists/Albums), Apple Music, Resso, Soundcloud, and local Telegram audio files.</p>
    </td>
    <td width="50%">
      <h3>🎨 Modern Visual Hierarchy</h3>
      <p>Refined, clean line-by-line blockquote typography with vibrant custom buttons and responsive UI across all devices.</p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <h3>🛡️ Enterprise Group Safeguards</h3>
      <p>Comprehensive admin validation, anti-flood protection, auto-leaving assistant logic, and automated queue cleanup.</p>
    </td>
    <td width="50%">
      <h3>🌐 Multi-Assistant & Multi-Lang</h3>
      <p>Supports multi-assistant clustering and real-time multi-language switching (English & Hindi built-in).</p>
    </td>
  </tr>
</table>

---

## 🚀 Instant Deployment

Deploy your instance of **Dolly Music** across cloud providers with a single click:

<div align="center">

| Platform | Deployment Method | Button |
| :---: | :---: | :---: |
| **Heroku** | One-Click Direct Deploy | <a href="https://dashboard.heroku.com/new?template=https://github.com/NottyBots/dollymusic"><img src="https://img.shields.io/badge/Deploy%20To%20Heroku-79589F?style=for-the-badge&logo=heroku&logoColor=white"/></a> |
| **Koyeb** | Container Cloud Deploy | <a href="https://app.koyeb.com/deploy?type=git&repository=NottyBots/dollymusic&branch=main"><img src="https://img.shields.io/badge/Deploy%20To%20Koyeb-121212?style=for-the-badge&logo=koyeb&logoColor=white"/></a> |
| **Railway** | Cloud Infrastructure | <a href="https://railway.app/new"><img src="https://img.shields.io/badge/Deploy%20To%20Railway-0B0D0E?style=for-the-badge&logo=railway&logoColor=white"/></a> |
| **Docker** | Self-Hosted Container | <a href="#-docker-deployment"><img src="https://img.shields.io/badge/Deploy%20With%20Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white"/></a> |

</div>

---

## 💻 VPS / Manual Deployment

Deploy directly onto your Ubuntu/Debian Linux VPS in just a few minutes:

### 1️⃣ Update & Install System Dependencies
```bash
sudo apt-get update -y && sudo apt-get upgrade -y
sudo apt-get install -y python3-pip ffmpeg git aria2 wget curl tmux
```

### 2️⃣ Clone Repository
```bash
git clone https://github.com/NottyBots/dollymusic.git
cd dollymusic
```

### 3️⃣ Setup Virtual Environment & Requirements
```bash
python3 -m venv venv
source venv/bin/activate
pip install -U pip wheel setuptools
pip install -r requirements.txt
```

### 4️⃣ Configure Environment Variables
```bash
cp sample.env .env
nano .env
```
> Fill in your `API_ID`, `API_HASH`, `BOT_TOKEN`, `MONGO_DB_URI`, `OWNER_ID`, and `STRING_SESSION`.

### 5️⃣ Launch Dolly Music Bot
```bash
# Run in background via tmux session
tmux new-session -s dolly
bash start
```
*(Detach tmux session using `Ctrl+B` then `D`)*

---

## 🐳 Docker Deployment

For containerized, zero-downtime production setups:

```bash
# 1. Clone repository
git clone https://github.com/NottyBots/dollymusic.git && cd dollymusic

# 2. Configure variables
cp sample.env .env
nano .env

# 3. Build & Run Container
docker build -t dollymusic .
docker run -d \
  --name dolly-music \
  --restart unless-stopped \
  --env-file .env \
  dollymusic
```

#### 🛠️ Essential Docker Management Commands
```bash
docker logs -f dolly-music        # View live real-time logs
docker restart dolly-music       # Restart container
docker stop dolly-music          # Stop container
docker update --restart=always dolly-music
```

---

## ⚙️ Configuration & Environment Variables

| Variable | Description | Mandatory | Example / Default |
| :--- | :--- | :---: | :--- |
| `API_ID` | Telegram API identifier from [my.telegram.org](https://my.telegram.org) | **YES** | `1234567` |
| `API_HASH` | Telegram API Hash from [my.telegram.org](https://my.telegram.org) | **YES** | `abcdef123456...` |
| `BOT_TOKEN` | Bot authorization token from [@BotFather](https://t.me/BotFather) | **YES** | `781293:AA...` |
| `MONGO_DB_URI` | MongoDB Atlas database connection string | **YES** | `mongodb+srv://user:pass@cluster...` |
| `OWNER_ID` | Telegram numerical ID of primary bot owner | **YES** | `8418648785` |
| `STRING_SESSION` | Pyrogram V2 session string for Assistant userbot | **YES** | `BAHVMU...` |
| `LOGGER_ID` | Telegram Group/Channel ID for logs and error dumps | **YES** | `-1002023049910` |
| `NOTTY_API_KEY` | Ultra-fast audio resolver API key | **OPTIONAL** | `ntapi_...` |
| `START_IMG_URL` | Image URL displayed in `/start` greeting message | **OPTIONAL** | `https://iili.io/nMDWjoX.jpg` |
| `SUPPORT_CHANNEL`| Telegram channel link for official updates | **OPTIONAL** | `https://t.me/Notty_Bots` |
| `SUPPORT_CHAT` | Telegram group link for user support | **OPTIONAL** | `https://t.me/NottyBotsSupport` |

---

## 🎮 Available Commands

### 🎧 User Playback Commands
* `/play <song name or link>` — Streams requested audio in group voice chat.
* `/vplay <video name or link>` — Streams requested video in group video chat.
* `/queue` — Displays currently queued songs with estimated playback times.
* `/ping` — Checks bot latency and uptime metrics.
* `/help` — Opens the interactive categorized command directory.

### 🛡️ Admin & Control Commands
* `/pause` — Pauses current voice chat stream.
* `/resume` — Resumes paused voice chat stream.
* `/skip` — Skips the current track to the next song in queue.
* `/stop` or `/end` — Stops stream, clears playlist, and leaves voice chat.
* `/shuffle` — Shuffles active songs in queue.
* `/seek <seconds>` — Seeks audio playback forward/backward.
* `/player` — Opens interactive inline controller buttons.

### 👑 Sudo & Owner Commands
* `/restart` — Restarts the bot and reload plugins.
* `/update` — Fetches upstream git updates and auto-syncs.
* `/stats` — Displays hardware, server load, and database statistics.
* `/gban <user>` — Globally bans malicious users across all bot groups.
* `/broadcast <message>` — Broadcasts announcement to all connected chats.

### 🎯 Multiplayer Number Guessing Game
* `/guess` (or `/guess [max]`) — Starts a multiplayer challenge in the group (default range 1–50, 5 attempts per player).
* `/g <number>` (or send raw number) — Submits your guess when a challenge is active.
* `/guessstatus` — Displays active challenge status, time left, and winners (never leaks answer).
* `/guessme` — Displays your personal remaining attempts, guesses, and points.
* `/guesslb` — Displays group leaderboard (`/guesslb global` for global top players).
* `/guesscancel` — Cancels active challenge (restricted to creator, group admins, sudoers).
* `/guesshelp` — Explains rules, higher/lower hints, and the 100–20 pts scoring schedule.

---

## 👑 Credits & Author

<div align="center">

<table style="border-collapse: collapse; border: none;">
  <tr style="border: none;">
    <td align="center" style="border: none; padding: 20px;">
      <a href="https://t.me/Notty_Bots">
        <img src="https://img.shields.io/badge/Powered%20By-Notty%20Bots-0088cc?style=for-the-badge&logo=telegram&logoColor=white" height="40"/>
      </a>
      <br/>
      <b>Brand / Network:</b> <a href="https://t.me/Notty_Bots">@Notty_Bots</a>
    </td>
    <td align="center" style="border: none; padding: 20px;">
      <a href="https://t.me/INNOCENT_FUCKER">
        <img src="https://img.shields.io/badge/Created%20By-Jay-ff007f?style=for-the-badge&logo=telegram&logoColor=white" height="40"/>
      </a>
      <br/>
      <b>Author & Developer:</b> <a href="https://t.me/INNOCENT_FUCKER">Jay (@INNOCENT_FUCKER)</a>
    </td>
    <td align="center" style="border: none; padding: 20px;">
      <a href="https://t.me/NottyBotsSupport">
        <img src="https://img.shields.io/badge/Support-Group-28a745?style=for-the-badge&logo=telegram&logoColor=white" height="40"/>
      </a>
      <br/>
      <b>Support Chat:</b> <a href="https://t.me/NottyBotsSupport">@NottyBotsSupport</a>
    </td>
  </tr>
</table>

<br/>

**Created & Developed by [Jay](https://t.me/INNOCENT_FUCKER) (@INNOCENT_FUCKER) | Powered by [Notty Bots](https://t.me/Notty_Bots) (@Notty_Bots)**

---

### 📄 License: All Rights Reserved
All Rights Reserved. Copyright © 2026 Jay (@INNOCENT_FUCKER).  
Source is visible for viewing and learning only. No copying, redistribution, rebranding, or commercial use without written permission.

See the full [LICENSE](./LICENSE) for terms and restrictions.

</div>
