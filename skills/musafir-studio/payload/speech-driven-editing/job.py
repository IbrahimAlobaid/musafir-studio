"""Data-only bridge between the free planner and local media tools."""

import json
import math
import sys
from fractions import Fraction
from pathlib import Path

SUITE = Path(__file__).resolve().parents[1]
for sibling in (
    "motion-compositor",
    "gesture-tracking",
    "background-removal",
    "arabic-transcription",
    "audio-mastering",
):
    sys.path.insert(0, str(SUITE / sibling))
KINDS = {
    "title",
    "label",
    "image",
    "icon",
    "network",
    "statistics",
    "cutout",
    "galaxy",
    "moon",
}
IMAGES = {"image", "icon", "galaxy", "moon"}


def dump(path, data):
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf8"
    )


def validate(plan, duration, assets):
    if (
        not isinstance(plan, dict)
        or set(plan) != {"scenes"}
        or not isinstance(plan["scenes"], list)
        or not 1 <= len(plan["scenes"]) <= 100
    ):
        raise ValueError("Expected an object with 1 to 100 scenes")
    previous = 0
    for i, s in enumerate(plan["scenes"]):
        if not isinstance(s, dict) or set(s) - {
            "kind",
            "start",
            "end",
            "asset",
            "text",
        }:
            raise ValueError(f"Unexpected fields in scene {i}")
        kind = s.get("kind")
        if not isinstance(kind, str) or kind not in KINDS:
            raise ValueError(f"Unknown scene kind at {i}")
        a, b = s.get("start"), s.get("end")
        if (
            not all(type(x) in (float, int) and math.isfinite(x) for x in (a, b))
            or not previous <= a < b <= duration + 0.001
            or b - a < 0.6499
        ):
            raise ValueError(f"Invalid times or overlap at scene {i}")
        previous = b
        text = s.get("text", "")
        if (
            not isinstance(text, str)
            or len(text) > 22
            or any(ord(c) < 32 for c in text)
            or kind in {"icon", "title", "label"}
            and not text.strip()
        ):
            raise ValueError(f"Check text length and content at {i}")
        if kind not in IMAGES and "asset" in s:
            raise ValueError(f"Unexpected asset at {i}")
        if kind in IMAGES and (
            not isinstance(s.get("asset"), str) or s["asset"] not in assets
        ):
            raise ValueError(f"Use an available asset at {i}, or change the effect")
    return plan["scenes"]


def media_info(src):
    from master import probe

    data = probe(src)
    v = next(s for s in data["streams"] if s["codec_type"] == "video")
    a = next((s for s in data["streams"] if s["codec_type"] == "audio"), None)
    if not a:
        raise ValueError("A spoken video requires an audio stream")
    if abs(float(v.get("start_time", 0)) - float(a.get("start_time", 0))) > 0.04:
        raise ValueError("Normalize audio and video start times before editing")
    fps = float(Fraction(v["avg_frame_rate"]))
    if abs(fps - float(Fraction(v["r_frame_rate"]))) > 0.01 or not 10 <= fps <= 120:
        raise ValueError("Use a constant frame rate between 10 and 120 fps")
    if abs(v["width"] / v["height"] - 9 / 16) > 0.005 or any(
        int(s.get("rotation", 0)) % 180 for s in v.get("side_data_list", [])
    ):
        raise ValueError("This renderer requires upright 9:16 footage")
    return (
        float(v.get("duration") or data["format"]["duration"]),
        v["avg_frame_rate"],
        fps,
        int(v.get("nb_frames") or 0),
    )


def process(settings, action):
    src, job, models, assets, font = [
        Path(settings[k]) for k in ("input", "job", "models", "assets", "font")
    ]
    catalog = sorted(
        p.name
        for p in assets.glob("*")
        if p.is_file()
        and not p.is_symlink()
        and p.suffix.lower() in (".png", ".jpg", ".jpeg")
    )
    duration, rate, fps, count = media_info(src)
    if action == "listen":
        from transcribe import transcribe

        cues = job / "cues.json"
        if not cues.exists():
            speech = transcribe(src, job, models / "small", settings["glossary"])
            dump(cues, dict(duration=round(duration, 3), assets=catalog, **speech))
        print(cues.read_text(encoding="utf8"), flush=True)
        return
    if action != "render" or not (job / "words.json").exists():
        raise ValueError("Run listen first")
    plan = job / "control/plan.json"
    if plan.is_symlink() or plan.stat().st_size > 65536:
        raise ValueError("Expected a small regular plan")
    scenes = validate(
        json.loads(plan.read_text(encoding="utf-8-sig")), duration, catalog
    )
    from hands import track
    from compose import render, proof
    from master import master, check
    import cv2

    cv2.setNumThreads(3)
    # A retry writes to a fresh take, never over the source or a previous export.
    for i in range(1, 100):
        take = job / f"take-{i:02}"
        if not take.exists():
            break
    take.mkdir()
    dump(take / "timeline.json", {"scenes": scenes})
    tracks = track(src, scenes, models / "hand.task", fps)
    dump(take / "tracking.json", tracks)
    print("Landmarks processed. Rendering locally.", flush=True)
    vid = take / "picture.mp4"
    frames = render(src, vid, scenes, tracks, assets, models, font, fps, rate)
    if count and count != frames:
        raise ValueError("Decoded frame count differs from input")
    final = take / "final.mp4"
    master(src, vid, final, frames / fps)
    qa = check(src, final, frames, fps)
    qa["anchors"] = [
        {"kind": v["kind"], "mode": v["mode"], "samples": v["detections"]}
        for v in tracks.values()
    ]
    proof(final, scenes, fps, take / "proof.jpg")
    dump(take / "qa.json", qa)
    print(json.dumps(qa), flush=True)
    if not qa["pass"]:
        raise ValueError("Technical QA failed, inspect local qa.json")
    dump(job / "complete.json", {"take": take.name})


if __name__ == "__main__":
    config = json.loads(Path(sys.argv[1]).read_text(encoding="utf8"))
    try:
        process(config, sys.argv[2])
    except Exception as exc:
        import traceback

        (Path(config["job"]) / "diagnostics.txt").write_text(
            traceback.format_exc(), encoding="utf8"
        )
        if (
            isinstance(exc, ValueError)
            and exc.__traceback__.tb_next
            and exc.__traceback__.tb_next.tb_next
            and exc.__traceback__.tb_next.tb_next.tb_frame.f_code.co_name == "validate"
        ):
            print(str(exc))
        else:
            print(
                "Local stage failed. Inspect diagnostics.txt locally. Do not attempt to read files."
            )
        sys.exit(1)
