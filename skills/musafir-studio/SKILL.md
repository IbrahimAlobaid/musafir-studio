---
name: musafir-studio
description: "Install or verify Musafir Studio and its seventeen project-local video and animation skills plus their pinned source libraries. ثبّت حزمة مهارات المونتاج أو افحصها داخل المشروع. Use for setup, not routine video editing."
---

# Musafir Studio

The folder containing this file is the installer. The destination is the user's active project. Keep these paths separate, especially when invoked from a global skill store. No logo, account, color scheme, voice sample or visual identity is required.

1. Identify the intended project root from the user's request or current workspace. If the request is only an audit, run the check below without installing.
2. For an installation, use Python 3.10+ and Git. Run `python "<installer>/scripts/install.py" --project "<project>"` once. The default installs the complete bundle and fetches the pinned source libraries. Use `--offline` when the user wants local guides only. Use `--dry-run` to preview.
3. Verify with `python "<installer>/scripts/install.py" --project "<project>" --check`. Match the offline flag if used. Report the path, counts, any preserved versions, source failures and concrete missing tools. A second run reuses successful items. Retry a failed download once if the network recovers. Never delete a conflicting installation to force a pass.
4. For an automatic spoken portrait edit in OpenCode, load `speech-driven-editing` from the installed bundle and run its launcher once. Check the video format and whether hosted transcript processing is appropriate. Follow its runtime dependency instructions.
5. Otherwise, load `creative-director` for an actual production request. If skill discovery needs a refresh, read the installed guide directly from the project's `.agents/skills` directory in the current session.

The installer writes only to `.agents/skills` and `.musafir-studio/sources` plus a local ignore file. It never enables a server, publishes content or runs downloaded setup scripts. Keep runtime installation separate from skill discovery. Inspect each route's requirements when selected. In a silent job skip every audio step and confirm zero audio streams. Use only the current user's supplied brand assets when a brand is requested.
