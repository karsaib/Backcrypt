# Linux Backup Tool

A simple, configurable Linux backup script that creates compressed archives of selected folders and optionally uploads them to Google Drive.

## Features

* Backup multiple source directories
* Compression support (`gz`, `xz`, `zst`)
* Local backup storage
* Optional upload to Google Drive via rclone
* Config-driven setup
* Retention policy for old backups

---

## Requirements

* Bash (Linux)
* tar
* rclone

Install dependencies (Ubuntu/Debian):

```bash
sudo apt update
sudo apt install tar rclone
```

---

## Configuration

Copy the example config file:

```bash
cp backup.conf.example backup.conf
```

Edit `backup.conf`:

```bash
SOURCE_DIRS=(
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
```

---

## Google Drive Setup

Configure rclone:

```bash
rclone config
```

* Create a new remote (e.g. `gdrive`)
* Select `drive` as storage type
* Follow authentication steps

Test:

```bash
rclone lsd gdrive:
```

---

## Usage

Make the script executable:

```bash
chmod +x backup.sh
```

Run backup:

```bash
./backup.sh backup.conf
```

Or use default config:

```bash
./backup.sh
```

---

## Output

Backups are stored as compressed archives:

```
backup_<hostname>_<timestamp>.tar.gz
```

Example:

```
backup_myhost_2026-04-20_14-30-00.tar.gz
```

---

## Restore

Extract a backup:

```bash
tar -xzf backup.tar.gz -C /restore/path
```

---

## Retention

Old backups are automatically deleted based on:

```bash
RETENTION_DAYS=14
```

---

## Notes

* Do NOT commit `backup.conf` (contains local paths)
* Use `.gitignore` to exclude:

  * logs/
  * *.tar.gz
  * backup.conf

---

## Security (Recommended)

For cloud backups, consider:

* rclone crypt (encrypted remote)
* GPG encryption

---

## Future Improvements

* Exclude patterns in config
* Logging to file
* Incremental backups
* Restore command
* Systemd timer integration
* Encryption support

---

## License

MIT License (or your preferred license)
