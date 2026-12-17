"""Decode a video and produce a six-frame review sheet."""

import argparse
import json
import subprocess as sp
import sys
from fractions import Fraction
from pathlib import Path


def inspect(args):
    src = args.file.resolve(strict=True)
    data = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_format",
                "-show_streams",
                "-of",
                "json",
                str(src),
            ]
        )
    )
    tracks = data["streams"]
    video = next(s for s in tracks if s["codec_type"] == "video")
    audio = [s for s in tracks if s["codec_type"] == "audio"]
    duration = float(data["format"]["duration"])
    rate = float(Fraction(video["avg_frame_rate"]))
    size = f"{video['width']}x{video['height']}"
    errors = []
    if args.silent and audio:
        errors.append("Audio stream present in silent export")
    if args.sound and not audio:
        errors.append("No audio stream")
    if args.size and size != args.size:
        errors.append("Unexpected dimensions")
    if args.fps and abs(rate - args.fps) > 0.01:
        errors.append("Unexpected frame rate")
    if args.duration and abs(duration - args.duration) > max(0.08, 1 / rate):
        errors.append("Unexpected duration")
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(src)]
    sp.run(cmd + ["-map", "0:v:0", "-map", "0:a?", "-f", "null", "-"], check=True)
    args.out.mkdir(parents=True, exist_ok=False)
    sp.run(
        cmd
        + [
            "-an",
            "-vf",
            f"fps=6/{duration:.8f},scale=300:-2,tile=3x2",
            "-frames:v",
            "1",
            "-q:v",
            "2",
            str(args.out / "sheet.jpg"),
        ],
        check=True,
    )
    if not (args.out / "sheet.jpg").is_file():
        errors.append("No contact sheet")
    report = dict(
        file=src.name,
        duration=duration,
        size=size,
        fps=rate,
        video=video["codec_name"],
        audio=[s["codec_name"] for s in audio],
        errors=errors,
        visual_review="pending",
    )
    (args.out / "check.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    print(json.dumps(report))
    return int(bool(errors))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--size")
    parser.add_argument("--fps", type=float)
    parser.add_argument("--duration", type=float)
    parser.add_argument("--out", type=Path, required=True)
    audio = parser.add_mutually_exclusive_group()
    audio.add_argument("--silent", action="store_true")
    audio.add_argument("--sound", action="store_true")
    sys.exit(inspect(parser.parse_args()))
