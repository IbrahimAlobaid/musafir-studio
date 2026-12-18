"""Offline contracts for the free planner, local manifests and timeline boundary."""

import hashlib
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

PAYLOAD = Path(__file__).resolve().parents[1] / "skills/musafir-studio/payload"
sys.path.insert(0, str(PAYLOAD / "speech-driven-editing"))
import auto  # noqa: E402
import job  # noqa: E402
import resources  # noqa: E402


class SpeechTest(unittest.TestCase):
    def test_free_only(self):
        names = (
            "other/abc-free\nopencode/paid\nopencode/test-free\nopencode/a-free-trial"
        )
        self.assertEqual(auto.choose(None, names), "opencode/test-free")
        for request in (
            "other/abc-free",
            "opencode/paid",
            "opencode/gone-free",
            "opencode/a-free-trial",
        ):
            with self.subTest(request=request), self.assertRaises(ValueError):
                auto.choose(request, names)
        with self.assertRaises(ValueError):
            auto.choose(None, "ollama/test-free\nopencode/paid")

    def test_limited_permissions(self):
        policy = auto.policy("opencode/test-free")
        rules = policy["permissions"]
        allowed = {
            (r["action"], r["resource"]) for r in rules if r["effect"] == "allow"
        }
        self.assertEqual(
            allowed,
            {
                ("shell", "python bridge.py listen"),
                ("shell", "python bridge.py render"),
                ("edit", "plan.json"),
                ("read", "plan.json"),
                ("skill", "speech-driven-editing"),
            },
        )
        for action, _ in allowed:
            self.assertEqual(
                next(r for r in rules if r["action"] == action)["effect"], "deny"
            )

    def test_plan_contract(self):
        title = dict(kind="title", start=0, end=1, text="تجربة")
        icon = dict(kind="icon", start=1, end=3, text="Example", asset="sample.png")
        assets = ["sample.png"]
        self.assertEqual(
            job.validate({"scenes": [title, icon]}, 3, assets), [title, icon]
        )
        for change in (
            dict(start=True),
            dict(start=0.8),
            dict(start=-1),
            dict(end=3.1),
            dict(end=float("nan")),
            dict(end=float("inf")),
            dict(end=1.1),
            dict(text=""),
            dict(text="x" * 23),
            dict(text="a\nb"),
            dict(asset="../sample.png"),
            dict(asset="unknown"),
            dict(kind="shell"),
            dict(x=20),
            dict(command="do anything"),
            dict(kind=[]),
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                job.validate({"scenes": [title, icon | change]}, 3, assets)
        for data in (
            [],
            {"scenes": []},
            {"scenes": [title], "script": ""},
            {"scenes": [dict(title, asset="sample.png")]},
        ):
            with self.assertRaises(ValueError):
                job.validate(data, 3, assets)

    def test_local_files(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "project"
            auto.ignore_local(root)
            marker = root / ".gitignore"
            self.assertEqual(marker.read_text().strip(), "*")
            marker.write_text("keep")
            auto.ignore_local(root)
            self.assertEqual(marker.read_text(), "keep")
            manifest = {
                "example.dat": (
                    "https://example.invalid/",
                    hashlib.sha256(b"expected").hexdigest(),
                )
            }
            with patch.object(resources, "urlopen") as network:
                with self.assertRaises(FileNotFoundError):
                    resources.ensure(root, manifest, False)
                file = root / "example.dat"
                file.write_bytes(b"custom")
                with self.assertRaises(ValueError):
                    resources.ensure(root, manifest, True)
                self.assertEqual(file.read_bytes(), b"custom")
                file.write_bytes(b"expected")
                resources.ensure(root, manifest, True)
                network.assert_not_called()

    def test_verified_take_survives_provider_disconnect(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            with self.assertRaises(RuntimeError):
                auto.verified_export(root)
            marker = root / "complete.json"
            marker.write_text('{"take":"../outside"}')
            with self.assertRaises(ValueError):
                auto.verified_export(root)
            marker.write_text('{"take":"take-01"}')
            take = root / "take-01"
            take.mkdir()
            movie = take / "final.mp4"
            movie.write_bytes(b"dummy")
            (take / "proof.jpg").write_bytes(b"sheet")
            qa = take / "qa.json"
            qa.write_text('{"pass": false}')
            with self.assertRaises(RuntimeError):
                auto.verified_export(root)
            qa.write_text('{"pass": true}')
            self.assertEqual(auto.verified_export(root), movie)

    def test_resources(self):
        for url, digest in (resources.MODELS | resources.PACK).values():
            self.assertTrue(url.startswith("https://"))
            self.assertNotIn("@latest", url)
            self.assertRegex(digest, "^[0-9a-f]{64}$")
