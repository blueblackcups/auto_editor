# editor.py

import os
from moviepy import VideoFileClip
from rich import print
from rich.progress import Progress, SpinnerColumn, TextColumn

def cut_segments(video_path, segments, output_dir):
    """
    Cut video into segments based on selected timestamps.
    Expects segments in format: [{"start": float, "end": float, "text": str}]
    """
    if not segments:
        print("⚠️ هیچ بخشی برای برش یافت نشد.")
        return
    
    os.makedirs(output_dir, exist_ok=True)
    base_name = os.path.splitext(os.path.basename(video_path))[0]
    
    print(f"🎬 شروع برش {len(segments)} بخش...")
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=None
    ) as progress:
        task = progress.add_task("برش ویدیو...", total=len(segments))
        
        for i, seg in enumerate(segments, 1):
            try:
                start = seg.get('start', 0)
                end = seg.get('end', 0)
                text = seg.get('text', '')
                
                # Validate timestamps
                if start >= end:
                    print(f"⚠️ بازه {i} نامعتبر است (start: {start}, end: {end})")
                    continue
                
                out_path = os.path.join(output_dir, f"{base_name}_clip_{i:02d}.mp4")
                
                # Load and cut video
                clip = VideoFileClip(video_path).subclip(start, end)
                clip.write_videofile(
                    out_path, 
                    codec='libx264', 
                    audio_codec='aac', 
                    verbose=False, 
                    logger=None
                )
                clip.close()
                
                print(f"[green]✅ کلیپ {i} ذخیره شد → {out_path}[/green]")
                if text:
                    print(f"   📝 متن: {text[:100]}{'...' if len(text) > 100 else ''}")
                    
            except Exception as e:
                print(f"[red]❌ خطا در برش کلیپ {i}: {e}[/red]")
            finally:
                progress.advance(task)
    
    print(f"🎉 برش {len(segments)} بخش کامل شد!")
