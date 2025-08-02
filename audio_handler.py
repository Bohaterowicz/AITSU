"""
Audio handling module for microphone input and speech detection
"""

import queue
import time
from collections import deque
from typing import Generator, Optional, Any

import sounddevice as sd
import numpy as np

from config import (
    INPUT_AUDIO_SAMPLE_RATE_PER_SECOND,
    INPUT_AUDIO_CHUNK_PER_SECOND,
    PRE_SPEECH_CHUNKS,
    SILENCE_THRESHOLD,
    SILENT_CHUNKS_TO_STOP,
    HEARTBEAT_INTERVAL
)


class AudioHandler:
    """Handles microphone input and speech detection"""
    
    def __init__(self, logger=None):
        self.logger = logger
        self.is_speaking = False
        self.silent_chunks = 0
        self.audio_queue: queue.Queue[Optional[bytes]] = queue.Queue()
        self.pre_speech_chunks: deque[bytes] = deque(maxlen=PRE_SPEECH_CHUNKS)
    
    def audio_input_callback(self, indata: bytes, frames: int, time: Any, status: sd.CallbackFlags) -> None:
        """Callback for audio input processing"""
        audio_array = np.frombuffer(indata, dtype=np.int16)
        volume = np.sqrt(np.mean(audio_array.astype(np.float32) ** 2))
        
        # Store the actual audio data, not volume
        audio_bytes = bytes(indata)
        self.pre_speech_chunks.append(audio_bytes)
        
        if volume > SILENCE_THRESHOLD:
            # Detected speech
            self.silent_chunks = 0
            if not self.is_speaking:
                message = "Speech started"
                if self.logger:
                    self.logger.log(message)
                print(f"🎙️ {message}")
                self.is_speaking = True
                # Send the pre-speech chunks
                for chunk in self.pre_speech_chunks:
                    self.audio_queue.put(chunk)
                self.pre_speech_chunks.clear()
            # Only send audio when speaking
            self.audio_queue.put(audio_bytes)
        else:
            # Detected silence
            if self.is_speaking:
                self.silent_chunks += 1
                if self.silent_chunks >= SILENT_CHUNKS_TO_STOP:
                    message = "Speech ended"
                    if self.logger:
                        self.logger.log(message)
                    print(f"🔇 {message}")
                    self.is_speaking = False
            if self.is_speaking:
                self.audio_queue.put(audio_bytes)
    
    def audio_byte_stream_generator(self) -> Generator[bytes, None, None]:
        """Generator that yields audio bytes with heartbeat mechanism"""
        last_heartbeat = time.time()
        
        while True:
            try:
                # Try to get audio data with a timeout
                data: Optional[bytes] = self.audio_queue.get(timeout=0.1)
                if data is None:
                    continue
                last_heartbeat = time.time()
                yield data
            except queue.Empty:
                # No audio data available, check if we need to send heartbeat
                current_time = time.time()
                if current_time - last_heartbeat > HEARTBEAT_INTERVAL:
                    # Send a small silence chunk to keep connection alive
                    silence_chunk = b'\x00' * (INPUT_AUDIO_CHUNK_PER_SECOND * 2)  # 2 bytes per sample
                    last_heartbeat = current_time
                    message = "Listening... (heartbeat)"
                    if self.logger:
                        self.logger.log(message)
                    print(f"👂 {message}")
                    yield silence_chunk
    
    def start_audio_stream(self):
        """Start the audio input stream"""
        try:
            # Set the audio input and output device to system default
            sd.default.device = (None, None)
            
            # Start recording audio from the microphone
            print("Starting audio input device...")
            self.stream = sd.RawInputStream(
                samplerate=INPUT_AUDIO_SAMPLE_RATE_PER_SECOND,
                blocksize=INPUT_AUDIO_CHUNK_PER_SECOND,
                dtype='int16',
                channels=1,
                callback=self.audio_input_callback
            )
            self.stream.start()
            print("Audio input device started...")
            print("🎤 Listening for speech... (Press Ctrl+C to stop)")
            return self.stream
        except Exception as e:
            error_msg = f"Error starting audio device: {e}"
            if self.logger:
                self.logger.log(error_msg)
            print(f"❌ {error_msg}")
            raise
    
    def stop_audio_stream(self):
        """Stop the audio input stream"""
        if hasattr(self, 'stream') and self.stream:
            try:
                self.stream.stop()
                self.stream.close()
                print("Audio input device stopped.")
            except Exception as e:
                error_msg = f"Error stopping audio device: {e}"
                if self.logger:
                    self.logger.log(error_msg)
                print(f"❌ {error_msg}") 