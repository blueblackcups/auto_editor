import json
import os
from rich import print
from rich.console import Console

console = Console()

def select_segments(transcript_path, min_duration=3.0, max_duration=30.0, keywords=None):
    """
    Select important segments using Groq AI for intelligent social media optimization.
    Falls back to basic keyword matching if Groq API is not available.
    Returns list of dicts with 'start', 'end', and 'text' keys.
    """
    
    try:
        # Try to use Groq AI for intelligent segment selection
        from groq_analyzer import analyze_video_with_groq
        
        print("🤖 Using Groq AI for intelligent content analysis...")
        
        # Analyze with Groq
        result = analyze_video_with_groq(transcript_path)
        
        if result and result.get('segments'):
            segments = result['segments']
            
            # Filter by duration constraints
            filtered_segments = []
            for seg in segments:
                duration = seg.get('end', 0) - seg.get('start', 0)
                if min_duration <= duration <= max_duration:
                    filtered_segments.append(seg)
            
            if filtered_segments:
                print(f"✅ Groq AI selected {len(filtered_segments)} optimized segments for social media")
                
                # Show analysis summary
                analysis = result.get('analysis', {})
                if analysis:
                    print(f"📊 Content Summary: {analysis.get('content_summary', 'N/A')}")
                    print(f"🎯 Target Audience: {analysis.get('target_audience', 'N/A')}")
                    print(f"🚀 Viral Potential: {analysis.get('viral_potential', 'N/A')}")
                
                # Show sample segments
                print("\n📝 Sample AI-optimized segments:")
                for i, seg in enumerate(filtered_segments[:3]):
                    platform = seg.get('platform', 'all')
                    score = seg.get('engagement_score', 0)
                    print(f"  {i+1}. [{seg['start']:.1f}s - {seg['end']:.1f}s] {platform} (Score: {score})")
                    print(f"     💡 {seg.get('reason', 'N/A')}")
                
                return filtered_segments
        
        print("⚠️ Groq AI analysis failed, falling back to basic selection...")
        
    except ImportError:
        print("⚠️ Groq analyzer not available, using basic keyword selection...")
    except Exception as e:
        print(f"⚠️ Groq AI failed: {e}, using basic keyword selection...")
    
    # Fallback to basic keyword-based selection
    return _fallback_keyword_selection(transcript_path, min_duration, max_duration, keywords)

def _fallback_keyword_selection(transcript_path, min_duration=3.0, max_duration=30.0, keywords=None):
    """Fallback method using basic keyword matching"""
    
    if keywords is None:
        # Keywords relevant to animal/wildlife video
        keywords = [
            "snake", "venomous", "rattlesnake", "copperhead", "cobra", "python", "boa",
            "reptile", "animal", "wildlife", "habitat", "behavior", "feeding", "breeding",
            "rescue", "adoption", "care", "enclosure", "species", "characteristics",
            "dangerous", "poisonous", "bite", "venom", "fangs", "rattle", "pattern",
            "color", "size", "age", "temperament", "personality", "training", "handling",
            "beautiful", "amazing", "interesting", "cool", "awesome", "incredible",
            "timber", "diamondback", "western", "eastern", "southern", "northern"
        ]
    
    try:
        with open(transcript_path, "r", encoding="utf-8") as f:
            segments = json.load(f)
    except FileNotFoundError:
        print(f"❌ transcript file not found: {transcript_path}")
        return []
    except json.JSONDecodeError:
        print(f"❌ error reading transcript file: {transcript_path}")
        return []

    print(f"📊 Processing {len(segments)} transcript segments with keywords...")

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

    print(f"✅ {len(selected)} segments selected with keywords.")
    
    # If no segments found with keywords, select some based on duration and text quality
    if not selected:
        print("⚠️ No segments found with keywords. Selecting based on duration and quality...")
        for seg in segments:
            start = seg.get("start", 0)
            end = seg.get("end", 0)
            text = seg.get("text", "").strip()
            duration = end - start

            # Check duration constraints
            if duration < min_duration or duration > max_duration:
                continue
                
            # Check text length
            if len(text) < 15:
                continue
                
            # Select segments with good text quality (avoid very short or repetitive text)
            if len(text.split()) > 5:  # At least 5 words
                selected.append({
                    "start": start, 
                    "end": end, 
                    "text": text,
                    "duration": duration
                })
                
            # Limit to reasonable number of segments
            if len(selected) >= 20:
                break

    print(f"✅ Total segments selected: {len(selected)}")
    
    # Show some examples of selected segments
    if selected:
        print("\n📝 Sample selected segments:")
        for i, seg in enumerate(selected[:3]):
            print(f"  {i+1}. [{seg['start']:.1f}s - {seg['end']:.1f}s] {seg['text'][:80]}...")
    
    return selected

def _convert_time_to_seconds(time_str):
    """Convert SRT time format (HH:MM:SS,mmm) to seconds"""
    try:
        h, m, s = time_str.strip().split(":")
        s, ms = s.split(",")
        return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000
    except (ValueError, AttributeError):
        return 0.0
