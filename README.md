# Musafir Studio

**Give your coding agent one repository link to set up a video production workspace.**

Musafir Studio installs 11 production skills for OpenCode and Codex, from planning a shot list to checking the final MP4. It also downloads four source libraries at pinned Git revisions. You can start with a blank project and supply a brand kit only when a film calls for one.

[Quick start](#quick-start) · [Installation guide](#agent-installation) · [Skill catalog](#skill-catalog) · [First video](#make-your-first-video) · [Troubleshooting](#troubleshooting) · [Source credits](SOURCES.md)

## Quick start

Open the **project where you want to create videos** in OpenCode or Codex. Choose a mode that can write files and run commands. Send your agent the following message.

```text
Install Musafir Studio from https://github.com/IbrahimAlobaid/musafir-studio in the current project.
Follow the Agent installation section of its README. Install all 11 skills,
download the four pinned source libraries, run the verification command,
and report any missing tools. Preserve my existing skills and project files.
```

If the repository link is already attached to your message, simply say **“Install and verify Musafir Studio from this repository in my current project.”**

The agent needs **Python 3.10 or newer**, **Git**, write access to the project, and HTTPS access to GitHub. The installer uses the Python standard library. You do not need to copy individual skills, configure an API key for the installer, or install a package manager.

> **What gets installed?** The default command installs the setup skill, 11 production skills, their bundled helpers, and four source libraries. Rendering applications and third-party runtime packages are separate. See [Rendering requirements](#rendering-requirements) before starting a production job.

## Agent installation

These steps are for an agent that has been asked to install Musafir Studio. They also work as a manual installation guide. Opening the repository link in a browser only displays the project.

### 1. Identify the destination

Keep the user's existing video project as the working directory. Use the repository URL supplied by the user. If the user already opened a checkout of Musafir Studio and wants the skills installed there, use the [existing checkout](#install-from-an-existing-checkout) instructions.

Check the available tools.

```sh
python --version
git --version
```

Use `python3` on macOS or Linux, or `py -3` on Windows, if that is how Python 3.10+ is available. Use the same interpreter throughout.

### 2. Download and install

Run these commands from the **destination project root**. Keep the quotes around paths.

```sh
git clone --depth 1 "https://github.com/IbrahimAlobaid/musafir-studio.git" ".musafir-studio/installer"
python ".musafir-studio/installer/skills/musafir-studio/scripts/install.py" --project .
python ".musafir-studio/installer/skills/musafir-studio/scripts/install.py" --project . --check
```

- For a repeat installation, confirm that `.musafir-studio/installer` is the intended checkout and skip the clone. If that path belongs to another project, use a fresh directory and adjust the next two commands.
- Keep the working directory at the project root. Changing into the installer directory would change the meaning of `--project .`.
- Run the default installation once. It fetches the source libraries in parallel. A slow connection can make the first installation take several minutes.
- If a download fails, resolve the reported issue and rerun the install command. Completed, verified checkouts are reused.
- Preserve local edits. Report any conflicting skill or source directory by name. Do not delete it to force a successful check.

### 3. Verify the result

A complete online installation ends with this line and exit code `0`.

```text
OK | 11 production skills + musafir-studio
```

Confirm that the output also lists all four `source/` entries as verified. The offline check skips them. Report the destination folder, verified skills, verified sources, preserved custom versions, and any missing tools needed for the user's requested video.

If the agent was running during setup, reopen the project or start a fresh session to refresh skill discovery. The first skill to use for a new film is **`creative-director`**.

## Other installation methods

### Install from an existing checkout

From the root of a cloned or extracted copy of this repository, point the installer at an existing project directory.

```sh
python skills/musafir-studio/scripts/install.py --project "../my-video"
python skills/musafir-studio/scripts/install.py --project "../my-video" --check
```

Use `--project .` if the current directory is the intended destination. You can also pass an absolute path to a folder containing spaces.

### Start with the setup skill alone

Copy the complete [musafir-studio folder](skills/musafir-studio) into `.agents/skills/` in your project. Keep its `payload`, `scripts`, `agents`, and `catalog.json` together. The entry point should be `.agents/skills/musafir-studio/SKILL.md`.

In Codex, invoke `$musafir-studio` to install and verify the collection, or run the installed copy directly.

```sh
python .agents/skills/musafir-studio/scripts/install.py --project .
python .agents/skills/musafir-studio/scripts/install.py --project . --check
```

### Work offline

Once you have a copy of the repository, you can install every bundled guide and helper without contacting GitHub. Run these commands from the repository root.

```sh
python skills/musafir-studio/scripts/install.py --project "../my-video" --offline
python skills/musafir-studio/scripts/install.py --project "../my-video" --check --offline
```

Run the first command again without `--offline` when you want to fetch the external libraries. Features that need those libraries or additional applications will remain unavailable until their dependencies are present.

## Skill catalog

The [setup skill](skills/musafir-studio/SKILL.md) manages installation. The following 11 skills handle production. A film can use just the skills it needs.

| Skill | When to use it | Typical output |
| --- | --- | --- |
| [`creative-director`](skills/musafir-studio/payload/creative-director/guide.md) | Turn a brief into a production plan | Shot list, timing, asset requirements and review criteria |
| [`lemo-opuscar`](skills/musafir-studio/payload/lemo-opuscar/guide.md) | Explore cinematic styles and plan an original treatment | Visual direction and reference frames |
| [`video-shotcraft`](skills/musafir-studio/payload/video-shotcraft/guide.md) | Animate a software demo, product launch or interface | Editable Remotion scenes and shot transitions |
| [`manim-animation`](skills/musafir-studio/payload/manim-animation/guide.md) | Explain a formula, chart or algorithm | Python scene and rendered diagram |
| [`blender-3d`](skills/musafir-studio/payload/blender-3d/guide.md) | Design a 3D object, material or camera setup | Editable Blender scene and proof render |
| [`physics-animation`](skills/musafir-studio/payload/physics-animation/guide.md) | Simulate gravity, collisions or constraints | Reproducible motion data and capture instructions |
| [`pixelfx`](skills/musafir-studio/payload/pixelfx/guide.md) | Create pixel effects and animation loops | Sprite sheets, frame metadata and previews |
| [`audio-sync`](skills/musafir-studio/payload/audio-sync/guide.md) | Align visuals with recorded speech or music | Timed cues, amplitude data and a spectrogram |
| [`personal-brand-motion`](skills/musafir-studio/payload/personal-brand-motion/guide.md) | Set typography, motion and optional identity rules | Project-specific styling and safe areas |
| [`video-post-production`](skills/musafir-studio/payload/video-post-production/guide.md) | Assemble clips, add captions or export a silent cut | MP4, still frame or thumbnail |
| [`visual-quality-assurance`](skills/musafir-studio/payload/visual-quality-assurance/guide.md) | Check a rendered file against delivery requirements | JSON report and six-frame contact sheet |

## What gets downloaded

The [catalog](skills/musafir-studio/catalog.json) specifies each repository, Git commit, entry file and SHA-256 digest. The installer checks the selected commit, verifies the entry file and detects tracked changes in existing checkouts.

| Source | What it provides |
| --- | --- |
| [Lemo Opuscar](https://github.com/lemomo-ai/lemo-opuscar) | Cinematic style references and production techniques |
| [Video ShotCraft](https://github.com/Vincentwei1021/video-shotcraft) | Product-video shot recipes and templates |
| [PixelFX](https://github.com/patch-gg/pixelfx) | Pixel effects and rendering utilities |
| [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) | Source for an optional Blender integration |

The installer downloads source code without running upstream setup scripts. It leaves global agent settings unchanged, keeps the Blender integration inactive, and does not publish media or send project files to a rendering service.

### Project layout

A first installation using the repository link creates this structure in the video project.

```text
my-video/
├── .agents/
│   └── skills/
│       ├── musafir-studio/
│       ├── creative-director/
│       └── ... 10 more production skills
└── .musafir-studio/
    ├── .gitignore
    ├── installer/
    └── sources/
        ├── lemo-opuscar/
        ├── video-shotcraft/
        ├── pixelfx/
        └── mcp-for-blender/
```

The clone command creates `.musafir-studio/installer/`. The other installation methods do not need that folder. The installer creates `.musafir-studio/.gitignore` if absent to keep the downloaded checkouts out of the parent repository. Review `.agents/skills/` separately before committing project files.

## Rendering requirements

The installation check verifies the skill collection and its source libraries. To test a rendering tool, run a small example using that tool.

| Task | Additional software | Quick check |
| --- | --- | --- |
| Planning and the bundled physics example | Python standard library | `python --version` |
| Encoding, assembly and video QA | FFmpeg with the required encoders and ffprobe | `ffmpeg -version` and `ffprobe -version` |
| Audio analysis | FFmpeg, librosa, NumPy and Pillow | `python -c "import librosa, numpy, PIL"` |
| Mathematical animation | Manim Community and its platform dependencies | `python -m manim --version` |
| 3D rendering | Blender with its executable on the system path | `blender --version` |
| Web animation and pixel effects | Node.js and the packages required by the selected project | `node --version` and `npm --version` |

Use an isolated Python environment for production dependencies. Install Node packages in the relevant job directory. Review the [source and licensing notes](SOURCES.md) before redistributing assets or using third-party templates in a commercial project.

## Make your first video

### Silent educational reel

```text
Use creative-director to create a vertical 30-second video explaining browser caching.
Show the first request, a cached response, and what happens when the copy expires.
Use original diagrams, calm motion, and readable captions. Leave out branding.
Export a 1080x1920 H.264 MP4 at 30 fps with zero audio streams.
Deliver the editable source and use visual-quality-assurance to check the export.
```

### Product walkthrough

```text
Use video-shotcraft to turn the screen recordings in this project into a
45-second product walkthrough. Pick one user task and show it from start
to finish. Use the supplied interface footage, keep private details out of
frame, and flag any missing shot. Render a preview before the final MP4.
```

### Test the installation without a renderer

From the video project root, run the bundled physics example. It prints a deterministic JSON trajectory to the terminal and requires only Python.

```sh
python .agents/skills/physics-animation/bounce.py
```

### Inspect a silent export

With FFmpeg and ffprobe available, run this command from a project containing `final.mp4`. Choose a fresh output directory for each review.

```sh
python .agents/skills/visual-quality-assurance/qa.py final.mp4 --size 1080x1920 --fps 30 --duration 30 --silent --out review-01
```

Open `review-01/check.json` and `review-01/sheet.jpg`. The check decodes the video and tests the requested dimensions, frame rate, duration and absence of audio streams. Inspect the contact sheet and watch the video to judge pacing, accuracy, text shaping and legibility. A passing report leaves visual review marked as pending.

## Installer reference

| Option | Behavior |
| --- | --- |
| `--project PATH` | Target an existing directory. Defaults to the current working directory. |
| `--dry-run` | Preview skill installation and planned source checks without writing files or downloading. |
| `--check` | Check the local installation and source checkouts without fetching. |
| `--offline` | Skip external source repositories. Combine with `--check` to verify the bundled skills alone. |
| `--help` | Show the command reference. |

Use either `--dry-run` or `--check` in a single invocation. The installer recognizes existing skills in `.agents/skills`, `.opencode/skills` and `.claude/skills` within the target project.

| Exit code | Meaning | Next step |
| --- | --- | --- |
| `0` | The requested installation, check or preview completed | Check the mode before assuming sources are available. |
| `1` | A required item failed | Inspect the reported file, directory or failed download. |
| `2` | A local variant was preserved, or command arguments were invalid | Read the message and compare the affected files or correct the command. |

## Troubleshooting

| Symptom | What to do |
| --- | --- |
| The agent summarizes the repository | Ask it to **install and verify** the collection in the current project. Confirm it can run shell commands. |
| Git reports that the installer folder already exists | Confirm the checkout with `git -C .musafir-studio/installer remote get-url origin`. Reuse the intended checkout and skip the clone. |
| The first download stops | Check GitHub connectivity, available disk space and the reported source name. Rerun the installer to reuse successful downloads. |
| Skills appear in the wrong folder | Check the working directory. Pass the intended project as an absolute path with `--project`. |
| The agent cannot find a skill | Check for `.agents/skills/creative-director/SKILL.md` or an existing project-specific version. Reopen the same project and refresh the session. |
| A skill is marked `preserved` | Compare it with the corresponding file in [the bundled guides](skills/musafir-studio/payload). Back up edits before deciding whether to replace it. |
| A source has a different commit or local edits | Keep the existing work. Compare it with the pinned revision in the catalog and test a clean installation in a separate project. |
| Installation passes but rendering fails | Check the executable and packages for that particular task in the same environment the agent uses. |

## Development and verification

From the repository root, run the local test suite.

```sh
python -B -m unittest discover -s tests -v
```

The [tests](tests/test_install.py) cover repeat installations, offline operation, preservation of local changes, line endings, conflicting paths, source verification and deterministic motion. The [CI workflow](.github/workflows/test.yml) runs the suite on Windows and Linux with Python 3.10 and 3.12.

For exact upstream revisions, license links and attribution requirements, see [SOURCES.md](SOURCES.md).
