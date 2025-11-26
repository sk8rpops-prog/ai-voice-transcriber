#!/usr/bin/env python3
from faster_whisper import WhisperModel

print("Loading Whisper model (this may take a moment)...")
model = WhisperModel("base", device="cpu", compute_type="int8")

print("Transcribing audio file...")
segments, info = model.transcribe("/home/sk8r/test-voice.wav")

print("\n--- Transcription ---")
for segment in segments:
    print(segment.text)
print("--- Done ---")
