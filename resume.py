# resume.py

import os
import sys
import json
from rich import print
from rich.console import Console
from rich.panel import Panel

# Add current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from config import OUTPUT_DIR
from downloader import verify_video_file, verify_audio_file, download_audio_first, download_video_segment

console = Console()

def find_latest_project():
    """Find the most recent project that can be resumed"""
    if not os.path.exists(OUTPUT_DIR):
        return None
    
    # Get all date folders
    date_folders = [d for d in os.listdir(OUTPUT_DIR) if os.path.isdir(os.path.join(OUTPUT_DIR, d))]
    if not date_folders:
        return None
    
    # Sort by date (newest first)
    date_folders.sort(reverse=True)
    
    # Look in the most recent date folder
    latest_date = date_folders[0]
    date_path = os.path.join(OUTPUT_DIR, latest_date)
    
    # Find the highest project number
    project_folders = [d for d in os.listdir(date_path) if d.startswith("project_")]
    if not project_folders:
        return None
    
    # Sort by project number (highest first)
    project_folders.sort(key=lambda x: int(x.split('_')[1]), reverse=True)
    latest_project = project_folders[0]
    
    return os.path.join(date_path, latest_project)

def check_project_status(project_path):
    """Check what stage the project is at"""
    status = {
        'has_audio': False,
        'has_video': False,
        'has_transcript': False,
        'has_analysis': False,
        'has_segments': False,
        'audio_path': None,
        'video_path': None,
        'transcript_path': None,
        'analysis_path': None,
        'segments_path': None
    }
    
    # Check for audio file
    audio_dir = os.path.join(project_path, "audio")
    if os.path.exists(audio_dir):
        audio_files = [f for f in os.listdir(audio_dir) if f.endswith(('.mp3', '.m4a', '.wav', '.ogg', '.flac'))]
        status['has_audio'] = len(audio_files) > 0
        if status['has_audio']:
            status['audio_path'] = os.path.join(audio_dir, audio_files[0])
    
    # Check for original video (if using old approach)
    original_dir = os.path.join(project_path, "original")
    if os.path.exists(original_dir):
        video_files = [f for f in os.listdir(original_dir) if f.endswith(('.mp4', '.avi', '.mov'))]
        status['has_video'] = len(video_files) > 0
        if status['has_video']:
            status['video_path'] = os.path.join(original_dir, video_files[0])
    
    # Check for transcript
    transcript_dir = os.path.join(project_path, "transcript")
    if os.path.exists(transcript_dir):
        transcript_files = [f for f in os.listdir(transcript_dir) if f.endswith('.json')]
        status['has_transcript'] = len(transcript_files) > 0
        if status['has_transcript']:
            status['transcript_path'] = os.path.join(transcript_dir, transcript_files[0])
    
    # Check for Groq analysis
    analysis_file = os.path.join(project_path, "groq_analysis.json")
    status['has_analysis'] = os.path.exists(analysis_file)
    if status['has_analysis']:
        status['analysis_path'] = analysis_file
    
    # Check for selected segments
    segments_file = os.path.join(project_path, "selected_segments.json")
    status['has_segments'] = os.path.exists(segments_file)
    if status['has_segments']:
        status['segments_path'] = segments_file
    
    return status

