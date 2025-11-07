"""
Video thumbnail module for TeleCloner
Handles thumbnail extraction from video files
"""

import os
import asyncio
import logging
from typing import Optional

from ..utils import check_ffmpeg, safe_remove_file
from .metadata import get_video_thumbnail_time

logger = logging.getLogger(__name__)

async def extract_video_thumbnail(
    video_path: str, 
    output_path: Optional[str] = None,
    width: int = 320,
    quality: int = 2
) -> Optional[str]:
    """
    Extract thumbnail dari video untuk upload
    
    Args:
        video_path: Path to video file
        output_path: Custom output path (optional)
        width: Thumbnail width in pixels
        quality: JPEG quality (1-31, lower is better)
        
    Returns:
        Path to thumbnail file or None if failed
    """
    if not check_ffmpeg():
        logger.warning("FFmpeg not installed, cannot extract thumbnail")
        return None
    
    if not os.path.exists(video_path):
        logger.error(f"Video file not found: {video_path}")
        return None
    
    try:
        # Generate output path if not provided
        if not output_path:
            base, _ = os.path.splitext(video_path)
            output_path = f"{base}_thumb.jpg"
        
        # Get optimal thumbnail time
        thumbnail_time = await get_video_thumbnail_time(video_path)
        
        # Build FFmpeg command
        cmd = [
            'ffmpeg',
            '-ss', str(thumbnail_time),
            '-i', video_path,
            '-vframes', '1',
            '-vf', f'scale={width}:-1',
            '-q:v', str(quality),
            '-y', output_path
        ]
        
        logger.debug(f"Extracting thumbnail at {thumbnail_time}s")
        
        # Execute command
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        stdout, stderr = await process.communicate()
        
        if process.returncode == 0 and os.path.exists(output_path):
            # Verify thumbnail was created and has reasonable size
            file_size = os.path.getsize(output_path)
            if file_size > 0:
                logger.debug(f"Thumbnail extracted: {output_path} ({file_size} bytes)")
                return output_path
            else:
                logger.error("Thumbnail file is empty")
                safe_remove_file(output_path)
                return None
        else:
            logger.error(f"Thumbnail extraction failed: {stderr.decode()}")
            return None
            
    except Exception as e:
        logger.error(f"Error extracting thumbnail: {e}")
        # Clean up on error
        if output_path and os.path.exists(output_path):
            safe_remove_file(output_path)
        return None

async def extract_multiple_thumbnails(
    video_path: str,
    output_dir: str,
    count: int = 3,
    width: int = 320
) -> list[str]:
    """
    Extract multiple thumbnails from different points in video
    
    Args:
        video_path: Path to video file
        output_dir: Directory to save thumbnails
        count: Number of thumbnails to extract
        width: Thumbnail width in pixels
        
    Returns:
        List of thumbnail file paths
    """
    if not check_ffmpeg():
        logger.warning("FFmpeg not installed, cannot extract thumbnails")
        return []
    
    if not os.path.exists(video_path):
        logger.error(f"Video file not found: {video_path}")
        return []
    
    try:
        # Ensure output directory exists
        os.makedirs(output_dir, exist_ok=True)
        
        # Get video duration
        from .metadata import get_video_info
        video_info = await get_video_info(video_path)
        if not video_info:
            logger.error("Could not get video info")
            return []
        
        duration = video_info['duration']
        if duration <= 0:
            logger.error("Invalid video duration")
            return []
        
        # Calculate time points for thumbnails
        time_points = []
        for i in range(count):
            # Distribute thumbnails evenly throughout the video
            time_point = (duration / (count + 1)) * (i + 1)
            time_points.append(time_point)
        
        thumbnails = []
        base_name = os.path.splitext(os.path.basename(video_path))[0]
        
        for i, time_point in enumerate(time_points):
            output_path = os.path.join(output_dir, f"{base_name}_thumb_{i+1}.jpg")
            
            # Extract thumbnail at specific time point
            cmd = [
                'ffmpeg',
                '-ss', str(time_point),
                '-i', video_path,
                '-vframes', '1',
                '-vf', f'scale={width}:-1',
                '-q:v', '2',
                '-y', output_path
            ]
            
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0 and os.path.exists(output_path):
                file_size = os.path.getsize(output_path)
                if file_size > 0:
                    thumbnails.append(output_path)
                    logger.debug(f"Thumbnail {i+1} extracted at {time_point}s")
                else:
                    logger.warning(f"Thumbnail {i+1} is empty")
                    safe_remove_file(output_path)
            else:
                logger.error(f"Thumbnail {i+1} extraction failed: {stderr.decode()}")
        
        logger.info(f"Extracted {len(thumbnails)}/{count} thumbnails")
        return thumbnails
        
    except Exception as e:
        logger.error(f"Error extracting multiple thumbnails: {e}")
        return []

