import json
import unicodedata
from pathlib import Path


def validate_translation(text):
    errors = []

    if not text or not text.strip():
        return ["Empty translation"]

    has_telugu = False

    for char in text:

        # Telugu Unicode range
        if "\u0C00" <= char <= "\u0C7F":
            has_telugu = True
            continue

        # English letters
        if char.isascii() and char.isalpha():
            continue

        # Numbers, spaces and punctuation are allowed
        if not char.isalpha():
            continue

        # Any other alphabetic script is invalid
        errors.append(
            f"Unexpected character: {char} "
            f"({unicodedata.name(char, 'Unknown')})"
        )

    if not has_telugu:
        errors.append("No Telugu characters found")

    return errors


def main():

    input_file = Path(
        "output/real_translation_test/results/telugu_segments.json"
    )

    with open(input_file, "r", encoding="utf-8") as file:
        data = json.load(file)

    # Support either a list or a dictionary containing translated_segments
    if isinstance(data, dict):
        data = data.get("translated_segments", [])

    if not isinstance(data, list):
        print("Invalid JSON structure!")
        return

    print("\n========== TELUGU VALIDATION ==========\n")

    passed = 0
    failed = 0

    for index, segment in enumerate(data, 1):

        text = (
            segment.get("translated_text")
            or segment.get("translation")
            or ""
        )

        errors = validate_translation(text)

        if errors:
            failed += 1
            print(f"SEGMENT {index}: FAILED")

            for error in errors:
                print("  -", error)

        else:
            passed += 1
            print(f"SEGMENT {index}: PASSED")

    print("\n========== SUMMARY ==========")
    print("Total:", len(data))
    print("Passed:", passed)
    print("Failed:", failed)


if __name__ == "__main__":
    main()