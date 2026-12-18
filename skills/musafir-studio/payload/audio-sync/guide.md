---
name: audio-sync
description: "Analyze licensed sound, beats, onsets and amplitude for deterministic scene timing. تحليل الصوت ومزامنة الحركة."
---

# Audio Sync

For a spoken portrait edit, use `speech-driven-editing` with `arabic-transcription` to obtain timed words. Use the original timeline for visuals and `audio-mastering` once at export.

Skip this route entirely for silent work. Keep recordings local. Use an isolated Python environment with librosa, NumPy and Pillow plus system FFmpeg. From a fresh job use `python <skill-dir>/audio.py track.wav cues --fps 30` to produce cues.json and cues.png. Use an unused output prefix. Replace the FPS with the actual composition rate.

Audition the recording before choosing beat accents. Check double or half tempo, quiet phrases and natural pauses. Convert seconds to frames with round(time × fps), bounded by the last available frame. Smooth RMS over adjacent frames for animation and limit maximum displacement. Review the first, middle and last cue against the rendered media. Preserve stems separately.
