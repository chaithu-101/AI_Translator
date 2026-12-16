import subprocess
from pathlib import Path


def create_dubbed_video(
    video_path,
    audio_path,
    output_path="output/dubbed_video.mp4"
):
    """
    Combine original video with synchronized Telugu audio.

    Original video stream is copied without re-encoding.
    Telugu audio replaces the original audio.
    """

    video_path = Path(video_path)
    audio_path = Path(audio_path)
    output_path = Path(output_path)

    if not video_path.exists():
        raise FileNotFoundError(
            f"Video not found: {video_path}"
        )

    if not audio_path.exists():
        raise FileNotFoundError(
            f"Audio not found: {audio_path}"
        )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    command = [
        "ffmpeg",
        "-y",

        "-i", str(video_path),
        "-i", str(audio_path),

        "-map", "0:v:0",
        "-map", "1:a:0",

        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",

        "-shortest",

        "-movflags", "+faststart",

        str(output_path)
    ]

    print("Creating Telugu dubbed video...")
    print("Original video:", video_path)
    print("Telugu audio:", audio_path)

    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        raise RuntimeError(
            "FFmpeg failed:\n" + result.stderr[-4000:]
        )

    print("\n================================")
    print("VIDEO CREATION COMPLETED!")
    print("================================")
    print("Output:", output_path)

    return str(output_path)