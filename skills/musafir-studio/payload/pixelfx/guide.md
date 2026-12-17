---
name: pixelfx
description: "Design and render pixel effects, sprite atlases and loops. توليد مؤثرات بكسل وأوراق رسوم متحركة."
---

# Pixelfx

Resolve `.musafir-studio/sources/pixelfx` from the project root. Review skills/pixelfx/SKILL.md, LICENSE, NOTICE.md and tools/render.mjs. For a local contact sheet, run `node .musafir-studio/sources/pixelfx/tools/render.mjs fire/torch --sheet --out jobs/torch` from the project root. Use an unused output path. The online Musafir Studio installer can restore an absent checkout.

Select palette, pixel grid, frame count and random seed deliberately. Keep color and additive light passes separate. Use nearest-neighbor scaling. Inspect alpha on light and dark backgrounds, verify loop boundaries, then provide the atlas and frame metadata. Request GIF or MP4 only if needed and check FFmpeg availability. Carry applicable notices with redistributed code.
