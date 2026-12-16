import json
import warnings
from pathlib import Path

import librosa
import numpy as np
from pydub import AudioSegment


SAMPLE_RATE = 24000
MAX_SPEED = 1.20


def stretch_audio(audio, target_duration):
    """
    Speed up audio without changing pitch.
    Never cut off the original sentence.
    """

    audio = audio.set_channels(1).set_frame_rate(SAMPLE_RATE)

    samples = np.array(
        audio.get_array_of_samples(),
        dtype=np.float32
    )

    samples /= 32768.0

    original_duration = len(samples) / SAMPLE_RATE

    if original_duration <= target_duration:
        return audio

    required_speed = original_duration / target_duration

    speed = min(required_speed, MAX_SPEED)

    if speed > 1.0:
        print(f"Adjusting speech speed: {speed:.2f}x")

        stretched = librosa.effects.time_stretch(
            samples,
            rate=speed
        )

        stretched = np.clip(
            stretched * 32768.0,
            -32768,
            32767
        ).astype(np.int16)

        return AudioSegment(
            data=stretched.tobytes(),
            sample_width=2,
            frame_rate=SAMPLE_RATE,
            channels=1
        )

    return audio


def synchronize_audio(
    manifest_path,
    output_path="output/dubbed_audio.mp3",
    video_duration=None
):
    """
    Synchronize Telugu audio segments with original video timestamps.

    Priorities:
    1. Preserve complete sentences.
    2. Maintain natural voice quality.
    3. Preserve original timestamps.
    4. Avoid unnecessary speed changes.
    """

    manifest_path = Path(manifest_path)
    output_path = Path(output_path)

    if not manifest_path.exists():
        raise FileNotFoundError(
            f"Audio manifest not found: {manifest_path}"
        )

    with manifest_path.open("r", encoding="utf-8") as file:
        segments = json.load(file)

    if not segments:
        raise ValueError("No audio segments found.")

    processed_segments = []

    for index, segment in enumerate(segments, start=1):

        start = float(segment["start"])
        end = float(segment["end"])

        if start < 0 or end <= start:
            raise ValueError(
                f"Invalid timestamps in segment {index}"
            )

        audio_path = Path(segment["audio_file"])

        if not audio_path.is_absolute() and not audio_path.exists():
            audio_path = manifest_path.parent / audio_path

        if not audio_path.exists():
            raise FileNotFoundError(
                f"Audio file missing: {audio_path}"
            )

        print(
            f"Processing segment {index}/{len(segments)}..."
        )

        audio = AudioSegment.from_file(audio_path)

        audio = audio.set_channels(1).set_frame_rate(SAMPLE_RATE)

        available_duration = end - start

        audio = stretch_audio(
            audio,
            available_duration
        )

        processed_segments.append({
            "start": start,
            "end": end,
            "audio": audio,
            "index": index
        })

    # Check possible overlaps.
    processed_segments.sort(key=lambda item: item["start"])

    for index in range(len(processed_segments) - 1):

        current = processed_segments[index]
        following = processed_segments[index + 1]

        actual_end = (
            current["start"]
            + len(current["audio"]) / 1000
        )

        if actual_end > following["start"]:
            warnings.warn(
                f"Segment {current['index']} overlaps "
                f"segment {following['index']}. "
                "Complete speech will be preserved."
            )

    # Determine final audio duration.
    latest_audio_end = max(
        item["start"] + len(item["audio"]) / 1000
        for item in processed_segments
    )

    if video_duration is None:
        final_duration = max(
            latest_audio_end,
            max(item["end"] for item in processed_segments)
        )
    else:
        final_duration = max(
            float(video_duration),
            latest_audio_end
        )

    final_audio = AudioSegment.silent(
        duration=int(final_duration * 1000),
        frame_rate=SAMPLE_RATE
    )

    # Place audio at original timestamps.
    for item in processed_segments:

        position = int(item["start"] * 1000)

        final_audio = final_audio.overlay(
            item["audio"],
            position=position
        )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    final_audio.export(
        output_path,
        format="mp3",
        bitrate="192k"
    )

    print("\n================================")
    print("AUDIO SYNCHRONIZATION COMPLETED")
    print("================================")
    print("Segments:", len(processed_segments))
    print("Duration:", round(len(final_audio) / 1000, 2), "seconds")
    print("Output:", output_path)

    return str(output_path)