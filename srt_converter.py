# srt_converter.py

import os
import re
import json
from rich import print

def convert_srt_to_json(srt_path, transcript_dir):
    """
    Convert SRT subtitle file to JSON format compatible with Groq analysis.
    """
    print(f"🔄 Converting SRT to JSON format...")
    
    os.makedirs(transcript_dir, exist_ok=True)
    
    try:
        with open(srt_path, 'r', encoding='utf-8') as f:
            srt_content = f.read()
        
        # Parse SRT format
        # SRT format: number, timestamp, text, blank line
        srt_pattern = r'(\d+)\n(\d{2}:\d{2}:\d{2},\d{3}) --> (\d{2}:\d{2}:\d{2},\d{3})\n(.*?)(?=\n\d+\n|\n*$)'
        matches = re.findall(srt_pattern, srt_content, re.DOTALL)
        
        segments = []
        for match in matches:
            number, start_time, end_time, text = match
            
            # Convert SRT timestamp to seconds
            start_seconds = srt_time_to_seconds(start_time)
            end_seconds = srt_time_to_seconds(end_time)
            
            # Clean up text
            text = text.strip().replace('\n', ' ')
            
            if text:  # Only add non-empty segments
                segments.append({
                    "start": start_seconds,
                    "end": end_seconds,
                    "text": text
                })
        
        # Create JSON file
        base_name = os.path.splitext(os.path.basename(srt_path))[0]
        json_path = os.path.join(transcript_dir, f"{base_name}_transcript.json")
        
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(segments, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Converted SRT to JSON: {len(segments)} segments")
        print(f"📁 Saved to: {os.path.basename(json_path)}")
        
        return json_path
        
    except Exception as e:
        print(f"❌ Failed to convert SRT to JSON: {e}")
        return None

def srt_time_to_seconds(srt_time):
    """Convert SRT timestamp (HH:MM:SS,mmm) to seconds"""
    try:
        # Split time and milliseconds
        time_part, ms_part = srt_time.split(',')
        
        # Parse time components
        hours, minutes, seconds = map(int, time_part.split(':'))
        milliseconds = int(ms_part)
        
        # Convert to total seconds
        total_seconds = hours * 3600 + minutes * 60 + seconds + milliseconds / 1000.0
        
        return total_seconds
    except Exception:
        return 0.0
