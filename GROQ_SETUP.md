# 🚀 Groq API Setup Guide

## What is Groq?
Groq is a lightning-fast AI inference platform that provides access to powerful language models like Llama 3, Mixtral, and Gemma. It's perfect for analyzing video content and optimizing it for social media platforms.

## 🔑 Getting Your Groq API Key

1. **Visit [Groq Console](https://console.groq.com/)**
2. **Sign up/Login** to your account
3. **Navigate to API Keys** section
4. **Create a new API key**
5. **Copy the API key** (it starts with `gsk_...`)

## 📁 Setting Up Environment Variables

### Option 1: Create .env file (Recommended)
1. **Rename** `env_template.txt` to `.env`
2. **Edit** the `.env` file:
   ```bash
   GROQ_API_KEY=gsk_your_actual_api_key_here
   GROQ_MODEL=llama3-8b-8192
   ```

### Option 2: Set System Environment Variables
- **Windows PowerShell:**
  ```powershell
  $env:GROQ_API_KEY="gsk_your_actual_api_key_here"
  $env:GROQ_MODEL="llama3-8b-8192"
  ```

- **Windows Command Prompt:**
  ```cmd
  set GROQ_API_KEY=gsk_your_actual_api_key_here
  set GROQ_MODEL=llama3-8b-8192
  ```

## 🧪 Testing the Integration

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Test Groq connection:**
   ```bash
   python -c "from groq_analyzer import GroqAnalyzer; print('✅ Groq integration ready!')"
   ```

## 🎯 Available Models

- **`llama3-8b-8192`** - Fast, good quality (default)
- **`llama3-70b-8192`** - Higher quality, slower
- **`mixtral-8x7b-32768`** - Balanced performance
- **`gemma2-9b-it`** - Google's model, good for content

## 🔄 How It Works

1. **Video Processing:** Downloads and transcribes YouTube videos
2. **AI Analysis:** Groq analyzes transcript for social media optimization
3. **Smart Selection:** Identifies viral-worthy segments with engagement scores
4. **Platform Optimization:** Tailors content for Instagram Reels, YouTube Shorts, TikTok
5. **Video Cutting:** Creates optimized clips using FFmpeg

## 💡 Features

- **Intelligent Content Analysis** - AI identifies high-engagement moments
- **Platform-Specific Optimization** - Tailored for each social media platform
- **Hashtag & Caption Suggestions** - AI-generated content optimization
- **Engagement Scoring** - Rate segments by viral potential
- **Fallback Support** - Works even if Groq API is unavailable

## 🚨 Troubleshooting

### "GROQ_API_KEY not found"
- Check if `.env` file exists and contains your API key
- Verify the API key format: `gsk_...`
- Restart your terminal after setting environment variables

### "Module not found" errors
- Install dependencies: `pip install -r requirements.txt`
- Check Python version compatibility

### API rate limits
- Groq has generous free tier limits
- If you hit limits, wait a few minutes and retry

## 📊 Example Output

```
🤖 Using Groq AI for intelligent content analysis...
✅ Groq AI selected 15 optimized segments for social media
📊 Content Summary: Educational content about venomous snakes
🎯 Target Audience: Wildlife enthusiasts and educational content consumers
🚀 Viral Potential: High

📝 Sample AI-optimized segments:
  1. [45.2s - 60.1s] instagram_reels (Score: 9.8)
     💡 High-energy moment showing snake behavior
  2. [120.5s - 135.2s] youtube_shorts (Score: 9.5)
     💡 Educational value about snake identification
  3. [180.1s - 195.3s] tiktok (Score: 9.2)
     💡 Trending topic with visual appeal
```

## 🎉 Ready to Go!

Once you've set up your Groq API key, the system will automatically:
- Use AI-powered content analysis
- Select the most engaging segments
- Optimize for social media platforms
- Provide hashtag and caption suggestions
- Fall back to basic selection if needed

**Happy content creating! 🎬✨**
