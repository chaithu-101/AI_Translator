import json
from pathlib import Path
from generate_audio import generate_audio

job_id = "775c45e1-5ef2-4aa4-b0c3-8ad2325686c5"

project_dir = Path(__file__).resolve().parent.parent

translation_file = (
    project_dir
    / "output"
    / job_id
    / "telugu_segments.json"
)

audio_folder = (
    project_dir
    / "output"
    / job_id
    / "telugu_audio"
)

# Load all translated segments
with translation_file.open("r", encoding="utf-8") as file:
    segments = json.load(file)

print("Total segments:", len(segments))

# Generate Telugu audio for all segments
generate_audio(
    segments,
    audio_folder,
    gender="male"
)

print("\nComplete Telugu audio generation finished!")