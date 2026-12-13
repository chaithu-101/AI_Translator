
from faster_whisper import WhisperModel

# Load Whisper model
model = WhisperModel(
    "base",
    device="cpu",
    compute_type="int8"
)

# Transcribe original audio
segments, info = model.transcribe(
    "audio/original.mp3",
    beam_size=5
)

print("Detected language:", info.language)
print("Language probability:", info.language_probability)

# Save transcription
with open("output/transcription.txt", "w", encoding="utf-8") as file:
    for segment in segments:
        text = segment.text.strip()
        print(text)
        file.write(text + "\n")

print("\nTranscription completed!")
