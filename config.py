# config.py

import os
from datetime import datetime

# Base output directory - now consistent with main.py
OUTPUT_DIR = "results"

# Whisper model size for speech-to-text (tiny, base, small, medium, large)
WHISPER_MODEL = "base"  # Changed from "large" to "base" for faster processing

# Function to get the path for today's date
def get_today_output_folder():
    today = datetime.now().strftime("%Y-%m-%d")
    path = os.path.join(OUTPUT_DIR, today)
    os.makedirs(path, exist_ok=True)
    return path

# Function to create a new project folder with all subdirectories
def create_project_folder(project_id=None):
    today_folder = get_today_output_folder()
    
    if project_id is None:
        # Find next project ID
        existing_projects = [
            d for d in os.listdir(today_folder)
            if os.path.isdir(os.path.join(today_folder, d)) and d.startswith("project_")
        ] if os.path.exists(today_folder) else []
        
        project_id = len(existing_projects) + 1
    
    # Create project folder with auto-incrementing ID
    project_folder = os.path.join(today_folder, f"project_{project_id}")
    
    # Create all subdirectories - now consistent with main.py
    subdirs = ["original", "audio", "transcript", "edited", "final"]
    for subdir in subdirs:
        os.makedirs(os.path.join(project_folder, subdir), exist_ok=True)
    
    return project_folder
