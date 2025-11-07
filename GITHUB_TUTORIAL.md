# Tutorial: Push TeleCloner ke GitHub

## Prasyarat
- Akun GitHub
- Git terinstall di komputer
- Project TeleCloner sudah siap

## Langkah 1: Inisialisasi Repository Git

Buka terminal/command prompt di direktori project TeleCloner:

```bash
# Inisialisasi repository Git
git init

# Konfigurasi user (jika belum pernah)
git config --global user.name "Nama Anda"
git config --global user.email "email@example.com"
```

## Langkah 2: Buat Repository di GitHub

1. Login ke akun GitHub
2. Klik tombol "+" di kanan atas dan pilih "New repository"
3. Isi detail repository:
   - Repository name: `TeleCloner` (atau nama yang Anda inginkan)
   - Description: "Advanced Telegram Media Saver Bot with rich visual progress"
   - Pilih Public atau Private sesuai kebutuhan
   - Jangan centang "Initialize this repository with a README" (karena sudah ada)
4. Klik "Create repository"

## Langkah 3: Hubungkan Local Repository dengan GitHub

Setelah repository dibuat, GitHub akan menampilkan beberapa perintah. Gunakan yang sesuai:

```bash
# Tambahkan remote repository
git remote add origin https://github.com/username/TeleCloner.git

# Ganti username dengan username GitHub Anda
```

## Langkah 4: Siapkan .gitignore

Buat file `.gitignore` untuk mengabaikan file yang tidak perlu di-upload:

```bash
# Buat file .gitignore
touch .gitignore
```

Edit file `.gitignore` dan tambahkan:

```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
*.egg-info/

# Environment
.env
.venv
env/
venv/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Telegram sessions
*.session
*.session-journal

# Database
bot_db.json

# Logs
*.log
```

## Langkah 5: Add dan Commit Files

```bash
# Tambahkan semua file ke staging area
git add .

# Buat commit pertama
git commit -m "Initial commit: TeleCloner bot with modular architecture"
```

## Langkah 6: Push ke GitHub

```bash
# Push ke branch main
git push -u origin main
```

Jika ada error tentang branch yang tidak ada, buat branch main terlebih dahulu:

```bash
# Buat dan pindah ke branch main
git checkout -b main

# Push ke GitHub
git push -u origin main
```

## Langkah 7: Verifikasi

1. Buka halaman repository GitHub Anda
2. Refresh halaman
3. Semua file project seharusnya sudah muncul

## Tips Tambahan

### 1. Update README.md

Pastikan file README.md sudah lengkap dengan informasi project:

```markdown
# TeleCloner

Advanced Telegram Media Saver Bot with rich visual progress tracking.

## Features

- 📥 Download media from Telegram links
- 📦 Bulk download from channels/groups
- 📋 Clone media between channels
- 🎬 Video compression with FFmpeg
- 📊 Rich visual progress tracking
- ⚙️ Customizable settings

## Installation

1. Clone repository:
```bash
git clone https://github.com/username/TeleCloner.git
cd TeleCloner
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment:
```bash
cp .env.example .env
# Edit .env with your credentials
```

4. Run the bot:
```bash
python main.py
```

## Configuration

Edit `.env` file with your Telegram API credentials:
```
API_ID=your_api_id
API_HASH=your_api_hash
PHONE=your_phone_number
BOT_TOKEN=your_bot_token
OWNER_ID=your_user_id
BOT_USERNAME=your_bot_username
```

## Usage

- Send `/start` to see main menu
- Send Telegram links to download media
- Use `/bulk` for bulk downloads
- Use `/clone` to clone media between channels

## Requirements

- Python 3.7+
- Telegram API credentials
- FFmpeg (for video compression)
```

### 2. Branching Strategy

Untuk pengembangan lebih lanjut:

```bash
# Buat branch untuk fitur baru
git checkout -b feature/nama-fitur

# Setelah selesai, commit dan push
git add .
git commit -m "Add: nama fitur baru"
git push origin feature/nama-fitur

# Buat Pull Request di GitHub untuk merge ke main
```

### 3. Release Management

Untuk membuat release:

```bash
# Buat tag untuk versi
git tag -a v1.0.0 -m "Version 1.0.0"

# Push tag ke GitHub
git push origin v1.0.0
```

### 4. Clone di Komputer Lain

Untuk mengclone project di komputer lain:

```bash
git clone https://github.com/username/TeleCloner.git
cd TeleCloner
pip install -r requirements.txt
cp .env.example .env
# Edit .env
python main.py
```

## Troubleshooting

### Error: "fatal: not a git repository"
Pastikan Anda berada di direktori project yang benar dan sudah menjalankan `git init`.

### Error: "Permission denied (publickey)"
Setup SSH key untuk GitHub:
```bash
ssh-keygen -t ed25519 -C "email@example.com"
# Tambahkan SSH key ke akun GitHub Anda
```

### Error: "Authentication failed"
Gunakan HTTPS dengan token atau setup SSH key dengan benar.

### Error: "Push rejected"
Pull perubahan terlebih dahulu:
```bash
git pull origin main
git push origin main
```

## Best Practices

1. **Commit yang baik**: Buat commit yang spesifik dengan deskripsi jelas
2. **Regular push**: Push perubahan secara berkala untuk backup
3. **Branching**: Gunakan branch terpisah untuk fitur baru
4. **Documentation**: Update README dan dokumentasi lainnya
5. **Security**: Jangan upload file sensitif seperti API keys

## Next Steps

Setelah project di GitHub, Anda bisa:
- Menambahkan collaborators
- Mengaktifkan GitHub Actions untuk CI/CD
- Menggunakan GitHub Issues untuk tracking bugs
- Menggunakan GitHub Projects untuk task management