"""
Database module for TeleCloner
Handles database operations and settings persistence
"""

import json
import logging
from typing import Dict, Any, List
from .config import DB_FILE, DEFAULT_SETTINGS

logger = logging.getLogger(__name__)

def load_db() -> Dict[str, Any]:
    """Load database from file"""
    try:
        if os.path.exists(DB_FILE):
            with open(DB_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            # Create default database
            default_db = {
                'auto_save_chats': [],
                'clone_tasks': {},
                'settings': DEFAULT_SETTINGS.copy()
            }
            save_db(default_db)
            return default_db
    except Exception as e:
        logger.error(f"Error loading database: {e}")
        # Return default database on error
        return {
            'auto_save_chats': [],
            'clone_tasks': {},
            'settings': DEFAULT_SETTINGS.copy()
        }

def save_db(data: Dict[str, Any]) -> bool:
    """Save database to file"""
    try:
        with open(DB_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        logger.error(f"Error saving database: {e}")
        return False

def get_setting(key: str, default: Any = None) -> Any:
    """Get a specific setting from database"""
    db = load_db()
    return db['settings'].get(key, default)

def update_setting(key: str, value: Any) -> bool:
    """Update a specific setting in database"""
    try:
        db = load_db()
        db['settings'][key] = value
        return save_db(db)
    except Exception as e:
        logger.error(f"Error updating setting {key}: {e}")
        return False

def get_auto_save_chats() -> List[int]:
    """Get list of auto-save chat IDs"""
    db = load_db()
    return db.get('auto_save_chats', [])

def add_auto_save_chat(chat_id: int) -> bool:
    """Add chat ID to auto-save list"""
    try:
        db = load_db()
        if chat_id not in db['auto_save_chats']:
            db['auto_save_chats'].append(chat_id)
            return save_db(db)
        return True  # Already exists
    except Exception as e:
        logger.error(f"Error adding auto-save chat {chat_id}: {e}")
        return False

def remove_auto_save_chat(chat_id: int) -> bool:
    """Remove chat ID from auto-save list"""
    try:
        db = load_db()
        if chat_id in db['auto_save_chats']:
            db['auto_save_chats'].remove(chat_id)
            return save_db(db)
        return True  # Already removed
    except Exception as e:
        logger.error(f"Error removing auto-save chat {chat_id}: {e}")
        return False

def get_clone_task(task_id: str) -> Dict[str, Any]:
    """Get clone task by ID"""
    db = load_db()
    return db['clone_tasks'].get(task_id, {})

def save_clone_task(task_id: str, task_data: Dict[str, Any]) -> bool:
    """Save clone task"""
    try:
        db = load_db()
        db['clone_tasks'][task_id] = task_data
        return save_db(db)
    except Exception as e:
        logger.error(f"Error saving clone task {task_id}: {e}")
        return False

def delete_clone_task(task_id: str) -> bool:
    """Delete clone task"""
    try:
        db = load_db()
        if task_id in db['clone_tasks']:
            del db['clone_tasks'][task_id]
            return save_db(db)
        return True  # Already deleted
    except Exception as e:
        logger.error(f"Error deleting clone task {task_id}: {e}")
        return False

def reset_settings() -> bool:
    """Reset all settings to default values"""
    try:
        db = load_db()
        db['settings'] = DEFAULT_SETTINGS.copy()
        return save_db(db)
    except Exception as e:
        logger.error(f"Error resetting settings: {e}")
        return False

# Import os here to avoid circular import
import os