from faster_whisper import WhisperModel
import json
from pathlib import Path


def transcribe_audio(audio_path, output_dir="output"):

    audio_path = Path(audio_path)
    output_dir = Path(output_dir)

    output_dir.mkdir(parents=True, exist_ok=True)

    if not audio_path.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    print("Loading Faster-Whisper model...")

    model = WhisperModel(
        "base",
        device="cpu",
        compute_type="int8"
    )

    print("Starting transcription...")

    segments, info = model.transcribe(
        str(audio_path),
        beam_size=5
    )

    all_segments = []

    transcription_path = output_dir / "transcription.txt"
    json_path = output_dir / "transcription_segments.json"

    with transcription_path.open("w", encoding="utf-8") as text_file:

        for segment in segments:

            text = segment.text.strip()

            if not text:
                continue

            segment_data = {
                "start": round(segment.start, 3),
                "end": round(segment.end, 3),
                "text": text
            }

            all_segments.append(segment_data)

            text_file.write(text + "\n")

    with json_path.open("w", encoding="utf-8") as json_file:

        json.dump(
            all_segments,
            json_file,
            ensure_ascii=False,
            indent=4
        )

    print("Transcription completed!")
    print("Detected language:", info.language)
    print("Language probability:", info.language_probability)
    print("Total segments:", len(all_segments))

    return {
        "language": info.language,
        "language_probability": info.language_probability,
        "total_segments": len(all_segments),
        "transcription_file": str(transcription_path),
        "segments_file": str(json_path)
    }
