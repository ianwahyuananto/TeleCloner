"""
Video processing module for TeleCloner
Contains video compression, metadata extraction, and thumbnail generation
"""

from .compressor import compress_video, fix_video_metadata
from .metadata import get_video_info, verify_video_integrity
from .thumbnail import extract_video_thumbnail

__all__ = [
    'compress_video',
    'fix_video_metadata', 
    'get_video_info',
    'verify_video_integrity',
    'extract_video_thumbnail'
]