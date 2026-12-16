import json
from pathlib import Path
from translate import translate_segments

# Input transcription
input_file = Path(
    "output/real_translation_test/input_segments.json"
)

# Load existing transcription
with open(input_file, "r", encoding="utf-8") as f:
    segments = json.load(f)

# Test first 20 segments
test_segments = segments

print(f"Total available segments: {len(segments)}")
print(f"Testing segments: {len(test_segments)}")

# Translate using modern Telugu + English
result = translate_segments(
    test_segments,
    output_dir="output/real_translation_test/results",
    style="modern"
)

# Display translations
print("\n========== REAL TRANSLATION RESULTS ==========\n")

for i, segment in enumerate(
    result["translated_segments"], 1
):
    print(f"SEGMENT {i}")
    print("English:", segment["original_text"])
    print("Telugu:", segment["translated_text"])
    print("-" * 60)

print("\nTranslation testing completed!")