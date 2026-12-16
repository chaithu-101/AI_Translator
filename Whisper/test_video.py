from pathlib import Path
from create_dubbed_video import create_dubbed_video


project_dir = Path(__file__).resolve().parent.parent

job_id = "775c45e1-5ef2-4aa4-b0c3-8ad2325686c5"

video_path = project_dir / "videos" / "input_video.mp4"

audio_path = (
    project_dir
    / "output"
    / job_id
    / "dubbed_audio.mp3"
)

output_path = (
    project_dir
    / "output"
    / job_id
    / "telugu_dubbed_video.mp4"
)


create_dubbed_video(
    video_path=video_path,
    audio_path=audio_path,
    output_path=output_path
)