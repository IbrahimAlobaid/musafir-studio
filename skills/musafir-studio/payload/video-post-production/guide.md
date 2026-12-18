---
name: video-post-production
description: "Assemble clips, transcode, subtitle, normalize and export video with FFmpeg. مونتاج وتصدير الفيديو مع دعم الصمت التام."
---

# Video Post Production

For an automated OpenCode portrait job, use `speech-driven-editing` and its `motion-compositor` with `background-removal` when needed. Use the verified take directly to avoid a second encode.

Use FFmpeg and ffprobe. Inspect streams, duration, rotation, dimensions, frame rate and color before editing. Choose a new destination. Use the adjacent `post.py --help` for available options. Example from a job with two clips:

```sh
python <skill-dir>/post.py intro.mp4 main.mp4 --preset reels --silent -o final.mp4
```

Replace <skill-dir> with the actual path. Use --silent to omit all audio streams. For spoken work preserve speech, check true peak and avoid clipping. For burned captions check libass and the actual font. Inspect aspect ratio before choosing padding or an intentional crop. Decode the output, inspect the start and end, then run the QA route.
