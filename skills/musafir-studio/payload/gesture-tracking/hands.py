"""Estimate palm motion in normalized portrait footage without exporting any frames."""

import cv2
import numpy as np


def safe(x, y, w, h, face):
    x = int(np.clip(x, w / 2 + 18, 720 - w / 2 - 18))
    y = int(np.clip(y, h / 2 + 45, 1280 - h / 2 - 60))
    if face:
        fx, fy, fw, fh = face
        if (
            x + w / 2 > fx - 20
            and x - w / 2 < fx + fw + 20
            and y + h / 2 > fy - 20
            and y - h / 2 < fy + fh + 20
        ):
            y = max(int(h / 2 + 20), int(fy - h / 2 - 36))
    return [x, y]


def anchor(samples, w, h, face):
    # Select the dominant raised side, dropping briefly visible hands on the other side.
    if not samples:
        return {"mode": "fallback", "anchor": safe(360, 166, w, h, face), "path": []}
    side = np.median([x for _, x, y in samples]) >= 360
    good = [s for s in samples if (s[1] >= 360) == side]
    p = np.array(good)
    mid = np.median(p[:, 1:], axis=0)
    pts = []
    for t, x, y in good:
        near = p[np.abs(p[:, 0] - t) < 0.28, 1:]
        xy = mid * 0.60 + np.median(near, axis=0) * 0.40
        pts.append([round(float(t), 3), *safe(xy[0], xy[1] - h / 2 - 45, w, h, face)])
    return {
        "mode": "palm",
        "anchor": safe(mid[0], mid[1] - h / 2 - 45, w, h, face),
        "path": pts,
    }


def track(src, scenes, model, fps):
    import mediapipe as mp

    vision = mp.tasks.vision
    opt = vision.HandLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_buffer=model.read_bytes()),
        num_hands=2,
        min_hand_detection_confidence=0.34,
        min_hand_presence_confidence=0.32,
        running_mode=vision.RunningMode.VIDEO,
    )
    face = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )
    cap = cv2.VideoCapture(str(src))
    tracks = {}
    with vision.HandLandmarker.create_from_options(opt) as detector:
        for idx, s in enumerate(scenes):
            kind = s["kind"]
            if kind not in (
                "icon",
                "image",
                "moon",
                "statistics",
                "network",
                "label",
                "title",
            ):
                continue
            sample = []
            boxes = []
            start = round(s["start"] * fps)
            cap.set(cv2.CAP_PROP_POS_FRAMES, start)
            for i in range(start, round(s["end"] * fps)):
                if not cap.grab():
                    break
                if (i - start) % max(1, round(fps / 6)):
                    continue
                ok, fr = cap.retrieve()
                if not ok:
                    continue
                fr = cv2.resize(fr, (720, 1280))
                if len(boxes) < 5 and not face.empty():
                    gray = cv2.cvtColor(cv2.resize(fr, (360, 640)), cv2.COLOR_BGR2GRAY)
                    found = face.detectMultiScale(gray, 1.1, 5, minSize=(42, 42))
                    if len(found):
                        boxes.append(max(found, key=lambda b: b[2] * b[3]) * 2)
                if kind in ("network", "title", "label"):
                    if len(boxes) >= 4:
                        break
                    continue
                data = mp.Image(
                    image_format=mp.ImageFormat.SRGB,
                    data=cv2.cvtColor(fr, cv2.COLOR_BGR2RGB),
                )
                result = detector.detect_for_video(data, round(i * 1000 / fps))
                candidates = []
                for hand in result.hand_landmarks:
                    x = np.median([v.x for v in hand]) * 720
                    y = min(v.y for v in hand) * 1280
                    if 170 < y < 800 and abs(x - 360) > 80:
                        candidates.append((float(x), float(y)))
                if candidates:
                    x, y = min(candidates, key=lambda v: v[1] - 0.35 * abs(v[0] - 360))
                    sample.append((i / fps, x, y))
            box = np.median(boxes, axis=0).astype(int).tolist() if boxes else None
            w, h = {
                "statistics": (278, 205),
                "moon": (190, 190),
                "image": (248, 192),
            }.get(kind, (172, 216))
            record = anchor(sample, w, h, box)
            if kind in ("title", "label", "network"):
                record["mode"] = "layout"
            tracks[str(idx)] = dict(record, face=box, kind=kind, detections=len(sample))
    cap.release()
    return tracks
