"""Launch a scoped OpenCode job with a free model, or replay an existing plan locally."""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess as sp
import sys
import time

from resources import MODELS, PACK, ensure

HERE = Path(__file__).resolve().parent
PROMPT = (
    "Use the skill tool to load speech-driven-editing. You are inside its isolated bridge now. "
    "Run python bridge.py listen using shell. Direct a complete edit from that timed Arabic speech. "
    "Follow the speaker visual cues and available assets. For ordinary narration add restrained relevant titles or illustrations. "
    "Use your write tool to create plan.json here. Then run python bridge.py render with shell. "
    "Do not send media or read any files except plan.json. Never invoke other commands. "
    "Only retry a validation error, once. Finish by reporting the actual result."
)


def choose(request, available):
    ids = set(re.findall(r"(?m)^\s*(opencode/[a-z0-9.-]+-free)\s*$", available))
    if request:
        if request not in ids:
            raise ValueError("Only an available opencode/*-free model is accepted")
        return request
    for model in (
        "opencode/deepseek-v4.1-flash-free",
        "opencode/hy4-flash-free",
        "opencode/mimo-v2.6-flash-free",
        *sorted(ids),
    ):
        if model in ids:
            return model
    raise ValueError("No free OpenCode model available. Stopping.")


def policy(model):
    deny = [
        "read",
        "edit",
        "shell",
        "external_directory",
        "subagent",
        "webfetch",
        "websearch",
        "skill",
        "glob",
        "grep",
        "list",
        "execute",
    ]
    allow = [
        ("skill", "speech-driven-editing"),
        ("shell", "python bridge.py listen"),
        ("shell", "python bridge.py render"),
        ("read", "plan.json"),
        ("edit", "plan.json"),
    ]
    rules = [dict(action=x, resource="*", effect="deny") for x in deny]
    rules.extend(dict(action=x, resource=r, effect="allow") for x, r in allow)
    return dict(model=model, permissions=rules)


def setup_python(root, current):
    if current:
        return Path(sys.executable)
    base = root / "venv"
    py = base / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not py.exists():
        sp.run([sys.executable, "-m", "venv", base], check=True)
    req = HERE / "requirements.txt"
    marker = base / "musafir-requirements.txt"
    if not marker.exists() or marker.read_bytes() != req.read_bytes():
        sp.run([py, "-m", "pip", "install", "-r", req], check=True)
        marker.write_bytes(req.read_bytes())
    return py.absolute()


def ignore_local(path):
    path.mkdir(parents=True, exist_ok=True)
    marker = path / ".gitignore"
    if not os.path.lexists(marker):
        marker.write_text("*\n", encoding="utf8")


