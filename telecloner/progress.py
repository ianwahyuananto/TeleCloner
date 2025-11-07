"""
Progress tracking module for TeleCloner
Contains ProgressTracker class for detailed progress monitoring
"""

import time
import logging
from typing import List, Optional
from .utils import format_size, format_speed, format_eta, get_progress_bar

logger = logging.getLogger(__name__)

class ProgressTracker:
    """Track progress dengan detail statistics"""
    
    def __init__(self):
        self.start_time = time.time()
        self.total_bytes = 0
        self.downloaded_bytes = 0
        self.uploaded_bytes = 0
        self.current_file = ""
        self.current_action = ""
        self.speed_samples: List[float] = []
        self.last_update_time = time.time()
        self.last_bytes = 0
        self._logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
    
    def update_download(self, current: int, total: int) -> None:
        """Update download progress"""
        self.current_action = "download"
        self.downloaded_bytes = current
        self.total_bytes = total
        self._update_speed(current)
    
    def update_upload(self, current: int, total: int) -> None:
        """Update upload progress"""
        self.current_action = "upload"
        self.uploaded_bytes = current
        self.total_bytes = total
        self._update_speed(current)
    
    def set_current_file(self, filename: str) -> None:
        """Set current file name"""
        self.current_file = filename
    
    def _update_speed(self, current_bytes: int) -> None:
        """Calculate current speed"""
        now = time.time()
        time_diff = now - self.last_update_time
        
        if time_diff >= 1.0:  # Update every second
            bytes_diff = current_bytes - self.last_bytes
            speed = bytes_diff / time_diff if time_diff > 0 else 0
            
            self.speed_samples.append(speed)
            if len(self.speed_samples) > 5:
                self.speed_samples.pop(0)
            
            self.last_update_time = now
            self.last_bytes = current_bytes
    
    def get_avg_speed(self) -> float:
        """Get average speed"""
        if not self.speed_samples:
            return 0
        return sum(self.speed_samples) / len(self.speed_samples)
    
    def get_eta(self) -> float:
        """Calculate ETA in seconds"""
        speed = self.get_avg_speed()
        if speed <= 0:
            return -1
        
        if self.current_action == "download":
            remaining = self.total_bytes - self.downloaded_bytes
        else:
            remaining = self.total_bytes - self.uploaded_bytes
        
        return remaining / speed if speed > 0 else -1
    
    def get_elapsed_time(self) -> float:
        """Get elapsed time in seconds"""
        return time.time() - self.start_time
    
    def get_progress_percent(self) -> int:
        """Get progress percentage"""
        if self.total_bytes <= 0:
            return 0
        
        if self.current_action == "download":
            current = self.downloaded_bytes
        else:
            current = self.uploaded_bytes
        
        return int((current / self.total_bytes) * 100)
    
    def get_progress_text(self) -> str:
        """Get formatted progress text"""
        if self.current_action == "download":
            current = self.downloaded_bytes
        else:
            current = self.uploaded_bytes
        
        total = self.total_bytes
        percent = self.get_progress_percent()
        
        progress_bar = get_progress_bar(percent)
        speed = format_speed(self.get_avg_speed())
        eta = format_eta(self.get_eta())
        
        return (
            f"{progress_bar}\n"
            f"📊 {format_size(current)} / {format_size(total)}\n"
            f"⚡ Speed: {speed}\n"
            f"⏱️ ETA: {eta}"
        )
    
    def get_detailed_status(self) -> str:
        """Get detailed status information"""
        elapsed = self.get_elapsed_time()
        avg_speed = self.get_avg_speed()
        eta = self.get_eta()
        
        status = f"Action: {self.current_action.title()}\n"
        status += f"File: {self.current_file}\n"
        status += f"Progress: {self.get_progress_percent()}%\n"
        status += f"Elapsed: {elapsed:.1f}s\n"
        
        if avg_speed > 0:
            status += f"Speed: {format_speed(avg_speed)}\n"
        
        if eta > 0:
            status += f"ETA: {format_eta(eta)}\n"
        
        return status
    
    def reset(self) -> None:
        """Reset all tracking data"""
        self.start_time = time.time()
        self.total_bytes = 0
        self.downloaded_bytes = 0
        self.uploaded_bytes = 0
        self.current_file = ""
        self.current_action = ""
        self.speed_samples.clear()
        self.last_update_time = time.time()
        self.last_bytes = 0
    
    def log_progress(self, message: str = "") -> None:
        """Log current progress"""
        if message:
            self._logger.info(f"{message} - {self.get_progress_text()}")
        else:
            self._logger.info(self.get_progress_text())

class MultiProgressTracker:
    """Track multiple operations progress"""
    
    def __init__(self, total_operations: int):
        self.total_operations = total_operations
        self.completed_operations = 0
        self.failed_operations = 0
        self.current_operation = 0
        self.start_time = time.time()
        self.operation_trackers: List[ProgressTracker] = []
        self._logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
    
    def start_operation(self, operation_name: str = "") -> ProgressTracker:
        """Start a new operation and return its tracker"""
        tracker = ProgressTracker()
        if operation_name:
            tracker.set_current_file(operation_name)
        
        self.operation_trackers.append(tracker)
        self.current_operation = len(self.operation_trackers)
        
        return tracker
    
    def complete_operation(self, success: bool = True) -> None:
        """Mark current operation as completed"""
        if success:
            self.completed_operations += 1
        else:
            self.failed_operations += 1
    
    def get_overall_progress(self) -> str:
        """Get overall progress text"""
        total_processed = self.completed_operations + self.failed_operations
        percent = int((total_processed / self.total_operations) * 100) if self.total_operations > 0 else 0
        
        progress_bar = get_progress_bar(percent, length=15)
        elapsed = time.time() - self.start_time
        
        return (
            f"Progress: {progress_bar}\n"
            f"Operations: {total_processed}/{self.total_operations}\n"
            f"✅ Success: {self.completed_operations} | ❌ Failed: {self.failed_operations}\n"
            f"⏱️ Elapsed: {elapsed:.1f}s"
        )
    
    def get_summary(self) -> str:
        """Get operation summary"""
        elapsed = time.time() - self.start_time
        total_processed = self.completed_operations + self.failed_operations
        success_rate = (self.completed_operations / total_processed * 100) if total_processed > 0 else 0
        
        return (
            f"Summary:\n"
            f"Total: {self.total_operations}\n"
            f"Completed: {total_processed}\n"
            f"Success: {self.completed_operations} ({success_rate:.1f}%)\n"
            f"Failed: {self.failed_operations}\n"
            f"Time: {elapsed:.1f}s"
        )