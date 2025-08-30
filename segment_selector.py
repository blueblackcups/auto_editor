import json
import os
from rich import print

def select_segments(transcript_path, min_duration=3.0, max_duration=30.0, keywords=None):
    """
    Select important segments from transcript based on duration and optional keywords.
    Returns list of dicts with 'start', 'end', and 'text' keys.
    """
    if keywords is None:
        keywords = ["architecture", "problem", "solution", "component", "security", "performance"]
    
    try:
        with open(transcript_path, "r", encoding="utf-8") as f:
            segments = json.load(f)
    except FileNotFoundError:
        print(f"❌ transcript file not found: {transcript_path}")
        return []
    except json.JSONDecodeError:
        print(f"❌ error reading transcript file: {transcript_path}")
        return []

    selected = []
    for seg in segments:
        start = seg.get("start", 0)
        end = seg.get("end", 0)
        text = seg.get("text", "").strip()
        duration = end - start

        # Check duration constraints
        if duration < min_duration or duration > max_duration:
            continue
            
        # Check text length
        if len(text) < 10:
            continue
            
        # Check for keywords (case-insensitive)
        text_lower = text.lower()
        if any(keyword.lower() in text_lower for keyword in keywords):
            selected.append({
                "start": start, 
                "end": end, 
                "text": text,
                "duration": duration
            })

    print(f"✅ {len(selected)} segments selected.")
    return selected

def _convert_time_to_seconds(time_str):
    """Convert SRT time format (HH:MM:SS,mmm) to seconds"""
    try:
        h, m, s = time_str.strip().split(":")
        s, ms = s.split(",")
        return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000
    except (ValueError, AttributeError):
        return 0.0
