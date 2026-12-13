
import os
import time
from google import genai

# 1. Check API key
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is not configured!")

client = genai.Client(api_key=api_key)

# 2. Read English transcription
with open("output/transcription.txt", "r", encoding="utf-8") as file:
    english_text = file.read().strip()

if not english_text:
    raise ValueError("Transcription file is empty!")

# 3. Split text into manageable chunks
def split_text(text, max_chars=3500):
    words = text.split()
    chunks = []
    current = ""

    for word in words:
        if len(current) + len(word) + 1 > max_chars:
            if current:
                chunks.append(current)
            current = word
        else:
            current += (" " if current else "") + word

    if current:
        chunks.append(current)

    return chunks


chunks = split_text(english_text)

# 4. Select Gemini model
MODEL = "gemini-3.5-flash-lite"

telugu_parts = []
os.makedirs("output", exist_ok=True)

# 5. Translate each chunk
for i, chunk in enumerate(chunks, start=1):

    print(f"\nTranslating chunk {i}/{len(chunks)}...")

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=(
                    "Translate the following English text into natural, "
                    "fluent Telugu. Preserve the original meaning. "
                    "Return only the Telugu translation, without explanations.\n\n"
                    + chunk
                )
            )

            translated = (response.text or "").strip()

            if not translated:
                raise ValueError("Gemini returned an empty translation.")

            telugu_parts.append(translated)

            # Save progress after every successful chunk
            with open(
                "output/telugu_translation.txt",
                "w",
                encoding="utf-8"
            ) as file:
                file.write("\n".join(telugu_parts))

            print(f"Chunk {i} completed!")
            break

        except Exception as error:
            print(f"Attempt {attempt + 1} failed: {error}")

            if attempt == 2:
                raise

            time.sleep(15)

    if i < len(chunks):
        time.sleep(3)

print("\nTranslation completed successfully!")
print(f"Total chunks translated: {len(telugu_parts)}")
print("Saved: output/telugu_translation.txt")
