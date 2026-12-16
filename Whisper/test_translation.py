from translate import translate_segments

test_segments = [
    {
        "start": 0,
        "end": 4,
        "text": "Actually, I don't know what happened."
    },
    {
        "start": 4,
        "end": 8,
        "text": "Let's try something different."
    },
    {
        "start": 8,
        "end": 12,
        "text": "Don't worry, everything will be fine."
    }
]

result = translate_segments(
    test_segments,
    output_dir="output/translation_test",
    style="modern"
)

for segment in result["translated_segments"]:
    print(segment["translated_text"])