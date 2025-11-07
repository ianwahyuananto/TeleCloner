# TeleCloner

TeleCloner adalah bot Telegram yang canggih untuk mengkloning media dari channel atau grup Telegram ke channel atau grup lainnya. Bot ini dilengkapi dengan fitur visual progress yang kaya, bulk download, dan kompresi video otomatis.

## Fitur Utama

- 🔥 **Download by Link**: Download media dari link Telegram tunggal atau batch
- 📦 **Bulk Download**: Download banyak pesan sekaligus dari channel/grup
- 📋 **Clone Group**: Clone semua media dari source ke destination
- 📊 **Visual Progress**: Progress bar real-time dengan speed, ETA, dan detail file
- 🎬 **Video Compression**: Kompresi video dengan berbagai kualitas (Low/Medium/High)
- ⚙️ **Settings**: Konfigurasi bot melalui menu interaktif
- 📈 **Statistics**: Laporan lengkap dengan statistik transfer data

## Instalasi

### Persyaratan Sistem

- Python 3.8+
- FFmpeg (untuk kompresi video)
- Akun Telegram dengan API credentials

### Langkah Instalasi

1. **Clone repository ini:**
   ```bash
   git clone https://github.com/yourusername/telecloner.git
   cd telecloner
   ```

2. **Install dependencies:**
   ```bash
   pip install telethon python-dotenv pyrogram tgcrypto ffmpeg-python
   ```

3. **Setup environment variables:**
   Buat file `.env` di root directory:
   ```bash
   cp .env.example .env
   # Edit .env dengan kredensial Anda
   ```
   
   Isi dengan:
   ```env
   API_ID=your_api_id
   API_HASH=your_api_hash
   PHONE=+1234567890
   BOT_TOKEN=your_bot_token
   OWNER_ID=your_telegram_user_id
   BOT_USERNAME=@your_bot_username
   ```

## Development Setup

Untuk development atau kontribusi:

1. **Clone repository:**
   ```bash
   git clone https://github.com/yourusername/telecloner.git
   cd telecloner
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Setup environment:**
   ```bash
   cp .env.example .env
   # Edit .env dengan kredensial Anda
   ```

5. **Run development mode:**
   ```bash
   python main.py
   ```

4. **Jalankan bot:**
   ```bash
   python main.py
   ```
   atau
   ```bash
   python -m telecloner
   ```

## Cara Penggunaan

### Perintah Dasar

- `/start` - Menu utama bot
- `/clone <source> <dest>` - Clone grup/channel
- `/bulk <chat> <limit>` - Bulk download
- Kirim link Telegram - Auto download

### Contoh Penggunaan

#### Clone Group
```
/clone -1001234567890 -1009876543210
/clone @sourcechannel @destchannel
```

#### Bulk Download
```
/bulk -1001234567890 50
/bulk @channelname 100
```

#### Download by Link
Kirim link seperti:
```
https://t.me/channel/123
```

### Settings

Bot dapat dikonfigurasi melalui menu settings:
- Use Userbot for Upload
- Auto Delete Files
- Compress Videos
- Fast Compression
- Quality Settings
- Minimum Size for Compression

## Struktur Project

```
telecloner/
├── telecloner/
│   ├── __init__.py
│   ├── __main__.py
│   ├── bot.py                 # Entry point utama (disederhanakan)
│   ├── config.py              # Konfigurasi dan environment variables
│   ├── database.py            # Database operations
│   ├── utils.py               # Helper functions
│   ├── progress.py            # Progress tracking class
│   ├── video/                 # Video processing module
│   │   ├── __init__.py
│   │   ├── compressor.py      # Video compression functions
│   │   ├── metadata.py        # Video metadata functions
│   │   └── thumbnail.py      # Thumbnail extraction
│   ├── handlers/              # Event handlers
│   │   ├── __init__.py
│   │   ├── base.py            # Base handler class
│   │   ├── download.py        # Download handlers
│   │   ├── clone.py           # Clone handlers
│   │   ├── bulk.py            # Bulk download handlers
│   │   ├── settings.py        # Settings handlers
│   │   └── menu.py            # Menu handlers
│   └── services/              # Business logic services
│       ├── __init__.py
│       ├── download_service.py
│       ├── upload_service.py
│       └── compression_service.py
├── main.py
├── requirements.txt
├── .env.example              # Template untuk environment variables
├── .gitignore               # File yang diabaikan Git
├── LICENSE                  # Lisensi MIT
├── CONTRIBUTING.md           # Panduan kontributor
├── CHANGELOG.md             # Riwayat perubahan
├── README.md
└── downloads/
```

## API Credentials

Untuk mendapatkan API credentials Telegram:

1. Pergi ke [my.telegram.org](https://my.telegram.org)
2. Login dengan akun Telegram Anda
3. Buat aplikasi baru di "API Development tools"
4. Salin `api_id` dan `api_hash`

## Lisensi

This project is licensed under the MIT License - see the LICENSE file for details.

## Kontribusi

Kontribusi sangat diterima! Silakan buat issue atau pull request.

## Disclaimer

Bot ini hanya untuk penggunaan pribadi. Pastikan Anda mematuhi Terms of Service Telegram dan hukum yang berlaku di negara Anda.