def verified_export(job):
    marker = job / "complete.json"
    if not marker.is_file():
        raise RuntimeError("No verified export. Inspect the local job before retrying.")
    name = json.loads(marker.read_text(encoding="utf8"))["take"]
    if not re.fullmatch(r"take-[0-9]{2}", name):
        raise ValueError("Invalid take name")
    take = job / name
    qa = json.loads((take / "qa.json").read_text(encoding="utf8"))
    output = take / "final.mp4"
    if (
        qa.get("pass") is not True
        or not output.is_file()
        or not output.stat().st_size
        or not (take / "proof.jpg").is_file()
    ):
        raise RuntimeError("Incomplete or failed technical checks")
    return output


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", type=Path)
    p.add_argument("--models", type=Path, default=Path(".musafir-studio/models"))
    p.add_argument("--assets", type=Path, default=Path("assets"))
    p.add_argument("--out", type=Path)
    p.add_argument("--font", type=Path)
    p.add_argument("--model")
    p.add_argument("--download", action="store_true")
    p.add_argument("--demo-assets", action="store_true")
    p.add_argument("--current-python", action="store_true")
    p.add_argument("--glossary", default="")
    p.add_argument(
        "--plan",
        type=Path,
        help="Local replay with a supplied JSON plan. No OpenCode call.",
    )
    a = p.parse_args()
    src = a.video.resolve(strict=True)
    if not src.is_file():
        p.error("Expected a local file")
    paths = [
        a.font,
        Path("NotoKufiArabic-Bold.ttf"),
        Path("C:/Windows/Fonts/NotoKufiArabic-Bold.ttf"),
        Path("C:/Windows/Fonts/arial.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        Path("/System/Library/Fonts/Supplemental/Arial.ttf"),
    ]
    font = next((f for f in paths if f and f.is_file()), None)
    if not font or a.font and not a.font.is_file():
        p.error("Provide an Arabic TTF using --font")
    for app in ["ffmpeg", "ffprobe"] + ([] if a.plan else ["opencode", "git"]):
        if not shutil.which(app):
            p.error("Missing " + app)
    if not a.plan:
        oc = shutil.which("opencode")
        model = choose(
            a.model, sp.check_output([oc, "models"], encoding="utf8", timeout=90)
        )
        print("Selected", model, flush=True)
    root = Path(".musafir-studio").resolve()
    ignore_local(root)
    py = setup_python(root, a.current_python)
    ensure(a.models, MODELS, a.download)
    if a.demo_assets:
        ensure(a.assets, PACK, a.download)
    job = (a.out or Path("jobs") / ("edit-" + time.strftime("%Y%m%d-%H%M%S"))).resolve()
    job.mkdir(parents=True, exist_ok=False)
    ignore_local(job)
    print("Project", job, flush=True)
    control = job / "control"
    control.mkdir()
    config = job / "local.json"
    settings = dict(
        input=str(src),
        job=str(job),
        font=str(font.resolve()),
        models=str(a.models.resolve()),
        assets=str(a.assets.resolve()),
        glossary=a.glossary or ("ChatGPT, Claude, AI" if a.demo_assets else ""),
    )
    config.write_text(json.dumps(settings), encoding="utf8")
    env = dict(
        os.environ,
        HF_HUB_OFFLINE="1",
        HF_HUB_DISABLE_TELEMETRY="1",
        PYTHONUTF8="1",
        PYTHONDONTWRITEBYTECODE="1",
        PYTHONWARNINGS="ignore",
        OPENCODE_DISABLE_AUTOUPDATE="1",
    )
    bridge = [str(py), "-B", str(HERE / "job.py"), str(config)]
    if a.plan:
        shutil.copyfile(a.plan, control / "plan.json")
        for act in ("listen", "render"):
            sp.run([*bridge, act], check=True, env=env)
    else:
        sp.run(["git", "init", "-q"], cwd=control, check=True)
        (control / "opencode.json").write_text(
            json.dumps(policy(model)), encoding="utf8"
        )
        # Only a small, dedicated worktree is exposed to the planner.
        (control / "bridge.py").write_text(
            "import subprocess,sys\nraise SystemExit(subprocess.call("
            + repr(bridge)
            + "+sys.argv[1:]))\n",
            encoding="utf8",
        )
        skill = control / ".agents/skills/speech-driven-editing"
        skill.mkdir(parents=True)
        shutil.copyfile(
            next(
                path for path in (HERE / "SKILL.md", HERE / "guide.md") if path.exists()
            ),
            skill / "SKILL.md",
        )
        env["PATH"] = str(py.parent) + os.pathsep + env["PATH"]
        args = [
            oc,
            "run",
            "--standalone",
            "-m",
            model,
            "--format",
            "json",
            "--title",
            "Musafir speech edit",
            PROMPT,
        ]
        result = {"model": model, "cost": 0, "actions": []}
        with sp.Popen(
            args,
            cwd=control,
            env=env,
            stdout=sp.PIPE,
            encoding="utf8",
            errors="replace",
        ) as proc:
            for line in proc.stdout:
                try:
                    msg = json.loads(line)
                except ValueError:
                    continue
                part = msg.get("part", {})
                result["session"] = msg.get("sessionID")
                if msg.get("type") == "step_finish":
                    result["cost"] += part.get("cost") or 0
                if msg.get("type") == "tool_use":
                    state = part.get("state", {})
                    event = [part.get("tool"), state.get("status")]
                    if part.get("tool") == "shell" and state.get("input", {}).get(
                        "command"
                    ) in ("python bridge.py listen", "python bridge.py render"):
                        event.append(state["input"]["command"])
                    print(*event, flush=True)
                    result["actions"].append(event)
                if msg.get("type") == "error":
                    result["error"] = msg.get("error", {}).get("type")
                    print(
                        "OpenCode error:", msg.get("error", {}).get("type"), flush=True
                    )
                (job / "session.json").write_text(
                    json.dumps(result, indent=2), encoding="utf8"
                )
        result["exit_code"] = proc.returncode
        (job / "session.json").write_text(json.dumps(result, indent=2), encoding="utf8")
        if proc.returncode or result.get("error"):
            if not (job / "complete.json").exists():
                raise RuntimeError(
                    "OpenCode session failed. Check the session ID and local diagnostics."
                )
            print(
                "Warning: OpenCode reported an error after a local take was saved. Checking the take independently.",
                file=sys.stderr,
            )
    print("Export", verified_export(job))


if __name__ == "__main__":
    main()
