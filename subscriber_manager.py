# subscriber_manager.py


import json
import os

SUBSCRIBER_FILE = "subscriber.json"

def load_subscribers():
    if os.path.exists(SUBSCRIBER_FILE):
        try:
            with open(SUBSCRIBER_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []

def save_subscribers():
    with open(SUBSCRIBER_FILE, "w", encoding="utf-8") as f:
        json.dump(subscriber_list, f, ensure_ascii=False, indent=2)

subscriber_list = load_subscribers()

def add_subscriber(email):
    if email not in subscriber_list:
        subscriber_list.append(email)
        save_subscribers()

def remove_subscriber(email):
    if email in subscriber_list:
        subscriber_list.remove(email)
        save_subscribers()

def get_subscribers():
    return subscriber_list
