import asyncio
import edge_tts
from pathlib import Path

OUTPUT_DIR = Path("output/voice_tests")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

TEXT = "నమస్కారం! మన AI వీడియో ట్రాన్స్‌లేటర్ ప్రాజెక్ట్‌కు స్వాగతం."

async def generate_sample(text, voice, filename):
    output_path = OUTPUT_DIR / filename

    communicate = edge_tts.Communicate(
        text,
        voice
    )

    await communicate.save(str(output_path))

    print(f"Generated: {output_path}")


async def main():
    await generate_sample(
        TEXT,
        "te-IN-MohanNeural",
        "telugu_male.mp3"
    )

    await generate_sample(
        TEXT,
        "te-IN-ShrutiNeural",
        "telugu_female.mp3"
    )


asyncio.run(main())