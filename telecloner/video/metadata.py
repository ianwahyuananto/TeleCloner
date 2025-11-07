"""
Video metadata module for TeleCloner
Handles video information extraction and integrity verification
"""

import asyncio
import json
import logging
from typing import Optional, Dict, Any

from ..utils import check_ffmpeg

logger = logging.getLogger(__name__)

async def get_video_info(file_path: str) -> Optional[Dict[str, Any]]:
    """
    Get detailed video information
    
    Args:
        file_path: Path to video file
        
    Returns:
        Dictionary with video information or None if failed
    """
    if not check_ffmpeg():
        logger.warning("FFmpeg not installed, cannot get video info")
        return None
    
    try:
        cmd = [
            'ffprobe',
            '-v', 'error',
            '-select_streams', 'v:0',
            '-show_entries', 'stream=duration,codec_name,width,height,r_frame_rate,bit_rate',
            '-show_entries', 'format=size',
            '-of', 'json',
            file_path
        ]
        
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        stdout, stderr = await process.communicate()
        
        if process.returncode != 0:
            logger.error(f"FFprobe failed: {stderr.decode()}")
            return None
        
        data = json.loads(stdout.decode())
        
        if 'streams' in data and len(data['streams']) > 0:
            stream = data['streams'][0]
            format_info = data.get('format', {})
            
            # Parse frame rate safely
            fps = 0
            try:
                fps_str = stream.get('r_frame_rate', '0/1')
                if '/' in fps_str:
                    num, den = fps_str.split('/')
                    fps = float(num) / float(den) if float(den) != 0 else 0
                else:
                    fps = float(fps_str)
            except (ValueError, ZeroDivisionError):
                fps = 0
            
            video_info = {
                'duration': float(stream.get('duration', 0)),
                'width': int(stream.get('width', 0)),
                'height': int(stream.get('height', 0)),
                'codec': stream.get('codec_name', 'unknown'),
                'fps': fps,
                'bitrate': int(stream.get('bit_rate', 0)),
                'size': int(format_info.get('size', 0))
            }
            
            logger.debug(f"Video info: {video_info}")
            return video_info
        else:
            logger.error("No video streams found in file")
            return None
            
    except Exception as e:
        logger.error(f"Error getting video info: {e}")
        return None

async def verify_video_integrity(file_path: str) -> bool:
    """
    Verify video has proper duration and can be played
    
    Args:
        file_path: Path to video file
        
    Returns:
        True if video is valid, False otherwise
    """
    if not check_ffmpeg():
        logger.warning("FFmpeg not installed, skipping video verification")
        return True
    
    try:
        cmd = [
            'ffprobe',
            '-v', 'error',
            '-select_streams', 'v:0',
            '-show_entries', 'stream=duration,codec_name,width,height',
            '-of', 'json',
            file_path
        ]
        
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        stdout, stderr = await process.communicate()
        
        if process.returncode != 0:
            logger.error(f"Video verification failed: {stderr.decode()}")
            return False
        
        data = json.loads(stdout.decode())
        
        if 'streams' in data and len(data['streams']) > 0:
            stream = data['streams'][0]
            duration = float(stream.get('duration', 0))
            has_video = 'codec_name' in stream
            
            if has_video and duration > 0:
                logger.info(f"Video verified: {duration}s, {stream.get('width')}x{stream.get('height')}")
                return True
            else:
                logger.warning("Video verification failed: no valid video stream or duration")
                return False
        else:
            logger.warning("Video verification failed: no streams found")
            return False
            
    except Exception as e:
        logger.error(f"Video verification error: {e}")
        return False

