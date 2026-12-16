
import os
import json
import time
import unicodedata
from pathlib import Path
from google import genai


MODEL = "gemini-3.5-flash-lite"


# ==========================================
# TELUGU SCRIPT VALIDATION
# ==========================================

def validate_telugu_script(text):

    errors = []

    if not isinstance(text, str) or not text.strip():
        return ["Empty translation"]

    has_telugu = False

    for char in text:

        # Telugu Unicode characters
        if "\u0C00" <= char <= "\u0C7F":
            has_telugu = True
            continue

        # English letters
        if char.isascii() and char.isalpha():
            continue

        # Numbers, spaces and punctuation
        if not char.isalpha():
            continue

        # Reject unexpected scripts
        errors.append(
            f"Unexpected character: {char} "
            f"({unicodedata.name(char, 'Unknown')})"
        )

    if not has_telugu:
        errors.append("No Telugu characters found")

    return errors


# ==========================================
# TRANSLATION STYLES
# ==========================================

TRANSLATION_STYLES = {

    "modern": """
Translate the English text into natural, modern Andhra conversational Telugu.

STRICT LANGUAGE RULES:

1. Telugu words MUST be written ONLY in Telugu script.
2. English words MUST be written ONLY in English (Latin) script.
3. NEVER use Bengali, Hindi, Tamil, Kannada, Malayalam,
   Devanagari, or any other language scripts.
4. Do not write Telugu words using English letters.
5. Use natural Telugu-English mixing (Teluglish).
6. Use commonly spoken English words naturally.
7. Do not force English words into every sentence.
8. Avoid literary, textbook, or overly formal Telugu.

TRANSLATION QUALITY:

1. Preserve the complete original meaning.
2. Do not omit important information.
3. Do not add information that is not present.
4. Maintain the speaker's emotion and conversational tone.
5. Maintain consistency across consecutive segments.
6. Translate according to the context of the previous sentences.
7. Make sentences natural and easy to speak aloud.

SPEECH STYLE:

- Use conversational Andhra Telugu.
- Prefer natural spoken expressions.
- Use "మీరు" when addressing the audience formally.
- Avoid unnecessary repetition.
- Keep the translation suitable for AI voice dubbing.

EXAMPLES:

English: Actually, I don't know what happened.
Telugu: Actually, ఏం జరిగిందో నాకు తెలియదు.

English: Let's try something different.
Telugu: ఈసారి ఏదైనా different గా try చేద్దాం.

English: Don't worry, everything will be fine.
Telugu: Don't worry, అంతా బాగానే ఉంటుంది.

English: I think we need to change our approach.
Telugu: మన approach మార్చాలని అనుకుంటున్నాను.

IMPORTANT:
Return exactly one Telugu translation for each input segment.
Return valid JSON only, following the requested output format.
""",

    "pure": """
Translate English speech into natural Telugu using predominantly
Telugu vocabulary.

RULES:

1. Prefer commonly understood Telugu words.
2. Minimize unnecessary English mixing.
3. Avoid extremely literary or difficult Telugu vocabulary.
4. Preserve the original meaning and emotions.
5. Use natural spoken Telugu rather than rigid word-for-word translation.
6. Keep technical terms understandable.
7. Maintain natural conversational flow.
8. Return valid JSON array only.
IMPORTANT TRANSLATION RULES:

1. Translate each segment independently while using
   surrounding context to understand its meaning.

2. Never move information from one segment into another.

3. Never combine two segments or omit information.

4. Preserve the exact meaning of the original English segment.

5. Do not invent words or explanations.

6. Use natural conversational Andhra Telugu mixed
   with commonly used English words.

7. Avoid awkward Telugu-English combinations.

8. Preserve names, technical terms and important phrases.

9. If a sentence is incomplete because it continues
   in the next segment, keep the translation incomplete
   in the same way.

10. Prioritize meaning and natural speech over
    word-for-word translation.
""",

    "professional": """
Translate English speech into natural, professional Telugu.

RULES:

1. Use respectful and grammatically correct Telugu.
2. Maintain a professional but approachable tone.
3. Suitable for educational videos, presentations and tutorials.
4. Avoid overly literary vocabulary.
5. Preserve technical terminology when appropriate.
6. Preserve the original meaning and emotions.
7. Use natural Telugu sentence construction.
8. Return valid JSON array only.
"""
}


# ==========================================
# MAIN TRANSLATION FUNCTION
# ==========================================

