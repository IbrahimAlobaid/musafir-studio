"""Portrait motion renderer. Coordinates are inferred from the source, in design pixels."""

import math
import subprocess as sp
import cv2
import numpy as np
import gfx_core as gc
import gfx_panels as gp
import gfx_assets as ga
from matte import Matte

W, H = 720, 1280


def placement(track, t):
    pts = track["path"]
    if not pts:
        return track["anchor"]
    times, x, y = zip(*pts)
    return int(np.interp(t, times, x)), int(np.interp(t, times, y))


def render(src, picture, scenes, tracks, assets, models, font, fps, rate):
    cap = cv2.VideoCapture(str(src))
    T = gc.Text(str(font))
    stars = gc.Starfield()
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-loglevel",
        "error",
        "-n",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgr24",
        "-s",
        "720x1280",
        "-r",
        rate,
        "-i",
        "pipe:0",
        "-an",
        "-c:v",
        "libx264",
        "-crf",
        "17",
        "-preset",
        "fast",
        "-pix_fmt",
        "yuv420p",
        str(picture),
    ]
    idx = i = 0
    obj = None
    with sp.Popen(cmd, stdin=sp.PIPE) as encoder:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            frame = cv2.resize(frame, (W, H), interpolation=cv2.INTER_AREA)
            t = i / fps
            while idx < len(scenes) and t >= scenes[idx]["end"]:
                idx += 1
                obj = None
            if idx < len(scenes) and t >= scenes[idx]["start"]:
                s = scenes[idx]
                k, a, b = s["kind"], s["start"], s["end"]
                u = t - a
                fade = min(0.32, (b - a) * 0.32)
                opacity = gc.smoothstep(a, a + fade, t) * (
                    1 - gc.smoothstep(b - fade, b, t)
                )
                tr = tracks.get(str(idx))
                if tr:
                    x, y = placement(tr, t)
                if obj is None:
                    if k == "network":
                        obj = gp.NeuralPanel(T)
                    if k == "statistics":
                        obj = gp.BellPanel(T)
                    if k == "cutout":
                        obj = Matte(models / "rvm.onnx")
                    if k in ("icon", "image", "moon", "galaxy"):
                        file = str(assets / s["asset"])
                        obj = {
                            "icon": ga.IconCard,
                            "moon": ga.Moon,
                            "galaxy": ga.Galaxy,
                            "image": cv2.imread,
                        }[k](file)
                        if obj is None:
                            raise ValueError("Unreadable asset")
                if k in ("title", "label"):
                    ga.draw_hook(frame, T, t, a, b, s["text"])
                elif k == "icon":
                    obj.draw(frame, T, s["text"], x, y, t, a, b)
                elif k == "image":
                    scale = min(248 / obj.shape[1], 192 / obj.shape[0])
                    patch = cv2.resize(obj, None, fx=scale, fy=scale)
                    h, w = patch.shape[:2]
                    gc.blend(
                        frame,
                        patch,
                        gc.rr_mask(w, h, 12) * opacity,
                        x - w // 2,
                        y - h // 2,
                    )
                elif k == "moon":
                    obj.draw(frame, x, y + int(3 * math.sin(2 * u)), t, a, opacity)
                elif k == "statistics":
                    rgb, alpha = obj.render(u, opacity)
                    gc.blend(frame, rgb, alpha, x - obj.w // 2, y - obj.h // 2)
                elif k == "network":
                    face = tr["face"]
                    crop = (
                        int(np.clip(face[1] + face[3] * 0.5 - 260, 0, 640))
                        if face
                        else 160
                    )
                    panel = obj.render(t, u * 9.0 / (b - a))
                    split = np.vstack([panel, frame[crop : crop + 640]])
                    cv2.line(split, (0, 639), (719, 639), gc.C(gc.GOLD), 2, cv2.LINE_AA)
                    frame = cv2.addWeighted(frame, 1 - opacity, split, opacity, 0)
                elif k in ("cutout", "galaxy"):
                    back = stars.render(t, drift=1.5)
                    if k == "cutout":
                        back = obj.apply(frame, back)
                        if (
                            idx + 1 < len(scenes)
                            and scenes[idx + 1]["kind"] == "galaxy"
                            and scenes[idx + 1]["start"] - b < 0.05
                        ):
                            opacity = gc.smoothstep(a, a + fade, t)
                    else:
                        rgb, al = obj.render(u / (b - a))
                        gc.blend(
                            back,
                            rgb,
                            al,
                            360 - rgb.shape[1] // 2,
                            630 - rgb.shape[0] // 2,
                        )
                        if (
                            idx
                            and scenes[idx - 1]["kind"] == "cutout"
                            and a - scenes[idx - 1]["end"] < 0.05
                        ):
                            opacity = 1 - gc.smoothstep(b - fade, b, t)
                    frame = cv2.addWeighted(frame, 1 - opacity, back, opacity, 0)
            encoder.stdin.write(frame.tobytes())
            i += 1
    cap.release()
    if encoder.returncode or not i:
        raise RuntimeError("Video encode failed")
    return i


def proof(video, scenes, fps, file):
    cap = cv2.VideoCapture(str(video))
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    frames = [0] + [int((s["start"] + s["end"]) * 0.5 * fps) for s in scenes] + [n - 1]
    if len(frames) > 24:
        frames = [frames[i] for i in np.linspace(0, len(frames) - 1, 24, dtype=int)]
    sheet = np.full((math.ceil(len(frames) / 3) * 454, 750, 3), 16, np.uint8)
    for i, f in enumerate(frames):
        cap.set(cv2.CAP_PROP_POS_FRAMES, min(n - 1, f))
        ok, im = cap.read()
        if not ok:
            raise ValueError("Missing proof frame")
        y, x = i // 3 * 454, i % 3 * 250
        sheet[y : y + 432, x + 3 : x + 246] = cv2.resize(
            im, (243, 432), interpolation=cv2.INTER_AREA
        )
        cv2.putText(
            sheet,
            f"{f / fps:.2f}s",
            (x + 8, y + 448),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (225, 225, 225),
            1,
            cv2.LINE_AA,
        )
    cap.release()
    if not cv2.imwrite(str(file), sheet):
        raise ValueError("Could not save proof")
