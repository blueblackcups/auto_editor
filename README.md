# YouTube Highlighter Auto-Editor 🎬

An intelligent Python tool that automatically downloads YouTube videos, transcribes them, selects important segments, and creates edited highlights.

## ✨ Features

- **Automatic Download**: Downloads YouTube videos using yt-dlp
- **Speech-to-Text**: Converts audio to text using OpenAI Whisper
- **Smart Segmentation**: Automatically selects important video segments
- **Video Editing**: Cuts and edits videos using MoviePy and Auto-Editor
- **Silence Removal**: Optional audio processing to remove silent parts
- **Project Organization**: Organizes projects by date with auto-incrementing IDs
- **Rich UI**: Beautiful console interface with progress tracking

## 🚀 Installation

### Prerequisites

1. **Python 3.8+** installed on your system
2. **FFmpeg** installed and available in PATH
3. **Auto-Editor** CLI tool (optional, for advanced editing)

### Install FFmpeg

#### Windows:
```bash
# Using chocolatey
choco install ffmpeg

# Or download from https://ffmpeg.org/download.html
```

#### macOS:
```bash
# Using Homebrew
brew install ffmpeg
```

#### Linux:
```bash
# Ubuntu/Debian
sudo apt update && sudo apt install ffmpeg

# CentOS/RHEL
sudo yum install ffmpeg
```

### Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Install Auto-Editor (Optional)

```bash
pip install auto-editor
```

## 📖 Usage

### Basic Usage

```bash
python main.py "https://www.youtube.com/watch?v=VIDEO_ID"
```

### Example

```bash
python main.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
```

### What Happens

1. **Download**: Downloads the YouTube video to `results/YYYY-MM-DD/project_N/original/`
2. **Transcribe**: Converts audio to text using Whisper
3. **Select Segments**: Automatically identifies important parts
4. **Edit**: Creates individual clips and final edited video
5. **Organize**: Saves everything in organized project folders

## 📁 Project Structure

```
results/
├── 2025-01-15/
│   ├── project_1/
│   │   ├── original/     # Downloaded video
│   │   ├── audio/        # Extracted audio
│   │   ├── transcript/   # Whisper transcript
│   │   ├── edited/       # Individual clips
│   │   └── final/        # Final edited video
│   └── project_2/
└── 2025-01-16/
    └── project_1/
```

## ⚙️ Configuration

Edit `config.py` to customize:

- **Whisper Model**: Choose between `tiny`, `base`, `small`, `medium`, `large`
- **Output Directory**: Change base output path
- **Project Structure**: Modify subdirectory names

## 🔧 Customization

### Modify Segment Selection

Edit `segment_selector.py` to change how important segments are identified:

```python
# Change keywords for different content types
keywords = ["architecture", "problem", "solution", "component", "security", "performance"]

# Adjust duration constraints
min_duration = 3.0  # Minimum segment length in seconds
max_duration = 30.0 # Maximum segment length in seconds
```

### Audio Processing

Use `audio_tools.py` to remove silence:

```python
from audio_tools import remove_silence

# Remove silence from video
cleaned_video = remove_silence(
    input_path="video.mp4",
    silence_thresh=-30.0,    # Silence threshold in dB
    silence_duration=0.5     # Minimum silence duration to remove
)
```

## 🐛 Troubleshooting

### Common Issues

1. **FFmpeg not found**: Install FFmpeg and ensure it's in your PATH
2. **Whisper model download fails**: Check internet connection and try again
3. **Video download fails**: Verify YouTube URL and check yt-dlp installation
4. **Memory issues**: Use smaller Whisper models (tiny/base instead of large)

### Error Messages

- `❌ دانلود ویدیو با مشکل مواجه شد`: Video download failed
- `❌ تبدیل گفتار به متن با مشکل مواجه شد`: Transcription failed
- `❌ انتخاب بازه‌های مناسب شکست خورد`: Segment selection failed

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- **yt-dlp**: YouTube video downloading
- **OpenAI Whisper**: Speech-to-text transcription
- **MoviePy**: Video editing and manipulation
- **Auto-Editor**: Automated video editing
- **Rich**: Beautiful terminal output

## 📞 Support

If you encounter issues or have questions:

1. Check the troubleshooting section
2. Search existing issues
3. Create a new issue with detailed information

---

**Happy Video Editing! 🎉** 