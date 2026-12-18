"""Install the Musafir Studio video skills in one project. Python 3.10+, standard library."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
META = json.loads((HERE / "catalog.json").read_text(encoding="utf-8"))
SKILLS = META["skills"]
SOURCES = META["sources"]


def validate_catalog():
    for key in [*SKILLS, *SOURCES]:
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key):
            raise ValueError(f"Invalid name {key!r}")
    if len(set(SKILLS)) != 17 or len(SKILLS) != 17:
        raise ValueError("Expected seventeen distinct skills")
    for spec in SOURCES.values():
        if not (
            re.fullmatch(r"[\w.-]+/[\w.-]+", spec["repo"])
            and re.fullmatch("[a-f0-9]{40}", spec["commit"])
            and re.fullmatch("[a-f0-9]{64}", spec["sha256"])
            and re.fullmatch(r"[\w.-]+(?:/[\w.-]+)*", spec["entry"])
            and ".." not in spec["entry"].split("/")
        ):
            raise ValueError("Invalid source specification")


def is_link(p: Path):
    return p.is_symlink() or (
        os.name == "nt"
        and os.path.lexists(p)
        and bool(p.lstat().st_file_attributes & 0x400)
    )


def safe_dir(base: Path, relative: str, write: bool):
    path = base
    for part in Path(relative).parts:
        if part in ("..", ".") or Path(part).anchor:
            raise ValueError("Expected a project-relative path")
        path = path / part
        if is_link(path) or (path.exists() and not path.is_dir()):
            raise ValueError(f"Refusing a link or non-directory at {path}")
        if write:
            path.mkdir(exist_ok=True)
    return path


def git(where, *args):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    env.update(
        GIT_OPTIONAL_LOCKS="0",
        GIT_TERMINAL_PROMPT="0",
        GIT_CONFIG_NOSYSTEM="1",
        GIT_CONFIG_GLOBAL=os.devnull,
    )
    cmd = [
        "git",
        "-c",
        "core.hooksPath=" + os.devnull,
        "-c",
        "core.autocrlf=false",
        "-c",
        "core.symlinks=false",
        "-c",
        "protocol.allow=never",
        "-c",
        "protocol.https.allow=always",
        "-C",
        str(where),
        *args,
    ]
    result = subprocess.run(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env,
        timeout=1200,
        stdin=subprocess.DEVNULL,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.decode("utf-8", "replace").strip()[-400:])
    return result.stdout.decode("utf-8", "replace").strip()


def verify_source(path, spec):
    if is_link(path) or not (path / ".git").is_dir() or is_link(path / ".git"):
        raise ValueError("Expected a local Git checkout")
    if git(path, "rev-parse", "HEAD") != spec["commit"]:
        raise ValueError("Unexpected commit")
    entry = path / spec["entry"]
    if not entry.resolve().is_relative_to(path.resolve()) or is_link(entry):
        raise ValueError("Unsafe entry path")
    if hashlib.sha256(entry.read_bytes()).hexdigest() != spec["sha256"]:
        raise ValueError("Entry digest mismatch")
    if git(path, "status", "--porcelain", "--untracked-files=no"):
        raise ValueError("Source has local edits")


def fetch_source(parent, name, check=False):
    spec = SOURCES[name]
    dest = safe_dir(parent, name, False)
    if dest.exists() or check:
        verify_source(dest, spec)
        return "verified"
    with tempfile.TemporaryDirectory(prefix=".download-", dir=parent) as tmp:
        stage = Path(tmp) / name
        stage.mkdir()
        git(stage, "init", "-q")
        url = "https://github.com/" + spec["repo"] + ".git"
        git(stage, "remote", "add", "origin", url)
        git(
            stage,
            "fetch",
            "--quiet",
            "--no-tags",
            "--depth=1",
            "origin",
            spec["commit"],
        )
        git(stage, "checkout", "-q", "--detach", "FETCH_HEAD")
        verify_source(stage, spec)
        if os.path.lexists(dest):
            raise ValueError("Destination appeared during download")
        stage.rename(dest)
    return "downloaded"


def files_for(name):
    if name == "musafir-studio":
        items = [
            HERE / item
            for item in (
                "SKILL.md",
                "agents/openai.yaml",
                "scripts/install.py",
                "catalog.json",
            )
        ]
        items.extend((HERE / "payload").rglob("*"))
        return {
            p.relative_to(HERE): p
            for p in items
            if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"
        }
    src = HERE / "payload" / name
    paths = {Path("SKILL.md"): src / "guide.md"}
    for p in src.rglob("*"):
        if (
            p.is_file()
            and p.name != "guide.md"
            and "__pycache__" not in p.parts
            and p.suffix != ".pyc"
        ):
            paths[p.relative_to(src)] = p
    return paths


def check_bundle():
    for name in SKILLS:
        paths = files_for(name)
        guide = paths[Path("SKILL.md")].read_text(encoding="utf-8")
        if not guide.startswith("---\nname: " + name + "\n"):
            raise ValueError(f"Invalid guide for {name}")
        for src in paths.values():
            if not src.resolve().is_relative_to(HERE):
                raise ValueError(f"Unexpected resource for {name}")


def add_skill(root, dest, name, mode):
    files = files_for(name)
    for area in [".agents/skills", ".opencode/skills", ".claude/skills"]:
        candidate = root / area / name
        if not os.path.lexists(candidate):
            continue
        if candidate.resolve() == HERE and name == "musafir-studio":
            return "verified"
        if (
            name
            in [
                "speech-driven-editing",
                "arabic-transcription",
                "gesture-tracking",
                "background-removal",
                "motion-compositor",
                "audio-mastering",
            ]
            and area != ".agents/skills"
        ):
            raise ValueError(
                f"Keep all six speech skills together under .agents/skills. Preserved {candidate}"
            )
        entry = candidate / "SKILL.md"
        if not entry.is_file():
            raise ValueError(f"Conflicting directory {candidate}, preserved")
        if not re.search(
            r"(?m)^name:\s*['\"]?" + re.escape(name) + r"['\"]?\s*$",
            entry.read_text(encoding="utf-8-sig").split("\n---", 1)[0],
        ):
            raise ValueError(f"Different skill in {candidate}, preserved")
        if all(
            (candidate / key).is_file()
            and (candidate / key).read_bytes().replace(b"\r\n", b"\n")
            == src.read_bytes().replace(b"\r\n", b"\n")
            for key, src in files.items()
        ):
            return "verified"
        return "preserved (different local version)"
    if mode == "check":
        raise ValueError("missing")
    if mode == "dry-run":
        return "would install"
    with tempfile.TemporaryDirectory(prefix=".install-", dir=dest) as tmp:
        stage = Path(tmp) / name
        for rel, src in files.items():
            target = stage / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, target)
            if target.read_bytes() != src.read_bytes():
                raise OSError("Copy verification failed")
        if os.path.lexists(dest / name):
            raise ValueError("Destination appeared during install")
        stage.rename(dest / name)
    return "installed"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--project", type=Path, default=Path.cwd(), help="Existing project directory"
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--check", action="store_true", help="Verify without writing or downloading"
    )
    mode.add_argument(
        "--dry-run", action="store_true", help="Show planned changes only"
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Use bundled skills only, skip upstream libraries",
    )
    args = parser.parse_args()
    root = args.project.resolve(strict=True)
    if not root.is_dir() or root == root.parent:
        raise ValueError("Choose an existing project folder")
    validate_catalog()
    check_bundle()
    action = "check" if args.check else "dry-run" if args.dry_run else "install"
    dest = safe_dir(root, ".agents/skills", action == "install")
    print(f"Musafir Studio {META['version']} | {root} | {action}", flush=True)
    failures, custom = [], []
    for name in ["musafir-studio", *SKILLS]:
        try:
            status = add_skill(root, dest, name, action)
            if status.startswith("preserved"):
                custom.append(name)
        except (ValueError, OSError) as exc:
            failures.append(name)
            status = f"ERROR {exc}"
        print(f"  {name}: {status}", flush=True)
    if args.offline:
        print("Offline mode. External libraries were skipped.")
    elif args.dry_run:
        for name, spec in SOURCES.items():
            print(f"  verify or fetch {spec['repo']} @ {spec['commit']}")
    else:
        parent = safe_dir(root, ".musafir-studio/sources", not args.check)
        ignore = parent.parent / ".gitignore"
        if not args.check and not os.path.lexists(ignore):
            with ignore.open("x", encoding="utf-8") as f:
                f.write("*\n")
        with ThreadPoolExecutor(max_workers=3) as pool:
            tasks = {
                k: pool.submit(fetch_source, parent, k, args.check) for k in SOURCES
            }
            for name, task in tasks.items():
                try:
                    status = task.result()
                except (
                    OSError,
                    RuntimeError,
                    ValueError,
                    subprocess.SubprocessError,
                ) as exc:
                    failures.append("source/" + name)
                    status = f"ERROR {exc}"
                print(f"  source/{name}: {status}", flush=True)
    if failures:
        print("Incomplete. Fix the reported items and retry:", ", ".join(failures))
        return 1
    if custom:
        print("Existing versions left unchanged:", ", ".join(custom))
        return 2
    print(
        "Dry run complete."
        if args.dry_run
        else "OK | 17 production skills + musafir-studio"
    )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError) as exc:
        sys.exit(f"Musafir Studio: {exc}")