def translate_segments(segments, output_dir="output", style="modern"):

    # 1. Validate translation style

    if style not in TRANSLATION_STYLES:
        raise ValueError(
            f"Invalid translation style: {style}. "
            f"Choose from: {list(TRANSLATION_STYLES.keys())}"
        )

    # 2. Validate input

    if not segments:
        raise ValueError("No segments provided for translation.")

    for segment in segments:

        if not all(key in segment for key in ("start", "end", "text")):
            raise ValueError(
                "Each segment must contain start, end and text."
            )

    # 3. Validate API key

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY is not configured!")

    client = genai.Client(api_key=api_key)

    # 4. Create output directory

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    translated_segments = []

    batch_size = 4

    # 5. Process segments in batches

    for start in range(0, len(segments), batch_size):

        batch = segments[start:start + batch_size]

        input_data = [
            {
                "id": start + i,
                "text": segment["text"]
            }
            for i, segment in enumerate(batch)
        ]

        expected_ids = {
            item["id"] for item in input_data
        }

        prompt = f"""
{TRANSLATION_STYLES[style]}

Translate the following English video speech into Telugu.

IMPORTANT:
- Translate every segment.
- Keep original segment IDs unchanged.
- Do not combine or remove segments.
- Do not add explanations.
- Return a JSON array only.
- Every input ID must appear exactly once.

INPUT:

{json.dumps(input_data, ensure_ascii=False)}

OUTPUT FORMAT:

[
    {{"id": 0, "translation": "Telugu translation"}}
]
"""

        # 6. Gemini API with retry mechanism

        for attempt in range(3):

            try:

                response = client.models.generate_content(
                    model=MODEL,
                    contents=prompt
                )

                if not response.text:
                    raise ValueError(
                        "Gemini returned an empty response."
                    )

                response_text = response.text.strip()

                # Remove Markdown code fences

                if response_text.startswith("```"):

                    response_text = response_text.split(
                        "\n", 1
                    )[1]

                    response_text = response_text.rsplit(
                        "```", 1
                    )[0].strip()

                # Parse JSON

                batch_translations = json.loads(response_text)

                if not isinstance(batch_translations, list):
                    raise ValueError(
                        "Gemini returned an invalid JSON array."
                    )

                # 7. Validate translation IDs

                translation_map = {}

                for item in batch_translations:

                    if not isinstance(item, dict):
                        raise ValueError(
                            "Invalid translation item."
                        )

                    if "id" not in item or "translation" not in item:
                        raise ValueError(
                            "Missing ID or translation."
                        )

                    segment_id = item["id"]

                    if segment_id in translation_map:
                        raise ValueError(
                            f"Duplicate segment ID: {segment_id}"
                        )

                    translation_map[segment_id] = item["translation"]

                if set(translation_map.keys()) != expected_ids:
                    raise ValueError(
                        "Missing or unexpected segment IDs."
                    )

                # 8. Validate entire batch before appending

                batch_results = []

                for i, segment in enumerate(batch):

                    segment_id = start + i

                    translated_text = translation_map[segment_id]

                    if (
                        not isinstance(translated_text, str)
                        or not translated_text.strip()
                    ):
                        raise ValueError(
                            f"Empty translation for segment {segment_id}"
                        )

                    # Telugu script validation

                    script_errors = validate_telugu_script(
                        translated_text
                    )

                    if script_errors:

                        raise ValueError(
                            f"Invalid Telugu script in segment "
                            f"{segment_id}: {script_errors}"
                        )

                    batch_results.append({

                        "start": segment["start"],

                        "end": segment["end"],

                        "original_text": segment["text"],

                        "translated_text": translated_text.strip()

                    })

                # Append only after complete batch validation

                translated_segments.extend(batch_results)

                print(
                    f"Translated "
                    f"{min(start + batch_size, len(segments))}"
                    f"/{len(segments)} segments"
                )

                break

            except Exception as e:

                print(
                    f"Attempt {attempt + 1} failed: {e}"
                )

                if attempt == 2:
                    raise

                time.sleep(3)

        # 9. Delay between batches

        if start + batch_size < len(segments):
            time.sleep(2)

    # ======================================
    # SAVE TRANSLATED OUTPUT
    # ======================================

    # 10. Save JSON

    json_path = output_dir / "telugu_segments.json"

    with open(json_path, "w", encoding="utf-8") as f:

        json.dump(
            translated_segments,
            f,
            ensure_ascii=False,
            indent=4
        )

    # 11. Save readable Telugu text

    text_path = output_dir / "telugu_translation.txt"

    with open(text_path, "w", encoding="utf-8") as f:

        for segment in translated_segments:

            f.write(
                segment["translated_text"] + "\n"
            )

    print("\nTranslation completed successfully!")

    print(f"Total segments: {len(translated_segments)}")

    print(f"Translation file: {text_path}")

    print(f"JSON file: {json_path}")

    # 12. Return results

    return {

        "total_segments": len(translated_segments),

        "translation_file": str(text_path),

        "segments_file": str(json_path),

        "translated_segments": translated_segments

    }