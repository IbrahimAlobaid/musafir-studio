---
name: visual-quality-assurance
description: "Check video streams, decode errors, contact sheets, timing and legibility. مراجعة جودة الفيديو بصريًا وتقنيًا."
---

# Visual Quality Assurance

For speech edits, verify complete.json, the selected take’s qa.json, tracking.json and proof.jpg. Flag fallback placements, check gesture timing, Arabic shaping and matte edges, and distinguish automatic checks from playback review.

Use the adjacent `qa.py` with Python, FFmpeg and ffprobe. Example from a job:

```sh
python <skill-dir>/qa.py final.mp4 --size 1080x1920 --fps 30 --silent --out review
```

Use a fresh output directory. Set --sound for required audio or omit both audio flags when unspecified. Add --duration in seconds when a target is fixed. Inspect the resulting JSON and contact sheet. A successful command checks technical constraints only.

Review opening and closing frames, both sides of important cuts, Arabic letter connections, safe margins, contrast, motion continuity and clip permissions. Listen to required audio and check sync at the start, middle and end. Record defects and rerender after fixes. If visual inspection was unavailable, say so explicitly.
