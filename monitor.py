"""
API monitoring module for tracking Google Speech API usage
"""

import time
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from logger import AsyncLogger


@dataclass
class SpeechAPIMonitor:
    """Monitor for tracking Google Speech API usage"""
    requests_sent: int = 0
    responses_received: int = 0
    total_bytes_sent: int = 0
    session_start_time: float = field(default_factory=time.time)
    last_request_time: float = 0
    last_response_time: float = 0
    logger: 'AsyncLogger' = None
    
    def log_request(self, bytes_sent: int) -> None:
        """Log when a request is sent"""
        self.requests_sent += 1
        self.total_bytes_sent += bytes_sent
        self.last_request_time = time.time()
        message = f"API Request #{self.requests_sent}: {bytes_sent} bytes sent (Total: {self.total_bytes_sent} bytes)"
        if self.logger:
            self.logger.log(message)
        print(f"📤 {message}")
    
    def log_response(self) -> None:
        """Log when a response is received"""
        self.responses_received += 1
        self.last_response_time = time.time()
        message = f"API Response #{self.responses_received} received"
        if self.logger:
            self.logger.log(message)
        print(f"📥 {message}")
    
    def print_summary(self) -> None:
        """Print a summary of API usage"""
        session_duration = time.time() - self.session_start_time
        summary_lines = [
            "="*50,
            "GOOGLE SPEECH API USAGE SUMMARY",
            "="*50,
            f"Session duration: {session_duration:.2f} seconds",
            f"Total requests sent: {self.requests_sent}",
            f"Total responses received: {self.responses_received}",
            f"Total data sent: {self.total_bytes_sent} bytes ({self.total_bytes_sent / 1024:.2f} KB)"
        ]
        
        if self.requests_sent > 0:
            summary_lines.extend([
                f"Average request size: {self.total_bytes_sent / self.requests_sent:.2f} bytes",
                f"Requests per second: {self.requests_sent / session_duration:.2f}"
            ])
        if self.responses_received > 0:
            summary_lines.append(f"Response rate: {self.responses_received / session_duration:.2f} responses/sec")
        
        summary_lines.append("="*50)
        
        # Log to file
        if self.logger:
            for line in summary_lines:
                self.logger.log(line)
        
        # Print to console
        print("\n" + "\n".join(summary_lines))

    def get_current_stats(self) -> dict:
        """Get current API usage statistics as a dictionary"""
        session_duration = time.time() - self.session_start_time
        return {
            'session_duration': session_duration,
            'requests_sent': self.requests_sent,
            'responses_received': self.responses_received,
            'total_bytes_sent': self.total_bytes_sent,
            'avg_request_size': self.total_bytes_sent / self.requests_sent if self.requests_sent > 0 else 0,
            'requests_per_second': self.requests_sent / session_duration if session_duration > 0 else 0
        } 