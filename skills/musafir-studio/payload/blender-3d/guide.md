---
name: blender-3d
description: "Create and render 3D scenes using Blender or an explicitly requested local Blender MCP connection. تصميم وإخراج مشاهد ثلاثية الأبعاد."
---

# Blender 3d

Prefer background Blender for self-contained shots. Copy `example.py` beside this guide into a new job and run `blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P example.py -- proof` from that job. Use a fresh basename. The script saves a .blend and a PNG. Stage scale, key, fill, rim, material roughness and focal length separately. Review contact shadows, clipping and framing on a small render before increasing samples.

Optional integration source lives in `.musafir-studio/sources/mcp-for-blender` at the project root. Downloading it does not start a listener. Only configure MCP for an explicit integration request. Review its README and local security settings, bind to loopback, keep remote providers disabled, inspect the scene and use a disposable copy for scripts. Never change the user's open scene for a test.
