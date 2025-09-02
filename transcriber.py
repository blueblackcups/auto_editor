# transcriber.py

import os
import subprocess
import whisper
import json
from rich import print

# Use the model from config, fallback to base if not available
try:
    from config import WHISPER_MODEL
except ImportError:
    WHISPER_MODEL = "base"

def extract_audio(input_video: str, output_dir: str) -> str:
    """Extract audio from video file and save it to the audio directory"""
    base_name = os.path.basename(os.path.splitext(input_video)[0])
    audio_path = os.path.join(output_dir, f"{base_name}.mp3")
    
    command = [
        "ffmpeg", "-i", input_video,
        "-vn", "-acodec", "libmp3lame",
        "-ar", "44100", "-ac", "2",
        audio_path, "-y"
    ]
    subprocess.run(command, check=True)
    return audio_path

def transcribe_audio(video_path, audio_dir, transcript_dir):
    """Transcribe audio from video file and save transcript with timestamps"""
    print("📝 Transcribing audio to text...")

    # Extract audio first
    audio_path = extract_audio(video_path, audio_dir)
    
    # Load model
    model = whisper.load_model(WHISPER_MODEL)

    # Transcribe audio
    result = model.transcribe(audio_path, verbose=True)

    # Create output directory
    os.makedirs(transcript_dir, exist_ok=True)
    json_path = os.path.join(transcript_dir, "transcript_segments.json")

    # Save segments with timestamps
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(result["segments"], f, ensure_ascii=False, indent=2)

    print(f"✅ Transcript file with timestamps saved in [green]{json_path}[/green].")
    return json_path

def transcribe_audio_file(audio_path, transcript_dir):
    """Transcribe audio file directly and save transcript with timestamps"""
    print("📝 Transcribing audio file to text...")

    # Load model
    model = whisper.load_model(WHISPER_MODEL)

    # Transcribe audio
    result = model.transcribe(audio_path, verbose=True)

    # Create output directory
    os.makedirs(transcript_dir, exist_ok=True)
    json_path = os.path.join(transcript_dir, "transcript_segments.json")

    # Save segments with timestamps
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(result["segments"], f, ensure_ascii=False, indent=2)

    print(f"✅ Transcript file with timestamps saved in [green]{json_path}[/green].")
    return json_path

