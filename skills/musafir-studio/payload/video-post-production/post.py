"""Compose local clips on a common timeline. Use unique output names."""

import argparse
import json
import shutil
import subprocess as sp
import tempfile
from pathlib import Path

presets = {
    "reels": [1080, 1920],
    "square": [1080, 1080],
    "hd": [1920, 1080],
    "preview": [960, 540],
}


def probe(p):
    return json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_format",
                "-show_streams",
                "-of",
                "json",
                str(p),
            ]
        )
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("files", type=Path, nargs="+")
    ap.add_argument("-o", "--output", required=True, type=Path)
    ap.add_argument("--preset", choices=presets, default="preview")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--crf", type=int, default=19)
    ap.add_argument("--music", type=Path)
    ap.add_argument("--volume", type=float, default=0.4)
    ap.add_argument("--captions", type=Path)
    ap.add_argument("--normalize", action="store_true")
    ap.add_argument("--thumb", action="store_true")
    ap.add_argument("--frame", type=float)
    ap.add_argument(
        "--silent", action="store_true", help="Export without any audio streams"
    )
    o = ap.parse_args()
    out = o.output.resolve()
    if o.silent and (o.music or o.normalize):
        ap.error("Incompatible silent and audio options")
    if o.fps < 1:
        ap.error("FPS must be positive")
    if out.exists():
        ap.error("Destination exists")
    w, h = presets[o.preset]
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-v",
        "error",
        "-nostdin",
        "-n",
        "-filter_complex_threads",
        "2",
    ]
    if o.thumb or o.frame is not None:
        if out.suffix.lower() not in (".jpg", ".png"):
            ap.error("Still extension required")
        sp.run(
            cmd
            + [
                "-ss",
                str(
                    o.frame
                    if o.frame is not None
                    else float(probe(o.files[0])["format"]["duration"]) * 0.33
                ),
                "-i",
                str(o.files[0]),
                "-frames:v",
                "1",
                "-q:v",
                "2",
                str(out),
            ],
            check=True,
        )
        if not out.exists():
            raise ValueError("No frame at requested time")
        return
    if out.suffix.lower() not in [".mp4", ".mov", ".mkv"]:
        ap.error("Use mp4, mov or mkv")
    with tempfile.TemporaryDirectory(dir=out.parent, prefix="mix-") as tmp:
        filters = []
        inputs = ""
        n = len(o.files)
        for i, f in enumerate(o.files):
            info = probe(f)
            v = next(x for x in info["streams"] if x["codec_type"] == "video")
            dur = float(v.get("duration", info["format"]["duration"]))
            cmd += ["-threads", "2", "-i", str(f.resolve())]
            filters.append(
                f"[{i}:v]setpts=PTS-STARTPTS,fps={o.fps},scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1,format=yuv420p[v{i}]"
            )
            if o.silent:
                inputs += f"[v{i}]"
                continue
            source = (
                f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,apad"
                if any(x["codec_type"] == "audio" for x in info["streams"])
                else "anullsrc=r=48000:cl=stereo"
            )
            filters.append(f"{source},atrim=duration={dur},asetpts=PTS-STARTPTS[a{i}]")
            inputs += f"[v{i}][a{i}]"
        filters.append(
            inputs + f"concat=n={n}:v=1:a=0[pic]"
            if o.silent
            else inputs + f"concat=n={n}:v=1:a=1[pic][aud]"
        )
        pic = "pic"
        aud = "aud"
        if o.captions:
            shutil.copyfile(o.captions, Path(tmp) / "text.srt")
            filters.append(
                "[pic]subtitles=text.srt:charenc=UTF-8:force_style='FontName=Noto Sans Arabic,FontSize=25,Bold=1,Outline=0.75,MarginV=8,Shadow=0'[sub]"
            )
            pic = "sub"
        if o.music:
            cmd += ["-i", str(o.music.resolve())]
            filters.extend(
                [
                    f"[{n}:a]aresample=48000,volume={o.volume}[music]",
                    "[aud][music]amix=inputs=2:duration=first:normalize=0[mix]",
                ]
            )
            aud = "mix"
        if o.normalize:
            filters.append(f"[{aud}]loudnorm=I=-16:TP=-1.5:LRA=10[norm]")
            aud = "norm"
        cmd += [
            "-filter_complex",
            ";".join(filters),
            "-map",
            f"[{pic}]",
            "-c:v",
            "libx264",
            "-threads",
            "3",
            "-crf",
            str(o.crf),
            "-pix_fmt",
            "yuv420p",
            "-fps_mode",
            "cfr",
            "-r",
            str(o.fps),
        ]
        cmd += (
            ["-an"]
            if o.silent
            else ["-map", f"[{aud}]", "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
        )
        if out.suffix != ".mkv":
            cmd += ["-movflags", "+faststart"]
        sp.run(cmd + [str(out)], cwd=tmp, check=True)
    print(out, probe(out)["format"]["duration"])


if __name__ == "__main__":
    main()
