"""
Asynchronous logging module for the Google Speech API monitoring application
"""

import queue
import threading
from datetime import datetime
from typing import Optional


class AsyncLogger:
    """Asynchronous logger that writes to file without blocking the main thread"""
    
    def __init__(self, log_file: str):
        self.log_file = log_file
        self.log_queue = queue.Queue()
        self.running = True
        self.log_thread = threading.Thread(target=self._log_worker, daemon=True)
        self.log_thread.start()
        
    def _log_worker(self):
        """Background thread that writes log messages to file"""
        with open(self.log_file, 'a', encoding='utf-8') as f:
            while self.running:
                try:
                    # Get message with timeout to allow graceful shutdown
                    message = self.log_queue.get(timeout=0.1)
                    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
                    f.write(f"[{timestamp}] {message}\n")
                    f.flush()  # Ensure immediate write to disk
                except queue.Empty:
                    continue
                except Exception as e:
                    print(f"Logging error: {e}")
    
    def log(self, message: str):
        """Add message to log queue (non-blocking)"""
        try:
            self.log_queue.put_nowait(message)
        except queue.Full:
            # If queue is full, just print to console as fallback
            print(f"Log queue full, printing to console: {message}")
    
    def stop(self):
        """Stop the logging thread"""
        self.running = False
        if self.log_thread.is_alive():
            self.log_thread.join(timeout=1.0)


def create_logger() -> AsyncLogger:
    """Create and return a new logger instance with timestamped filename"""
    log_file = f"speech_api_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    return AsyncLogger(log_file) 