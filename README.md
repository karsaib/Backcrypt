Linux Backup & Crypto Tool (BackCrypt)

A configurable Linux backup and encryption tool with both CLI and GUI (Tkinter) interface.

Supports backup, compression, encryption, and optional cloud upload.

🚀 Features
📦 Backup
Backup multiple source directories
Compression support: gz, xz, zst
Local backup storage
Optional upload to Google Drive via rclone
Retention policy (auto-delete old backups)
Config-driven setup
🔐 Encryption / Decryption
Encrypt single file or entire folder
Recursive file processing
AES-256 encryption via GPG
Optional deletion of original files
Skip already encrypted files (*.gpg)
🖥️ GUI (Tkinter)
Folder/file selection
Password input (hidden)
Real-time execution log
Backup + Encrypt + Decrypt buttons
Config file generation
⚙️ CLI
Unified script with actions:
backup
encrypt
decrypt
📋 Requirements
Linux
Bash
Python 3 (for GUI)
tar
gpg
rclone (optional)

Install dependencies (Ubuntu/Debian):

sudo apt update
sudo apt install tar gpg rclone python3
⚙️ Configuration

Create config file:

cp backcrypt.conf.example backcrypt.conf

Example:

BACKUP_SOURCE_DIRS=(
  "/home/user/Documents"
  "/home/user/Projects"
)

LOCAL_BACKUP_DIR="/home/user/backups"

ARCHIVE_PREFIX="backup"

RCLONE_REMOTE="gdrive"
RCLONE_REMOTE_DIR="LinuxBackups"
UPLOAD_TO_GDRIVE=true

COMPRESSION="gz"
RETENTION_DAYS=14

CRYPT_DELETE_ORIGINAL=true

⚠️ Note:

CRYPT_TARGET is NOT stored in config anymore
It is provided dynamically (CLI or GUI)
☁️ Google Drive Setup
rclone config

Test:

rclone lsd gdrive:
🧪 Usage (CLI)
Backup
./backcrypt.sh backcrypt.conf backup
Encrypt
./backcrypt.sh backcrypt.conf encrypt /path/to/file_or_folder
Decrypt
./backcrypt.sh backcrypt.conf decrypt /path/to/file_or_folder
🖥️ Usage (GUI)

Run:

python3 backcrypt_ui.py

Features:

Select backup folders
Select crypto target (file/folder)
Enter password
Run actions with buttons
Live log output
📂 Output
Backup:
backup_<hostname>_<timestamp>.tar.gz
Encryption:
file.txt → file.txt.gpg
Decryption:
file.txt.gpg → file.txt
🔐 Security Notes
Password is passed via environment variable (runtime only)
Not persisted in config
For higher security consider:
stdin password passing
GPG key-based encryption
rclone crypt remote

Licens: MIT
