
from gtts import gTTS
import os
import re
import time

# 1. Read Telugu translation
with open("output/telugu_translation.txt", "r", encoding="utf-8") as file:
    telugu_text = file.read().strip()

if not telugu_text:
    raise ValueError("Telugu translation is empty!")

# 2. Split text into chunks
def split_text(text, max_chars=2500):
    sentences = re.split(r'(?<=[.!?।])\s+', text)
    chunks = []
    current = ""

    for sentence in sentences:
        if len(current) + len(sentence) + 1 > max_chars:
            if current:
                chunks.append(current)
            current = sentence
        else:
            current += (" " if current else "") + sentence

    if current:
        chunks.append(current)

    return chunks


chunks = split_text(telugu_text)

os.makedirs("audio/telugu_parts", exist_ok=True)

# 3. Generate audio chunk by chunk
audio_files = []

for i, chunk in enumerate(chunks, start=1):

    print(f"Generating audio {i}/{len(chunks)}...")

    filename = f"audio/telugu_parts/part_{i}.mp3"

    if os.path.exists(filename):
        print(f"Part {i} already exists. Skipping.")
        audio_files.append(filename)
        continue

    for attempt in range(3):
        try:
            tts = gTTS(text=chunk, lang="te", slow=False)
            tts.save(filename)
            audio_files.append(filename)
            print(f"Part {i} completed!")
            break

        except Exception as error:
            print(f"Attempt {attempt + 1} failed: {error}")

            if attempt == 2:
                raise

            time.sleep(10)

# 4. Combine MP3 files without FFmpeg
print("\nCombining Telugu audio parts...")

with open("audio/telugu_audio.mp3", "wb") as output_file:
    for filename in audio_files:
        with open(filename, "rb") as part_file:
            output_file.write(part_file.read())

print("All audio parts combined!")

