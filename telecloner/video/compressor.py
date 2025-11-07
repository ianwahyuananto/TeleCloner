"""
Video compression module for TeleCloner
Handles video compression with various quality settings
"""

import os
import asyncio
import json
import logging
from typing import Optional, Callable, Dict, Any

from ..config import COMPRESSION_PRESETS, DEFAULT_SETTINGS
from ..utils import check_ffmpeg, get_file_size_mb

logger = logging.getLogger(__name__)

async def compress_video(
    input_path: str, 
    quality: str = 'medium', 
    progress_callback: Optional[Callable[[int], None]] = None
) -> Optional[str]:
    """
    Compress video dengan preservasi metadata yang lebih baik
    
    Args:
        input_path: Path to input video file
        quality: Compression quality ('low', 'medium', 'high')
        progress_callback: Callback function for progress updates
        
    Returns:
        Path to compressed video file or None if failed
    """
    if not check_ffmpeg():
        logger.warning("FFmpeg not installed, skipping compression")
        return None
    
    file_size_mb = get_file_size_mb(input_path)
    min_size = DEFAULT_SETTINGS.get('min_size_for_compression', 10)
    
    if file_size_mb < min_size:
        logger.info(f"Video size {file_size_mb:.2f}MB is small, skipping compression")
        return None
    
    try:
        # Get video information
        probe_cmd = [
            'ffprobe',
            '-v', 'error',
            '-select_streams', 'v:0',
            '-show_entries', 'stream=duration,width,height,r_frame_rate',
            '-of', 'json',
            input_path
        ]
        
        probe_result = await asyncio.create_subprocess_exec(
            *probe_cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        stdout, stderr = await probe_result.communicate()
        
        if probe_result.returncode != 0:
            logger.error(f"FFprobe failed: {stderr.decode()}")
            return None
        
        video_info = json.loads(stdout.decode())
        
        if 'streams' not in video_info or len(video_info['streams']) == 0:
            logger.error("Could not get video information")
            return None
            
        stream = video_info['streams'][0]
        total_duration = float(stream.get('duration', 0))
        width = int(stream.get('width', 0))
        height = int(stream.get('height', 0))
        
        logger.info(f"Original video: {width}x{height}, {total_duration}s")
        
        # Prepare output path
        base, ext = os.path.splitext(input_path)
        output_path = f"{base}_compressed{ext}"
        
        # Get compression settings
        fast_compression = DEFAULT_SETTINGS.get('fast_compression', True)
        
        if fast_compression:
            settings = {
                'low': {'crf': '28', 'preset': 'ultrafast', 'scale': '640:-2', 'audio_bitrate': '64k'},
                'medium': {'crf': '23', 'preset': 'veryfast', 'scale': '1280:-2', 'audio_bitrate': '96k'},
                'high': {'crf': '20', 'preset': 'fast', 'scale': '1920:-2', 'audio_bitrate': '128k'}
            }
        else:
            settings = {
                'low': {'crf': '28', 'preset': 'medium', 'scale': '640:-2', 'audio_bitrate': '64k'},
                'medium': {'crf': '23', 'preset': 'medium', 'scale': '1280:-2', 'audio_bitrate': '96k'},
                'high': {'crf': '20', 'preset': 'slow', 'scale': '1920:-2', 'audio_bitrate': '128k'}
            }
        
        s = settings.get(quality, settings['medium'])
        
        # Build FFmpeg command
        cmd = [
            'ffmpeg', '-i', input_path,
            '-vf', f'scale={s["scale"]}',
            '-c:v', 'libx264', '-crf', s['crf'], '-preset', s['preset'],
            '-c:a', 'aac', '-b:a', s['audio_bitrate'],
            '-movflags', '+faststart',
            '-max_muxing_queue_size', '9999',
            '-map', '0:v:0', '-map', '0:a:0?',
            '-vsync', 'cfr', '-r', '30',
            '-pix_fmt', 'yuv420p',
            '-fflags', '+genpts',
            '-avoid_negative_ts', 'make_zero',
            '-start_at_zero', '-copyts',
            '-threads', '0',
            '-progress', 'pipe:1',
            '-y', output_path
        ]
        
        logger.info(f"Compressing video with {quality} quality...")
        
        # Start compression process
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        # Monitor progress
        if progress_callback and total_duration:
            while True:
                line = await process.stdout.readline()
                if not line:
                    break
                
                line = line.decode('utf-8').strip()
                
                if line.startswith('out_time_ms='):
                    try:
                        time_ms = int(line.split('=')[1])
                        current_time = time_ms / 1000000.0
                        percent = min(int((current_time / total_duration) * 100), 99)
                        await progress_callback(percent)
                    except (ValueError, IndexError):
                        pass
        
        # Wait for completion
        await process.wait()
        
        if progress_callback:
            await progress_callback(100)
        
        # Verify result
        if process.returncode == 0 and os.path.exists(output_path):
            # Verify compressed video
            if not await _verify_compressed_video(output_path):
                logger.error("Compressed video verification failed")
                if os.path.exists(output_path):
                    os.remove(output_path)
                return None
            
            # Calculate compression stats
            original_size = get_file_size_mb(input_path)
            compressed_size = get_file_size_mb(output_path)
            reduction = ((original_size - compressed_size) / original_size) * 100
            
            logger.info(
                f"Compression done: {original_size:.2f}MB → {compressed_size:.2f}MB "
                f"({reduction:.1f}% reduction)"
            )
            
            return output_path
        else:
            stderr_output = await process.stderr.read()
            logger.error(f"FFmpeg compression failed: {stderr_output.decode('utf-8', errors='ignore')}")
            return None
            
    except Exception as e:
        logger.error(f"Error compressing video: {e}")
        return None

async def _verify_compressed_video(file_path: str) -> bool:
    """Verify compressed video has proper duration and can be played"""
    try:
        cmd = [
            'ffprobe',
            '-v', 'error',
            '-select_streams', 'v:0',
            '-show_entries', 'stream=duration,width,height',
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

async def fix_video_metadata(input_path: str) -> Optional[str]:
    """
    Fix video metadata dengan remuxing
    
    Args:
        input_path: Path to input video file
        
    Returns:
        Path to fixed video file or None if failed
    """
    try:
        logger.info("Attempting to fix video metadata...")
        base, ext = os.path.splitext(input_path)
        fixed_path = f"{base}_fixed{ext}"
        
        cmd = [
            'ffmpeg', '-i', input_path,
            '-c', 'copy',
            '-movflags', '+faststart',
            '-fflags', '+genpts',
            '-avoid_negative_ts', 'make_zero',
            '-y', fixed_path
        ]
        
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        await process.wait()
        
        if process.returncode == 0 and os.path.exists(fixed_path):
            # Verify fixed video
            if await _verify_fixed_video(fixed_path):
                logger.info(f"Video metadata fixed successfully")
                return fixed_path
            else:
                logger.error("Fixed video verification failed")
                if os.path.exists(fixed_path):
                    os.remove(fixed_path)
                return None
        else:
            stderr_output = await process.stderr.read()
            logger.error(f"Metadata fix failed: {stderr_output.decode('utf-8', errors='ignore')}")
            return None
            
    except Exception as e:
        logger.error(f"Error fixing metadata: {e}")
        return None

async def _verify_fixed_video(file_path: str) -> bool:
    """Verify fixed video has proper duration"""
    try:
        cmd = [
            'ffprobe',
            '-v', 'error',
            '-select_streams', 'v:0',
            '-show_entries', 'stream=duration',
            '-of', 'default=noprint_wrappers=1:nokey=1',
            file_path
        ]
        
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        stdout, stderr = await process.communicate()
        
        if process.returncode != 0:
            logger.error(f"Fixed video verification failed: {stderr.decode()}")
            return False
        
        duration_str = stdout.strip().decode()
        duration = float(duration_str) if duration_str else 0
        
        if duration > 0:
            logger.info(f"Fixed video duration: {duration}s")
            return True
        else:
            logger.error("Fixed video has no duration")
            return False
            
    except Exception as e:
        logger.error(f"Error verifying fixed video: {e}")
        return False

def get_compression_settings(quality: str, fast_mode: bool = True) -> Dict[str, str]:
    """Get compression settings for specific quality and mode"""
    if fast_mode:
        return {
            'low': {'crf': '28', 'preset': 'ultrafast', 'scale': '640:-2', 'audio_bitrate': '64k'},
            'medium': {'crf': '23', 'preset': 'veryfast', 'scale': '1280:-2', 'audio_bitrate': '96k'},
            'high': {'crf': '20', 'preset': 'fast', 'scale': '1920:-2', 'audio_bitrate': '128k'}
        }
    else:
        return {
            'low': {'crf': '28', 'preset': 'medium', 'scale': '640:-2', 'audio_bitrate': '64k'},
            'medium': {'crf': '23', 'preset': 'medium', 'scale': '1280:-2', 'audio_bitrate': '96k'},
            'high': {'crf': '20', 'preset': 'slow', 'scale': '1920:-2', 'audio_bitrate': '128k'}
        }