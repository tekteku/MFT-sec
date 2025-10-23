#!/usr/bin/env python3

import os
import sqlite3
import datetime
import time
import argparse
from pathlib import Path

# Base directory
BASE_DIR = os.path.expanduser("~/mft-demo")

# SQLite database setup
def setup_database():
    db_path = os.path.join(BASE_DIR, "logs", "transfers.db")
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create transfers table if it doesn't exist
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS transfers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        filename TEXT NOT NULL,
        source_dir TEXT NOT NULL,
        destination_dir TEXT NOT NULL,
        timestamp TEXT NOT NULL,
        status TEXT NOT NULL,
        file_size INTEGER NOT NULL
    )
    ''')
    
    conn.commit()
    return conn, cursor

def monitor_directories(conn, cursor):
    sender_outbox = os.path.join(BASE_DIR, "sender", "outbox")
    sender_sent = os.path.join(BASE_DIR, "sender", "sent")
    receiver_inbox = os.path.join(BASE_DIR, "receiver", "inbox")
    
    print(f"Monitoring directories:")
    print(f"  Sender outbox: {sender_outbox}")
    print(f"  Sender sent: {sender_sent}")
    print(f"  Receiver inbox: {receiver_inbox}")
    
    # Track files in outbox
    outbox_files = {f.name: os.path.getsize(f) for f in Path(sender_outbox).glob("*") if f.is_file() and not f.name.startswith('.')}
    
    # Record initial state
    for filename, size in outbox_files.items():
        cursor.execute('''
        INSERT INTO transfers (filename, source_dir, destination_dir, timestamp, status, file_size)
        VALUES (?, ?, ?, ?, ?, ?)
        ''', (filename, sender_outbox, "pending", datetime.datetime.now().isoformat(), "queued", size))
    
    conn.commit()
    
    print(f"Found {len(outbox_files)} files in outbox queue")
    return outbox_files

def print_stats(cursor):
    # Get transfer statistics
    cursor.execute("SELECT status, COUNT(*) FROM transfers GROUP BY status")
    stats = cursor.fetchall()
    
    print("\nTransfer Statistics:")
    for status, count in stats:
        print(f"  {status}: {count} files")
    
    # Get recent transfers
    cursor.execute("SELECT filename, timestamp, status FROM transfers ORDER BY timestamp DESC LIMIT 5")
    recent = cursor.fetchall()
    
    print("\nRecent Transfers:")
    for name, ts, status in recent:
        print(f"  {name} - {ts} - {status}")

def main():
    parser = argparse.ArgumentParser(description="Monitor file transfers")
    parser.add_argument("--once", action="store_true", help="Run once instead of continuous monitoring")
    args = parser.parse_args()
    
    conn, cursor = setup_database()
    try:
        outbox_files = monitor_directories(conn, cursor)
        
        if args.once:
            print_stats(cursor)
            return
        
        # Continuous monitoring
        print("\nStarting continuous monitoring (Ctrl+C to stop)...\n")
        while True:
            # Check for completed transfers
            for filename in list(outbox_files.keys()):
                sent_path = os.path.join(BASE_DIR, "sender", "sent", filename)
                receiver_path = os.path.join(BASE_DIR, "receiver", "inbox", filename)
                
                if os.path.exists(sent_path):
                    # File was sent
                    cursor.execute('''
                    UPDATE transfers 
                    SET status = ?, timestamp = ? 
                    WHERE filename = ? AND status = ?
                    ''', ("sent", datetime.datetime.now().isoformat(), filename, "queued"))
                    outbox_files.pop(filename, None)
                
                if os.path.exists(receiver_path):
                    # File was received
                    cursor.execute('''
                    UPDATE transfers 
                    SET status = ?, destination_dir = ?, timestamp = ? 
                    WHERE filename = ? AND status = ?
                    ''', ("received", os.path.join(BASE_DIR, "receiver", "inbox"), 
                         datetime.datetime.now().isoformat(), filename, "sent"))
            
            conn.commit()
            
            # Check for new files
            current_outbox = {f.name: os.path.getsize(f) for f in Path(os.path.join(BASE_DIR, "sender", "outbox")).glob("*") 
                             if f.is_file() and not f.name.startswith('.')}
            
            # New files
            for filename, size in current_outbox.items():
                if filename not in outbox_files:
                    outbox_files[filename] = size
                    cursor.execute('''
                    INSERT INTO transfers (filename, source_dir, destination_dir, timestamp, status, file_size)
                    VALUES (?, ?, ?, ?, ?, ?)
                    ''', (filename, os.path.join(BASE_DIR, "sender", "outbox"), "pending", 
                         datetime.datetime.now().isoformat(), "queued", size))
            
            conn.commit()
            print_stats(cursor)
            time.sleep(10)  # Check every 10 seconds
            
    except KeyboardInterrupt:
        print("\nMonitoring stopped")
    finally:
        conn.close()

if __name__ == "__main__":
    main()
