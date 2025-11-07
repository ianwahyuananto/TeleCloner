"""
Configuration module for TeleCloner
Handles environment variables, database configuration, and client initialization
"""

import os
import logging
from typing import Dict, Any
from dotenv import load_dotenv
from telethon import TelegramClient

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Environment variables
API_ID = int(os.getenv('API_ID', 0))
API_HASH = os.getenv('API_HASH', '')
PHONE = os.getenv('PHONE', '')
BOT_TOKEN = os.getenv('BOT_TOKEN', '')
OWNER_ID = int(os.getenv('OWNER_ID', 0))
BOT_USERNAME = os.getenv('BOT_USERNAME', 'telecloner_bot')

# Validate required environment variables
def validate_config() -> bool:
    """Validate that all required environment variables are set"""
    required_vars = {
        'API_ID': API_ID,
        'API_HASH': API_HASH,
        'PHONE': PHONE,
        'BOT_TOKEN': BOT_TOKEN,
        'OWNER_ID': OWNER_ID
    }
    
    missing_vars = [var for var, value in required_vars.items() if not value]
    
    if missing_vars:
        logger.error(f"Missing required environment variables: {missing_vars}")
        return False
    
    return True

# Initialize clients
def initialize_clients() -> tuple[TelegramClient, TelegramClient]:
    """Initialize and return userbot and bot clients"""
    if not validate_config():
        raise ValueError("Invalid configuration. Check your environment variables.")
    
    userbot = TelegramClient('userbot_session', API_ID, API_HASH)
    bot = TelegramClient('bot_session', API_ID, API_HASH)
    
    return userbot, bot

# Default settings
DEFAULT_SETTINGS = {
    'use_userbot_upload': False,
    'auto_delete_after_upload': True,
    'compress_video': True,
    'compression_quality': 'medium',
    'min_size_for_compression': 10,
    'fast_compression': True
}

# Compression presets
COMPRESSION_PRESETS = {
    'low': {'crf': '28', 'preset': 'ultrafast', 'scale': '640:-2', 'audio_bitrate': '64k'},
    'medium': {'crf': '23', 'preset': 'veryfast', 'scale': '1280:-2', 'audio_bitrate': '96k'},
    'high': {'crf': '20', 'preset': 'fast', 'scale': '1920:-2', 'audio_bitrate': '128k'}
}

# File paths
DOWNLOAD_FOLDER = 'downloads'
DB_FILE = 'bot_db.json'

# Ensure download folder exists
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)