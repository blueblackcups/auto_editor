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

Please provide your analysis in the following JSON format:
{{
    "content_summary": "Brief summary of the video content",
    "target_audience": "Who would find this content most interesting",
    "viral_potential": "High/Medium/Low - based on trending topics and engagement factors",
    "recommended_segments": [
        {{
            "start_time": 0.0,
            "end_time": 15.0,
            "duration": 15.0,
            "platform": "instagram_reels",
            "reason": "Why this segment is perfect for this platform",
            "engagement_score": 9.5,
            "hashtag_suggestions": ["#trending", "#viral"],
            "caption_suggestions": "Suggested caption text"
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
- High-energy moments
- Educational value
- Emotional impact
- Trending topics
- Platform-specific requirements (vertical format, duration limits)
- Hashtag and caption optimization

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
        
        # Simple fallback: select segments with good duration
        good_segments = []
        for seg in segments:
            duration = seg.get('end', 0) - seg.get('start', 0)
            if 5 <= duration <= 30:  # Good for social media
                good_segments.append({
                    "start_time": seg.get('start', 0),
                    "end_time": seg.get('end', 0),
                    "duration": duration,
                    "platform": "all_platforms",
                    "reason": "Duration suitable for social media",
                    "engagement_score": 7.0,
                    "hashtag_suggestions": ["#content", "#video"],
                    "caption_suggestions": "Check out this interesting moment!"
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
    
    def get_optimized_segments(self, analysis: Dict[str, Any], max_segments: int = 15) -> List[Dict]:
        """Extract optimized segments from Groq analysis"""
        
        segments = analysis.get('recommended_segments', [])
        
        # Sort by engagement score (highest first)
        segments.sort(key=lambda x: x.get('engagement_score', 0), reverse=True)
        
        # Limit number of segments
        optimized_segments = segments[:max_segments]
        
        # Convert to standard format
        result = []
        for seg in optimized_segments:
            result.append({
                "start": seg.get('start_time', 0),
                "end": seg.get('end_time', 0),
                "text": seg.get('caption_suggestions', ''),
                "platform": seg.get('platform', 'all'),
                "engagement_score": seg.get('engagement_score', 0),
                "hashtags": seg.get('hashtag_suggestions', []),
                "reason": seg.get('reason', '')
            })
        
        return result

def analyze_video_with_groq(transcript_path: str, video_duration: float = None) -> Dict[str, Any]:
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
        
        # Get optimized segments
        optimized_segments = analyzer.get_optimized_segments(analysis)
        
        console.print(f"✅ Groq analysis completed! Found {len(optimized_segments)} optimized segments")
        
        return {
            "analysis": analysis,
            "segments": optimized_segments
        }
        
    except Exception as e:
        console.print(f"❌ Groq analysis failed: {e}")
        return None
