"""
Download service for TeleCloner
Handles media download with progress tracking and retry logic
"""

import asyncio
import logging
from typing import Optional, Callable, Any

from telethon import TelegramClient
from telethon.errors import FloodWaitError
from telethon.tl.types import Message

from ..config import DOWNLOAD_FOLDER
from ..progress import ProgressTracker
from ..utils import safe_remove_file

logger = logging.getLogger(__name__)

class DownloadService:
    """Service for downloading media files"""
    
    def __init__(self, client: TelegramClient):
        """
        Initialize download service
        
        Args:
            client: Telegram client instance
        """
        self.client = client
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
    
    async def download_media(
        self,
        message: Message,
        progress_callback: Optional[Callable[[str, ProgressTracker], None]] = None,
        retry_count: int = 0,
        timeout: int = 300
    ) -> Optional[str]:
        """
        Download media dengan progress tracking yang kaya
        
        Args:
            message: Message containing media
            progress_callback: Callback for progress updates
            retry_count: Current retry attempt
            timeout: Download timeout in seconds
            
        Returns:
            Path to downloaded file or None if failed
        """
        max_retries = 3
        
        try:
            tracker = ProgressTracker()
            
            async def download_progress(current: int, total: int):
                tracker.update_download(current, total)
                if progress_callback:
                    await progress_callback('download', tracker)
            
            # Download with timeout
            file_path = await asyncio.wait_for(
                self.client.download_media(
                    message,
                    file=DOWNLOAD_FOLDER,
                    progress_callback=download_progress
                ),
                timeout=timeout
            )
            
            if file_path:
                self.logger.info(f"Successfully downloaded: {file_path}")
                return file_path
            else:
                self.logger.error("Download returned None")
                return None
                
        except asyncio.TimeoutError:
            self.logger.warning(f"Download timeout (attempt {retry_count + 1}/{max_retries})")
            if retry_count < max_retries:
                await asyncio.sleep(2)
                return await self.download_media(message, progress_callback, retry_count + 1, timeout)
            else:
                self.logger.error("Download failed after max retries due to timeout")
                return None
                
        except FloodWaitError as e:
            self.logger.warning(f"FloodWait: {e.seconds}s")
            await asyncio.sleep(e.seconds)
            return await self.download_media(message, progress_callback, retry_count, timeout)
            
        except Exception as e:
            self.logger.error(f"Error download: {e}")
            if retry_count < max_retries:
                await asyncio.sleep(2)
                return await self.download_media(message, progress_callback, retry_count + 1, timeout)
            else:
                self.logger.error("Download failed after max retries")
                return None
    
    async def download_multiple_media(
        self,
        messages: list[Message],
        progress_callback: Optional[Callable[[int, int, ProgressTracker], None]] = None
    ) -> list[tuple[Message, Optional[str]]]:
        """
        Download multiple media files
        
        Args:
            messages: List of messages containing media
            progress_callback: Callback for overall progress
            
        Returns:
            List of tuples (message, file_path or None)
        """
        results = []
        total = len(messages)
        
        for idx, message in enumerate(messages, 1):
            try:
                # Progress callback for individual file
                async def file_progress(action: str, tracker: ProgressTracker):
                    if progress_callback:
                        await progress_callback(idx, total, tracker)
                
                file_path = await self.download_media(message, file_progress)
                results.append((message, file_path))
                
                # Small delay between downloads
                await asyncio.sleep(0.5)
                
            except Exception as e:
                self.logger.error(f"Error downloading message {idx}: {e}")
                results.append((message, None))
        
        return results
    
    async def download_from_link(
        self,
        chat_id: int,
        message_id: int,
        progress_callback: Optional[Callable[[str, ProgressTracker], None]] = None
    ) -> Optional[tuple[Message, Optional[str]]]:
        """
        Download media from Telegram link
        
        Args:
            chat_id: Chat ID
            message_id: Message ID
            progress_callback: Callback for progress updates
            
        Returns:
            Tuple of (message, file_path) or (None, None) if failed
        """
        try:
            message = await self.client.get_messages(chat_id, ids=message_id)
            
            if not message:
                self.logger.warning(f"Message {message_id} not found in chat {chat_id}")
                return None, None
            
            if not message.media:
                self.logger.warning(f"Message {message_id} has no media")
                return message, None
            
            file_path = await self.download_media(message, progress_callback)
            return message, file_path
            
        except Exception as e:
            self.logger.error(f"Error downloading from link {chat_id}/{message_id}: {e}")
            return None, None
    
    async def download_batch_from_links(
        self,
        links: list[tuple[int, int]],
        progress_callback: Optional[Callable[[int, int, ProgressTracker], None]] = None
    ) -> list[tuple[tuple[int, int], Optional[str]]]:
        """
        Download batch of media from links
        
        Args:
            links: List of (chat_id, message_id) tuples
            progress_callback: Callback for overall progress
            
        Returns:
            List of tuples ((chat_id, message_id), file_path or None)
        """
        results = []
        total = len(links)
        
        for idx, (chat_id, message_id) in enumerate(links, 1):
            try:
                # Progress callback for individual file
                async def file_progress(action: str, tracker: ProgressTracker):
                    if progress_callback:
                        await progress_callback(idx, total, tracker)
                
                message, file_path = await self.download_from_link(
                    chat_id, message_id, file_progress
                )
                results.append(((chat_id, message_id), file_path))
                
                # Small delay between downloads
                await asyncio.sleep(1)
                
            except Exception as e:
                self.logger.error(f"Error downloading link {idx}: {e}")
                results.append(((chat_id, message_id), None))
        
        return results
    
    def get_file_info(self, message: Message) -> dict:
        """
        Extract file information from message
        
        Args:
            message: Message containing media
            
        Returns:
            Dictionary with file information
        """
        file_info = {
            'name': 'unknown',
            'size': 0,
            'type': 'document',
            'emoji': '📄'
        }
        
        try:
            if message.document:
                if message.document.attributes:
                    for attr in message.document.attributes:
                        if hasattr(attr, 'file_name'):
                            file_info['name'] = attr.file_name
                            break
                
                file_info['size'] = message.document.size
                
                from ..utils import is_video_file, is_photo_file, get_file_type_emoji
                
                if is_video_file(file_info['name']):
                    file_info['type'] = 'video'
                    file_info['emoji'] = '🎬'
                elif is_photo_file(file_info['name']):
                    file_info['type'] = 'photo'
                    file_info['emoji'] = '🖼️'
                else:
                    file_info['type'] = 'document'
                    file_info['emoji'] = '📄'
                    
            elif message.photo:
                file_info['name'] = f"photo_{message.id}.jpg"
                if message.photo.sizes:
                    file_info['size'] = message.photo.sizes[-1].size
                file_info['type'] = 'photo'
                file_info['emoji'] = '🖼️'
                
            elif message.video:
                file_info['name'] = f"video_{message.id}.mp4"
                file_info['size'] = message.video.size
                file_info['type'] = 'video'
                file_info['emoji'] = '🎬'
                
            elif message.audio:
                file_info['name'] = f"audio_{message.id}.mp3"
                file_info['size'] = message.audio.size
                file_info['type'] = 'audio'
                file_info['emoji'] = '🎵'
                
        except Exception as e:
            self.logger.error(f"Error extracting file info: {e}")
        
        return file_info
    
    async def cleanup_downloads(self, file_paths: list[str]) -> None:
        """
        Clean up downloaded files
        
        Args:
            file_paths: List of file paths to remove
        """
        for file_path in file_paths:
            safe_remove_file(file_path)
    
    def get_download_stats(self, results: list[tuple[Any, Optional[str]]]) -> dict:
        """
        Get download statistics
        
        Args:
            results: List of download results
            
        Returns:
            Dictionary with statistics
        """
        total = len(results)
        successful = sum(1 for _, path in results if path is not None)
        failed = total - successful
        
        return {
            'total': total,
            'successful': successful,
            'failed': failed,
            'success_rate': (successful / total * 100) if total > 0 else 0
        }