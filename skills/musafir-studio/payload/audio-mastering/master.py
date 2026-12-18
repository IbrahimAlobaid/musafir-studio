"""Two-pass loudness normalization, mux and independent audio synchronization checks."""

import json
import math
import subprocess as sp
import numpy as np


def ff(*args):
    return sp.check_output(
        ["ffmpeg", "-nostdin", "-hide_banner", "-v", "error", *map(str, args)]
    )


def probe(path):
    return json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_streams",
                "-show_format",
                "-of",
                "json",
                str(path),
            ]
        )
    )


def measure(path, filters=""):
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-hide_banner",
        "-nostats",
        "-i",
        str(path),
        "-map",
        "0:a:0",
        "-af",
        filters + "loudnorm=I=-16:TP=-2:LRA=11:print_format=json",
        "-f",
        "null",
        "-",
    ]
    log = sp.run(cmd, capture_output=True, check=True).stderr.decode("utf8", "replace")
    result = json.loads(log[log.rindex("{") : log.rindex("}") + 1])
    if not all(
        math.isfinite(float(v)) for k, v in result.items() if k.startswith("input_")
    ):
        raise ValueError("Speech loudness could not be measured")
    return result


def master(src, picture, final, duration):
    chain = "highpass=f=70,acompressor=threshold=-26dB:ratio=2.6:attack=18:release=280,"
    stats = measure(src, chain)
    eq = (
        "loudnorm=I=-16:TP=-2:LRA=11:linear=true:measured_I={input_i}:measured_LRA={input_lra}"
        ":measured_TP={input_tp}:measured_thresh={input_thresh}:offset={target_offset}"
    ).format(**stats)
    ff(
        "-n",
        "-i",
        picture,
        "-i",
        src,
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-map_metadata",
        "-1",
        "-c:v",
        "copy",
        "-af",
        chain + eq + f",aresample=48000,apad,atrim=duration={duration:.7f}",
        "-c:a",
        "aac",
        "-ar",
        "48000",
        "-ac",
        "2",
        "-b:a",
        "192k",
        "-movflags",
        "+faststart",
        final,
    )


def offsets(src, final, duration):
    result = []
    for center in (0.12, 0.50, 0.88):
        start = max(0, min(duration - 4, duration * center - 2))

        def envelope(path):
            raw = ff(
                "-ss",
                start,
                "-i",
                path,
                "-map",
                "0:a:0",
                "-t",
                4,
                "-ar",
                16000,
                "-ac",
                1,
                "-f",
                "f32le",
                "-",
            )
            x = np.frombuffer(raw, "<f4")
            return np.sqrt((x[: len(x) // 16 * 16].reshape(-1, 16) ** 2).mean(1))

        a, b = envelope(final), envelope(src)
        n = min(len(a), len(b))
        if n < 100 or b.std() < 0.00004 or a.std() < 0.00004:
            result.append(None)
            continue
        c = np.correlate(a[:n] - a[:n].mean(), b[:n] - b[:n].mean(), "full")
        result.append(int(np.argmax(c) - n + 1))
    return result


def check(src, final, frames, fps):
    ff("-xerror", "-i", final, "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-")
    streams = probe(final)["streams"]
    video = next(s for s in streams if s["codec_type"] == "video")
    audio = next(s for s in streams if s["codec_type"] == "audio")
    levels = measure(final)
    shift = offsets(src, final, frames / fps)
    report = {
        "duration": float(video["duration"]),
        "frames": int(video["nb_frames"]),
        "fps": fps,
        "offset_ms": shift,
        "source_lufs": float(measure(src)["input_i"]),
        "output_lufs": float(levels["input_i"]),
        "true_peak": float(levels["input_tp"]),
        "decode": "ok",
        "visual_review": "pending",
    }
    report["pass"] = bool(
        report["frames"] == frames
        and abs(report["duration"] - float(audio["duration"])) < 1 / fps + 0.005
        and abs(report["output_lufs"] + 16) < 2
        and report["true_peak"] < 0
        and any(v is not None for v in shift)
        and all(abs(v) <= 1000 / fps for v in shift if v is not None)
    )
    return report
