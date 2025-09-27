# YouTube Highlighter Auto-Editor

An intelligent YouTube video processor that downloads videos, transcribes them, and uses **Groq AI** to identify viral-worthy segments optimized for social media platforms like Instagram Reels, YouTube Shorts, and TikTok.

## 🚀 Features

- **📝 Subtitle-First Strategy**: Downloads subtitles directly when available (fastest), falls back to audio + Whisper transcription
- **🎵 Audio-First Download Strategy**: Downloads audio first (much smaller/faster) for analysis, then optionally downloads only the important video segments
- **🤖 Groq AI Integration**: Advanced AI-powered content analysis for viral potential
- **🎤 OpenAI Whisper Integration**: High-quality speech-to-text transcription when subtitles aren't available
- **🧠 Smart Segmentation**: Identifies the most engaging, shareable moments (30+ seconds minimum)
- **📱 Platform Optimization**: Tailored recommendations for different social media platforms
- **📊 Engagement Scoring**: AI-powered scoring of content virality potential
- **🏷️ Hashtag & Caption Suggestions**: AI-generated social media optimization
- **🔄 Robust Resume Functionality**: Continues interrupted work from any point
- **🌐 Poor Internet Handling**: Designed for unreliable connections with automatic retries and corruption detection

## 🎯 Perfect For

- **Content Creators** who want to extract viral moments from long videos
- **Social Media Managers** looking for optimized content for different platforms
- **Researchers** analyzing video content for engagement patterns
- **Anyone** working with unreliable internet connections

## 📋 Prerequisites

