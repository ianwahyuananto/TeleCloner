"""
Base handler class for TeleCloner
Provides common functionality for all event handlers
"""

import logging
from typing import Optional, Any
from telethon import TelegramClient
from telethon.events import NewMessage, CallbackQuery

from ..config import OWNER_ID
from ..database import get_setting

logger = logging.getLogger(__name__)

class BaseHandler:
    """Base class for all event handlers"""
    
    def __init__(self, bot: TelegramClient, userbot: TelegramClient):
        """
        Initialize base handler
        
        Args:
            bot: Bot client instance
            userbot: Userbot client instance
        """
        self.bot = bot
        self.userbot = userbot
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
    
    async def is_owner(self, event: NewMessage.Event | CallbackQuery.Event) -> bool:
        """
        Check if event sender is the bot owner
        
        Args:
            event: Telethon event
            
        Returns:
            True if sender is owner, False otherwise
        """
        sender_id = getattr(event, 'sender_id', None)
        if sender_id is None:
            return False
        
        is_owner = sender_id == OWNER_ID
        if not is_owner:
            self.logger.warning(f"Unauthorized access attempt by user {sender_id}")
        
        return is_owner
    
    async def send_unauthorized_message(self, event: NewMessage.Event | CallbackQuery.Event) -> None:
        """
        Send unauthorized access message
        
        Args:
            event: Telethon event
        """
        await event.respond("⛔️ Bot ini hanya untuk owner.")
    
    async def send_error_message(
        self, 
        event: NewMessage.Event | CallbackQuery.Event,
        error_message: str,
        reply_to: Optional[int] = None
    ) -> None:
        """
        Send error message
        
        Args:
            event: Telethon event
            error_message: Error message to send
            reply_to: Message ID to reply to (optional)
        """
        full_message = f"❌ {error_message}"
        
        if reply_to:
            await event.respond(full_message, reply_to=reply_to)
        else:
            await event.respond(full_message)
    
    async def send_success_message(
        self,
        event: NewMessage.Event | CallbackQuery.Event,
        success_message: str,
        reply_to: Optional[int] = None
    ) -> None:
        """
        Send success message
        
        Args:
            event: Telethon event
            success_message: Success message to send
            reply_to: Message ID to reply to (optional)
        """
        full_message = f"✅ {success_message}"
        
        if reply_to:
            await event.respond(full_message, reply_to=reply_to)
        else:
            await event.respond(full_message)
    
    async def send_info_message(
        self,
        event: NewMessage.Event | CallbackQuery.Event,
        info_message: str,
        reply_to: Optional[int] = None
    ) -> None:
        """
        Send info message
        
        Args:
            event: Telethon event
            info_message: Info message to send
            reply_to: Message ID to reply to (optional)
        """
        full_message = f"ℹ️ {info_message}"
        
        if reply_to:
            await event.respond(full_message, reply_to=reply_to)
        else:
            await event.respond(full_message)
    
    async def send_progress_message(
        self,
        event: NewMessage.Event | CallbackQuery.Event,
        progress_message: str,
        reply_to: Optional[int] = None
    ) -> None:
        """
        Send progress message
        
        Args:
            event: Telethon event
            progress_message: Progress message to send
            reply_to: Message ID to reply to (optional)
        """
        full_message = f"⏳ {progress_message}"
        
        if reply_to:
            await event.respond(full_message, reply_to=reply_to)
        else:
            await event.respond(full_message)
    
    def get_setting(self, key: str, default: Any = None) -> Any:
        """
        Get setting value from database
        
        Args:
            key: Setting key
            default: Default value if not found
            
        Returns:
            Setting value or default
        """
        return get_setting(key, default)
    
    def get_upload_client(self, file_size: int) -> TelegramClient:
        """
        Get appropriate upload client based on file size
        
        Args:
            file_size: File size in bytes
            
        Returns:
            Bot or userbot client
        """
        # Use userbot for files larger than 50MB or if setting is enabled
        if file_size > 50 * 1024 * 1024 or self.get_setting('use_userbot_upload', False):
            return self.userbot
        else:
            return self.bot
    
    def get_upload_method(self, file_size: int) -> str:
        """
        Get upload method name based on file size
        
        Args:
            file_size: File size in bytes
            
        Returns:
            Upload method name
        """
        if file_size > 50 * 1024 * 1024 or self.get_setting('use_userbot_upload', False):
            return "Userbot"
        else:
            return "Bot"
    
    async def resolve_chat_id(self, chat_input: str) -> Optional[int]:
        """
        Resolve chat input to chat ID
        
        Args:
            chat_input: Chat ID or username
            
        Returns:
            Resolved chat ID or None if failed
        """
        try:
            from ..utils import validate_chat_id, resolve_chat_id
            
            if not validate_chat_id(chat_input):
                return None
            
            # If it's a username, resolve it
            if not chat_input.lstrip('-').isdigit():
                entity = await self.userbot.get_entity(chat_input)
                return entity.id
            
            # Convert numeric ID
            return resolve_chat_id(chat_input)
            
        except Exception as e:
            self.logger.error(f"Error resolving chat ID '{chat_input}': {e}")
            return None
    
    async def edit_message(
        self,
        event: CallbackQuery.Event,
        text: str,
        buttons: Optional[list] = None
    ) -> None:
        """
        Edit callback query message
        
        Args:
            event: Callback query event
            text: New message text
            buttons: New buttons (optional)
        """
        try:
            await event.edit(text, buttons=buttons)
        except Exception as e:
            self.logger.error(f"Error editing message: {e}")
    
    async def answer_callback(
        self,
        event: CallbackQuery.Event,
        text: str,
        alert: bool = False
    ) -> None:
        """
        Answer callback query
        
        Args:
            event: Callback query event
            text: Answer text
            alert: Whether to show as alert
        """
        try:
            await event.answer(text, alert=alert)
        except Exception as e:
            self.logger.error(f"Error answering callback: {e}")
    
    def format_file_info(
        self,
        file_name: str,
        file_size: int,
        file_type: str = "document"
    ) -> str:
        """
        Format file information for display
        
        Args:
            file_name: File name
            file_size: File size in bytes
            file_type: File type
            
        Returns:
            Formatted file information
        """
        from ..utils import format_size, get_file_type_emoji
        
        emoji = get_file_type_emoji(file_name)
        size_str = format_size(file_size)
        
        return f"{emoji} {file_name}\n💾 {size_str}"
    
    def truncate_text(self, text: str, max_length: int = 100) -> str:
        """
        Truncate text to specified length
        
        Args:
            text: Text to truncate
            max_length: Maximum length
            
        Returns:
            Truncated text
        """
        from ..utils import truncate_text
        return truncate_text(text, max_length)