async def get_audio_info(file_path: str) -> Optional[Dict[str, Any]]:
    """
    Get audio information from video file
    
    Args:
        file_path: Path to video file
        
    Returns:
        Dictionary with audio information or None if no audio
    """
    if not check_ffmpeg():
        logger.warning("FFmpeg not installed, cannot get audio info")
        return None
    
    try:
        cmd = [
            'ffprobe',
            '-v', 'error',
            '-select_streams', 'a:0',
            '-show_entries', 'stream=codec_name,bit_rate,sample_rate,channels',
            '-of', 'json',
            file_path
        ]
        
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        stdout, stderr = await process.communicate()
        
        if process.returncode != 0:
            logger.error(f"Audio info extraction failed: {stderr.decode()}")
            return None
        
        data = json.loads(stdout.decode())
        
        if 'streams' in data and len(data['streams']) > 0:
            stream = data['streams'][0]
            
            audio_info = {
                'codec': stream.get('codec_name', 'unknown'),
                'bitrate': int(stream.get('bit_rate', 0)),
                'sample_rate': int(stream.get('sample_rate', 0)),
                'channels': int(stream.get('channels', 0))
            }
            
            logger.debug(f"Audio info: {audio_info}")
            return audio_info
        else:
            logger.debug("No audio streams found in file")
            return None
            
    except Exception as e:
        logger.error(f"Error getting audio info: {e}")
        return None

async def get_video_thumbnail_time(file_path: str) -> float:
    """
    Get optimal time for thumbnail extraction
    
    Args:
        file_path: Path to video file
        
    Returns:
        Time in seconds for thumbnail extraction
    """
    try:
        video_info = await get_video_info(file_path)
        if not video_info:
            return 1.0  # Default to 1 second
        
        duration = video_info['duration']
        
        # Extract thumbnail at 10% of video duration, but at least 1 second
        thumbnail_time = max(duration * 0.1, 1.0)
        
        # Don't go beyond 90% of video duration
        thumbnail_time = min(thumbnail_time, duration * 0.9)
        
        return thumbnail_time
        
    except Exception as e:
        logger.error(f"Error calculating thumbnail time: {e}")
        return 1.0

def format_video_info(video_info: Dict[str, Any]) -> str:
    """
    Format video information for display
    
    Args:
        video_info: Dictionary with video information
        
    Returns:
        Formatted string with video information
    """
    if not video_info:
        return "No video information available"
    
    duration = video_info.get('duration', 0)
    width = video_info.get('width', 0)
    height = video_info.get('height', 0)
    codec = video_info.get('codec', 'unknown')
    fps = video_info.get('fps', 0)
    bitrate = video_info.get('bitrate', 0)
    size = video_info.get('size', 0)
    
    from ..utils import format_size, format_duration
    
    info_lines = [
        f"📐 Resolution: {width}x{height}",
        f"⏱️ Duration: {format_duration(duration)}",
        f"🎞️ Codec: {codec}",
        f"📊 FPS: {fps:.2f}",
    ]
    
    if bitrate > 0:
        info_lines.append(f"🔊 Bitrate: {bitrate // 1000} kbps")
    
    if size > 0:
        info_lines.append(f"💾 Size: {format_size(size)}")
    
    return " | ".join(info_lines)

def format_audio_info(audio_info: Dict[str, Any]) -> str:
    """
    Format audio information for display
    
    Args:
        audio_info: Dictionary with audio information
        
    Returns:
        Formatted string with audio information
    """
    if not audio_info:
        return "No audio information available"
    
    codec = audio_info.get('codec', 'unknown')
    bitrate = audio_info.get('bitrate', 0)
    sample_rate = audio_info.get('sample_rate', 0)
    channels = audio_info.get('channels', 0)
    
    info_lines = [
        f"🎵 Codec: {codec}",
    ]
    
    if bitrate > 0:
        info_lines.append(f"🔊 Bitrate: {bitrate // 1000} kbps")
    
    if sample_rate > 0:
        info_lines.append(f"📊 Sample Rate: {sample_rate // 1000} kHz")
    
    if channels > 0:
        channels_str = "Stereo" if channels == 2 else f"{channels} channels"
        info_lines.append(f"🔊 Channels: {channels_str}")
    
    return " | ".join(info_lines)