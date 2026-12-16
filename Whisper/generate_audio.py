import json
import asyncio
from pathlib import Path
import edge_tts


# Available Telugu voices
TELUGU_VOICES = {
    "male": "te-IN-MohanNeural",
    "female": "te-IN-ShrutiNeural"
}


async def generate_segment_audio(text, voice, audio_path):
    communicate = edge_tts.Communicate(
        text=text,
        voice=voice
    )

    await communicate.save(str(audio_path))


def generate_audio(
    segments,
    output_dir="audio",
    gender="male"
):
    """
    Generate natural Telugu speech using Edge-TTS.
    """

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    if gender not in TELUGU_VOICES:
        raise ValueError("Gender must be 'male' or 'female'.")

    voice = TELUGU_VOICES[gender]

    generated_segments = []

    for index, segment in enumerate(segments, start=1):

        text = segment.get("translated_text", "").strip()

        if not text:
            print(f"Skipping empty segment {index}")
            continue

        audio_filename = f"segment_{index:04d}.mp3"
        audio_path = output_dir / audio_filename

        print(
            f"Generating {gender} voice: "
            f"{index}/{len(segments)}"
        )

        asyncio.run(
            generate_segment_audio(
                text,
                voice,
                audio_path
            )
        )

        generated_segments.append({
            "start": segment["start"],
            "end": segment["end"],
            "text": text,
            "audio_file": str(audio_path),
            "voice": voice
        })

    manifest_path = output_dir / "audio_segments.json"

    with manifest_path.open("w", encoding="utf-8") as file:
        json.dump(
            generated_segments,
            file,
            ensure_ascii=False,
            indent=4
        )

    print("\nEdge-TTS audio generation completed!")
    print("Voice:", voice)
    print("Generated segments:", len(generated_segments))
    print("Audio folder:", output_dir)

    return generated_segments