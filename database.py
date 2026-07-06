# database.py
import json
import os
from datetime import datetime

HISTORY_FILE = "chat_history.json"

# Load all data from JSON file
def load_data():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r") as f:
            return json.load(f)
    return {"sessions": []}  # Empty structure if no file

# Save all data to JSON file
def save_data(data):
    with open(HISTORY_FILE, "w") as f:
        json.dump(data, f, indent=2)

# Create a new session
def save_session(session_id, title):
    data = load_data()
    # Check if session already exists
    for session in data["sessions"]:
        if session["id"] == session_id:
            return
    data["sessions"].append({
        "id": session_id,
        "title": title,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "messages": []
    })
    save_data(data)

# Save a message to a session
def save_message(session_id, role, content):
    data = load_data()
    for session in data["sessions"]:
        if session["id"] == session_id:
            session["messages"].append({
                "role": role,
                "content": content,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
            break
    save_data(data)

# Get all sessions (newest first)
def get_all_sessions():
    data = load_data()
    sessions = data["sessions"]
    return sorted(sessions, key=lambda x: x["created_at"], reverse=True)

# Get messages of a specific session
def get_messages(session_id):
    data = load_data()
    for session in data["sessions"]:
        if session["id"] == session_id:
            return [{"role": m["role"], "content": m["content"]} for m in session["messages"]]
    return []

# Delete a session
def delete_session(session_id):
    data = load_data()
    data["sessions"] = [s for s in data["sessions"] if s["id"] != session_id]
    save_data(data)