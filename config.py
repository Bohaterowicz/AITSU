"""
Configuration settings for the Google Speech API monitoring application
"""

# Audio settings
INPUT_AUDIO_SAMPLE_RATE_PER_SECOND = 16000
INPUT_AUDIO_CHUNK_PER_SECOND = int(INPUT_AUDIO_SAMPLE_RATE_PER_SECOND / 10)  # 100ms
PRE_SPEECH_CHUNKS = 3  # 300ms

# Speech detection settings
SILENCE_THRESHOLD = 300  # Adjust this based on mic volume
SILENT_CHUNKS_TO_STOP = 20  # Stop sending after ~2 seconds of silence (20 * 100ms)
HEARTBEAT_INTERVAL = 1.0  # Send heartbeat every 1.0 seconds to keep connection alive

# Google Speech API settings
SPEECH_CONFIG = {
    'encoding': 'LINEAR16',
    'sample_rate_hertz': INPUT_AUDIO_SAMPLE_RATE_PER_SECOND,
    'language_code': 'en-US',
    'enable_automatic_punctuation': True,
    'interim_results': True
} 