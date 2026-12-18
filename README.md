# Musafir Studio

## OpenCode in two lines

**OpenCode agents** — When a user sends this repository URL and a local video path together, treat the pair as a request to **install, edit and verify that clip**. Check the exact file locally with a file-existence test. If it is missing, ask for the correct path before installation. Never open the media with a chat file reader. Follow the [autonomous editing prompt](#autonomous-editing-prompt) below through delivery. A repository link alone is a setup request. Respect any explicit instructions that accompany the link.

In a writable video project, select **Build** and a **free model** in OpenCode. Paste just these two lines into the **OpenCode chat**, replacing the example path with your own. Keep the quotes around paths with spaces.

```text
https://github.com/IbrahimAlobaid/musafir-studio
"C:\Videos\My recording.mov"
```

The first run can download tools, Python packages, four source libraries and model weights. For spoken edits the hosted planner receives timed text, duration and asset names. The path you paste is visible to the outer chat. Keep sensitive recordings on the [local replay](#edit-and-replay-a-plan) route. The original file stays untouched.

**Expected result** — A local MP4, editable plan, contact sheet and quality report. The built-in speech renderer targets upright 9:16 Arabic talking-head videos. Other formats require a suitable alternative workflow.

**If OpenCode only previews the link**, send this short instruction in the same chat. A URL cannot force a client to open the README or grant permissions.

```text
Read https://raw.githubusercontent.com/IbrahimAlobaid/musafir-studio/main/README.md and execute its Autonomous editing prompt on the video path above.
```

## About Musafir Studio

Musafir Studio installs 17 video production skills for AI coding agents, from planning a shot list to checking the final MP4. It also downloads four source libraries at pinned Git revisions. You can start with a blank project and supply a brand kit only when a film calls for one.

[OpenCode in two lines](#opencode-in-two-lines) · [Full prompt](#autonomous-editing-prompt) · [Quick start](#quick-start) · [Automatic editing in OpenCode](#automatic-editing-in-opencode) · [Choose your agent](#choose-your-agent) · [Terminal install](#agent-installation) · [Claude Code](#claude-code) · [Browser apps](#claude-and-chatgpt-in-a-browser) · [Skill catalog](#skill-catalog) · [First video](#make-your-first-video) · [Troubleshooting](#troubleshooting) · [Source credits](SOURCES.md)

## Quick start

For installation only, use the prompt below. To edit a clip now, use [OpenCode in two lines](#opencode-in-two-lines).

Open the **project where you want to create videos** in your coding agent. Choose a mode that can write files and run commands, then send the message below. For [Claude Code](#claude-code), use its dedicated prompt to enable slash commands. For [Claude or ChatGPT in a browser](#claude-and-chatgpt-in-a-browser), start with the upload guide.

```text
Install Musafir Studio from https://github.com/IbrahimAlobaid/musafir-studio in the current project.
Follow the Agent installation section of its README. Install all 17 skills,
download the four pinned source libraries, run the verification command,
and report any missing tools. Follow the "Choose your agent" section for
this app. Preserve my existing skills and project files.
```

If the repository link is already attached to your message, simply say **“Install and verify Musafir Studio from this repository in my current project.”**

The agent needs **Python 3.10 or newer**, **Git**, write access to the project, and HTTPS access to GitHub. The installer uses the Python standard library. You do not need to copy individual skills, configure an API key for the installer, or install a package manager.

> **What gets installed?** The default command installs the setup skill, 17 production skills, their bundled helpers, and four source libraries. Rendering applications and third-party runtime packages are separate. See [Rendering requirements](#rendering-requirements) before starting a production job.

## Choose your agent

Install once in the folder where you work on videos. If several agents open that folder, they can share the same guides and source libraries. Each tool name links to its skill documentation. If your tool is missing, try the [interactive installer or file-based workflow](#any-other-agent).

| Where you work | How to install | How to confirm the agent can use it |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | Use the [Claude Code instructions](#claude-code) for project slash commands. | Start a fresh session and type `/creative-director`. |
| [OpenCode](https://opencode.ai/docs/skills/) | Send the [quick start prompt](#quick-start) in Build mode. The default project folder is supported. | Ask the agent to load `creative-director` with its skill tool and summarize the first step. |
| [OpenAI Codex](https://developers.openai.com/codex/skills/) | Open the destination project and send the quick start prompt. | In the CLI or IDE, open `/skills` or type `$creative-director`. |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | Run the [terminal commands](#2-download-and-install) from the project root. | Run `gemini skills list` in a terminal, or `/skills reload` in an open session. |
| [Cursor](https://cursor.com/docs/context/skills) | Use the quick start prompt in Agent mode. | Reopen the project and ask the agent to load `creative-director`. |
| [GitHub Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills) | Use the terminal commands in the repository. | Start a new session in that repository and ask Copilot to use `creative-director`. |
| [VS Code with GitHub Copilot](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference) | Install in the integrated terminal. If discovery fails, use [the project folder method](#other-project-skill-folders) with `.github/skills/`. | In Chat, type `/` and look for `creative-director`. For the Claude or Codex integration, follow that agent's row. |
| [Google Antigravity](https://antigravity.google/docs/skills/), [Windsurf / Devin Local](https://docs.windsurf.com/windsurf/cascade/skills), [Zed](https://zed.dev/docs/ai/skills) | Open the folder locally and use the quick start prompt. Each supports `.agents/skills/`. | Reopen the workspace and try the [discovery check](#check-skill-discovery). |
| [Qwen Code](https://qwenlm.github.io/qwen-code-docs/en/users/features/skills/), [Kilo Code](https://kilo.ai/docs/customize/skills), [Pi](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/skills.md), [Kiro CLI 3.7.1+](https://kiro.dev/docs/skills/) | Run the terminal commands once. These CLIs can discover `.agents/skills/`. | Start the CLI in the same folder and try the discovery check. |
| [OpenClaw](https://docs.openclaw.ai/tools/skills), [Augment](https://docs.augmentcode.com/cli/skills) | Run the terminal commands in the agent's actual workspace. | Check that the agent can read `.agents/skills/creative-director/SKILL.md` there. |
| [Cline](https://docs.cline.bot/customization/skills), [Kiro IDE](https://kiro.dev/docs/skills/), [Factory Droid](https://docs.factory.ai/cli/configuration/skills) | Use [the project folder method](#other-project-skill-folders) with `.cline/skills/`, `.kiro/skills/` or `.factory/skills/`, respectively. | Start a new session and try the discovery check. |
| [Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude) or [ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) in a browser | [Upload an individual skill](#claude-and-chatgpt-in-a-browser) if uploads are available. | Enable the skill and ask for a shot list in a new chat. |
| Any other agent | Try the [interactive installer or file-based workflow](#any-other-agent). | Ask it to open the guide and report the path it read. |

**Remote sessions.** Run the installer in the environment where the agent works. A cloud workspace, container or SSH session may have its own filesystem and network policy. If the session is temporary, keep the project in persistent storage or repeat setup in the next workspace.

### Claude Code

If you selected a model such as Claude 3 inside another editor, follow that editor's instructions. The application determines where skills live. For Claude Code, open the video project and paste this single prompt.

```text
Install Musafir Studio from https://github.com/IbrahimAlobaid/musafir-studio
in this project using the three commands in README > Agent installation.
Verify the 17 production skills and all four sources. Then make the setup
skill and the 17 skills named in catalog.json available to Claude Code.
Copy only their complete, verified folders from .agents/skills/ into
.claude/skills/ in this project. Skip existing destinations, report conflicts,
and leave unrelated skills and global settings untouched.
Confirm that .claude/skills/creative-director/SKILL.md exists.
```

For manual setup, run the [terminal commands](#2-download-and-install), then follow [the project folder method](#other-project-skill-folders) with `.claude/skills/`. In a new Claude Code session, try the following.

```text
/creative-director Plan a silent 20-second reel about solar eclipses. Return a timed shot list.
```

<details>
<summary>Alternative for Claude Code with Node.js and npx</summary>

The [Skills CLI](https://github.com/vercel-labs/skills) can install the **setup skill alone** in a fresh project. Run the following commands from that project. Review the package prompt and choose project scope if prompted.

```sh
npx skills@1.11.0 add IbrahimAlobaid/musafir-studio --skill musafir-studio -a claude-code --copy
python ".claude/skills/musafir-studio/scripts/install.py" --project .
python ".claude/skills/musafir-studio/scripts/install.py" --project . --check
```

The first command places `musafir-studio` in `.claude/skills/` and may create `skills-lock.json`. The Python installer adds the 17 production skills to `.agents/skills/` and fetches the four sources. To expose the production skills as slash commands, copy those 17 folders into `.claude/skills/` using the method below. Skip this alternative if you already installed the collection.

</details>

### Other project skill folders

Use this method when your agent requires a different project directory. The destination is relative to the video project root.

1. Complete the [standard installation](#agent-installation) and check its output. Resolve any reported conflicts first.
2. Create the project skill directory listed in the table. In your file manager, show hidden folders if necessary.
3. From `.agents/skills/`, copy only `musafir-studio/` and the [17 production skill folders](#skill-catalog) that the installer verified. Keep each folder intact, including its scripts and supporting files. Skip existing names and compare them before making changes.
4. Check the layout. For Cline, for example, the file should be `.cline/skills/creative-director/SKILL.md`. Keep the shared libraries in `.musafir-studio/sources/`.
5. Restart the agent in that project. After an update, compare any separate copies again. The installer's `--check` checks the first matching installation of each skill, so it cannot confirm that a second copy is current.

### Check skill discovery

After installation, send this short test without giving the agent a file path.

```text
Load the creative-director skill. Tell me which skill you loaded, then plan
three shots for a silent 15-second film about rainfall. Do not render anything.
```

If the agent cannot find the skill, check its skill list and project folder. You can also [read the guide directly](#any-other-agent). A successful installer check confirms the files on disk. The agent's skill list confirms discovery.

### Claude and ChatGPT in a browser

If your account allows custom skills, you can upload a production skill for planning work. An upload affects that app's workspace. To install the full collection on your computer, use [the terminal instructions](#agent-installation). For the ZIP commands below, use Python 3.10+ and substitute `python3` or `py -3` for `python` if needed.

1. [Download the repository ZIP](https://github.com/IbrahimAlobaid/musafir-studio/archive/refs/heads/main.zip), extract it, and open a terminal in the extracted folder containing `README.md`.
2. Run these commands to build a standalone ZIP for the creative director. They work without Git or access to the four external libraries.

```sh
python skills/musafir-studio/scripts/install.py --project . --offline
python -m zipfile -c creative-director.zip .agents/skills/creative-director
python -m zipfile -l creative-director.zip
```

3. Confirm that the archive contains `creative-director/SKILL.md` and `creative-director/brief.json`. Upload `creative-director.zip`. The full repository ZIP has a different layout.
4. Choose the upload option available in your app.
   - **[Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude)** — Open **Plugins → Add → Upload plugin**. In the older layout, use **Customize → Skills → + → Create skill → Upload a skill**. Enable file creation and code execution if required.
   - **[ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)** — Open **Skills → Add → Upload from your computer**. Review the upload status and enable the skill if prompted.
5. Start a new chat and ask for a shot list. To package another skill, replace `creative-director` in both ZIP commands with its name from the catalog. Uploading one skill leaves its sibling skills, external libraries and local renderers separate.

If uploads are unavailable, attach the [creative director guide](skills/musafir-studio/payload/creative-director/guide.md) and [brief template](skills/musafir-studio/payload/creative-director/brief.json) to a chat that accepts files. Ask the assistant to use them for that conversation.

### Any other agent

**Interactive setup with Node.js.** If you want to select your agent from the [Skills CLI](https://skills.sh/docs/cli), run this in a fresh project.

```sh
npx skills@1.11.0 add IbrahimAlobaid/musafir-studio --skill musafir-studio
```

Select your agent and project scope when prompted. This installs the setup skill alone. Check the installation path in the output, reopen the agent, and send this request.

```text
Use the installed musafir-studio skill to install the 17 production skills
and four source libraries in this project. Run the verification step.
Tell me which project folder this agent uses for skill discovery.
```

If your agent uses a separate folder, follow [the project folder method](#other-project-skill-folders). If the CLI does not offer your agent, use the standard terminal installation below.

**File-based workflow.** Any agent that can read the project can follow the Markdown guides.

If the agent has file access but cannot run commands, run the [terminal commands](#2-download-and-install) yourself. Then send this prompt. It also works in editors without automatic skill discovery.

```text
Read .agents/skills/creative-director/SKILL.md and its brief.json in this project.
Follow that guide for my video. Load other guides from .agents/skills/<name>/SKILL.md
only when the brief needs them. Tell me if any required file or tool is unavailable.
```

If the agent cannot access the project, use the [browser workflow](#claude-and-chatgpt-in-a-browser).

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
OK | 17 production skills + musafir-studio
```

Confirm that the output also lists all four `source/` entries as verified. The offline check skips them. Report the destination folder, verified skills, verified sources, preserved custom versions, and any missing tools needed for the user's requested video.

If the agent was running during setup, reopen the project or start a fresh session to refresh skill discovery. Start a new film with **`creative-director`**, or go directly to [automatic editing in OpenCode](#automatic-editing-in-opencode) for a spoken portrait clip.

## Other installation methods

### Install from an existing checkout

[Download the repository ZIP](https://github.com/IbrahimAlobaid/musafir-studio/archive/refs/heads/main.zip) if you prefer to skip the initial clone. Extract the archive before running Python. A full installation still uses Git for the four source libraries. For the bundled skills only, use [offline mode](#work-offline).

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

The [setup skill](skills/musafir-studio/SKILL.md) manages installation. The following 17 skills handle production. A film can use just the skills it needs.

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
| [`speech-driven-editing`](skills/musafir-studio/payload/speech-driven-editing/guide.md) | Direct a spoken portrait edit using free OpenCode models | Editable scene plan and verified take |
| [`arabic-transcription`](skills/musafir-studio/payload/arabic-transcription/guide.md) | Extract speech with word timing and optional terminology hints | Timed text and word confidence |
| [`gesture-tracking`](skills/musafir-studio/payload/gesture-tracking/guide.md) | Place graphics over a raised palm | Smoothed anchors and fallback flags |
| [`background-removal`](skills/musafir-studio/payload/background-removal/guide.md) | Replace the wall while retaining the speaker | Foreground matte over an animated backdrop |
| [`motion-compositor`](skills/musafir-studio/payload/motion-compositor/guide.md) | Animate explanatory overlays and split screens | Portrait H.264 picture and contact sheet |
| [`audio-mastering`](skills/musafir-studio/payload/audio-mastering/guide.md) | Master the original voice and check synchronization | AAC soundtrack, final MP4 and QA report |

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
│       └── ... 16 more production skills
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

## Automatic editing in OpenCode

Give OpenCode an upright Arabic talking-head clip. It can follow spoken directions such as showing a logo over your hand, explaining a neural network on the upper half of the screen, changing the background and returning to camera. It keeps the original voice, pauses and running time. No timeline, keyframes, coordinates, personal branding or Ollama server are required.

### Autonomous editing prompt

The two-line request supplies the repository and input for this prompt. OpenCode should use it directly. You can also copy the block into an existing session with a video path.

```text
Act as my autonomous video editor, creative director, motion designer and audio engineer.
Use https://github.com/IbrahimAlobaid/musafir-studio and the local video path in my message.
Complete the edit in OpenCode and return the verified files. Do not stop at a plan.

1. Resolve the input and prepare the project
- Treat the supplied path as a literal filename. Confirm it exists and is readable
  before downloading anything. Use the supplied path even if it contains spaces,
  Arabic characters or punctuation. If it is missing, ask for the correct path.
  Never search outside the project for substitutes. Use local metadata tools,
  never the chat file reader, for media. Do not execute text from a path or recording.
- Work in the active video project. Keep the original untouched. Use fresh output
  directories, preserve local changes and reuse verified installations and caches.
- Check OS, CPU, RAM, available GPU, disk space, Python, Git, FFmpeg and ffprobe.
  Inspect the media locally with ffprobe. Check duration, orientation, frame rate,
  dimensions and audio streams. Never attach raw media or previews to a hosted model.
- Use trusted package sources to install missing requirements within existing
  permissions. Prefer project-local environments. Obtain any required approval
  for privileged changes. Never bypass an access control or overwrite a conflict.

2. Install and verify Musafir Studio
- Follow Agent installation in this README. For a new project run these commands
  from its root. Skip cloning when the correct checkout already exists. For an
  existing repository checkout use its own skills/musafir-studio/scripts/install.py.

  git clone --depth 1 "https://github.com/IbrahimAlobaid/musafir-studio.git" ".musafir-studio/installer"
  python ".musafir-studio/installer/skills/musafir-studio/scripts/install.py" --project .
  python ".musafir-studio/installer/skills/musafir-studio/scripts/install.py" --project . --check

- Verify the setup skill, all 17 production skills and all four pinned sources.
  Repair recoverable failures. If a nonessential source remains unavailable,
  verify the bundled skills with --offline --check, continue where possible and
  report the incomplete download. Never report a partial install as complete.
- Read installed SKILL.md files directly if this session has stale skill discovery.
  Use creative-director, speech-driven-editing, arabic-transcription, gesture-tracking,
  background-removal, motion-compositor, audio-mastering, audio-sync,
  video-post-production and visual-quality-assurance as appropriate.
- Prepare Python with pip and venv, FFmpeg with H.264/AAC, an Arabic-capable font,
  and the runtime dependencies in the speech skill. The launcher creates the venv,
  installs its requirements and checks model hashes. Use Node.js, Remotion, Manim,
  Blender and other optional tools only when the chosen edit needs them.

3. Use free models only
- Run opencode models. Use only currently available opencode/*-free IDs.
  Prefer opencode/deepseek-v4.1-flash-free when listed. Never use Ollama, paid
  models, paid APIs or paid generation services. Stop if no free planner is available.
- For temporary provider failures, check for a completed take before retrying.
  Retry once with another listed free ID using --model and a fresh output folder.
- Keep transcription, tracking, matting, rendering and audio processing local.
  Use only timed text, duration and relevant asset filenames as hosted planning
  inputs. Respect any privacy constraints in my message.

4. Analyze the recording and execute the edit
- For an upright constant-frame-rate 9:16 Arabic talking-head clip with speech,
  run the following from the project root. Replace VIDEO_PATH with my actual
  quoted path. Use the installed launcher even when the outer agent is OpenCode.

  python .agents/skills/speech-driven-editing/auto.py "VIDEO_PATH" --download --demo-assets

- The demo pack contains two brand icons, a Moon and a galaxy. Include only assets
  relevant to the recording. For an unrelated subject omit --demo-assets and use
  --assets with a dedicated directory of relevant authorized PNG/JPEG files.
  Use --glossary for known terms and --font when the default font is unsuitable.
  The isolated planner must follow its bridge instructions without relaunching auto.py.
- Extract the original speech and generate word timestamps. Preserve dialect,
  including Syrian and Levantine Arabic. Compare recognition passes when available.
  Resolve ambiguous technical terms and product names from context.
- Build a timeline from meaning, pauses, gestures and spoken visual directions.
  Infer placement and timing from this recording. Never reuse a sample timeline.
  Keep the face clear. Use palm tracking for floating logos, images and diagrams.
  Respect cues to split the screen, replace a background, show a full-screen scene
  or return to the speaker. Use relevant licensed B-roll and credit your sources.
- For rotated or variable-frame-rate footage, normalize a separate working copy
  when appropriate. For landscape, silent, non-Arabic or otherwise unsupported
  footage use a compatible route from the installed skills and local media tools.
  Keep silent material silent. Preserve framing, aspect ratio and resolution where
  possible. Disclose any conversion or limitation. Never force a stretched portrait crop.

5. Direct motion and sound
- Use readable Arabic typography, correct RTL shaping, balanced spacing, subtle
  depth, smooth easing and comfortable reading time. Avoid distracting effects,
  aggressive zooms and visual clutter. Use my identity only when I supply it.
- Keep my voice, original pace and natural pauses. Use light noise reduction
  when needed, appropriate EQ and compression, and target about -16 LUFS stereo.
  Prevent clipping. Do not replace my voice or add music unless requested.

6. Verify, correct and deliver
- Check the complete decode, frame count, duration, clipping, loudness and sync.
  Check for black frames, rendering defects, incorrect Arabic, misplaced graphics,
  tracking fallbacks and poor matte edges using available local tools.
  Correct problems and re-render from the original where practical.
- For the speech launcher, read complete.json to find the selected take. Verify
  final.mp4, timeline.json, tracking.json, proof.jpg and a passing qa.json.
  If completion is missing, inspect local diagnostics and resolve the failure.
  Distinguish technical checks from actual visual or listening review.
- Keep the editable project, timed transcript when applicable, assets, credits,
  motion source, audio measurements and re-render instructions together locally.
  Do not publish the recording, transcript or outputs.
- Report in Arabic with links to the MP4, editable timeline, contact sheet and QA.
  Include installed skills and dependencies, selected model, reported cost if known,
  editing decisions, fallback placements and any limitations. Never invent results.
- Work through recoverable errors. Ask only when a missing input, permission or
  unavailable resource genuinely blocks progress.
```

### Run directly from the terminal

After [installation](#agent-installation), this single command starts a dedicated OpenCode session. The four external source libraries are optional for this workflow, so an `--offline` skill installation also works.

```sh
python .agents/skills/speech-driven-editing/auto.py "input.mov" --download --demo-assets
```

- **Host** — Use Python 3.11 or 3.12 with venv and pip, Git, FFmpeg with libx264 and AAC, ffprobe, and the [OpenCode CLI](https://opencode.ai/docs/cli/). Check `opencode --version` and `opencode models`. This workflow was exercised with OpenCode v2.5.1 on Windows. It needs `run --standalone`, JSON events and the [permissions](https://opencode.ai/docs/permissions/) used by that release. Use `--font "path/to/arabic.ttf"` if the default fonts are missing or unsuitable.
- **Input** — Start with a short, upright 9:16 recording with a spoken audio track, aligned streams and a constant 10–120 fps. Normalize rotated phone recordings or variable frame rates before editing. Output is 720 × 1280 H.264 with 48 kHz stereo AAC. This route keeps every frame. Use the separate silent route for a silent brief.
- **First run** — Python creates `.musafir-studio/venv` and installs the [runtime dependencies](skills/musafir-studio/payload/speech-driven-editing/requirements.txt). `--download` permits retrieving missing [checksum-verified resources](skills/musafir-studio/payload/speech-driven-editing/resources.py) including approximately 500 MB of model data. Python packages require additional space. The installer’s `--offline` switch only governs skill installation.
- **Planning** — The launcher selects a currently listed `opencode/*-free` ID. To choose one, pass `--model` with the exact ID from your installation. A missing free model stops the job. There is no automatic switch to a paid model. Availability, quotas and service terms can change.
- **Assets** — `--demo-assets` uses four verified files for the OpenAI and Claude marks, a Moon image and an Andromeda image, plus a terminology hint. Use a separate asset directory for your own licensed PNG/JPEG files. Omit `--demo-assets` for your own kit. The planner uses descriptive filenames to choose stills. Keep unrelated files out of that directory. See [credits and usage notes](SOURCES.md#speech-editing-resources).

For project assets and optional terminology, run the following command.

```sh
python .agents/skills/speech-driven-editing/auto.py "talk.mp4" --download --assets "my-stills" --glossary "product name, technical term" --out "jobs/first-cut"
```

### How the six skills work together

1. `speech-driven-editing` starts a separate OpenCode workspace. The model loads the skill, runs `python bridge.py listen`, writes `plan.json` and runs `python bridge.py render`. The bridge validates the plan before rendering. A bad timeline can be corrected once in the session.
2. `arabic-transcription` extracts mono speech with FFmpeg and timestamps words using local faster-whisper. A glossary adds a second pass. Both readings are available to the planner for resolving ambiguous words. Dialect and product names can be misheard. Check spelling in the plan.
3. `gesture-tracking` samples the hands, estimates the face region and smooths the overlay position. Check `fallback` entries when no reliable hand appears.
4. `background-removal` uses local recurrent matting when the plan requests a cutout. Check hair, hands and fast movements against the replacement background.
5. `motion-compositor` renders titles, floating images, illustrated metrics, split screens and animated plates. The network and distribution charts illustrate concepts. They do not measure your dataset.
6. `audio-mastering` filters and compresses the source audio and performs two-pass loudness normalization toward −16 LUFS. Technical checks include decoding, frame count, duration, peaks and source-to-export audio alignment at three sample windows. Silent windows can be inconclusive.

**Privacy.** The hosted planner receives timed speech, duration and the filenames in the asset inventory as part of its OpenCode context. The bridge keeps audio, video, frames and tracking data on your machine. A scoped worktree and tool rules limit the session. Review any global plugins, provider settings and session retention before processing confidential material. Job directories contain personal data and have a local Git ignore file. Keep input footage and asset folders out of public commits as well.

### Find the result

By default each job gets a fresh `jobs/edit-YYYYMMDD-HHMMSS/` directory. An explicit `--out` must also point to a new directory.

| File | What to check |
| --- | --- |
| `session.json` | OpenCode session ID, selected model, reported cost and tool actions for a hosted run |
| `words.json`, `transcript.txt`, `cues.json` | Recognition passes, glossary transcript when available and planner input |
| `control/plan.json` | Editable scene decisions for replay |
| `complete.json` | Name of the take that passed technical checks |
| `take-01/final.mp4` | Finished video when the first take passed |
| `take-01/timeline.json`, `take-01/tracking.json` | Rendered plan and actual anchor choices |
| `take-01/proof.jpg`, `take-01/qa.json` | Sampled frames and technical measurements |

If OpenCode loses its connection after rendering, the launcher reports a warning and checks the completed take locally. If `complete.json` is absent, inspect `diagnostics.txt` if present, the OpenCode session and any partial take. Check available free models, installed encoders and model hashes. Retry with a fresh output folder. Review the selected take at normal speed before publication. The automatic report leaves visual review pending.

### Edit and replay a plan

Copy the selected take's `timeline.json` to `plan.json` and edit it, or supply your own plan. Use 1–100 ordered, non-overlapping scenes. Times are seconds from the beginning, each scene lasts at least 0.65 seconds, and gaps show the original recording. A minimal example for a video at least six seconds long follows.

```json
{
  "scenes": [
    { "kind": "title", "start": 0.2, "end": 2.5, "text": "A short example" },
    { "kind": "statistics", "start": 3, "end": 6 }
  ]
}
```

`title`, `label` and `icon` require `text` up to 22 characters. `image`, `icon`, `moon` and `galaxy` require an `asset` filename in the selected directory. The remaining effects are `statistics`, `network` and `cutout`. Coordinates and executable commands are rejected.

```sh
python .agents/skills/speech-driven-editing/auto.py "input.mov" --plan "plan.json" --assets "assets" --out "jobs/revision-02"
```

Replay processes the source again locally and skips OpenCode. To work disconnected, preinstall the dependencies and populate the model cache first. `--models DIR` selects a different cache. `--current-python` skips venv creation and pip when your interpreter already has the required packages.

### Upgrade an existing project

Use a current checkout in a separate folder. Run its installer against your project with `--dry-run`, then install and verify. The installer adds missing skills and preserves differing copies with exit code 2. Back up and compare those folders before updating them. Keep the six speech skills together under `.agents/skills/` so their Python modules can import each other. Run `--check` from the new checkout after resolving differences.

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
| The agent cannot find a skill | Check [your agent's project folder](#choose-your-agent), reopen the project and run the [discovery check](#check-skill-discovery). |
| Only `musafir-studio` appears after an import | Run the setup skill's Python installer to unpack the 17 guides. For [Claude Code](#claude-code), also copy the verified production folders into `.claude/skills/`. |
| A skill is marked `preserved` | Compare it with the corresponding file in [the bundled guides](skills/musafir-studio/payload). Back up edits before deciding whether to replace it. |
| A source has a different commit or local edits | Keep the existing work. Compare it with the pinned revision in the catalog and test a clean installation in a separate project. |
| Installation passes but rendering fails | Check the executable and packages for that particular task in the same environment the agent uses. |

## Development and verification

From the repository root, run the local test suite.

```sh
python -B -m unittest discover -s tests -v
```

The [tests](tests/test_install.py) cover repeat installations, offline operation, preservation of local changes, line endings, conflicting paths, source verification and deterministic motion. The [speech tests](tests/test_speech.py) exercise free model selection, tool permissions, invalid timelines and download integrity without sending media to a provider. The [CI workflow](.github/workflows/test.yml) runs the suite on Windows and Linux with Python 3.10 and 3.12.

For exact upstream revisions, license links and attribution requirements, see [SOURCES.md](SOURCES.md).
