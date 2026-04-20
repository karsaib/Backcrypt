#!/usr/bin/env bash
set -euo pipefail

# ====== CONFIG BETÖLTÉS ======
CONFIG_FILE="${1:-./backup.conf}"

if [[ ! -f "$CONFIG_FILE" ]]; then
  echo "Hiba: config file nem található: $CONFIG_FILE"
  exit 1
fi

# betöltjük
source "$CONFIG_FILE"

# ====== VALIDÁCIÓ ======
: "${SOURCE_DIRS:?SOURCE_DIRS nincs beállítva}"
: "${LOCAL_BACKUP_DIR:?LOCAL_BACKUP_DIR nincs beállítva}"

# ====== IDŐ ======
TIMESTAMP="$(date '+%Y-%m-%d_%H-%M-%S')"
HOSTNAME_SHORT="$(hostname -s)"

mkdir -p "$LOCAL_BACKUP_DIR"

# ====== TÖMÖRÍTÉS ======
case "$COMPRESSION" in
  gz)
    EXT="tar.gz"
    TAR_OPTS=(-czf)
    ;;
  xz)
    EXT="tar.xz"
    TAR_OPTS=(-cJf)
    ;;
  zst)
    EXT="tar.zst"
    TAR_OPTS=(--zstd -cf)
    ;;
  *)
    echo "Ismeretlen tömörítés: $COMPRESSION"
    exit 1
    ;;
esac

ARCHIVE_NAME="${ARCHIVE_PREFIX}_${HOSTNAME_SHORT}_${TIMESTAMP}.${EXT}"
ARCHIVE_PATH="${LOCAL_BACKUP_DIR}/${ARCHIVE_NAME}"

echo "Backup indul: $ARCHIVE_PATH"

# ====== FORRÁSOK SZŰRÉSE ======
VALID_SOURCES=()
for dir in "${SOURCE_DIRS[@]}"; do
  if [[ -d "$dir" ]]; then
    VALID_SOURCES+=("$dir")
  else
    echo "Figyelem: nem létező mappa: $dir"
  fi
done

if [[ ${#VALID_SOURCES[@]} -eq 0 ]]; then
  echo "Nincs érvényes forrásmappa"
  exit 1
fi

# ====== ARCHIVÁLÁS ======
tar "${TAR_OPTS[@]}" "$ARCHIVE_PATH" "${VALID_SOURCES[@]}"

echo "Lokális mentés kész"

# ====== FELTÖLTÉS ======
if [[ "${UPLOAD_TO_GDRIVE:-false}" == true ]]; then
  echo "Feltöltés Google Drive-ra..."
  rclone copyto "$ARCHIVE_PATH" \
    "${RCLONE_REMOTE}:${RCLONE_REMOTE_DIR}/${ARCHIVE_NAME}"
  echo "Feltöltés kész"
fi

# ====== RETENTION ======
echo "Régi mentések törlése..."
find "$LOCAL_BACKUP_DIR" \
  -type f \
  -name "${ARCHIVE_PREFIX}_*.tar.*" \
  -mtime +"$RETENTION_DAYS" \
  -delete

echo "Backup kész"
