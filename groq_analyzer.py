# groq_analyzer.py

import os
import json
import requests
from typing import List, Dict, Any
from rich import print
from rich.console import Console

console = Console()

class GroqAnalyzer:
    """Groq API integration for intelligent video content analysis"""
    
    def __init__(self):
        self.api_key = os.getenv('GROQ_API_KEY')
        self.model = os.getenv('GROQ_MODEL', 'llama3-8b-8192')
        self.base_url = "https://api.groq.com/openai/v1/chat/completions"
        
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables")
    
    def analyze_content_for_social_media(self, transcript_segments: List[Dict], video_duration: float) -> Dict[str, Any]:
        """
        Analyze video content using Groq AI for social media optimization
        Returns analysis with recommended segments for different platforms
        """
        
        # Prepare transcript text for analysis
        transcript_text = self._prepare_transcript_for_analysis(transcript_segments)
        
        # Create prompt for Groq
        prompt = self._create_analysis_prompt(transcript_text, video_duration)
        
        try:
            # Call Groq API
            response = self._call_groq_api(prompt)
            
            # Parse and structure the response
            analysis = self._parse_groq_response(response)
            
            return analysis
            
        except Exception as e:
            console.print(f"❌ Groq API analysis failed: {e}")
            # Fallback to basic analysis
            return self._fallback_analysis(transcript_segments)
    
    def _prepare_transcript_for_analysis(self, segments: List[Dict]) -> str:
        """Prepare transcript text for AI analysis"""
        transcript_lines = []
        
        for i, seg in enumerate(segments):
            start_time = seg.get('start', 0)
            end_time = seg.get('end', 0)
            text = seg.get('text', '').strip()
            
            if text:
                # Format: [00:15] Speaker says something interesting
                time_str = f"[{int(start_time//60):02d}:{int(start_time%60):02d}]"
                transcript_lines.append(f"{time_str} {text}")
        
        return "\n".join(transcript_lines)
    
    def _create_analysis_prompt(self, transcript: str, duration: float) -> str:
        """Create the prompt for Groq AI analysis"""
        
        return f"""You are an expert social media content strategist and video editor. Analyze this video transcript and provide recommendations for creating engaging content for different social media platforms.

VIDEO TRANSCRIPT (Duration: {duration:.1f} seconds):
{transcript}

TASK: Analyze this content and identify the most engaging, viral-worthy segments for social media platforms.

CRITICAL REQUIREMENTS:
1. Each segment must be AT LEAST 30 seconds long (preferably 45-90 seconds)
2. NEVER cut in the middle of a sentence - always start and end at natural speech boundaries
3. Look for complete thoughts, stories, or explanations
4. Consider the flow of conversation and natural pauses
5. Vary segment lengths based on content (some 30s, some 60s, some 90s)

Please provide your analysis in the following JSON format:
{{
    "content_summary": "Brief summary of the video content",
    "target_audience": "Who would find this content most interesting",
    "viral_potential": "High/Medium/Low - based on trending topics and engagement factors",
    "recommended_segments": [
        {{
            "start_time": 0.0,
            "end_time": 45.0,
            "duration": 45.0,
            "platform": "instagram_reels",
            "reason": "Why this segment is perfect for this platform",
            "engagement_score": 9.5,
            "hashtag_suggestions": ["#trending", "#viral"],
            "caption_suggestions": "Suggested caption text",
            "content_description": "What happens in this segment"
        }}
    ],
    "platform_recommendations": {{
        "instagram_reels": "Why this content works for Instagram Reels",
        "youtube_shorts": "Why this content works for YouTube Shorts", 
        "tiktok": "Why this content works for TikTok"
    }},
    "editing_tips": "Specific editing suggestions for maximum engagement"
}}

Focus on:
- Complete thoughts and stories (not fragments)
- High-energy moments that last 30+ seconds
- Educational value with full explanations
- Emotional impact with context
- Trending topics with proper setup
- Natural speech boundaries and pauses
- Platform-specific requirements (vertical format, duration limits)
- Hashtag and caption optimization

IMPORTANT: Each segment must be a complete, self-contained piece of content that makes sense on its own.

Return only valid JSON, no additional text."""
    
    def _call_groq_api(self, prompt: str) -> Dict[str, Any]:
        """Make API call to Groq"""
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.7,
            "max_tokens": 4000
        }
        
        response = requests.post(self.base_url, headers=headers, json=data)
        response.raise_for_status()
        
        return response.json()
    
    def _parse_groq_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """Parse and validate Groq API response"""
        
        try:
            content = response['choices'][0]['message']['content']
            
            # Try to parse JSON from the response
            if content.strip().startswith('{'):
                analysis = json.loads(content)
            else:
                # Extract JSON from text if wrapped
                start_idx = content.find('{')
                end_idx = content.rfind('}') + 1
                if start_idx != -1 and end_idx != 0:
                    json_str = content[start_idx:end_idx]
                    analysis = json.loads(json_str)
                else:
                    raise ValueError("No valid JSON found in response")
            
            # Validate required fields
            required_fields = ['recommended_segments', 'platform_recommendations']
            for field in required_fields:
                if field not in analysis:
                    raise ValueError(f"Missing required field: {field}")
            
            return analysis
            
        except (json.JSONDecodeError, KeyError, ValueError) as e:
            console.print(f"❌ Failed to parse Groq response: {e}")
            console.print(f"Raw response: {response}")
            raise
    
    def _fallback_analysis(self, segments: List[Dict]) -> Dict[str, Any]:
        """Fallback analysis when Groq API fails"""
        
        console.print("⚠️ Using fallback analysis (basic keyword-based selection)")
        
        # Create longer segments by combining adjacent segments
        combined_segments = self._combine_segments_for_fallback(segments)
        
        # Select segments with good duration (10-60 seconds for social media)
        good_segments = []
        for seg in combined_segments:
            duration = seg.get('end', 0) - seg.get('start', 0)
            if 10 <= duration <= 60:  # Ideal range for social media
                good_segments.append({
                    "start_time": seg.get('start', 0),
                    "end_time": seg.get('end', 0),
                    "duration": duration,
                    "platform": "all_platforms",
                    "reason": f"Good duration for social media ({duration:.1f}s)",
                    "engagement_score": 7.0,
                    "hashtag_suggestions": ["#content", "#video"],
                    "caption_suggestions": "Check out this interesting moment!",
                    "content_description": f"Segment from {seg.get('start', 0):.1f}s to {seg.get('end', 0):.1f}s"
                })
        
        return {
            "content_summary": "Video content analyzed with fallback method",
            "target_audience": "General audience",
            "viral_potential": "Medium",
            "recommended_segments": good_segments[:10],  # Limit to 10 segments
            "platform_recommendations": {
                "instagram_reels": "Content suitable for Instagram Reels",
                "youtube_shorts": "Content suitable for YouTube Shorts",
                "tiktok": "Content suitable for TikTok"
            },
            "editing_tips": "Use basic editing techniques for social media optimization"
        }
    
    def _combine_segments_for_fallback(self, segments: List[Dict]) -> List[Dict]:
        """Combine adjacent segments to create longer segments for fallback analysis"""
        
        if not segments:
            return []
        
        # Sort segments by start time
        sorted_segments = sorted(segments, key=lambda x: x.get('start', 0))
        
        combined = []
        current_start = sorted_segments[0].get('start', 0)
        current_end = sorted_segments[0].get('end', 0)
        
        for i in range(1, len(sorted_segments)):
            seg = sorted_segments[i]
            seg_start = seg.get('start', 0)
            seg_end = seg.get('end', 0)
            
            # Calculate current duration
            current_duration = current_end - current_start
            
            # If segments are close (within 2 seconds) and total duration is reasonable (< 30 seconds), combine them
            if seg_start - current_end <= 2 and current_duration < 30:
                current_end = max(current_end, seg_end)
            else:
                # Save current combined segment if it's long enough
                if current_duration >= 10:  # Minimum 10 seconds
                    combined.append({
                        "start": current_start,
                        "end": current_end,
                        "text": f"Segment from {current_start:.1f}s to {current_end:.1f}s"
                    })
                
                # Start new segment
                current_start = seg_start
                current_end = seg_end
        
        # Add the last segment
        current_duration = current_end - current_start
        if current_duration >= 10:  # Minimum 10 seconds
            combined.append({
                "start": current_start,
                "end": current_end,
                "text": f"Segment from {current_start:.1f}s to {current_end:.1f}s"
            })
        
        return combined
    
    def get_optimized_segments(self, analysis: Dict[str, Any], max_segments: int = 15) -> List[Dict]:
        """Extract optimized segments from Groq analysis"""
        
        segments = analysis.get('recommended_segments', [])
        
        # Sort by engagement score (highest first)
        segments.sort(key=lambda x: x.get('engagement_score', 0), reverse=True)
        
        # Limit number of segments - use the requested number, not hardcoded limit
        optimized_segments = segments[:max_segments]
        
        # Post-process segments to ensure minimum duration and better boundaries
        processed_segments = self._post_process_segments(optimized_segments)
        
        # Convert to standard format
        result = []
        for seg in processed_segments:
            result.append({
                "start": seg.get('start_time', 0),
                "end": seg.get('end_time', 0),
                "text": seg.get('caption_suggestions', ''),
                "platform": seg.get('platform', 'all'),
                "engagement_score": seg.get('engagement_score', 0),
                "hashtags": seg.get('hashtag_suggestions', []),
                "reason": seg.get('reason', ''),
                "content_description": seg.get('content_description', '')
            })
        
        return result
    
    def _post_process_segments(self, segments: List[Dict]) -> List[Dict]:
        """Post-process segments to ensure minimum duration and better boundaries"""
        
        MIN_DURATION = 30.0  # Minimum 30 seconds
        PREFERRED_DURATION = 45.0  # Preferred 45+ seconds
        
        processed = []
        
        for seg in segments:
            start_time = float(seg.get('start_time', 0))
            end_time = float(seg.get('end_time', 0))
            duration = end_time - start_time
            
            # If segment is too short, extend it
            if duration < MIN_DURATION:
                # Extend the end time to meet minimum duration
                new_end_time = start_time + MIN_DURATION
                
                # If we have a preferred duration, try to extend to that
                if duration < PREFERRED_DURATION:
                    new_end_time = start_time + PREFERRED_DURATION
                
                console.print(f"⚠️ Extending short segment from {duration:.1f}s to {new_end_time - start_time:.1f}s")
                seg['end_time'] = new_end_time
                seg['duration'] = new_end_time - start_time
            
            # Ensure we don't have negative or zero duration
            if seg['end_time'] > seg['start_time']:
                processed.append(seg)
            else:
                console.print(f"⚠️ Skipping invalid segment: {seg['start_time']} - {seg['end_time']}")
        
        return processed

def analyze_video_with_groq(transcript_path: str, video_duration: float = None, max_segments: int = 15) -> Dict[str, Any]:
    """Main function to analyze video content using Groq API"""
    
    try:
        # Load transcript
        with open(transcript_path, 'r', encoding='utf-8') as f:
            transcript_segments = json.load(f)
        
        # Calculate video duration if not provided
        if video_duration is None and transcript_segments:
            video_duration = transcript_segments[-1].get('end', 0)
        
        # Initialize Groq analyzer
        analyzer = GroqAnalyzer()
        
        # Analyze content
        console.print("🤖 Analyzing video content with Groq AI...")
        analysis = analyzer.analyze_content_for_social_media(transcript_segments, video_duration)
        
        # Get optimized segments with the requested number
        optimized_segments = analyzer.get_optimized_segments(analysis, max_segments)
        
        console.print(f"✅ Groq analysis completed! Found {len(optimized_segments)} optimized segments")
        
        return {
            "analysis": analysis,
            "segments": optimized_segments
        }
        
    except Exception as e:
        console.print(f"❌ Groq analysis failed: {e}")
        return None
