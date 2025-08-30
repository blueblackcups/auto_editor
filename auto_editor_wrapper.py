# auto_editor_wrapper.py

import os
import subprocess
from rich import print

def edit_video(video_path, transcript_path, output_dir):
    """
    Edit video using Auto-Editor CLI tool based on selected segments.
    Expects segments in format: [{"start": float, "end": float, "text": str}]
    """
    try:
        from segment_selector import select_segments
        
        segments = select_segments(transcript_path)
        if not segments:
            print("⚠️ هیچ بخشی برای ویرایش یافت نشد.")
            return None

        # Create timeline file for Auto-Editor
        timeline_path = os.path.join(output_dir, "timeline.txt")
        with open(timeline_path, "w") as f:
            for seg in segments:
                start = seg.get("start", 0)
                end = seg.get("end", 0)
                f.write(f"{start:.2f} --> {end:.2f}\n")

        output_path = os.path.join(output_dir, "edited.mp4")

        command = [
            "auto-editor",
            video_path,
            "--edit", "timemarks",
            "--cut-timeline", timeline_path,
            "--output", output_path
        ]

        print("▶️ اجرای Auto-Editor...")
        subprocess.run(command, check=True)
        
        # Clean up timeline file
        os.remove(timeline_path)
        
        print(f"✅ ویدیو ویرایش شده ذخیره شد: {output_path}")
        return output_path
        
    except subprocess.CalledProcessError as e:
        print(f"❌ خطا در اجرای Auto-Editor: {e}")
        return None
    except Exception as e:
        print(f"❌ خطای کلی در edit_video: {e}")
        return None
