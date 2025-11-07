"""
Compression service for TeleCloner
Handles video compression with progress tracking and settings management
"""

import os
import logging
from typing import Optional, Callable, Dict, Any

from ..database import get_setting
from ..progress import ProgressTracker
from ..utils import is_video_file, get_file_size_mb, safe_remove_file
from ..video import compress_video, verify_video_integrity, get_video_info

logger = logging.getLogger(__name__)

class CompressionService:
    """Service for video compression operations"""
    
    def __init__(self):
        """Initialize compression service"""
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
    
    async def compress_if_needed(
        self,
        file_path: str,
        progress_callback: Optional[Callable[[int], None]] = None,
        custom_quality: Optional[str] = None
    ) -> Optional[str]:
        """
        Compress video if needed based on settings
        
        Args:
            file_path: Path to video file
            progress_callback: Callback for compression progress
            custom_quality: Custom quality setting (overrides settings)
            
        Returns:
            Path to compressed file or original path if no compression
        """
        if not is_video_file(file_path):
            self.logger.debug(f"File is not a video: {file_path}")
            return file_path
        
        if not self._should_compress(file_path):
            self.logger.info(f"Skipping compression for: {file_path}")
            return file_path
        
        quality = custom_quality or get_setting('compression_quality', 'medium')
        
        try:
            self.logger.info(f"Compressing video with {quality} quality: {file_path}")
            
            compressed_path = await compress_video(file_path, quality, progress_callback)
            
            if compressed_path:
                # Verify compressed video
                if await verify_video_integrity(compressed_path):
                    original_size = get_file_size_mb(file_path)
                    compressed_size = get_file_size_mb(compressed_path)
                    reduction = ((original_size - compressed_size) / original_size) * 100
                    
                    self.logger.info(
                        f"Compression successful: {original_size:.2f}MB → {compressed_size:.2f}MB "
                        f"({reduction:.1f}% reduction)"
                    )
                    
                    return compressed_path
                else:
                    self.logger.error("Compressed video verification failed")
                    safe_remove_file(compressed_path)
                    return file_path
            else:
                self.logger.warning("Compression failed, using original file")
                return file_path
                
        except Exception as e:
            self.logger.error(f"Error during compression: {e}")
            return file_path
    
    def _should_compress(self, file_path: str) -> bool:
        """
        Check if video should be compressed based on settings
        
        Args:
            file_path: Path to video file
            
        Returns:
            True if should compress, False otherwise
        """
        # Check if compression is enabled
        if not get_setting('compress_video', True):
            return False
        
        # Check file size
        file_size_mb = get_file_size_mb(file_path)
        min_size = get_setting('min_size_for_compression', 10)
        
        return file_size_mb >= min_size
    
    async def compress_with_verification(
        self,
        file_path: str,
        quality: str = 'medium',
        progress_callback: Optional[Callable[[int], None]] = None
    ) -> Optional[str]:
        """
        Compress video with verification and fallback
        
        Args:
            file_path: Path to video file
            quality: Compression quality
            progress_callback: Callback for compression progress
            
        Returns:
            Path to compressed file or None if failed
        """
        try:
            # First attempt
            compressed_path = await compress_video(file_path, quality, progress_callback)
            
            if compressed_path and await verify_video_integrity(compressed_path):
                return compressed_path
            
            # If first attempt failed, try with different settings
            self.logger.warning("First compression attempt failed, trying with different settings")
            
            # Try with lower quality
            fallback_quality = 'low' if quality != 'low' else 'medium'
            compressed_path = await compress_video(file_path, fallback_quality, progress_callback)
            
            if compressed_path and await verify_video_integrity(compressed_path):
                self.logger.info(f"Fallback compression successful with {fallback_quality} quality")
                return compressed_path
            
            # All attempts failed
            self.logger.error("All compression attempts failed")
            if compressed_path:
                safe_remove_file(compressed_path)
            return None
            
        except Exception as e:
            self.logger.error(f"Error in compress_with_verification: {e}")
            return None
    
    async def batch_compress(
        self,
        file_paths: list[str],
        progress_callback: Optional[Callable[[int, int, int], None]] = None
    ) -> list[tuple[str, Optional[str]]]:
        """
        Compress multiple videos
        
        Args:
            file_paths: List of video file paths
            progress_callback: Callback for overall progress (current, total, percent)
            
        Returns:
            List of tuples (original_path, compressed_path or None)
        """
        results = []
        total = len(file_paths)
        
        for idx, file_path in enumerate(file_paths, 1):
            try:
                # Progress callback for individual file
                async def file_progress(percent: int):
                    if progress_callback:
                        await progress_callback(idx, total, percent)
                
                compressed_path = await self.compress_if_needed(file_path, file_progress)
                
                if compressed_path != file_path:
                    results.append((file_path, compressed_path))
                else:
                    results.append((file_path, None))  # No compression needed
                    
            except Exception as e:
                self.logger.error(f"Error compressing file {idx}: {e}")
                results.append((file_path, None))
        
        return results
    
    def get_compression_stats(
        self,
        results: list[tuple[str, Optional[str]]]
    ) -> Dict[str, Any]:
        """
        Get compression statistics
        
        Args:
            results: List of compression results
            
        Returns:
            Dictionary with statistics
        """
        total = len(results)
        compressed = sum(1 for _, comp in results if comp is not None)
        skipped = total - compressed
        
        total_original_size = 0
        total_compressed_size = 0
        
        for original, compressed in results:
            if compressed:
                total_original_size += get_file_size_mb(original)
                total_compressed_size += get_file_size_mb(compressed)
        
        if total_original_size > 0:
            total_reduction = ((total_original_size - total_compressed_size) / total_original_size) * 100
        else:
            total_reduction = 0
        
        return {
            'total': total,
            'compressed': compressed,
            'skipped': skipped,
            'original_size_mb': total_original_size,
            'compressed_size_mb': total_compressed_size,
            'total_reduction_percent': total_reduction,
            'compression_rate': (compressed / total * 100) if total > 0 else 0
        }
    
    async def cleanup_compressed_files(
        self,
        compression_results: list[tuple[str, Optional[str]]],
        keep_original: bool = False
    ) -> None:
        """
        Clean up files after compression
        
        Args:
            compression_results: List of compression results
            keep_original: Whether to keep original files
        """
        for original, compressed in compression_results:
            try:
                if compressed and os.path.exists(compressed):
                    if not keep_original and os.path.exists(original):
                        safe_remove_file(original)
                    # Keep compressed file
                
                elif not compressed and os.path.exists(original):
                    # No compression, keep original
                    pass
                    
            except Exception as e:
                self.logger.error(f"Error cleaning up files: {e}")
    
    def get_quality_info(self, quality: str) -> Dict[str, str]:
        """
        Get information about compression quality settings
        
        Args:
            quality: Quality setting ('low', 'medium', 'high')
            
        Returns:
            Dictionary with quality information
        """
        quality_info = {
            'low': {
                'name': 'Low Quality',
                'description': 'Smallest file size, fastest compression',
                'crf': '28',
                'preset': 'ultrafast',
                'scale': '640x480',
                'audio_bitrate': '64k'
            },
            'medium': {
                'name': 'Medium Quality',
                'description': 'Balanced quality and size',
                'crf': '23',
                'preset': 'veryfast',
                'scale': '1280x720',
                'audio_bitrate': '96k'
            },
            'high': {
                'name': 'High Quality',
                'description': 'Best quality, larger file size',
                'crf': '20',
                'preset': 'fast',
                'scale': '1920x1080',
                'audio_bitrate': '128k'
            }
        }
        
        return quality_info.get(quality, quality_info['medium'])
    
    async def estimate_compression_time(self, file_path: str) -> float:
        """
        Estimate compression time based on file properties
        
        Args:
            file_path: Path to video file
            
        Returns:
            Estimated compression time in seconds
        """
        try:
            video_info = await get_video_info(file_path)
            if not video_info:
                return 0
            
            duration = video_info['duration']
            resolution = video_info['width'] * video_info['height']
            file_size_mb = get_file_size_mb(file_path)
            
            # Simple estimation based on duration, resolution, and file size
            # This is a rough estimate and may not be accurate
            base_time = duration * 0.1  # 10% of duration as base
            resolution_factor = resolution / (1920 * 1080)  # Normalize to 1080p
            size_factor = file_size_mb / 100  # Normalize to 100MB
            
            estimated_time = base_time * max(resolution_factor, size_factor)
            
            return max(estimated_time, 5)  # Minimum 5 seconds
            
        except Exception as e:
            self.logger.error(f"Error estimating compression time: {e}")
            return 30  # Default to 30 seconds