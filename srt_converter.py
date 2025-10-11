# srt_converter.py

import os
import re
import json
from rich import print

def clean_vtt_text(text):
    """Clean VTT text by removing HTML tags and timing markers"""
    if not text:
        return ""
    
    # Remove VTT timing markers like <00:00:04.640><c>
    text = re.sub(r'<[^>]*>', '', text)
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove leading/trailing whitespace
    text = text.strip()
    
    return text

def convert_subtitle_to_json(subtitle_path, transcript_dir):
    """
    Convert subtitle file (SRT or VTT) to JSON format compatible with Groq analysis.
    """
    print(f"🔄 Converting subtitle to JSON format...")
    
    os.makedirs(transcript_dir, exist_ok=True)
    
    try:
        with open(subtitle_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Determine file type and parse accordingly
        if subtitle_path.endswith('.vtt'):
            segments = parse_vtt_content(content)
        elif subtitle_path.endswith('.srt'):
            segments = parse_srt_content(content)
        else:
            print(f"❌ Unsupported subtitle format: {subtitle_path}")
            return None
        
        # Create JSON file
        base_name = os.path.splitext(os.path.basename(subtitle_path))[0]
        json_path = os.path.join(transcript_dir, f"{base_name}_transcript.json")
        
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(segments, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Converted subtitle to JSON: {len(segments)} segments")
        print(f"📁 Saved to: {os.path.basename(json_path)}")
        
        return json_path
        
    except Exception as e:
        print(f"❌ Failed to convert subtitle to JSON: {e}")
        return None

def parse_vtt_content(content):
    """Parse VTT subtitle content"""
    segments = []
    
    # Split by double newlines to get blocks
    blocks = content.split('\n\n')
    
    for block in blocks:
        lines = block.strip().split('\n')
        if len(lines) >= 2:
            # Look for timestamp line (contains -->)
            timestamp_line = None
            text_lines = []
            
            for line in lines:
                if '-->' in line:
                    timestamp_line = line
                else:
                    # Skip WEBVTT header and cue numbers
                    if not line.startswith('WEBVTT') and not line.isdigit():
                        text_lines.append(line)
            
            if timestamp_line and text_lines:
                # Parse timestamp
                timestamp_line = timestamp_line.strip()
                if '-->' in timestamp_line:
                    start_time, end_time = timestamp_line.split(' --> ')
                    start_seconds = vtt_time_to_seconds(start_time.strip())
                    end_seconds = vtt_time_to_seconds(end_time.strip())
                    
                    # Clean up text - remove VTT HTML tags and timing markers
                    text = ' '.join(text_lines).strip()
                    text = clean_vtt_text(text)
                    
                    if text:  # Only add non-empty segments
                        segments.append({
                            "start": start_seconds,
                            "end": end_seconds,
                            "text": text
                        })
    
    return segments

def parse_srt_content(content):
    """Parse SRT subtitle content"""
    segments = []
    
    # SRT format: number, timestamp, text, blank line
    srt_pattern = r'(\d+)\n(\d{2}:\d{2}:\d{2},\d{3}) --> (\d{2}:\d{2}:\d{2},\d{3})\n(.*?)(?=\n\d+\n|\n*$)'
    matches = re.findall(srt_pattern, content, re.DOTALL)
    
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
    
    return segments

def vtt_time_to_seconds(vtt_time):
    """Convert VTT timestamp (HH:MM:SS.mmm) to seconds"""
    try:
        # Remove any cue settings after timestamp
        vtt_time = vtt_time.split()[0]
        
        # Handle milliseconds (can be .mmm or ,mmm)
        if '.' in vtt_time:
            time_part, ms_part = vtt_time.split('.')
        elif ',' in vtt_time:
            time_part, ms_part = vtt_time.split(',')
        else:
            time_part = vtt_time
            ms_part = "000"
        
        # Parse time components
        hours, minutes, seconds = map(int, time_part.split(':'))
        milliseconds = int(ms_part)
        
        # Convert to total seconds
        total_seconds = hours * 3600 + minutes * 60 + seconds + milliseconds / 1000.0
        
        return total_seconds
    except Exception:
        return 0.0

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
