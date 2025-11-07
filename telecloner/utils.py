"""
Utility functions for TeleCloner
Contains helper functions for formatting, file checking, and other utilities
"""

import os
import subprocess
import logging
from typing import Optional

logger = logging.getLogger(__name__)

def format_size(bytes_size: float) -> str:
    """Format bytes to human readable format"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.2f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.2f} TB"

def format_duration(seconds: float) -> str:
    """Format seconds to human readable duration"""
    if seconds < 60:
        return f"{int(seconds)}s"
    elif seconds < 3600:
        minutes = int(seconds / 60)
        secs = int(seconds % 60)
        return f"{minutes}m {secs}s"
    else:
        hours = int(seconds / 3600)
        minutes = int((seconds % 3600) / 60)
        return f"{hours}h {minutes}m"

def format_speed(bytes_per_sec: float) -> str:
    """Format speed to human readable format"""
    return f"{format_size(bytes_per_sec)}/s"

def get_progress_bar(percent: int, length: int = 20) -> str:
    """Generate progress bar visual"""
    filled = int(length * percent / 100)
    bar = '█' * filled + '░' * (length - filled)
    return f"[{bar}] {percent}%"

def format_eta(seconds_remaining: float) -> str:
    """Format ETA"""
    if seconds_remaining < 0:
        return "calculating..."
    return format_duration(seconds_remaining)

def check_ffmpeg() -> bool:
    """Check if ffmpeg is installed"""
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def is_video_file(file_path: str) -> bool:
    """Check if file is a video"""
    video_extensions = ['.mp4', '.mkv', '.avi', '.mov', '.flv', '.wmv', '.webm', '.m4v', '.3gp']
    return any(file_path.lower().endswith(ext) for ext in video_extensions)

def is_photo_file(file_path: str) -> bool:
    """Check if file is a photo"""
    photo_extensions = ['.jpg', '.jpeg', '.png', '.webp', '.gif']
    return any(file_path.lower().endswith(ext) for ext in photo_extensions)

def get_file_type(file_path: str) -> str:
    """Get file type category"""
    if is_video_file(file_path):
        return "video"
    elif is_photo_file(file_path):
        return "photo"
    else:
        return "document"

def get_file_type_emoji(file_path: str) -> str:
    """Get emoji representation of file type"""
    if is_video_file(file_path):
        return "🎬"
    elif is_photo_file(file_path):
        return "🖼️"
    else:
        return "📄"

def get_file_type_label(file_path: str) -> str:
    """Get label representation of file type"""
    if is_video_file(file_path):
        return "🎬 Video"
    elif is_photo_file(file_path):
        return "🖼️ Photo"
    else:
        return "📄 Document"

def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe file operations"""
    # Remove or replace invalid characters
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    
    # Remove leading/trailing spaces and dots
    filename = filename.strip(' .')
    
    # Limit length
    if len(filename) > 200:
        name, ext = os.path.splitext(filename)
        filename = name[:200-len(ext)] + ext
    
    return filename or "unnamed_file"

def ensure_directory_exists(directory: str) -> bool:
    """Ensure directory exists, create if it doesn't"""
    try:
        os.makedirs(directory, exist_ok=True)
        return True
    except Exception as e:
        logger.error(f"Error creating directory {directory}: {e}")
        return False

def safe_remove_file(file_path: str) -> bool:
    """Safely remove a file"""
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            logger.debug(f"Removed file: {file_path}")
        return True
    except Exception as e:
        logger.error(f"Error removing file {file_path}: {e}")
        return False

def get_file_size_mb(file_path: str) -> float:
    """Get file size in MB"""
    try:
        if os.path.exists(file_path):
            return os.path.getsize(file_path) / (1024 * 1024)
    except Exception as e:
        logger.error(f"Error getting file size for {file_path}: {e}")
    return 0.0

def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """Truncate text to specified length"""
    if len(text) <= max_length:
        return text
    return text[:max_length-len(suffix)] + suffix

def parse_telegram_link(link: str) -> Optional[tuple]:
    """Parse Telegram link and extract chat info"""
    import re
    
    match = re.search(r't\.me/(?:c/)?([^/]+)/(\d+)', link)
    if match:
        username_or_id = match.group(1)
        msg_id = int(match.group(2))
        return username_or_id, msg_id
    return None

def validate_chat_id(chat_id: str) -> bool:
    """Validate chat ID format"""
    try:
        # Check if it's a numeric ID (with or without -100 prefix)
        if chat_id.lstrip('-').isdigit():
            return True
        
        # Check if it's a username
        if chat_id.startswith('@') and len(chat_id) > 1:
            return True
        
        return False
    except:
        return False

def resolve_chat_id(chat_id: str) -> int:
    """Convert chat ID string to integer format"""
    if chat_id.lstrip('-').isdigit():
        if chat_id.isdigit():
            # Convert regular ID to channel ID format
            return int(f"-100{chat_id}") if not chat_id.startswith('-100') else int(chat_id)
        else:
            return int(chat_id)
    
    # Return as-is for usernames (will be resolved by Telethon)
    return chat_id