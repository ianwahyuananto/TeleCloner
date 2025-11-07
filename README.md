# TeleCloner - Advanced Telegram Media Management Bot

<div align="center">

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Telethon](https://img.shields.io/badge/telethon-latest-orange.svg)

**Powerful Telegram bot for downloading, cloning, and managing media with rich visual progress tracking**

[Features](#-features) • [Installation](#-installation) • [Configuration](#-configuration) • [Usage](#-usage) • [Commands](#-commands)

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Prerequisites](#-prerequisites)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Usage](#-usage)
- [Commands](#-commands)
- [Settings](#-settings)
- [Troubleshooting](#-troubleshooting)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🌟 Overview

TeleCloner is an advanced Telegram bot designed for seamless media management. It provides powerful features for downloading, uploading, cloning entire channels/groups, and bulk downloading with beautiful visual progress tracking.

### Why TeleCloner?

- **Rich Visual Progress**: Real-time progress bars with speed, ETA, and file information
- **Smart Compression**: Automatic video compression with quality presets
- **Bulk Operations**: Download hundreds of files with detailed statistics
- **Channel Cloning**: Mirror entire channels/groups effortlessly
- **Flexible Upload**: Auto-detect best upload method (Bot/Userbot)
- **Video Intelligence**: Extract metadata, verify integrity, and optimize

---

## ✨ Features

### 📥 Download Features
- **Single/Multiple Links**: Download from one or multiple Telegram links
- **Bulk Download**: Download by message range or latest N messages
- **Progress Tracking**: 
  - Visual progress bar (20 characters)
  - Real-time speed (KB/s, MB/s, GB/s)
  - Accurate ETA calculation
  - Downloaded/Total size display
  - Time elapsed tracking

### 🎬 Video Processing
- **Smart Compression**: 
  - Fast mode (2-5x faster)
  - Quality presets: Low, Medium, High
  - Minimum size threshold
  - Metadata preservation
- **Video Verification**: Integrity checks post-download/compression
- **Thumbnail Extraction**: Auto-generate thumbnails for uploads
- **Format Support**: MP4, MKV, AVI, MOV, FLV, WMV, WebM, M4V, 3GP

### 🔄 Clone Operations
- **Full Channel Clone**: Copy all media from source to destination
- **Statistics Tracking**:
  - Total messages processed
  - Success/Failed/Skipped counters
  - Total data transferred
  - Average speed
  - Time per file
- **Smart Filtering**: Auto-skip non-media messages

### ⚙️ Advanced Settings
- **Upload Method**: Choose between Bot or Userbot
- **Auto Cleanup**: Delete files after successful upload
- **Compression Toggle**: Enable/disable video compression
- **Fast Compression**: Speed vs Quality trade-off
- **Quality Control**: Low/Medium/High presets
- **Size Threshold**: Set minimum file size for compression

### 🖼️ Media Support
- **Videos**: MP4, MKV, AVI, MOV, FLV, WMV, WebM, M4V, 3GP
- **Photos**: JPG, JPEG, PNG, WebP, GIF
- **Documents**: All file types

---

## 🔧 Prerequisites

Before installing TeleCloner, ensure you have:

1. **Python 3.8+**
   ```bash
   python --version
   ```

2. **FFmpeg** (for video processing)
   ```bash
   # Ubuntu/Debian
   sudo apt update && sudo apt install ffmpeg
   
   # macOS
   brew install ffmpeg
   
   # Windows
   # Download from: https://ffmpeg.org/download.html
   ```

3. **Telegram API Credentials**
   - Go to [my.telegram.org](https://my.telegram.org)
   - Login with your phone number
   - Navigate to "API Development Tools"
   - Create a new application
   - Note your `API_ID` and `API_HASH`

4. **Bot Token**
   - Talk to [@BotFather](https://t.me/BotFather)
   - Send `/newbot` and follow instructions
   - Save your bot token

---

## 📦 Installation

### Option 1: Clone from GitHub

```bash
# Clone the repository
git clone https://github.com/yourusername/telecloner.git
cd telecloner

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Linux/macOS:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Option 2: Manual Installation

```bash
# Create project directory
mkdir telecloner
cd telecloner

# Install dependencies
pip install telethon python-dotenv pyrogram tgcrypto
```

---

## ⚙️ Configuration

### 1. Create `.env` File

Create a `.env` file in the project root:

```env
# Telegram API Credentials
API_ID=12345678
API_HASH=your_api_hash_here

# Your Phone Number (with country code)
PHONE=+1234567890

# Bot Token from @BotFather
BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz

# Your Telegram User ID (get from @userinfobot)
OWNER_ID=123456789

# Bot Username (optional)
BOT_USERNAME=your_bot_username
```

### 2. Get Your User ID

Send `/start` to [@userinfobot](https://t.me/userinfobot) on Telegram to get your user ID.

### 3. Configuration Tips

- **Keep `.env` secure**: Never commit it to GitHub
- **Add to `.gitignore`**: Ensure `.env` is in your `.gitignore` file
- **API_HASH format**: Must be a 32-character hexadecimal string
- **PHONE format**: Include country code with `+` prefix

---

## 🚀 Usage

### Starting the Bot

```bash
# Activate virtual environment (if using)
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate  # Windows

# Run the bot
python src/bot.py
```

### First Run

On first run, you'll be prompted to:
1. Enter the code sent to your Telegram app (for userbot)
2. If 2FA is enabled, enter your password

### Using the Bot

1. Open Telegram and find your bot
2. Send `/start` to open the main menu
3. Choose an option using inline buttons
4. Follow the on-screen instructions

---

## 📝 Commands

### Main Commands

| Command | Description | Example |
|---------|-------------|---------|
| `/start` | Open main menu | `/start` |
| `/clone <source> <dest>` | Clone channel/group | `/clone @source @dest` |
| `/bulk <chat> <limit>` | Bulk download latest N | `/bulk @channel 50` |
| `/bulk <chat> <start> <end>` | Download message range | `/bulk -1001234567890 100 200` |

### Download by Link

Simply send Telegram links to the bot:

**Single Link:**
```
https://t.me/channel/123
```

**Multiple Links:**
```
https://t.me/channel/123
https://t.me/channel/456
https://t.me/c/789/10
```

### Clone Examples

**Username Format:**
```bash
/clone @sourcechannel @destchannel
```

**Chat ID Format:**
```bash
/clone -1001234567890 -1009876543210
```

**Mixed Format:**
```bash
/clone @sourcechannel -1009876543210
```

### Bulk Download Examples

**Latest N Messages:**
```bash
# Download latest 50 media files
/bulk @channelname 50
/bulk -1001234567890 50
```

**Message Range:**
```bash
# Download messages from ID 100 to 200
/bulk -1001234567890 100 200
```

---

## ⚙️ Settings

Access settings via `/start` → ⚙️ Settings

### Available Settings

| Setting | Description | Default |
|---------|-------------|---------|
| **Use Userbot Upload** | Use userbot for unlimited uploads | ❌ Off |
| **Auto Delete Files** | Delete files after upload | ✅ On |
| **Compress Videos** | Enable video compression | ✅ On |
| **Fast Compression** | Speed vs quality trade-off | ✅ On |
| **Quality** | Compression quality preset | Medium |
| **Min Size** | Minimum file size for compression | 10 MB |

### Compression Quality Presets

#### Fast Mode (Default)

| Quality | CRF | Preset | Max Resolution | Audio Bitrate |
|---------|-----|--------|----------------|---------------|
| Low | 28 | ultrafast | 640p | 64k |
| Medium | 23 | veryfast | 1280p | 96k |
| High | 20 | fast | 1920p | 128k |

#### Slow Mode (Higher Quality)

| Quality | CRF | Preset | Max Resolution | Audio Bitrate |
|---------|-----|--------|----------------|---------------|
| Low | 28 | medium | 640p | 64k |
| Medium | 23 | medium | 1280p | 96k |
| High | 20 | slow | 1920p | 128k |

**CRF Scale**: 0 (best) to 51 (worst). 18-28 is typical range.

---

## 📊 Progress Tracking

TeleCloner provides rich visual feedback:

### Download Progress
```
[████████████░░░░░░░░] 60%
📊 45.2 MB / 75.0 MB
⚡ Speed: 2.5 MB/s
⏱️ ETA: 12s
```

### Compression Progress
```
🎬 Compressing...
[██████████░░░░░░░░░░] 50%
Quality: MEDIUM
```

### Upload Progress
```
📤 Upload (Userbot):
[███████████████░░░░░] 75%
📊 56.2 MB / 75.0 MB
⚡ Speed: 3.1 MB/s
⏱️ ETA: 6s
```

### Summary Statistics
```
✅ Download Complete!

Summary:
📋 Total: 50
✅ Success: 48
❌ Failed: 2
📊 Data: 1.2 GB
⏱️ Time: 15m 30s
⚡ Avg Speed: 1.3 MB/s
```

---

## 🗂️ Project Structure

```
telecloner/
├── src/
│   ├── bot.py              # Main bot file
│   ├── config.py           # Configuration loader
│   ├── handlers/
│   │   ├── download.py     # Download handlers
│   │   ├── clone.py        # Clone handlers
│   │   └── bulk.py         # Bulk download handlers
│   ├── utils/
│   │   ├── progress.py     # Progress tracking
│   │   ├── video.py        # Video processing
│   │   └── helpers.py      # Helper functions
│   └── database/
│       └── db.py           # Database operations
├── downloads/              # Downloaded files (auto-created)
├── .env                    # Environment variables
├── .env.example           # Example environment file
├── .gitignore             # Git ignore rules
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── LICENSE               # MIT License
```

---

## 🐛 Troubleshooting

### Common Issues

#### 1. FloodWaitError
**Problem**: Too many requests to Telegram API

**Solution**: 
- The bot handles this automatically with delays
- Reduce concurrent operations
- Wait for the specified time

#### 2. FFmpeg Not Found
**Problem**: Video compression fails

**Solution**:
```bash
# Ubuntu/Debian
sudo apt install ffmpeg

# macOS
brew install ffmpeg

# Windows: Download from ffmpeg.org
```

#### 3. Invalid API Credentials
**Problem**: Bot won't start

**Solution**:
- Double-check `API_ID` and `API_HASH` in `.env`
- Ensure no extra spaces or quotes
- Verify credentials at my.telegram.org

#### 4. Permission Denied
**Problem**: Can't download from private channels

**Solution**:
- Ensure userbot is member of the channel
- Check if channel restricts saving content
- Use an account with proper permissions

#### 5. Large File Upload Fails
**Problem**: Files over 50MB fail with bot

**Solution**:
- Enable "Use Userbot Upload" in settings
- Userbot can upload up to 2GB files
- Bot is limited to 50MB

#### 6. Video Has No Duration
**Problem**: Uploaded video shows 0:00 duration

**Solution**:
- Enable video compression (fixes metadata)
- The bot attempts auto-fix with remuxing
- Check FFmpeg installation

---

## 🔐 Security & Privacy

### Best Practices

1. **Never Share Credentials**
   - Keep `.env` file private
   - Don't commit credentials to GitHub
   - Use environment variables

2. **Secure Your Bot**
   - Only owner can use the bot (built-in)
   - Keep `OWNER_ID` updated
   - Regularly rotate bot token if compromised

3. **Session Files**
   - `.session` files contain authentication
   - Add to `.gitignore`
   - Don't share with anyone

4. **Downloaded Files**
   - Enable "Auto Delete Files" to save space
   - Manually clean `downloads/` folder periodically

---

## 🔄 Updates & Maintenance

### Updating TeleCloner

```bash
# Pull latest changes
git pull origin main

# Update dependencies
pip install -r requirements.txt --upgrade

# Restart the bot
python src/bot.py
```

### Database Maintenance

The bot uses `bot_db.json` for storing settings and tasks. To reset:

```bash
# Stop the bot
# Delete the database file
rm bot_db.json
# Restart the bot (creates new database with defaults)
```

---

## 🤝 Contributing

Contributions are welcome! Here's how:

1. **Fork the Repository**
   ```bash
   git clone https://github.com/yourusername/telecloner.git
   ```

2. **Create a Branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make Changes**
   - Follow existing code style
   - Add comments for complex logic
   - Test thoroughly

4. **Commit Changes**
   ```bash
   git add .
   git commit -m "Add: your feature description"
   ```

5. **Push & Create PR**
   ```bash
   git push origin feature/your-feature-name
   ```

### Coding Standards

- Use meaningful variable names
- Add docstrings to functions
- Follow PEP 8 style guide
- Handle exceptions properly
- Add logging for debugging

---

## 📄 License

This project is licensed under the MIT License - see below for details:

```
MIT License

Copyright (c) 2024 TeleCloner

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 🙏 Acknowledgments

- [Telethon](https://github.com/LonamiWebs/Telethon) - Telegram client library
- [FFmpeg](https://ffmpeg.org/) - Video processing
- [Python-dotenv](https://github.com/theskumar/python-dotenv) - Environment management

---

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/telecloner/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/telecloner/discussions)
- **Telegram**: [@YourSupportGroup](https://t.me/yoursupportgroup)

---

## ⭐ Star History

If you find this project useful, please consider giving it a star on GitHub!

---

<div align="center">

**Made with ❤️ by the TeleCloner Team**

[⬆ Back to Top](#telecloner---advanced-telegram-media-management-bot)

</div>