async def create_thumbnail_grid(
    video_path: str,
    output_path: str,
    grid_size: tuple[int, int] = (3, 3),
    thumbnail_width: int = 160
) -> Optional[str]:
    """
    Create a grid of thumbnails from video
    
    Args:
        video_path: Path to video file
        output_path: Output path for grid image
        grid_size: Tuple of (cols, rows) for grid
        thumbnail_width: Width of each thumbnail
        
    Returns:
        Path to grid image or None if failed
    """
    if not check_ffmpeg():
        logger.warning("FFmpeg not installed, cannot create thumbnail grid")
        return None
    
    try:
        # Get video duration
        from .metadata import get_video_info
        video_info = await get_video_info(video_path)
        if not video_info:
            logger.error("Could not get video info")
            return None
        
        duration = video_info['duration']
        if duration <= 0:
            logger.error("Invalid video duration")
            return None
        
        cols, rows = grid_size
        total_thumbnails = cols * rows
        
        # Create temporary directory for thumbnails
        import tempfile
        with tempfile.TemporaryDirectory() as temp_dir:
            # Extract thumbnails
            thumbnails = await extract_multiple_thumbnails(
                video_path, 
                temp_dir, 
                total_thumbnails, 
                thumbnail_width
            )
            
            if len(thumbnails) != total_thumbnails:
                logger.error(f"Expected {total_thumbnails} thumbnails, got {len(thumbnails)}")
                return None
            
            # Create grid using FFmpeg
            input_args = []
            filter_complex = []
            
            for i, thumb in enumerate(thumbnails):
                input_args.extend(['-i', thumb])
            
            # Build filter complex for grid
            for i in range(total_thumbnails):
                row = i // cols
                col = i % cols
                filter_complex.append(f"[{i}:v]scale={thumbnail_width}:-1[v{i}]")
            
            # Arrange thumbnails in grid
            grid_filter = ""
            for row in range(rows):
                row_filters = []
                for col in range(cols):
                    idx = row * cols + col
                    row_filters.append(f"[v{idx}]")
                if row == 0:
                    grid_filter += "".join(row_filters) + f"hstack={cols}[row{row}];"
                else:
                    grid_filter += "".join(row_filters) + f"hstack={cols}[row{row}];"
            
            # Stack rows
            row_inputs = [f"[row{i}]" for i in range(rows)]
            grid_filter += "".join(row_inputs) + f"vstack={rows}[v]"
            
            # Complete command
            cmd = ['ffmpeg'] + input_args + ['-filter_complex', grid_filter, '-map', '[v]', '-y', output_path]
            
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0 and os.path.exists(output_path):
                logger.info(f"Thumbnail grid created: {output_path}")
                return output_path
            else:
                logger.error(f"Thumbnail grid creation failed: {stderr.decode()}")
                return None
        
    except Exception as e:
        logger.error(f"Error creating thumbnail grid: {e}")
        return None

def get_thumbnail_info(thumbnail_path: str) -> Optional[dict]:
    """
    Get information about thumbnail file
    
    Args:
        thumbnail_path: Path to thumbnail file
        
    Returns:
        Dictionary with thumbnail information or None if failed
    """
    try:
        if not os.path.exists(thumbnail_path):
            return None
        
        file_size = os.path.getsize(thumbnail_path)
        
        # Try to get image dimensions
        from PIL import Image
        with Image.open(thumbnail_path) as img:
            width, height = img.size
            format_name = img.format
        
        return {
            'path': thumbnail_path,
            'size': file_size,
            'width': width,
            'height': height,
            'format': format_name
        }
        
    except Exception as e:
        logger.error(f"Error getting thumbnail info: {e}")
        return None