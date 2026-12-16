from pathlib import Path
from synchronize_audio import synchronize_audio

project_dir = Path(__file__).resolve().parent.parent

job_id = "775c45e1-5ef2-4aa4-b0c3-8ad2325686c5"

manifest_path = (
    project_dir
    / "output"
    / job_id
    / "telugu_audio"
    / "audio_segments.json"
)

output_path = (
    project_dir
    / "output"
    / job_id
    / "dubbed_audio.mp3"
)

synchronize_audio(
    manifest_path=manifest_path,
    output_path=output_path,
    video_duration=220
)