import sys
import os
from datetime import datetime
from rich import print
from rich.progress import Progress, SpinnerColumn, TextColumn
from downloader import download_video
from transcriber import transcribe_audio
from auto_editor_wrapper import edit_video
from segment_selector import select_segments
from editor import cut_segments
from config import create_project_folder

def main():
    print("🚀 YouTube Highlighter Auto-Editor Started!")
    print("=" * 50)

    # Check if a link is provided
    if len(sys.argv) < 2:
        print("⚠️ Please provide a YouTube video link.")
        print("Example: python main.py https://youtube.com/watch?v=...")
        return
    input_arg = sys.argv[1]
    
    try:
        # Create project structure using config
        output_dir = create_project_folder()
        print(f"📁 New project created: {output_dir}")

        # Get subdirectory paths
        original_dir = os.path.join(output_dir, "original")
        audio_dir = os.path.join(output_dir, "audio")
        transcript_dir = os.path.join(output_dir, "transcript")
        edited_dir = os.path.join(output_dir, "edited")
        final_dir = os.path.join(output_dir, "final")

        # Download video
        print("\n🔽 Downloading video from link...")
        video_path = download_video(input_arg, original_dir)
        if not video_path:
            print("❌ Failed to download video.")
            return

        # Transcribe audio
        print("\n📝 Translating audio to text...")
        transcript_path = transcribe_audio(video_path, audio_dir, transcript_dir)
        if not transcript_path:
            print("❌ Failed to translate audio to text.")
            return

        # Select important segments
        print("\n🧠 Selecting important segments from transcript...")
        selected_segments = select_segments(transcript_path)
        if not selected_segments:
            print("❌ Failed to select appropriate segments.")
            return

        # Cut video segments
        print("\n🎬 Cutting video segments...")
        cut_segments(video_path, selected_segments, edited_dir)

        # Final editing with Auto-Editor
        print("\n✂️ Editing video based on transcript...")
        final_video_path = edit_video(video_path, transcript_path, final_dir)
        if not final_video_path:
            print("❌ Video editing failed.")
            return

        print("\n" + "=" * 50)
        print("🎉 The project has been completed successfully!")
        print(f"✅ Final video: {final_video_path}")
        print(f"📁 Entire project: {output_dir}")
        print(f"📊 Number of selected segments: {len(selected_segments)}")
        
    except KeyboardInterrupt:
        print("\n⚠️ The project has been stopped by the user.")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

