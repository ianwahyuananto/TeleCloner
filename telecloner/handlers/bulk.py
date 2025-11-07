"""
Bulk download handlers for TeleCloner
Handles bulk download operations with progress tracking
"""

import time
import asyncio
import logging
from typing import Optional, List

from telethon.events import NewMessage
from telethon.tl.types import Message

from .base import BaseHandler
from ..services import DownloadService, UploadService, CompressionService
from ..progress import ProgressTracker
from ..utils import (
    format_size, format_duration, truncate_text, 
    get_file_type_label, get_file_type_emoji
)
from ..database import get_setting

logger = logging.getLogger(__name__)

class BulkHandler(BaseHandler):
    """Handler for bulk download operations"""
    
    def __init__(self, bot, userbot):
        super().__init__(bot, userbot)
        self.download_service = DownloadService(userbot)
        self.upload_service = UploadService(bot)
        self.compression_service = CompressionService()
    
    async def handle_bulk_command(self, event: NewMessage.Event) -> None:
        """Handle bulk download command"""
        if not await self.is_owner(event):
            return
        
        try:
            parts = event.raw_text.split()
            if len(parts) < 3:
                await self.send_error_message(
                    event,
                    "Format salah!\n\n"
                    "**Range:** `/bulk <chat_id> <start_id> <end_id>`\n"
                    "**Latest:** `/bulk <chat_id> <limit>`\n"
                    "**Example:** `/bulk -1001234567890 50`"
                )
                return
            
            chat_input = parts[1]
            
            # Resolve chat_id
            chat_id = await self.resolve_chat_id(chat_input)
            if not chat_id:
                await self.send_error_message(event, f"Invalid chat: {chat_input}")
                return
            
            # Determine mode and get messages
            if len(parts) == 3:
                # Latest mode
                limit = int(parts[2])
                messages = await self.userbot.get_messages(chat_id, limit=limit)
                mode = "latest"
            else:
                # Range mode
                start_id = int(parts[2])
                end_id = int(parts[3])
                messages = []
                for msg_id in range(start_id, end_id + 1):
                    try:
                        msg = await self.userbot.get_messages(chat_id, ids=msg_id)
                        if msg:
                            messages.append(msg)
                    except:
                        pass
                mode = "range"
            
            # Filter only media messages
            media_messages = [msg for msg in messages if msg.media]
            total = len(media_messages)
            
            if total == 0:
                await self.send_error_message(event, "No media messages found!")
                return
            
            status_msg = await event.respond(
                f"📦 **Bulk Download Started**\n\n"
                f"Mode: {mode.upper()}\n"
                f"Total media: {total}\n"
                f"Preparing..."
            )
            
            await self._process_bulk_download(
                event, media_messages, status_msg, mode
            )
            
        except ValueError as e:
            await self.send_error_message(event, f"Invalid parameters: {e}")
        except Exception as e:
            self.logger.error(f"Error in bulk download: {e}")
            await self.send_error_message(event, f"Error: {str(e)}")
    
    async def _process_bulk_download(
        self,
        event: NewMessage.Event,
        media_messages: List[Message],
        status_msg,
        mode: str
    ) -> None:
        """Process bulk download with progress tracking"""
        success = 0
        failed = 0
        total_size = 0
        overall_start = time.time()
        
        for idx, msg in enumerate(media_messages, 1):
            try:
                # Get file info
                file_info = self.download_service.get_file_info(msg)
                file_name = file_info['name']
                file_size = file_info['size']
                file_type = get_file_type_label(file_name)
                
                # Progress callback
                last_percent = [0]
                async def progress_callback(action: str, tracker: ProgressTracker):
                    nonlocal last_percent
                    percent = tracker.get_progress_percent()
                    
                    if percent - last_percent[0] >= 10 or (percent == 100 and last_percent[0] != 100):
                        last_percent[0] = percent
                        
                        elapsed = time.time() - overall_start
                        
                        progress_text = (
                            f"📦 **Bulk Download Progress**\n\n"
                            f"**Overall:** {idx}/{len(media_messages)} files\n"
                            f"✅ Success: {success} | ❌ Failed: {failed}\n"
                            f"📊 Data: {format_size(total_size)}\n"
                            f"⏱️ Time: {format_duration(elapsed)}\n\n"
                            f"**Current File #{idx}:**\n"
                            f"{file_type} | {format_size(file_size)}\n"
                            f"📝 {truncate_text(file_name, 30)}...\n\n"
                            f"**Download Progress:**\n"
                            f"{tracker.get_progress_text()}"
                        )
                        
                        await status_msg.edit(progress_text)
                
                # Download
                file_path = await self.download_service.download_media(
                    msg, progress_callback
                )
                
                if not file_path:
                    failed += 1
                    continue
                
                # Process video
                compressed_path = None
                if get_setting('compress_video') and file_info['type'] == 'video':
                    video_info_text = await self._get_video_info_text(file_path)
                    
                    await status_msg.edit(
                        f"📦 **Bulk Download Progress**\n\n"
                        f"**Overall:** {idx}/{len(media_messages)} files\n"
                        f"✅ Success: {success} | ❌ Failed: {failed}\n\n"
                        f"**Current File:**\n"
                        f"🎬 Video | {format_size(file_size)}\n"
                        f"{video_info_text}\n\n"
                        f"🎬 Compressing video...\n"
                        f"Quality: {get_setting('compression_quality', 'medium').upper()}"
                    )
                    
                    last_compress = [0]
                    async def compress_callback(percent: int):
                        nonlocal last_compress
                        if percent - last_compress[0] >= 10:
                            last_compress[0] = percent
                            await status_msg.edit(
                                f"📦 **Bulk Download Progress**\n\n"
                                f"**Overall:** {idx}/{len(media_messages)} files\n"
                                f"✅ Success: {success} | ❌ Failed: {failed}\n\n"
                                f"🎬 Compressing... {percent}%"
                            )
                    
                    compressed_path = await self.compression_service.compress_if_needed(
                        file_path, compress_callback
                    )
                
                final_path = compressed_path if compressed_path else file_path
                final_size = self._get_file_size(final_path)
                total_size += final_size
                
                # Prepare caption
                caption = f"📦 Bulk #{idx}/{len(media_messages)}\n"
                caption += f"📝 {file_name}\n"
                caption += f"📊 {format_size(final_size)}"
                
                if compressed_path:
                    original_size = self._get_file_size(file_path)
                    reduction = ((original_size - final_size) / original_size) * 100
                    caption += f" (↓{reduction:.0f}%)"
                
                if msg.text:
                    caption += f"\n💬 {truncate_text(msg.text, 100)}"
                
                # Upload
                upload_client = self.get_upload_client(final_size)
                
                last_upload = [0]
                async def upload_callback(action: str, tracker: ProgressTracker):
                    nonlocal last_upload
                    percent = tracker.get_progress_percent()
                    
                    if percent - last_upload[0] >= 10:
                        last_upload[0] = percent
                        
                        await status_msg.edit(
                            f"📦 **Bulk Download Progress**\n\n"
                            f"**Overall:** {idx}/{len(media_messages)} files\n"
                            f"✅ Success: {success} | ❌ Failed: {failed}\n\n"
                            f"**Upload Progress:**\n"
                            f"{tracker.get_progress_text()}"
                        )
                
                result = await self.upload_service.upload_media(
                    upload_client,
                    event.chat_id,
                    final_path,
                    caption,
                    progress_callback=upload_callback
                )
                
                if result:
                    success += 1
                else:
                    failed += 1
                
                # Cleanup
                if get_setting('auto_delete_after_upload'):
                    from ..utils import safe_remove_file
                    safe_remove_file(file_path)
                    if compressed_path:
                        safe_remove_file(compressed_path)
                
                await asyncio.sleep(1)
                
            except Exception as e:
                self.logger.error(f"Error bulk download #{idx}: {e}")
                failed += 1
        
        # Final summary
        elapsed = time.time() - overall_start
        avg_speed = total_size / elapsed if elapsed > 0 else 0
        
        await status_msg.edit(
            f"✅ **Bulk Download Complete!**\n\n"
            f"**Summary:**\n"
            f"📦 Total: {len(media_messages)}\n"
            f"✅ Success: {success}\n"
            f"❌ Failed: {failed}\n"
            f"📊 Data: {format_size(total_size)}\n"
            f"⏱️ Time: {format_duration(elapsed)}\n"
            f"⚡ Avg Speed: {format_size(avg_speed)}/s"
        )
    
    async def _get_video_info_text(self, file_path: str) -> str:
        """Get formatted video info text"""
        try:
            from ..video import get_video_info
            video_info = await get_video_info(file_path)
            
            if video_info:
                duration_str = format_duration(video_info['duration'])
                resolution_str = f"{video_info['width']}x{video_info['height']}"
                return f"⏱️ {duration_str} | 📐 {resolution_str}"
            else:
                return ""
                
        except Exception as e:
            self.logger.error(f"Error getting video info: {e}")
            return ""
    
    def _get_file_size(self, file_path: str) -> int:
        """Get file size safely"""
        try:
            import os
            return os.path.getsize(file_path)
        except:
            return 0
    
    async def get_media_messages(
        self,
        chat_id: int,
        limit: Optional[int] = None,
        start_id: Optional[int] = None,
        end_id: Optional[int] = None
    ) -> List[Message]:
        """Get media messages from chat"""
        try:
            if limit:
                # Latest mode
                messages = await self.userbot.get_messages(chat_id, limit=limit)
            elif start_id and end_id:
                # Range mode
                messages = []
                for msg_id in range(start_id, end_id + 1):
                    try:
                        msg = await self.userbot.get_messages(chat_id, ids=msg_id)
                        if msg:
                            messages.append(msg)
                    except:
                        pass
                return messages
            else:
                # Default to latest 100
                messages = await self.userbot.get_messages(chat_id, limit=100)
            
            # Filter only media messages
            return [msg for msg in messages if msg.media]
            
        except Exception as e:
            self.logger.error(f"Error getting media messages: {e}")
            return []