# subscriber_manager.py


import email
import json
import os

from subscriber_manager import SUBSCRIBER_FILE, load_subscribers

CATEGORY_SELECTED_FILE = "category_selected.json"

def load_category_selected():
    if os.path.exists(CATEGORY_SELECTED_FILE):
        try:
            with open(CATEGORY_SELECTED_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []

def save_category_selected():
    with open(CATEGORY_SELECTED_FILE, "w", encoding="utf-8") as f:
        json.dump(category_selected_list, f, ensure_ascii=False, indent=2)

category_selected_list = load_category_selected()

def add_category_selected(category):
    if category not in category_selected_list:
        category_selected_list.append(category)
        save_category_selected()

def remove_category_selected(category):
    if category in category_selected_list:
        category_selected_list.remove(category)
        save_category_selected()

def get_category_selected():
    return category_selected_list
