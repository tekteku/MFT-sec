#!/bin/bash

# Configuration
SOURCE_DIR="$HOME/mft-demo/sender/outbox"
DEST_DIR="$HOME/mft-demo/receiver/inbox"
SENT_DIR="$HOME/mft-demo/sender/sent"
LOG_FILE="$HOME/mft-demo/logs/transfer.log"

# Ensure directories exist
mkdir -p "$(dirname "$LOG_FILE")"
mkdir -p "$DEST_DIR"
mkdir -p "$SENT_DIR"

# Log function
log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" >> "$LOG_FILE"
    echo "$1"
}

log "Starting file transfer process"

# Check for files to transfer
FILES=$(ls -1 "$SOURCE_DIR" 2>/dev/null | grep -v "^\.")
if [ -z "$FILES" ]; then
    log "No files to transfer"
    exit 0
fi

SUCCESS_COUNT=0
FAIL_COUNT=0

# Process each file
for FILE in $FILES; do
    SOURCE_FILE="$SOURCE_DIR/$FILE"
    DEST_FILE="$DEST_DIR/$FILE"
    
    log "Processing file: $FILE"
    
    # Transfer file (using direct copy for demo)
    cp "$SOURCE_FILE" "$DEST_FILE" 2>> "$LOG_FILE"
    
    if [ $? -eq 0 ]; then
        log "Successfully transferred: $FILE"
        
        # Move to sent directory
        mv "$SOURCE_FILE" "$SENT_DIR/"
        log "Moved $FILE to sent folder"
        ((SUCCESS_COUNT++))
    else
        log "Failed to transfer: $FILE"
        ((FAIL_COUNT++))
    fi
done

log "Transfer process completed: $SUCCESS_COUNT successful, $FAIL_COUNT failed"
exit 0
