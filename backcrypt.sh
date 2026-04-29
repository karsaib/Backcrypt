#!/usr/bin/env bash
set -euo pipefail

# Load config file
CONFIG_FILE="${1:-./backcrypt.conf}"
# Default :backup
ACTION="${2:-backup}"
CRYPT_TARGET="${3:-}"

if [[ ! -f "$CONFIG_FILE" ]]; then
  echo "Error: config file missing: $CONFIG_FILE"
  exit 1
fi

source "$CONFIG_FILE"

# ================= BACKUP =================
run_backup() {
  echo "Backup start..."

  : "${BACKUP_SOURCE_DIRS:?BACKUP_SOURCE_DIRS not set}"
  : "${LOCAL_BACKUP_DIR:?LOCAL_BACKUP_DIR not set}"

  local timestamp hostname_short ext archive_name archive_path
  timestamp="$(date '+%Y-%m-%d_%H-%M-%S')"
  hostname_short="$(hostname -s)"

  mkdir -p "$LOCAL_BACKUP_DIR"

  case "${COMPRESSION:-gz}" in
    gz)  ext="tar.gz";  TAR_OPTS=(-czf) ;;
    xz)  ext="tar.xz";  TAR_OPTS=(-cJf) ;;
    zst) ext="tar.zst"; TAR_OPTS=(--zstd -cf) ;;
    *) echo "Unknown compression type: $COMPRESSION"; exit 1 ;;
  esac

  archive_name="${ARCHIVE_PREFIX:-backup}_${hostname_short}_${timestamp}.${ext}"
  archive_path="${LOCAL_BACKUP_DIR}/${archive_name}"
# Recursive file list of root folder
  local valid_sources=()
  for dir in "${BACKUP_SOURCE_DIRS[@]}"; do
    if [[ -d "$dir" ]]; then
      valid_sources+=("$dir")
    else
      echo "WARNING: Folder does not exist: $dir"
    fi
  done

  if [[ ${#valid_sources[@]} -eq 0 ]]; then
    echo "No valid source folders"
    exit 1
  fi
# Compress
  tar "${TAR_OPTS[@]}" "$archive_path" "${valid_sources[@]}"
  echo "Local backup ready: $archive_path"
# Upload to Google Drive with rclone
  if [[ "${UPLOAD_TO_GDRIVE:-false}" == true ]]; then
    echo "Uploading to Google Drive..."
    rclone copyto "$archive_path" "${RCLONE_REMOTE}:${RCLONE_REMOTE_DIR}/${archive_name}"
    echo "Remote upload ready"
  fi
# Delete old backups
  find "$LOCAL_BACKUP_DIR" \
    -type f \
    -name "${ARCHIVE_PREFIX:-backup}_*.tar.*" \
    -mtime +"${RETENTION_DAYS:-14}" \
    -delete

  echo "Backup finished!"
}

# ================= ENCRYPT =================
encrypt_file() {
# Create encrypted file in same folder
  local input_file="$1"
  local output_file="${input_file}.gpg"

  echo "Encrypting: $input_file"

  if [[ -f "$output_file" ]]; then
    echo "Skipped (already exists): $output_file"
    return 0
  fi
# Execute gpg command with parameters
  gpg --batch \
      --yes \
      --pinentry-mode loopback \
      --passphrase "$BACKCRYPT_PASSPHRASE" \
      --symmetric \
      --cipher-algo AES256 \
      --output "$output_file" \
      "$input_file"
# Remove source file
  if [[ "${CRYPT_DELETE_ORIGINAL:-true}" == true ]]; then
    rm -f "$input_file"
    echo "Original deleted: $input_file"
  fi
}

run_encrypt() {
  echo "Encrypt start..."

  : "${CRYPT_TARGET:?CRYPT_TARGET not set}"
  : "${BACKCRYPT_PASSPHRASE:?BACKCRYPT_PASSPHRASE not set}"

  if [[ -f "$CRYPT_TARGET" ]]; then
    encrypt_file "$CRYPT_TARGET"
  elif [[ -d "$CRYPT_TARGET" ]]; then
    find "$CRYPT_TARGET" -type f ! -name "*.gpg" -print0 |
    # Internal Field Separator,not escape
    while IFS= read -r -d '' file; do
      encrypt_file "$file"
    done
  else
    echo "Error: CRYPT_TARGET invalid: $CRYPT_TARGET"
    exit 1
  fi

  echo "Encrypt finished!"
}

# ================= DECRYPT =================
decrypt_file() {
  local encrypted_file="$1"
# Selected file is gpg already
  if [[ "$encrypted_file" != *.gpg ]]; then
    echo "Skipped (not .gpg): $encrypted_file"
    return 0
  fi
# Remove extension and safely gpg added
  local output_file="${encrypted_file%.gpg}"

  echo "Decrypting: $encrypted_file"

  # Outpout exists
  if [[ -f "$output_file" ]]; then
    echo "Output already exists: $output_file"
  fi

# Execute gpg command with parameters
  gpg --batch \
      --yes \
      --pinentry-mode loopback \
      --passphrase "$BACKCRYPT_PASSPHRASE" \
      --decrypt \
      --output "$output_file" \
      "$encrypted_file"

  # Remove gpg sourcefile
    if [[ "${CRYPT_DELETE_ORIGINAL:-true}" == true ]]; then
      rm -f "$encrypted_file"
      echo "Encrypted deleted (already existed): $encrypted_file"
    else
      echo "Encrypted kept: $encrypted_file"
    fi

  
}

run_decrypt() {
  echo "Decrypt start..."

  : "${CRYPT_TARGET:?CRYPT_TARGET not set}"
  : "${BACKCRYPT_PASSPHRASE:?BACKCRYPT_PASSPHRASE not set}"

  if [[ -f "$CRYPT_TARGET" ]]; then
    decrypt_file "$CRYPT_TARGET"
  elif [[ -d "$CRYPT_TARGET" ]]; then
    find "$CRYPT_TARGET" -type f -name "*.gpg" -print0 |
    while IFS= read -r -d '' file; do
      decrypt_file "$file"
    done
  else
    echo "Error: CRYPT_TARGET invalid: $CRYPT_TARGET"
    exit 1
  fi

  echo "Decrypt finished!"
}

# ================= Command selector =================
case "$ACTION" in
  backup)
    run_backup
    ;;
  encrypt|crypt)
    run_encrypt
    ;;
  decrypt)
    run_decrypt
    ;;
  *)
    echo "Unknown action: $ACTION"
    echo "Usage: $0 <config-file> <backup|encrypt|decrypt>"
    exit 1
    ;;
esac
