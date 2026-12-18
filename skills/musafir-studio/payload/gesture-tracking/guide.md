---
name: gesture-tracking
description: "Track raised palms and find safe overlay positions near a speaker in portrait videos. تتبع اليد وتجنب الوجه."
---

# Gesture Tracking

Use hands.py with the compositor. It samples hand landmarks and face boxes locally, ranks visible palms and smooths their anchors. Check tracking.json for detected samples and fallback placement. Never infer identity. If the hand disappears, keep the last reliable anchor within that cue or use a safe upper position. Inspect the rendered overlap at transitions.
