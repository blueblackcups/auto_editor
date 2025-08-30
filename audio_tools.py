# audio_tools.py

import os
import subprocess
from rich import print

def remove_silence(input_path: str, output_path: str = None, silence_thresh: float = -30.0, silence_duration: float = 0.5) -> str:
    """
    Remove silence from video using ffmpeg.
    
    Args:
        input_path: Path to input video file
        output_path: Path for output file (auto-generated if None)
        silence_thresh: Silence threshold in dB (default: -30.0)
        silence_duration: Minimum silence duration to remove in seconds (default: 0.5)
    
    Returns:
        Path to the processed video file
    """
    # Validate input file
    if not os.path.exists(input_path):
        print(f"❌ Input file not found: {input_path}")
        return input_path
    
    if not os.path.isfile(input_path):
        print(f"❌ Input path is not a file: {input_path}")
        return input_path
    
    # Generate output path if not provided
    if output_path is None:
        base, ext = os.path.splitext(input_path)
        output_path = base + "_nosilence.mp4"
    
    # Check if output directory exists
    output_dir = os.path.dirname(output_path)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)
    
    print("🎧 Removing silence...")
    print(f"   📁 Input: {input_path}")
    print(f"   📁 Output: {output_path}")
    print(f"   🔊 Silence threshold: {silence_thresh} dB")
    print(f"   ⏱️ Minimum silence duration: {silence_duration} seconds")

    # FFmpeg filter for removing silence from video
    command = [
        "ffmpeg", "-i", input_path,
        "-af", f"silenceremove=start_periods=1:start_duration={silence_duration}:start_threshold={silence_thresh}dB",
        "-c:v", "copy",  # Copy video stream without re-encoding
        "-c:a", "aac",   # Re-encode audio to AAC for compatibility
        output_path,
        "-y"  # Overwrite output file if it exists
    ]

    try:
        # Run FFmpeg command
        result = subprocess.run(
            command, 
            check=True, 
            capture_output=True, 
            text=True
        )
        
        # Verify output file was created
        if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
            input_size = os.path.getsize(input_path)
            output_size = os.path.getsize(output_path)
            size_diff = input_size - output_size
            
            print(f"✅ Silence removed: {output_path}")
            print(f"   📊 File size: {input_size / (1024*1024):.1f} MB → {output_size / (1024*1024):.1f} MB")
            if size_diff > 0:
                print(f"   💾 Savings: {size_diff / (1024*1024):.1f} MB")
            
            return output_path
        else:
            print("❌ Output file not created or empty.")
            return input_path
            
    except subprocess.CalledProcessError as e:
        print(f"❌ Error in removing silence (FFmpeg): {e}")
        if e.stderr:
            print(f"   🔍 Error details: {e.stderr}")
        return input_path
    except FileNotFoundError:
        print("❌ FFmpeg not found. Please install it.")
        return input_path
    except Exception as e:
        print(f"❌ Unexpected error in remove_silence: {e}")
        return input_path
