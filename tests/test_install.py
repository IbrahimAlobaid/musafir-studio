"""Project-local acceptance tests. No account, network, or installed editor needed."""

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "skills/musafir-studio"
NAMES = set(json.loads((SOURCE / "catalog.json").read_text(encoding="utf8"))["skills"])
ENTRY = SOURCE / "scripts/install.py"


class InstallTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.base = Path(scratch.name) / "مشروع تجريبي"
        self.base.mkdir()
        self.skills = self.base / ".agents/skills"

    def cli(self, *args, entry=ENTRY, code=0):
        result = subprocess.run(
            [
                sys.executable,
                "-B",
                "-X",
                "utf8",
                str(entry),
                "--project",
                str(self.base),
                *args,
            ],
            cwd=self.base,
            capture_output=True,
            encoding="utf8",
        )
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout

    def test_speech_siblings(self):
        self.cli("--offline")
        misplaced = self.base / ".opencode/skills/audio-mastering"
        misplaced.parent.mkdir(parents=True)
        (self.skills / "audio-mastering").rename(misplaced)
        for args in [("--offline",), ("--offline", "--check")]:
            self.assertIn("Keep all six", self.cli(*args, code=1))
        self.assertTrue((misplaced / "master.py").is_file())

    def test_preview_then_install(self):
        self.cli("--dry-run")
        self.assertEqual(list(self.base.iterdir()), [])
        self.cli("--offline")
        self.assertEqual(
            {p.name for p in self.skills.iterdir()}, NAMES | {"musafir-studio"}
        )
        self.assertEqual(len(list(self.base.rglob("SKILL.md"))), 18)
        for name in NAMES:
            text = (self.skills / name / "SKILL.md").read_text(encoding="utf8")
            self.assertIn("name: " + name + "\n", text)
        self.assertFalse((self.base / ".musafir-studio").exists())

    def test_idempotent_and_missing_repair(self):
        self.cli("--offline")
        entry = self.skills / "musafir-studio/scripts/install.py"
        before = {p: p.stat().st_mtime_ns for p in self.base.rglob("*") if p.is_file()}
        self.cli("--offline", entry=entry)
        self.assertEqual(before, {p: p.stat().st_mtime_ns for p in before})
        new = self.base / "new"
        new.mkdir()
        self.base = new
        self.cli("--offline", "--check", entry=entry, code=1)
        self.assertEqual(list(new.iterdir()), [])
        self.cli("--offline", entry=entry)
        self.cli("--offline", "--check", entry=entry)

    def test_portable_line_endings(self):
        self.cli("--offline")
        p = self.skills / "creative-director/SKILL.md"
        raw = p.read_bytes().replace(b"\r\n", b"\n")
        p.write_bytes(raw.replace(b"\n", b"\r\n"))
        self.cli("--offline", "--check")
        p.write_bytes(raw)
        self.cli("--offline", "--check")

    def test_edits_are_preserved(self):
        self.cli("--offline")
        path = self.skills / "creative-director/SKILL.md"
        path.write_bytes(path.read_bytes() + b"\nCustom.\n")
        before = path.read_bytes()
        self.cli("--offline", code=2)
        self.assertEqual(before, path.read_bytes())
        self.cli("--offline", "--check", code=2)

    def test_conflict_and_missing_source(self):
        p = self.skills / "audio-sync"
        p.mkdir(parents=True)
        self.cli("--offline", code=1)
        self.assertEqual(list(p.iterdir()), [])
        self.cli("--check", code=1)
        self.assertFalse((self.base / ".musafir-studio").exists())

    def test_no_duplicate_native_skill(self):
        old = self.base / ".opencode/skills/pixelfx"
        old.mkdir(parents=True)
        (old / "SKILL.md").write_text(
            "---\nname: pixelfx\n---\ncustom", encoding="utf8"
        )
        self.cli("--offline", code=2)
        self.assertFalse((self.skills / "pixelfx").exists())

    def test_linked_target_refused(self):
        outside = self.base.parent / "outside"
        outside.mkdir()
        try:
            (self.base / ".agents").symlink_to(outside, target_is_directory=True)
        except OSError:
            self.skipTest("Directory symlinks unavailable")
        self.cli("--offline", code=1)
        self.assertEqual(list(outside.iterdir()), [])

    def test_motion_example(self):
        self.cli("--offline")
        cmd = [sys.executable, str(self.skills / "physics-animation/bounce.py")]
        a = subprocess.check_output(cmd)
        self.assertEqual(a, subprocess.check_output(cmd))
        positions = [point["y"] for point in json.loads(a)]
        self.assertEqual(len(positions), 90)
        self.assertGreaterEqual(min(positions), 0.12)
        self.assertLessEqual(max(positions), 2)

    def test_pinned_source_verification(self):
        sys.path.insert(0, str(ENTRY.parent))
        self.addCleanup(sys.path.pop, 0)
        import install

        folder = self.base / "local-only"
        folder.mkdir()
        install.git(folder, "init", "-q")
        doc = folder / "SKILL.md"
        doc.write_bytes(b"demo")
        install.git(folder, "add", "SKILL.md")
        install.git(
            folder,
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.invalid",
            "commit",
            "-qm",
            "fixture",
        )
        spec = dict(
            entry=doc.name,
            commit=install.git(folder, "rev-parse", "HEAD"),
            sha256=hashlib.sha256(doc.read_bytes()).hexdigest(),
        )
        install.verify_source(folder, spec)
        # A checkout may have a different spelling from its resolved path on Windows.
        install.verify_source(folder / ".." / folder.name, spec)
        outside = self.base / "outside.md"
        outside.write_bytes(doc.read_bytes())
        with self.assertRaisesRegex(ValueError, "Unsafe entry path"):
            install.verify_source(folder, dict(spec, entry="../outside.md"))
        with self.assertRaises(ValueError):
            install.verify_source(folder, dict(spec, commit="0" * 40))
        doc.write_bytes(b"changed")
        with self.assertRaises(ValueError):
            install.verify_source(folder, spec)


if __name__ == "__main__":
    unittest.main()
