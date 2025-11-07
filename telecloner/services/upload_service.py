"""
Upload service for TeleCloner
Handles media upload with progress tracking and fallback logic
"""

import os
import asyncio
import logging
import subprocess
import json
from typing import Optional, Callable, Any, Dict

from telethon import TelegramClient
from telethon.errors import FloodWaitError
from telethon.tl.types import DocumentAttributeVideo, Message

from ..progress import ProgressTracker
from ..utils import is_video_file, safe_remove_file
from ..video import extract_video_thumbnail, get_video_info

logger = logging.getLogger(__name__)

class UploadService:
    """Service for uploading media files"""
    
    def __init__(self, client: TelegramClient):
        """
        Initialize upload service
        
        Args:
            client: Telegram client instance
        """
        self.client = client
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
    
    async def upload_media(
        self,
        chat_id: int,
        file_path: str,
        caption: str = "",
        force_document: bool = False,
        progress_callback: Optional[Callable[[str, ProgressTracker], None]] = None,
        supports_streaming: bool = False
    ) -> Optional[Message]:
        """
        Upload media dengan progress tracking yang kaya
        
        Args:
            chat_id: Target chat ID
            file_path: Path to file to upload
            caption: Caption for the uploaded file
            force_document: Force upload as document
            progress_callback: Callback for progress updates
            supports_streaming: Enable streaming for videos
            
        Returns:
            Uploaded message or None if failed
        """
        try:
            tracker = ProgressTracker()
            
            async def upload_progress(current: int, total: int):
                tracker.update_upload(current, total)
                if progress_callback:
                    await progress_callback('upload', tracker)
            
            # Prepare video attributes if it's a video file
            video_attrs = None
            thumb_path = None
            
            if is_video_file(file_path) and not force_document:
                video_attrs, thumb_path = await self._prepare_video_attributes(file_path)
            
            # Determine upload method
            if is_video_file(file_path) and not force_document:
                result = await self._upload_video(
                    chat_id, file_path, caption, video_attrs, thumb_path,
                    upload_progress, supports_streaming
                )
            else:
                result = await self._upload_document(
                    chat_id, file_path, caption, upload_progress
                )
            
            # Cleanup thumbnail
            if thumb_path and os.path.exists(thumb_path):
                safe_remove_file(thumb_path)
            
            return result
            
        except FloodWaitError as e:
            self.logger.warning(f"FloodWait upload: {e.seconds}s")
            await asyncio.sleep(e.seconds)
            return await self.upload_media(
                chat_id, file_path, caption, force_document, 
                progress_callback, supports_streaming
            )
        except Exception as e:
            self.logger.error(f"Error upload: {e}")
            return None
    
    async def _upload_video(
        self,
        chat_id: int,
        file_path: str,
        caption: str,
        video_attrs: Optional[list],
        thumb_path: Optional[str],
        progress_callback: Callable,
        supports_streaming: bool
    ) -> Optional[Message]:
        """
        Upload video file
        
        Args:
            chat_id: Target chat ID
            file_path: Path to video file
            caption: Caption for the video
            video_attrs: Video attributes
            thumb_path: Thumbnail path
            progress_callback: Progress callback
            supports_streaming: Enable streaming
            
        Returns:
            Uploaded message or None if failed
        """
        try:
            msg = await self.client.send_file(
                chat_id, file_path,
                caption=caption,
                supports_streaming=supports_streaming,
                force_document=False,
                video_note=False,
                attributes=video_attrs,
                thumb=thumb_path,
                progress_callback=progress_callback,
                part_size_kb=512,
                file_size=os.path.getsize(file_path)
            )
            
            self.logger.info(f"Video uploaded successfully: {file_path}")
            return msg
            
        except Exception as e:
            self.logger.warning(f"Video upload failed, retrying as document: {e}")
            
            # Fallback to document upload
            return await self._upload_document(
                chat_id, file_path, 
                caption + "\n⚠️ Uploaded as document", 
                progress_callback
            )
    
    async def _upload_document(
        self,
        chat_id: int,
        file_path: str,
        caption: str,
        progress_callback: Callable
    ) -> Optional[Message]:
        """
        Upload document file
        
        Args:
            chat_id: Target chat ID
            file_path: Path to document file
            caption: Caption for the document
            progress_callback: Progress callback
            
        Returns:
            Uploaded message or None if failed
        """
        try:
            msg = await self.client.send_file(
                chat_id, file_path,
                caption=caption,
                force_document=True,
                progress_callback=progress_callback,
                part_size_kb=512
            )
            
            self.logger.info(f"Document uploaded successfully: {file_path}")
            return msg
            
        except Exception as e:
            self.logger.error(f"Document upload failed: {e}")
            raise e
    
    async def _prepare_video_attributes(
        self, file_path: str
    ) -> tuple[Optional[list], Optional[str]]:
        """
        Prepare video attributes and thumbnail
        
        Args:
            file_path: Path to video file
            
        Returns:
            Tuple of (video_attributes, thumbnail_path)
        """
        try:
            # Get video info using FFmpeg
            video_info = await get_video_info(file_path)
            
            if not video_info:
                self.logger.warning("Could not get video info")
                return None, None
            
            # Create video attributes
            duration = int(video_info['duration'])
            width = video_info['width']
            height = video_info['height']
            
            video_attrs = [
                DocumentAttributeVideo(
                    duration=duration,
                    w=width,
                    h=height,
                    supports_streaming=True
                )
            ]
            
            # Extract thumbnail
            thumb_path = await extract_video_thumbnail(file_path)
            
            return video_attrs, thumb_path
            
        except Exception as e:
            self.logger.warning(f"Could not prepare video attributes: {e}")
            return None, None
    
    async def upload_with_fallback(
        self,
        primary_client: TelegramClient,
        fallback_client: TelegramClient,
        chat_id: int,
        file_path: str,
        caption: str = "",
        force_document: bool = False,
        progress_callback: Optional[Callable[[str, ProgressTracker], None]] = None
    ) -> Optional[Message]:
        """
        Upload with fallback client
        
        Args:
            primary_client: Primary upload client
            fallback_client: Fallback upload client
            chat_id: Target chat ID
            file_path: Path to file
            caption: Caption for the file
            force_document: Force upload as document
            progress_callback: Progress callback
            
        Returns:
            Uploaded message or None if failed
        """
        # Try primary client first
        primary_service = UploadService(primary_client)
        result = await primary_service.upload_media(
            chat_id, file_path, caption, force_document, progress_callback
        )
        
        if result:
            return result
        
        # Fallback to secondary client
        self.logger.info("Primary client failed, trying fallback client")
        fallback_service = UploadService(fallback_client)
        fallback_caption = caption + "\n⚠️ Uploaded with fallback client"
        
        return await fallback_service.upload_media(
            chat_id, file_path, fallback_caption, force_document, progress_callback
        )
    
    async def upload_multiple(
        self,
        uploads: list[tuple[int, str, str]],
        progress_callback: Optional[Callable[[int, int, ProgressTracker], None]] = None
    ) -> list[tuple[int, Optional[Message]]]:
        """
        Upload multiple files
        
        Args:
            uploads: List of (chat_id, file_path, caption) tuples
            progress_callback: Callback for overall progress
            
        Returns:
            List of tuples (index, uploaded_message or None)
        """
        results = []
        total = len(uploads)
        
        for idx, (chat_id, file_path, caption) in enumerate(uploads, 1):
            try:
                # Progress callback for individual file
                async def file_progress(action: str, tracker: ProgressTracker):
                    if progress_callback:
                        await progress_callback(idx, total, tracker)
                
                result = await self.upload_media(
                    chat_id, file_path, caption, progress_callback=file_progress
                )
                results.append((idx, result))
                
                # Small delay between uploads
                await asyncio.sleep(1)
                
            except Exception as e:
                self.logger.error(f"Error uploading file {idx}: {e}")
                results.append((idx, None))
        
        return results
    
    def get_upload_stats(self, results: list[tuple[int, Optional[Message]]]) -> Dict[str, Any]:
        """
        Get upload statistics
        
        Args:
            results: List of upload results
            
        Returns:
            Dictionary with statistics
        """
        total = len(results)
        successful = sum(1 for _, msg in results if msg is not None)
        failed = total - successful
        
        return {
            'total': total,
            'successful': successful,
            'failed': failed,
            'success_rate': (successful / total * 100) if total > 0 else 0
        }
    
    async def cleanup_uploads(self, file_paths: list[str]) -> None:
        """
        Clean up uploaded files
        
        Args:
            file_paths: List of file paths to remove
        """
        for file_path in file_paths:
            safe_remove_file(file_path)