def auto_resume():
    """Automatically resume from where the process failed"""
    console.print(Panel.fit("🔄 YouTube Highlighter - Auto Resume", style="bold blue"))
    
    # Find the latest project
    project_path = find_latest_project()
    if not project_path:
        console.print("❌ No projects found. Run main.py first to create a project.")
        return
    
    console.print(f"📁 Found project: {os.path.basename(project_path)}")
    
    # Check current status
    status = check_project_status(project_path)
    
    # Show what we have
    if status['has_audio']:
        console.print(f"✅ Audio: {os.path.basename(status['audio_path'])}")
    if status['has_video']:
        console.print(f"✅ Video: {os.path.basename(status['video_path'])}")
    if status['has_transcript']:
        console.print(f"✅ Transcript: {os.path.basename(status['transcript_path'])}")
    if status['has_analysis']:
        console.print("✅ Groq AI Analysis: Available")
    if status['has_segments']:
        console.print("✅ Selected Segments: Available")
    
    # Determine what needs to be done
    if not status['has_audio'] and not status['has_video']:
        console.print("❌ No audio or video found. Cannot resume.")
        console.print("💡 Try running main.py again to download the content.")
        return
    
    # Check if audio/video is corrupted
    if status['has_audio'] and status['audio_path']:
        is_valid, message = verify_audio_file(status['audio_path'])
        if not is_valid:
            console.print(f"⚠️ Audio file is corrupted: {message}")
            console.print("🗑️ Removing corrupted audio...")
            try:
                os.remove(status['audio_path'])
                console.print("✅ Corrupted audio removed")
                status['has_audio'] = False
                status['audio_path'] = None
            except Exception as e:
                console.print(f"❌ Could not remove corrupted audio: {e}")
                return
    
    if status['has_video'] and status['video_path']:
        is_valid, message = verify_video_file(status['video_path'])
        if not is_valid:
            console.print(f"⚠️ Video file is corrupted: {message}")
            console.print("🗑️ Removing corrupted video...")
            try:
                os.remove(status['video_path'])
                console.print("✅ Corrupted video removed")
                status['has_video'] = False
                status['video_path'] = None
            except Exception as e:
                console.print(f"❌ Could not remove corrupted video: {e}")
                return
    
    # If we have audio but no transcript, transcribe it
    if status['has_audio'] and not status['has_transcript']:
        console.print("\n📝 Transcribing audio...")
        try:
            from transcriber import transcribe_audio_file
            transcript_dir = os.path.join(project_path, "transcript")
            transcript_path = transcribe_audio_file(status['audio_path'], transcript_dir)
            if transcript_path:
                console.print("✅ Transcript created successfully")
                status['has_transcript'] = True
                status['transcript_path'] = transcript_path
            else:
                console.print("❌ Failed to create transcript")
                return
        except Exception as e:
            console.print(f"❌ Error during transcription: {e}")
            return
    
    # If we have transcript but no analysis, run Groq analysis
    if status['has_transcript'] and not status['has_analysis']:
        console.print("\n🤖 Running Groq AI analysis...")
        try:
            from groq_analyzer import analyze_video_with_groq
            analysis_result = analyze_video_with_groq(status['transcript_path'])
            
            if analysis_result:
                # Save analysis results
                analysis_file = os.path.join(project_path, "groq_analysis.json")
                try:
                    with open(analysis_file, 'w', encoding='utf-8') as f:
                        json.dump(analysis_result, f, indent=2, ensure_ascii=False)
                    console.print("💾 Saved Groq AI analysis results")
                    status['has_analysis'] = True
                    status['analysis_path'] = analysis_file
                    
                    # Show analysis summary
                    analysis = analysis_result.get('analysis', {})
                    if analysis:
                        console.print(f"\n📊 Content Summary: {analysis.get('content_summary', 'N/A')}")
                        console.print(f"🎯 Target Audience: {analysis.get('target_audience', 'N/A')}")
                        console.print(f"🚀 Viral Potential: {analysis.get('viral_potential', 'N/A')}")
                    
                    segments = analysis_result.get('segments', [])
                    if segments:
                        console.print(f"\n📝 AI-optimized segments: {len(segments)}")
                        console.print("Sample segments:")
                        for i, seg in enumerate(segments[:3]):
                            platform = seg.get('platform', 'all')
                            score = seg.get('engagement_score', 0)
                            console.print(f"  {i+1}. [{seg['start']:.1f}s - {seg['end']:.1f}s] {platform} (Score: {score})")
                    
                except Exception as e:
                    console.print(f"⚠️ Warning: Could not save analysis: {e}")
                
                console.print("✅ Groq AI analysis completed!")
            else:
                console.print("❌ Groq AI analysis failed")
                return
            
        except ImportError as e:
            console.print(f"❌ Import error: {e}")
            console.print("Make sure groq_analyzer module is available")
            return
        except Exception as e:
            console.print(f"❌ Error during Groq analysis: {e}")
            return
    
    # If we have analysis but no segments, extract segments
    if status['has_analysis'] and not status['has_segments']:
        console.print("\n📋 Extracting selected segments...")
        try:
            with open(status['analysis_path'], 'r', encoding='utf-8') as f:
                analysis_data = json.load(f)
            
            segments = analysis_data.get('segments', [])
            if segments:
                segments_file = os.path.join(project_path, "selected_segments.json")
                try:
                    with open(segments_file, 'w', encoding='utf-8') as f:
                        json.dump(segments, f, indent=2, ensure_ascii=False)
                    console.print(f"💾 Saved {len(segments)} selected segments")
                    status['has_segments'] = True
                    status['segments_path'] = segments_file
                except Exception as e:
                    console.print(f"⚠️ Warning: Could not save segments: {e}")
            else:
                console.print("❌ No segments found in analysis")
                return
        except Exception as e:
            console.print(f"❌ Error reading analysis: {e}")
            return
    
    # If we have segments but no video segments downloaded, offer to download them
    if status['has_segments'] and not os.path.exists(os.path.join(project_path, "segments")):
        console.print("\n🎬 Video segments not yet downloaded.")
        console.print("💡 You can download them now or later.")
        
        try:
            download_now = input("❓ Download video segments now? (y/n): ").lower().strip()
            if download_now in ['y', 'yes']:
                # Load stored project metadata if available
                meta_path = os.path.join(project_path, "project_meta.json")
                url = None
                desired_num_clips = None
                if os.path.exists(meta_path):
                    try:
                        with open(meta_path, 'r', encoding='utf-8') as f:
                            meta = json.load(f)
                        url = meta.get('youtube_url')
                        desired_num_clips = meta.get('desired_num_clips')
                        if url:
                            console.print("🔗 Loaded stored YouTube URL from project metadata.")
                    except Exception:
                        pass
                if not url:
                    console.print("⚠️ Note: Original YouTube URL not stored. You'll need to provide it.")
                    url = input("🔗 Enter the original YouTube URL: ").strip()
                
                if url:
                    segments_dir = os.path.join(project_path, "segments")
                    os.makedirs(segments_dir, exist_ok=True)
                    
                    # Load segments
                    with open(status['segments_path'], 'r', encoding='utf-8') as f:
                        selected_segments = json.load(f)
                    # If user provides "n" via CLI, respect it; else use stored desired_num_clips
                    cli_desired = None
                    # Parse CLI args like: python resume.py n 4  or  n=4
                    if len(sys.argv) >= 2:
                        tokens = sys.argv[1:]
                        for i, token in enumerate(tokens):
                            low = token.lower()
                            if low in ("n", "-n", "--n") and i + 1 < len(tokens):
                                try:
                                    cli_desired = max(1, int(tokens[i + 1]))
                                except Exception:
                                    pass
                                break
                            if low.startswith("n="):
                                try:
                                    cli_desired = max(1, int(low.split("=", 1)[1]))
                                except Exception:
                                    pass
                                break
                    if cli_desired is not None:
                        desired_num_clips = cli_desired
                    
                    # Normalize and limit segments
                    normalized_segments = []
                    for seg in selected_segments:
                        try:
                            start = float(seg.get('start', 0))
                            end = float(seg.get('end', 0))
                            if end > start:
                                seg['start'] = start
                                seg['end'] = end
                                normalized_segments.append(seg)
                        except Exception:
                            continue
                    if desired_num_clips:
                        normalized_segments = normalized_segments[:desired_num_clips]
                    
                    successful_downloads = 0
                    total_to_download = len(normalized_segments)
                    for i, segment in enumerate(normalized_segments):
                        start_time = segment.get('start', 0)
                        end_time = segment.get('end', 0)
                        
                        if end_time > start_time:
                            console.print(f"\n📥 Downloading segment {i+1}/{total_to_download}: {start_time:.1f}s - {end_time:.1f}s")
                            segment_path = download_video_segment(url, start_time, end_time, segments_dir)
                            if segment_path:
                                successful_downloads += 1
                                console.print(f"✅ Segment {i+1} downloaded successfully")
                            else:
                                console.print(f"❌ Failed to download segment {i+1}")
                        else:
                            console.print(f"⚠️ Skipping invalid segment {i+1}: invalid time range")
                    
                    console.print(f"\n📊 Download Summary: {successful_downloads}/{total_to_download} segments downloaded")
                else:
                    console.print("⏭️ Skipping segment download.")
            else:
                console.print("⏭️ Skipping segment download.")
        except KeyboardInterrupt:
            console.print("\n⏭️ Segment download cancelled by user.")
    
    console.print("\n🎉 Resume completed successfully!")
    console.print("\n💡 Next steps:")
    console.print("   - Review Groq AI analysis in groq_analysis.json")
    console.print("   - Check selected segments in selected_segments.json")
    console.print("   - Use your preferred video editor to cut the segments")
    console.print("   - Optimize for social media platforms")

def main():
    """Main function - just auto-resume"""
    try:
        auto_resume()
    except KeyboardInterrupt:
        console.print("\n⚠️ Operation cancelled by user.")
    except Exception as e:
        console.print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
