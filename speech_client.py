"""
Google Speech API client module for speech recognition
"""

import google.cloud.speech as speech
from typing import Generator

from config import (
    INPUT_AUDIO_SAMPLE_RATE_PER_SECOND,
    INPUT_AUDIO_CHUNK_PER_SECOND,
    SPEECH_CONFIG
)


class SpeechClient:
    """Handles Google Speech API interactions"""
    
    def __init__(self, monitor=None, logger=None):
        self.monitor = monitor
        self.logger = logger
        self.client = speech.SpeechClient()
        
        # Configure speech recognition
        self.speech_config = speech.RecognitionConfig(
            encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
            sample_rate_hertz=SPEECH_CONFIG['sample_rate_hertz'],
            language_code=SPEECH_CONFIG['language_code'],
            enable_automatic_punctuation=SPEECH_CONFIG['enable_automatic_punctuation'],
        )
        
        self.streaming_config = speech.StreamingRecognitionConfig(
            config=self.speech_config,
            interim_results=SPEECH_CONFIG['interim_results'],
        )
    
    def create_monitored_requests(self, audio_generator: Generator[bytes, None, None]):
        """Create a generator that logs requests and handles heartbeats"""
        try:
            for chunk in audio_generator:
                request = speech.StreamingRecognizeRequest(audio_content=chunk)
                self.monitor.log_request(len(chunk))
                yield request
        except Exception as e:
            error_msg = f"Error in monitored_requests generator: {e}"
            if self.logger:
                self.logger.log(error_msg)
            print(f"❌ {error_msg}")
            raise
    
    def process_responses(self, responses):
        """Process speech recognition responses"""
        try:
            for response in responses:
                if self.monitor:
                    self.monitor.log_response()
                
                if not response.results:
                    continue
                
                result = response.results[0]
                if result.is_final:
                    transcript = result.alternatives[0].transcript
                    message = f"Final transcript: {transcript}"
                    if self.logger:
                        self.logger.log(message)
                    print(f"📝 {message}")
                else:
                    transcript = result.alternatives[0].transcript
                    message = f"Interim transcript: {transcript}"
                    if self.logger:
                        self.logger.log(message)
                    print(f"📝 {message}")
        except Exception as e:
            error_msg = f"Error processing responses: {e}"
            if self.logger:
                self.logger.log(error_msg)
            print(f"❌ {error_msg}")
            raise
    
    def start_recognition(self, audio_generator: Generator[bytes, None, None]):
        """Start speech recognition with the given audio generator"""
        requests = self.create_monitored_requests(audio_generator)
        responses = self.client.streaming_recognize(self.streaming_config, requests)
        self.process_responses(responses) 