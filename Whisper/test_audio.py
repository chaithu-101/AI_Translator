import json
from pathlib import Path

from generate_audio import generate_audio


# Previous successful translation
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

# Load translated segments
with translation_file.open("r", encoding="utf-8") as file:
    segments = json.load(file)

# Test only the first 3 segments
test_segments = segments[:3]

# Generate Telugu speech
generate_audio(test_segments, audio_folder)