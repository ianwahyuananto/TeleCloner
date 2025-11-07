"""
Download handlers for TeleCloner
Handles link downloads and auto-save functionality
"""

import re
import time
import asyncio
import logging
from typing import Optional, List, Tuple

from telethon.events import NewMessage, CallbackQuery
from telethon.tl.types import Message

from .base import BaseHandler
from ..services import DownloadService, UploadService, CompressionService
from ..progress import ProgressTracker, MultiProgressTracker
from ..utils import (
    parse_telegram_link, format_size, format_duration, 
    truncate_text, get_file_type_emoji
)
from ..database import get_setting

logger = logging.getLogger(__name__)

class DownloadHandler(BaseHandler):
    """Handler for download-related operations"""
    
    def __init__(self, bot, userbot):
        super().__init__(bot, userbot)
        self.download_service = DownloadService(userbot)
        self.upload_service = UploadService(bot)
        self.compression_service = CompressionService()
    
    async def handle_link_download(self, event: NewMessage.Event) -> None:
        """Handle Telegram link downloads"""
        if not await self.is_owner(event):
            return
        
        links = re.findall(r'https?://t\.me/(?:c/)?(?:[\w-]+/)?\d+', event.raw_text)
        
        if not links:
            return
        
        total_links = len(links)
        status_msg = await event.respond(
            f"🔥 **Download Started**\n\n"
            f"📋 Total links: {total_links}\n"
            f"⏳ Initializing..."
        )
        
        success = 0
        failed = 0
        total_size = 0
        overall_start = time.time()
        
        for idx, link in enumerate(links, 1):
            try:
                link_info = parse_telegram_link(link)
                if not link_info:
                    failed += 1
                    continue
                
                username_or_id, msg_id = link_info
                
                # Resolve chat_id
                chat_id = await self.resolve_chat_id(username_or_id)
                if not chat_id:
                    failed += 1
                    continue
                
                # Download with rich progress
                last_percent = [0]
                async def download_progress_callback(action: str, tracker: ProgressTracker):
                    nonlocal last_percent
                    percent = tracker.get_progress_percent()
                    
                    if percent - last_percent[0] >= 10 or percent == 100:
                        last_percent[0] = percent
                        
                        elapsed = time.time() - overall_start
                        
                        progress_text = (
                            f"🔥 **Download Progress**\n\n"
                            f"**Overall:** {idx}/{total_links} links\n"
                            f"✅ Success: {success} | ❌ Failed: {failed}\n"
                            f"📊 Total: {format_size(total_size)}\n"
                            f"⏱️ Elapsed: {format_duration(elapsed)}\n\n"
                            f"**Current File #{idx}:**\n"
                            f"Downloading from {link}...\n\n"
                            f"**📥 Download:**\n"
                            f"{tracker.get_progress_text()}"
                        )
                        
                        await status_msg.edit(progress_text)
                
                message, file_path = await self.download_service.download_from_link(
                    chat_id, msg_id, download_progress_callback
                )
                
                if not file_path:
                    failed += 1
                    continue
                
                # Get file info
                file_info = self.download_service.get_file_info(message)
                file_name = file_info['name']
                file_size = file_info['size']
                file_type = file_info['emoji']
                
                # Get video info if applicable
                video_info_text = ""
                if file_info['type'] == 'video':
                    from ..video import get_video_info
                    video_info = await get_video_info(file_path)
                    if video_info:
                        video_duration = format_duration(video_info['duration'])
                        video_resolution = f"{video_info['width']}x{video_info['height']}"
                        video_info_text = f"⏱️ {video_duration} | 📐 {video_resolution}"
                
                # Compress if video
                compressed_path = None
                if get_setting('compress_video') and file_info['type'] == 'video':
                    await status_msg.edit(
                        f"🔥 **Download Progress**\n\n"
                        f"**Overall:** {idx}/{total_links} links\n"
                        f"✅ Success: {success} | ❌ Failed: {failed}\n\n"
                        f"**Current File:**\n"
                        f"{file_type} {file_name[:30]}...\n"
                        f"💾 {format_size(file_size)}\n"
                        f"{video_info_text}\n\n"
                        f"🎬 **Compressing...**\n"
                        f"Quality: {get_setting('compression_quality', 'medium').upper()}"
                    )
                    
                    last_compress = [0]
                    async def compress_progress_callback(percent: int):
                        nonlocal last_compress
                        if percent - last_compress[0] >= 5:
                            last_compress[0] = percent
                            
                            await status_msg.edit(
                                f"🔥 **Download Progress**\n\n"
                                f"**Overall:** {idx}/{total_links} links\n"
                                f"✅ Success: {success} | ❌ Failed: {failed}\n\n"
                                f"**Current File:**\n"
                                f"{file_type} {file_name[:30]}...\n"
                                f"{video_info_text}\n\n"
                                f"🎬 **Compressing:**\n"
                                f"{'█' * (percent // 10)}{'░' * (10 - percent // 10)} {percent}%\n"
                                f"Quality: {get_setting('compression_quality', 'medium').upper()}"
                            )
                    
                    compressed_path = await self.compression_service.compress_if_needed(
                        file_path, compress_progress_callback
                    )
                
                final_path = compressed_path if compressed_path else file_path
                final_size = self._get_file_size(final_path)
                total_size += final_size
                
                # Prepare caption
                caption = f"🔥 From: {link}\n"
                caption += f"📄 {file_name}\n"
                caption += f"💾 {format_size(final_size)}"
                
                if compressed_path:
                    original_size = self._get_file_size(file_path)
                    reduction = ((original_size - final_size) / original_size) * 100
                    caption += f" (↓{reduction:.0f}%)"
                
                if message.text:
                    caption += f"\n💬 {truncate_text(message.text, 150)}"
                
                if video_info_text:
                    caption += f"\n{video_info_text}"
                
                # Upload
                upload_client = self.get_upload_client(final_size)
                upload_method = self.get_upload_method(final_size)
                
                last_upload = [0]
                async def upload_progress_callback(action: str, tracker: ProgressTracker):
                    nonlocal last_upload
                    percent = tracker.get_progress_percent()
                    
                    if percent - last_upload[0] >= 10:
                        last_upload[0] = percent
                        
                        await status_msg.edit(
                            f"🔥 **Download Progress**\n\n"
                            f"**Overall:** {idx}/{total_links} links\n"
                            f"✅ Success: {success} | ❌ Failed: {failed}\n\n"
                            f"**Current File:**\n"
                            f"{file_type} {file_name[:30]}...\n"
                            f"💾 {format_size(final_size)}\n"
                            f"{video_info_text}\n\n"
                            f"**📤 Upload ({upload_method}):**\n"
                            f"{tracker.get_progress_text()}"
                        )
                
                result = await self.upload_service.upload_media(
                    upload_client,
                    event.chat_id,
                    final_path,
                    caption,
                    progress_callback=upload_progress_callback,
                    supports_streaming=True
                )
                
                if result:
                    success += 1
                else:
                    # Fallback
                    if upload_client == self.bot:
                        fallback_result = await self.upload_service.upload_media(
                            self.userbot,
                            event.chat_id,
                            final_path,
                            caption + "\n⚠️ Fallback: Userbot",
                            progress_callback=upload_progress_callback
                        )
                        if fallback_result:
                            success += 1
                        else:
                            failed += 1
                    else:
                        failed += 1
                
                # Cleanup
                if get_setting('auto_delete_after_upload'):
                    from ..utils import safe_remove_file
                    safe_remove_file(file_path)
                    if compressed_path:
                        safe_remove_file(compressed_path)
                
                if total_links > 1:
                    await asyncio.sleep(2)
                
            except Exception as e:
                self.logger.error(f"Error processing link {link}: {e}")
                failed += 1
        
        # Final summary
        elapsed = time.time() - overall_start
        avg_speed = total_size / elapsed if elapsed > 0 else 0
        
        await status_msg.edit(
            f"✅ **Download Complete!**\n\n"
            f"**Summary:**\n"
            f"📋 Total: {total_links}\n"
            f"✅ Success: {success}\n"
            f"❌ Failed: {failed}\n"
            f"📊 Data: {format_size(total_size)}\n"
            f"⏱️ Time: {format_duration(elapsed)}\n"
            f"⚡ Avg Speed: {format_size(avg_speed)}/s"
        )
    
    async def handle_auto_save(self, event: NewMessage.Event) -> None:
        """Handle auto-save from userbot"""
        from ..database import get_auto_save_chats
        
        if event.chat_id not in get_auto_save_chats():
            return
        
        message = event.message
        if not message.media:
            return
        
        try:
            file_path = await self.download_service.download_media(message)
            
            if file_path:
                chat = await event.get_chat()
                caption = f"📥 Auto-saved from: {getattr(chat, 'title', 'Private')}\n"
                if message.text:
                    caption += f"💬 {message.text}"
                
                upload_client = self.get_upload_client(self._get_file_size(file_path))
                
                result = await self.upload_service.upload_media(
                    upload_client,
                    event.chat_id,
                    caption,
                    supports_streaming=True
                )
                
                if get_setting('auto_delete_after_upload'):
                    from ..utils import safe_remove_file
                    safe_remove_file(file_path)
        
        except Exception as e:
            self.logger.error(f"Error auto-save: {e}")
    
    def _get_file_size(self, file_path: str) -> int:
        """Get file size safely"""
        try:
            import os
            return os.path.getsize(file_path)
        except:
            return 0
    
    async def download_multiple_links(
        self,
        links: List[str],
        progress_callback: Optional[callable] = None
    ) -> List[Tuple[str, Optional[str]]]:
        """Download multiple links and return results"""
        results = []
        
        for link in links:
            link_info = parse_telegram_link(link)
            if not link_info:
                results.append((link, None))
                continue
            
            username_or_id, msg_id = link_info
            chat_id = await self.resolve_chat_id(username_or_id)
            
            if chat_id:
                message, file_path = await self.download_service.download_from_link(
                    chat_id, msg_id
                )
                results.append((link, file_path))
            else:
                results.append((link, None))
        
        return results