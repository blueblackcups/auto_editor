#!/usr/bin/env python3
"""
Test script for Groq API integration
"""

import os
import json
from rich import print
from rich.console import Console

console = Console()

def test_groq_integration():
    """Test if Groq integration is working"""
    
    print("🧪 Testing Groq API Integration...")
    print("=" * 50)
    
    # Test 1: Check if .env file exists
    if os.path.exists('.env'):
        print("✅ .env file found")
    else:
        print("⚠️ .env file not found - create one from env_template.txt")
        print("   This will disable Groq AI features")
    
    # Test 2: Check environment variables
    api_key = os.getenv('GROQ_API_KEY')
    model = os.getenv('GROQ_MODEL', 'llama3-8b-8192')
    
    if api_key and api_key != 'your_groq_api_key_here':
        print(f"✅ GROQ_API_KEY found: {api_key[:10]}...")
        print(f"✅ GROQ_MODEL: {model}")
    else:
        print("❌ GROQ_API_KEY not set or still using placeholder")
        print("   Set your actual API key in .env file")
    
    # Test 3: Test module imports
    try:
        from groq_analyzer import GroqAnalyzer
        print("✅ GroqAnalyzer module imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import GroqAnalyzer: {e}")
        return False
    
    # Test 4: Test basic functionality
    try:
        # Create a dummy transcript for testing
        test_transcript = [
            {"start": 0, "end": 10, "text": "This is a test segment for Groq analysis"},
            {"start": 10, "end": 20, "text": "Another test segment with interesting content"},
            {"start": 20, "end": 30, "text": "Final test segment for demonstration"}
        ]
        
        # Save test transcript
        with open('test_transcript.json', 'w') as f:
            json.dump(test_transcript, f)
        
        print("✅ Test transcript created")
        
        # Test Groq analyzer initialization
        if api_key and api_key != 'your_groq_api_key_here':
            try:
                analyzer = GroqAnalyzer()
                print("✅ GroqAnalyzer initialized successfully")
                
                # Test analysis (this will make an actual API call)
                print("🤖 Testing Groq API call...")
                analysis = analyzer.analyze_content_for_social_media(test_transcript, 30.0)
                
                if analysis:
                    print("✅ Groq API analysis successful!")
                    print(f"   Found {len(analysis.get('recommended_segments', []))} recommended segments")
                else:
                    print("❌ Groq API analysis failed")
                    
            except Exception as e:
                print(f"❌ Groq API test failed: {e}")
                print("   This might be due to invalid API key or network issues")
        else:
            print("⚠️ Skipping API test - no valid API key")
        
        # Cleanup
        if os.path.exists('test_transcript.json'):
            os.remove('test_transcript.json')
            print("✅ Test files cleaned up")
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False
    
    print("\n🎉 Groq integration test completed!")
    return True

if __name__ == "__main__":
    test_groq_integration()

