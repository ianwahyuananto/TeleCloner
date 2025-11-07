"""
Clone handlers for TeleCloner
Handles group/channel cloning operations with progress tracking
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

class CloneHandler(BaseHandler):
    """Handler for clone operations"""
    
    def __init__(self, bot, userbot):
        super().__init__(bot, userbot)
        self.download_service = DownloadService(userbot)
        self.upload_service = UploadService(bot)
        self.compression_service = CompressionService()
    
    async def handle_clone_command(self, event: NewMessage.Event) -> None:
        """Handle clone command"""
        if not await self.is_owner(event):
            return
        
        try:
            parts = event.raw_text.split()
            if len(parts) != 3:
                await self.send_error_message(
                    event,
                    "Format salah!\n\n"
                    "**Command:**\n"
                    "`/clone <source_chat_id> <dest_chat_id>`\n\n"
                    "**Example:**\n"
                    "`/clone -1001234567890 -1009876543210`\n"
                    "`/clone @sourcechannel @destchannel`"
                )
                return
            
            source_input = parts[1]
            dest_input = parts[2]
            
            # Resolve chat IDs
            source_chat = await self.resolve_chat_id(source_input)
            dest_chat = await self.resolve_chat_id(dest_input)
            
            if not source_chat or not dest_chat:
                await self.send_error_message(
                    event,
                    f"Invalid chat IDs: source={source_input}, dest={dest_input}"
                )
                return
            
            status_msg = await event.respond(
                "📋 **Clone Started**\n\n"
                "📊 Analyzing source chat...\n"
                "⏳ Please wait..."
            )
            
            await self._perform_clone(
                event, source_chat, dest_chat, status_msg
            )
            
        except ValueError as e:
            await self.send_error_message(event, f"Invalid parameters: {e}")
        except Exception as e:
            self.logger.error(f"Error in clone: {e}")
            await self.send_error_message(event, f"Error: {str(e)}")
    
    async def _perform_clone(
        self,
        event: NewMessage.Event,
        source_chat: int,
        dest_chat: int,
        status_msg
    ) -> None:
        """Perform the actual clone operation"""
        try:
            # Count messages
            await status_msg.edit(
                "📋 **Clone Progress**\n\n"
                "📊 Counting total messages...\n"
                "⏳ This may take a while..."
            )
            
            messages = await self.userbot.get_messages(source_chat, limit=None)
            total = len(messages)
            media_messages = [msg for msg in messages if msg.media]
            media_count = len(media_messages)
            
            await status_msg.edit(
                f"📋 **Clone Analysis Complete**\n\n"
                f"📊 **Statistics:**\n"
                f"• Total messages: {total}\n"
                f"• Media messages: {media_count}\n"
                f"• Text only: {total - media_count}\n\n"
                f"🚀 Starting clone process..."
            )
            
            await asyncio.sleep(2)
            
            success = 0
            failed = 0
            skipped = 0
            total_size = 0
            overall_start = time.time()
            
            for idx, msg in enumerate(messages, 1):
                try:
                    if not msg.media:
                        skipped += 1
                        continue
                    
                    # Get file info
                    file_info = self.download_service.get_file_info(msg)
                    file_name = file_info['name']
                    file_size = file_info['size']
                    file_type = get_file_type_label(file_name)
                    
                    # Update progress
                    elapsed = time.time() - overall_start
                    progress_percent = int((idx / total) * 100)
                    
                    # Download progress
                    last_download = [0]
                    async def download_progress(action: str, tracker: ProgressTracker):
                        nonlocal last_download
                        percent = tracker.get_progress_percent()
                        
                        if percent - last_download[0] >= 15:
                            last_download[0] = percent
                            
                            progress_text = (
                                f"📋 **Clone Progress**\n\n"
                                f"**Overall:** {self._get_progress_bar(progress_percent)}\n"
                                f"📊 {idx}/{total} messages | Media: {success + failed}/{media_count}\n"
                                f"✅ Success: {success} | ❌ Failed: {failed} | ⏭️ Skip: {skipped}\n"
                                f"📦 Data: {format_size(total_size)}\n"
                                f"⏱️ Time: {format_duration(elapsed)}\n\n"
                                f"**Current File #{idx}:**\n"
                                f"{file_type} | 💾 {format_size(file_size)}\n"
                                f"📝 {truncate_text(file_name, 35)}...\n\n"
                                f"**📥 Download:**\n"
                                f"{tracker.get_progress_text()}"
                            )
                            
                            await status_msg.edit(progress_text)
                    
                    file_path = await self.download_service.download_media(
                        msg, download_progress
                    )
                    
                    if not file_path:
                        failed += 1
                        continue
                    
                    # Get video info
                    video_info_text = ""
                    if file_info['type'] == 'video':
                        video_info_text = await self._get_video_info_text(file_path)
                    
                    # Compress if needed
                    compressed_path = None
                    if get_setting('compress_video') and file_info['type'] == 'video':
                        await status_msg.edit(
                            f"📋 **Clone Progress**\n\n"
                            f"**Overall:** {self._get_progress_bar(progress_percent)}\n"
                            f"📊 {idx}/{total} | Media: {success + failed}/{media_count}\n"
                            f"✅ {success} | ❌ {failed} | ⏭️ {skipped}\n\n"
                            f"**Current File:**\n"
                            f"🎬 {truncate_text(file_name, 35)}...\n"
                            f"💾 {format_size(file_size)}\n"
                            f"{video_info_text}\n\n"
                            f"🎬 **Compressing...**\n"
                            f"Quality: {get_setting('compression_quality', 'medium').upper()}"
                        )
                        
                        last_compress = [0]
                        async def compress_callback(percent: int):
                            nonlocal last_compress
                            if percent - last_compress[0] >= 10:
                                last_compress[0] = percent
                                
                                await status_msg.edit(
                                    f"📋 **Clone Progress**\n\n"
                                    f"**Overall:** {idx}/{total} | ✅ {success} | ❌ {failed}\n\n"
                                    f"🎬 **Compressing:**\n"
                                    f"{self._get_progress_bar(percent)}\n"
                                    f"Quality: {get_setting('compression_quality', 'medium').upper()}"
                                )
                        
                        compressed_path = await self.compression_service.compress_if_needed(
                            file_path, compress_callback
                        )
                    
                    final_path = compressed_path if compressed_path else file_path
                    final_size = self._get_file_size(final_path)
                    total_size += final_size
                    
                    # Prepare caption
                    caption = msg.text or ""
                    if compressed_path:
                        original_size = self._get_file_size(file_path)
                        reduction = ((original_size - final_size) / original_size) * 100
                        caption += f"\n\n🎬 Compressed: {reduction:.0f}% | {format_size(original_size)} → {format_size(final_size)}"
                    
                    if video_info_text:
                        caption += f"\n{video_info_text}"
                    
                    # Upload
                    upload_client = self.userbot if get_setting('use_userbot_upload') else self.bot
                    upload_method = "Userbot" if get_setting('use_userbot_upload') else "Bot"
                    
                    last_upload = [0]
                    async def upload_callback(action: str, tracker: ProgressTracker):
                        nonlocal last_upload
                        percent = tracker.get_progress_percent()
                        
                        if percent - last_upload[0] >= 15:
                            last_upload[0] = percent
                            
                            await status_msg.edit(
                                f"📋 **Clone Progress**\n\n"
                                f"**Overall:** {self._get_progress_bar(progress_percent)}\n"
                                f"📊 {idx}/{total} | Media: {success + failed}/{media_count}\n"
                                f"✅ {success} | ❌ {failed} | ⏭️ {skipped}\n"
                                f"📦 {format_size(total_size)}\n\n"
                                f"**Current File:**\n"
                                f"{file_type} | 💾 {format_size(final_size)}\n"
                                f"📝 {truncate_text(file_name, 35)}...\n\n"
                                f"**📤 Upload ({upload_method}):**\n"
                                f"{tracker.get_progress_text()}"
                            )
                    
                    result = await self.upload_service.upload_media(
                        upload_client,
                        dest_chat,
                        final_path,
                        caption,
                        progress_callback=upload_callback,
                        supports_streaming=True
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
                    self.logger.error(f"Error cloning message {idx}: {e}")
                    failed += 1
            
            # Final summary
            elapsed = time.time() - overall_start
            avg_speed = total_size / elapsed if elapsed > 0 else 0
            
            await status_msg.edit(
                f"✅ **Clone Complete!**\n\n"
                f"**📊 Final Summary:**\n"
                f"• Total messages: {total}\n"
                f"• Media processed: {media_count}\n"
                f"• Successful: {success}\n"
                f"• Failed: {failed}\n"
                f"• Skipped (no media): {skipped}\n\n"
                f"**📦 Data Transferred:**\n"
                f"• Total: {format_size(total_size)}\n"
                f"• Average speed: {format_size(avg_speed)}/s\n\n"
                f"**⏱️ Time:**\n"
                f"• Total: {format_duration(elapsed)}\n"
                f"• Per file: {format_duration(elapsed / success if success > 0 else 0)}"
            )
            
        except Exception as e:
            self.logger.error(f"Error in clone operation: {e}")
            await status_msg.edit(f"❌ Clone failed: {str(e)}")
    
    async def _get_video_info_text(self, file_path: str) -> str:
        """Get formatted video info text"""
        try:
            from ..video import get_video_info
            video_info = await get_video_info(file_path)
            
            if video_info:
                duration_str = format_duration(video_info['duration'])
                resolution_str = f"{video_info['width']}x{video_info['height']}"
                codec = video_info['codec']
                return f"⏱️ {duration_str} | 📐 {resolution_str} | 🎞️ {codec}"
            else:
                return ""
                
        except Exception as e:
            self.logger.error(f"Error getting video info: {e}")
            return ""
    
    def _get_progress_bar(self, percent: int, length: int = 20) -> str:
        """Generate progress bar visual"""
        filled = int(length * percent / 100)
        bar = '█' * filled + '░' * (length - filled)
        return f"[{bar}] {percent}%"
    
    def _get_file_size(self, file_path: str) -> int:
        """Get file size safely"""
        try:
            import os
            return os.path.getsize(file_path)
        except:
            return 0
    
    async def get_chat_messages(
        self,
        chat_id: int,
        limit: Optional[int] = None
    ) -> List[Message]:
        """Get messages from chat with error handling"""
        try:
            return await self.userbot.get_messages(chat_id, limit=limit)
        except Exception as e:
            self.logger.error(f"Error getting messages from {chat_id}: {e}")
            return []