from pathlib import Path
import shutil
import subprocess
import uuid
import json

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from starlette.concurrency import run_in_threadpool

from Whisper.transcribe import transcribe_audio
from Whisper.translate import translate_segments

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent

VIDEO_DIR = BASE_DIR / "videos"
OUTPUT_DIR = BASE_DIR / "output"

VIDEO_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)


# FastAPI application
app = FastAPI(
    title="AI Translator API",
    description="AI-powered multilingual video translation and dubbing",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "Welcome to AI Translator!",
        "status": "Backend is running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/upload")
async def upload_video(file: UploadFile = File(...)):

    allowed_extensions = {".mp4", ".mov", ".webm"}

    extension = Path(file.filename).suffix.lower()

    if extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Only MP4, MOV and WEBM videos are allowed"
        )

    # Generate unique ID for each uploaded video
    job_id = str(uuid.uuid4())

    safe_filename = f"{job_id}{extension}"

    video_path = VIDEO_DIR / safe_filename

    job_output_dir = OUTPUT_DIR / job_id
    job_output_dir.mkdir(parents=True, exist_ok=True)

    # Save uploaded video
    with video_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Extract audio using FFmpeg
    audio_path = job_output_dir / "original.wav"

    try:
        result = subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i", str(video_path),
                "-vn",
                "-ac", "1",
                "-ar", "16000",
                str(audio_path)
            ],
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            raise RuntimeError(result.stderr[-1500:])

        # Run Whisper transcription without blocking the event loop
        transcription_result = await run_in_threadpool(
            transcribe_audio,
            audio_path,
            job_output_dir
        )

        # Read transcription text
        transcription_path = Path(
            transcription_result["transcription_file"]
        )

        transcription_text = transcription_path.read_text(
            encoding="utf-8"
        )

        # Read timestamped segments
        segments_path = Path(
            transcription_result["segments_file"]
        )

        segments = json.loads(
            segments_path.read_text(encoding="utf-8")
        )
        # Translate transcription segments into Telugu
        translation_result = await run_in_threadpool(
            translate_segments,
            segments,
            job_output_dir
            )

        return {
            "message": "Video uploaded, transcribed, and translated successfully!",
            "job_id": job_id,
            "filename": safe_filename,
            "language": transcription_result["language"],
            "language_probability": transcription_result["language_probability"],
            "total_segments": transcription_result["total_segments"],
            "transcription": transcription_text,
            "segments": segments,
            "translated_segments": translation_result["translated_segments"],
            "translated_text_file": translation_result["translation_file"],
            "translated_segments_file": translation_result["segments_file"]
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Video processing failed: {str(error)}"
        )