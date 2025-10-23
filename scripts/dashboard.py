#!/usr/bin/env python3

from flask import Flask, render_template_string, jsonify
import sqlite3
import os
import datetime

app = Flask(__name__)

BASE_DIR = os.path.expanduser("~/mft-demo")
DB_PATH = os.path.join(BASE_DIR, "logs", "transfers.db")

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>MFT Demo Dashboard</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 0; padding: 20px; background: #f5f5f5; }
        .container { max-width: 1000px; margin: 0 auto; background: white; padding: 20px; border-radius: 5px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }
        h1, h2 { color: #333; }
        table { width: 100%; border-collapse: collapse; margin-bottom: 20px; }
        th, td { padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }
        th { background-color: #f2f2f2; }
        .status-sent { color: orange; }
        .status-received { color: green; }
        .status-queued { color: blue; }
        .status-error { color: red; }
        .stats { display: flex; justify-content: space-between; margin-bottom: 20px; }
        .stat-card { background: #f9f9f9; padding: 15px; border-radius: 5px; width: 22%; text-align: center; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
        .stat-value { font-size: 24px; font-weight: bold; margin: 10px 0; }
        .refresh-btn { padding: 10px 15px; background: #4CAF50; color: white; border: none; border-radius: 4px; cursor: pointer; }
        .refresh-btn:hover { background: #45a049; }
    </style>
</head>
<body>
    <div class="container">
        <h1>MFT Demo Dashboard</h1>
        <p>Last updated: {{ last_updated }}</p>
        
        <button class="refresh-btn" onclick="window.location.reload();">Refresh Data</button>
        
        <h2>Transfer Statistics</h2>
        <div class="stats">
            {% for stat in stats %}
            <div class="stat-card">
                <div class="stat-title">{{ stat.status|capitalize }}</div>
                <div class="stat-value">{{ stat.count }}</div>
                <div>files</div>
            </div>
            {% endfor %}
        </div>
        
        <h2>Recent Transfers</h2>
        <table>
            <thead>
                <tr>
                    <th>Filename</th>
                    <th>Status</th>
                    <th>Size</th>
                    <th>Timestamp</th>
                </tr>
            </thead>
            <tbody>
                {% for transfer in transfers %}
                <tr>
                    <td>{{ transfer.filename }}</td>
                    <td class="status-{{ transfer.status }}">{{ transfer.status }}</td>
                    <td>{{ transfer.file_size }} bytes</td>
                    <td>{{ transfer.timestamp }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
        
        <h2>System Status</h2>
        <table>
            <tr>
                <th>Component</th>
                <th>Status</th>
                <th>Details</th>
            </tr>
            <tr>
                <td>Sender</td>
                <td>{{ system_status.sender.status }}</td>
                <td>{{ system_status.sender.files_count }} files in outbox</td>
            </tr>
            <tr>
                <td>Receiver</td>
                <td>{{ system_status.receiver.status }}</td>
                <td>{{ system_status.receiver.files_count }} files received</td>
            </tr>
        </table>
    </div>
</body>
</html>
"""

def get_db_connection():
    if not os.path.exists(DB_PATH):
        # If DB doesn't exist, create an empty one
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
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
        return conn
    return sqlite3.connect(DB_PATH)

def get_system_status():
    sender_outbox = os.path.join(BASE_DIR, "sender", "outbox")
    receiver_inbox = os.path.join(BASE_DIR, "receiver", "inbox")
    
    # Count files (excluding hidden files)
    sender_files = [f for f in os.listdir(sender_outbox) if os.path.isfile(os.path.join(sender_outbox, f)) and not f.startswith('.')]
    receiver_files = [f for f in os.listdir(receiver_inbox) if os.path.isfile(os.path.join(receiver_inbox, f)) and not f.startswith('.')]
    
    return {
        "sender": {
            "status": "Active" if os.path.exists(sender_outbox) else "Error",
            "files_count": len(sender_files)
        },
        "receiver": {
            "status": "Active" if os.path.exists(receiver_inbox) else "Error",
            "files_count": len(receiver_files)
        }
    }

@app.route('/')
def dashboard():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get transfer statistics
        cursor.execute("SELECT status, COUNT(*) as count FROM transfers GROUP BY status")
        stats = [{"status": row[0], "count": row[1]} for row in cursor.fetchall()]
        
        # Ensure we have all possible statuses
        status_map = {s["status"]: s["count"] for s in stats}
        for status in ["queued", "sent", "received", "error"]:
            if status not in status_map:
                stats.append({"status": status, "count": 0})
        
        # Get recent transfers
        cursor.execute("""
            SELECT filename, status, file_size, timestamp 
            FROM transfers 
            ORDER BY timestamp DESC 
            LIMIT 10
        """)
        transfers = [
            {
                "filename": row[0], 
                "status": row[1], 
                "file_size": row[2], 
                "timestamp": row[3]
            } 
            for row in cursor.fetchall()
        ]
        
        conn.close()
        
        system_status = get_system_status()
        last_updated = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        return render_template_string(
            HTML_TEMPLATE, 
            transfers=transfers, 
            stats=stats, 
            system_status=system_status,
            last_updated=last_updated
        )
    except Exception as e:
        return f"Error: {str(e)}"

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
