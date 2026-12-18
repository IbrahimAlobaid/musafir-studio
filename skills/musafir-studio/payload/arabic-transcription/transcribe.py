"""Local transcription. The planner receives segments only."""

import json
import subprocess


def transcribe(src, job, model_path, glossary):
    from faster_whisper import WhisperModel

    wav = job / "speech.wav"
    subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-n",
            "-i",
            str(src),
            "-map",
            "0:a:0",
            "-vn",
            "-af",
            "highpass=f=65,dynaudnorm=f=150:g=7",
            "-ar",
            "16000",
            "-ac",
            "1",
            str(wav),
        ],
        check=True,
    )
    model = WhisperModel(
        str(model_path),
        device="cpu",
        compute_type="int8",
        cpu_threads=6,
        local_files_only=True,
    )
    passes = []
    for hint in (None, glossary):
        if hint == "" or hint is None and passes:
            continue
        items, _ = model.transcribe(
            str(wav),
            language="ar",
            beam_size=5,
            word_timestamps=True,
            vad_filter=not hint,
            vad_parameters={"min_silence_duration_ms": 470},
            condition_on_previous_text=False,
            initial_prompt=hint,
        )
        lines = []
        for seg in items:
            words = [
                dict(
                    start=round(w.start, 3),
                    end=round(w.end, 3),
                    word=w.word.strip(),
                    confidence=round(w.probability, 3),
                )
                for w in seg.words or []
                if w.word.strip()
            ]
            if words:
                lines.append(
                    dict(
                        start=words[0]["start"],
                        end=words[-1]["end"],
                        text=seg.text.strip(),
                        words=words,
                    )
                )
        if lines:
            passes.append(lines)
    if not passes:
        raise ValueError("No speech detected")
    (job / "words.json").write_text(
        json.dumps(passes, ensure_ascii=False, indent=2), encoding="utf8"
    )
    (job / "transcript.txt").write_text(
        "\n".join(f"{s['start']:07.2f} {s['text']}" for s in passes[-1]),
        encoding="utf8",
    )
    # Short groups keep gesture and object timing visible even in long ASR segments.
    result = []
    for line in passes[-1]:
        group = []
        for word in line["words"]:
            if group and (word["start"] - group[-1]["end"] > 0.42 or len(group) == 5):
                result.append(
                    [
                        group[0]["start"],
                        group[-1]["end"],
                        " ".join(w["word"] for w in group),
                    ]
                )
                group = []
            group.append(word)
        if group:
            result.append(
                [
                    group[0]["start"],
                    group[-1]["end"],
                    " ".join(w["word"] for w in group),
                ]
            )
    # Keep both readings available when a terminology hint degrades ordinary words.
    payload = {"speech": result}
    if len(passes) > 1:
        payload["unprompted"] = [[s["start"], s["end"], s["text"]] for s in passes[0]]
    return payload
