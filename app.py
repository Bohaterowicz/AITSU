"""
Main application for Google Speech API monitoring
"""

import os
import traceback

from logger import create_logger
from monitor import SpeechAPIMonitor
from audio_handler import AudioHandler
from speech_client import SpeechClient
from config import (
    INPUT_AUDIO_SAMPLE_RATE_PER_SECOND,
    INPUT_AUDIO_CHUNK_PER_SECOND
)


class SpeechMonitoringApp:
    """Main application class for speech monitoring"""
    
    def __init__(self):
        self.logger = create_logger()
        self.monitor = SpeechAPIMonitor(logger=self.logger)
        self.audio_handler = AudioHandler(logger=self.logger)
        self.speech_client = SpeechClient(monitor=self.monitor, logger=self.logger)
    
    def print_startup_info(self):
        """Print startup information"""
        startup_messages = [
            "Google Cloud Speech client initialized.",
            "API monitoring enabled - tracking requests, responses, and data usage",
            f"Audio settings: {INPUT_AUDIO_SAMPLE_RATE_PER_SECOND}Hz, {INPUT_AUDIO_CHUNK_PER_SECOND} samples/chunk",
            f"Expected chunk size: ~{INPUT_AUDIO_CHUNK_PER_SECOND * 2} bytes (16-bit audio)",
            f"Logging to file: {self.logger.log_file}",
            "Press Ctrl+C to stop and see summary"
        ]
        
        for msg in startup_messages:
            self.logger.log(msg)
            print(f"✅ {msg}")
        
        self.logger.log("-" * 50)
        print("-" * 50)
    
    def run(self):
        """Run the main application"""
        try:
            self.print_startup_info()
            
            # Start audio stream
            stream = self.audio_handler.start_audio_stream()
            
            # Start speech recognition
            audio_generator = self.audio_handler.audio_byte_stream_generator()
            self.speech_client.start_recognition(audio_generator)
            
        except KeyboardInterrupt:
            message = "Session interrupted by user"
            self.logger.log(message)
            print(f"\n🛑 {message}")
        except Exception as e:
            error_msg = f"Error during speech recognition: {e}"
            self.logger.log(error_msg)
            print(f"\n❌ {error_msg}")
            traceback.print_exc()
        finally:
            # Clean up resources
            self.audio_handler.stop_audio_stream()
            self.monitor.print_summary()
            self.logger.stop()


def main():
    """Main entry point"""
    try:
        # Check Google Cloud credentials
        print("🔑 Checking Google Cloud credentials...")
        credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        if not credentials_path:
            print("❌ GOOGLE_APPLICATION_CREDENTIALS environment variable not set!")
            print("Please set it to the path of your service account JSON file.")
            return
        if not os.path.exists(credentials_path):
            print(f"❌ Credentials file not found: {credentials_path}")
            return
        print(f"✅ Credentials found: {credentials_path}")
        
        # Create and run the application
        app = SpeechMonitoringApp()
        app.run()
        
    except Exception as e:
        print(f"❌ Error in main: {e}")
        traceback.print_exc()
