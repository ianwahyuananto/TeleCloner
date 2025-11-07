"""
Main bot module for TeleCloner
Entry point and event handler registration
"""

import asyncio
import logging
from typing import Optional

from telethon import TelegramClient, events, Button
from telethon.errors import FloodWaitError

from .config import (
    API_ID, API_HASH, PHONE, BOT_TOKEN, OWNER_ID, BOT_USERNAME,
    initialize_clients, validate_config, check_ffmpeg
)
from .database import load_db, save_db
from .handlers import (
    BaseHandler, MenuHandler, DownloadHandler, 
    BulkHandler, CloneHandler, SettingsHandler
)
from .services import DownloadService, UploadService, CompressionService

logger = logging.getLogger(__name__)

class TeleClonerBot:
    """Main bot class"""
    
    def __init__(self):
        """Initialize bot"""
        self.userbot: Optional[TelegramClient] = None
        self.bot: Optional[TelegramClient] = None
        self.db = load_db()
        
        # Initialize handlers
        self.menu_handler: Optional[MenuHandler] = None
        self.download_handler: Optional[DownloadHandler] = None
        self.bulk_handler: Optional[BulkHandler] = None
        self.clone_handler: Optional[CloneHandler] = None
        self.settings_handler: Optional[SettingsHandler] = None
        
        # Initialize services
        self.download_service: Optional[DownloadService] = None
        self.upload_service: Optional[UploadService] = None
        self.compression_service: Optional[CompressionService] = None
    
    async def initialize(self) -> bool:
        """
        Initialize bot components
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Validate configuration
            if not validate_config():
                logger.error("Invalid configuration")
                return False
            
            # Initialize clients
            self.userbot, self.bot = initialize_clients()
            
            # Initialize services
            self.download_service = DownloadService(self.userbot)
            self.upload_service = UploadService(self.bot)
            self.compression_service = CompressionService()
            
            # Initialize handlers
            self.menu_handler = MenuHandler(self.bot, self.userbot)
            self.download_handler = DownloadHandler(self.bot, self.userbot)
            self.bulk_handler = BulkHandler(self.bot, self.userbot)
            self.clone_handler = CloneHandler(self.bot, self.userbot)
            self.settings_handler = SettingsHandler(self.bot, self.userbot)
            
            # Register event handlers
            await self._register_handlers()
            
            logger.info("Bot components initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error initializing bot: {e}")
            return False
    
    async def _register_handlers(self) -> None:
        """Register all event handlers"""
        # Start command
        @self.bot.on(events.NewMessage(pattern='/start'))
        async def start_handler(event):
            await self.menu_handler.handle_start(event)
        
        # Menu callbacks
        @self.bot.on(events.CallbackQuery(pattern=b"menu_main"))
        async def menu_main_handler(event):
            await self.menu_handler.handle_main_menu(event)
        
        @self.bot.on(events.CallbackQuery(pattern=b"menu_download"))
        async def menu_download_handler(event):
            await self.menu_handler.handle_download_menu(event)
        
        @self.bot.on(events.CallbackQuery(pattern=b"menu_bulk"))
        async def menu_bulk_handler(event):
            await self.menu_handler.handle_bulk_menu(event)
        
        @self.bot.on(events.CallbackQuery(pattern=b"menu_clone"))
        async def menu_clone_handler(event):
            await self.menu_handler.handle_clone_menu(event)
        
        @self.bot.on(events.CallbackQuery(pattern=b"menu_settings"))
        async def menu_settings_handler(event):
            await self.menu_handler.handle_settings_menu(event)
        
        @self.bot.on(events.CallbackQuery(pattern=b"menu_status"))
        async def menu_status_handler(event):
            await self.menu_handler.handle_status_menu(event)
        
        @self.bot.on(events.CallbackQuery(pattern=b"menu_help"))
        async def menu_help_handler(event):
            await self.menu_handler.handle_help_menu(event)
        
        # Settings callbacks
        @self.bot.on(events.CallbackQuery(pattern=b"toggle_"))
        async def settings_toggle_handler(event):
            await self.settings_handler.handle_toggle(event)
        
        # Command handlers
        @self.bot.on(events.NewMessage(pattern='/bulk'))
        async def bulk_command_handler(event):
            await self.bulk_handler.handle_bulk_command(event)
        
        @self.bot.on(events.NewMessage(pattern='/clone'))
        async def clone_command_handler(event):
            await self.clone_handler.handle_clone_command(event)
        
        # Link download handler
        @self.bot.on(events.NewMessage(pattern=r'https?://t\.me/'))
        async def link_download_handler(event):
            await self.download_handler.handle_link_download(event)
        
        # Auto-save handler (userbot)
        @self.userbot.on(events.NewMessage)
        async def auto_save_handler(event):
            await self.download_handler.handle_auto_save(event)
        
        logger.info("Event handlers registered successfully")
    
    async def start(self) -> None:
        """Start the bot"""
        try:
            logger.info("🚀 Starting Enhanced Telegram Saver Bot...")
            
            # Check FFmpeg
            if check_ffmpeg():
                logger.info("✅ FFmpeg detected")
            else:
                logger.warning("⚠️ FFmpeg not found - video compression disabled")
            
            # Start userbot
            logger.info("Starting userbot...")
            await self.userbot.start(phone=PHONE)
            me = await self.userbot.get_me()
            logger.info(f"✅ Userbot started: @{me.username}")
            
            # Start bot
            logger.info("Starting bot...")
            await self.bot.start(bot_token=BOT_TOKEN)
            bot_me = await self.bot.get_me()
            logger.info(f"✅ Bot started: @{bot_me.username}")
            
            logger.info("🎉 Bot is ready with enhanced visual progress!")
            logger.info(f"Owner ID: {OWNER_ID}")
            logger.info("Features: Rich progress bars, Speed tracking, ETA, Video info")
            
            # Run until disconnected
            await self.userbot.run_until_disconnected()
            
        except Exception as e:
            logger.error(f"Error starting bot: {e}")
            raise
    
    async def stop(self) -> None:
        """Stop the bot"""
        try:
            if self.userbot and self.userbot.is_connected():
                await self.userbot.disconnect()
                logger.info("Userbot disconnected")
            
            if self.bot and self.bot.is_connected():
                await self.bot.disconnect()
                logger.info("Bot disconnected")
                
        except Exception as e:
            logger.error(f"Error stopping bot: {e}")
    
    def get_services(self) -> dict:
        """Get service instances"""
        return {
            'download': self.download_service,
            'upload': self.upload_service,
            'compression': self.compression_service
        }
    
    def get_handlers(self) -> dict:
        """Get handler instances"""
        return {
            'menu': self.menu_handler,
            'download': self.download_handler,
            'bulk': self.bulk_handler,
            'clone': self.clone_handler,
            'settings': self.settings_handler
        }

# Global bot instance
_bot_instance: Optional[TeleClonerBot] = None

async def main() -> None:
    """Main function"""
    global _bot_instance
    
    try:
        _bot_instance = TeleClonerBot()
        
        if await _bot_instance.initialize():
            await _bot_instance.start()
        else:
            logger.error("Failed to initialize bot")
            
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
    finally:
        if _bot_instance:
            await _bot_instance.stop()

def get_bot() -> Optional[TeleClonerBot]:
    """Get global bot instance"""
    return _bot_instance

if __name__ == '__main__':
    asyncio.run(main())