- Python 3.8+
- FFmpeg (for audio processing)
- Groq API key
- OpenAI Whisper (for transcription when subtitles aren't available)

## 🛠️ Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd auto_editor1
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Install FFmpeg**:
   - **Windows**: Download from [ffmpeg.org](https://ffmpeg.org/download.html)
   - **macOS**: `brew install ffmpeg`
   - **Linux**: `sudo apt install ffmpeg`

4. **Set up Groq API**:
   - Create a `.env` file in the project root
   - Add your Groq API key:
     ```
     GROQ_API_KEY=your_api_key_here
     GROQ_MODEL=llama3-8b-8192
     ```

## 🚀 Usage

### Basic Workflow

```bash
# Process a YouTube video with optimized approach (subtitles first, then audio)
python main_optimized.py "https://www.youtube.com/watch?v=VIDEO_ID"

# Or use the original audio-first approach
python main.py "https://www.youtube.com/watch?v=VIDEO_ID"
```

### Resume Interrupted Work

```bash
# Automatically resume from where you left off
python resume.py
```

### Test the Audio-First Approach

```bash
# Test the new audio-first workflow
python test_audio_first.py
```

## 🔄 How It Works

### 1. **Subtitle-First Download** 📝 (Optimized)
- Attempts to download subtitles directly from YouTube (fastest)
- Falls back to audio + Whisper if subtitles aren't available
- Converts SRT subtitles to JSON format for analysis

### 2. **Audio-First Download** 🎵 (Fallback)
- Downloads audio only (much smaller, faster, more reliable)
- Automatically handles poor internet connections
- Resumes interrupted downloads seamlessly

### 3. **AI-Powered Transcription** 🎤
- Uses OpenAI Whisper for high-quality speech-to-text
- Creates timestamped transcript segments
- Only used when subtitles aren't available

### 4. **Groq AI Analysis** 🤖
- Analyzes content for viral potential
- Identifies target audience and engagement patterns
- Recommends optimal segments for different platforms
- Ensures segments are 30+ seconds with natural boundaries

### 5. **Smart Segment Selection** 🧠
- AI selects the most engaging moments
- Optimized for Instagram Reels, YouTube Shorts, TikTok
- Includes engagement scores and platform recommendations
- Post-processes to ensure minimum duration requirements

### 6. **Optional Video Segment Download** 🎬
- Downloads only the important video segments
- Much more efficient than downloading the full video
- Can be skipped if you only need the analysis

## 📁 Project Structure

```
results/
├── 2025-08-30/
│   ├── project_1/
│   │   ├── audio/           # Downloaded audio files
│   │   ├── transcript/      # Generated transcripts
│   │   ├── segments/        # Downloaded video segments (optional)
│   │   ├── groq_analysis.json    # AI analysis results
│   │   └── selected_segments.json # Selected viral segments
│   └── project_2/
└── ...
```

## 🔄 Resume Functionality

The system automatically detects where your work was interrupted and continues from that exact point:

- **Partial Downloads**: Automatically resumes interrupted audio/video downloads
- **Corruption Detection**: Identifies and removes corrupted files
- **Smart Recovery**: Continues from any stage (download, transcription, analysis)
- **No Data Loss**: All progress is preserved and can be resumed

## 🌐 Poor Internet Handling

The audio-first approach is specifically designed for unreliable internet connections:

- **Smaller Files**: Audio files are 10-100x smaller than video
- **Automatic Retries**: Multiple retry attempts with exponential backoff
- **Corruption Detection**: Verifies file integrity and removes corrupted files
- **Resume Support**: Continues interrupted downloads from where they left off
- **Segment Downloads**: Only downloads the parts that matter

## 🤖 Groq AI Integration

The system uses Groq's fast AI models to:

- **Analyze Content**: Understand video themes and audience
- **Score Engagement**: Predict viral potential
- **Platform Optimization**: Tailor recommendations for different social media
- **Hashtag Suggestions**: Generate relevant hashtags and captions
- **Audience Targeting**: Identify the best audience for each segment

## 📱 Supported Platforms

- **Instagram Reels**: Vertical video optimization
- **YouTube Shorts**: Short-form content analysis
- **TikTok**: Trend-aware segment selection
- **General Social Media**: Universal viral content identification

## 🧪 Testing

Test the system with:

```bash
# Test the complete audio-first workflow
python test_audio_first.py

# Test internet connectivity
python test_connection.py

# Test Groq API integration
python test_groq.py
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file with:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama3-8b-8192
```

### Customization

- **Audio Quality**: Modify audio download settings in `downloader.py`
- **Segment Limits**: Adjust the number of segments downloaded
- **Retry Settings**: Configure retry attempts and timeouts
- **Platform Preferences**: Customize social media platform targeting

## 🚨 Troubleshooting

### Common Issues

1. **Groq API Errors**: Check your API key and internet connection
2. **Download Failures**: The system automatically retries and handles poor connections
3. **Corrupted Files**: Automatically detected and removed
4. **Import Errors**: Ensure all dependencies are installed

### Getting Help

- Check the error messages for specific issues
- Use `python test_connection.py` to diagnose network problems
- Verify your `.env` file is properly configured
- Check that FFmpeg is installed and accessible

## 🔄 Migration from Old Version

If you're upgrading from the previous version:

1. **Backup your projects**: Copy your `results/` folder
2. **Update dependencies**: Run `pip install -r requirements.txt`
3. **Test the new system**: Use `python test_audio_first.py`
4. **Migrate old projects**: Use `python resume.py` to continue old work

## 📈 Performance Benefits

- **10-100x faster downloads** (audio vs video)
- **Better reliability** on poor internet connections
- **Automatic corruption handling** and recovery
- **Smart resume functionality** from any interruption point
- **Efficient segment-only downloads** when needed

## 🤝 Contributing

Contributions are welcome! Areas for improvement:

- Additional AI model integrations
- More social media platform optimizations
- Enhanced corruption detection algorithms
- Better resume functionality
- Performance optimizations

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- **Groq AI** for fast, reliable AI analysis
- **OpenAI Whisper** for high-quality speech-to-text transcription
- **yt-dlp** for robust YouTube downloading and subtitle extraction
- **FFmpeg** for audio/video processing

## 📞 Support

For issues and questions:

1. Check the troubleshooting section above
2. Review error messages carefully
3. Test with the provided test scripts
4. Ensure your environment is properly configured

---

**🎉 Ready to extract viral moments from any YouTube video with AI-powered intelligence!** 