import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest

from data import make_triage, owned_library, renderer, resolve_names

ROOT = Path(__file__).resolve().parents[1]


class MacTools(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.bottle = self.base / "Steam"
        self.bottle.mkdir()
        self.conf = self.bottle / "cxbottle.conf"
        self.initial = b'[EnvironmentVariables]\n"OTHER" = "1"\n'
        self.conf.write_bytes(self.initial)
        self.env = dict(os.environ, BOTTLE="Steam", BOTTLES=str(self.base),
                        CX_BIN=str(self.base / "fake bin"), HOME=str(self.base))

    def call(self, script, *args):
        return subprocess.run(["/bin/bash", str(ROOT / (script + ".sh")), *args],
                              capture_output=True, text=True, env=self.env, timeout=8)

    def test_example(self):
        inputs = [make_triage.read(ROOT / "example" / (name + ".json"))
                  for name in ("catalog", "ratings", "results")]
        text = make_triage.render(*inputs)
        self.assertIn("Tested locally", text)
        self.assertIn("Mac version listed", text)
        self.assertIn("Requires setup", text)
        self.assertIn("Tools or DLC", text)
        self.assertNotIn("102", text)

    def test_local_verdict_does_not_borrow_rating_details(self):
        catalog = {"1": {"name": "Practice game"}}
        ratings = {"1": {"renderer": "dxvk", "note": "Worked with no issues"}}
        for status, label in (("broken", "Failed locally"), ("works", "Tested locally")):
            with self.subTest(status=status):
                report = make_triage.render(catalog, ratings, {"1": {"status": status}})
                self.assertIn(f"| {label} | Practice game | — | — |", report)

    def test_input_escaping(self):
        text = make_triage.cell("Hello\nA|B <small> ![x](image)")
        self.assertNotIn("\n", text)
        self.assertIn(r"A\|B", text)
        self.assertNotIn("<small>", text)
        self.assertNotIn("![", text)

    def test_catalog_selection(self):
        sample = {"1": {"name": "A", "private_field": "omit"}}
        self.assertEqual(resolve_names.resolve(["1", "2"], sample),
                         {"1": {"name": "A"}, "2": {"name": None}})
        with self.assertRaises(ValueError):
            resolve_names.resolve(["not-a-number"], sample)

    def test_cache_format(self):
        for version in (0x27, 0x28):
            path = self.base / "packageinfo.bin"
            head = struct.pack("<III", version, 1, 9) + bytes(24 + (8 if version >= 0x28 else 0))
            data = b"\x009\0\0appids\0\x020\0" + struct.pack("<i", 101)
            path.write_bytes(head + data + b"\x08\x08\x08" + b"\xff"*4)
            actual, entries = owned_library.parse_packageinfo(path)
            self.assertEqual(actual, version)
            self.assertEqual(owned_library.app_ids(entries), [101])

    def test_missing_terminator(self):
        path = self.base / "packageinfo.bin"
        path.write_bytes(bytes(8))
        with self.assertRaises(ValueError):
            owned_library.parse_packageinfo(path)

    def test_duplicate_ids(self):
        self.assertEqual(owned_library.app_ids({1: {"appids": {"0": 5, "1": 5, "2": 0}}}), [5])

    def test_plan_is_inert(self):
        for command, args in (("switch-renderer", ["dxmt"]), ("launch-game", ["101"])):
            result = self.call(command, *args)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Preview only", result.stdout)
        self.assertEqual(self.conf.read_bytes(), self.initial)
        self.assertEqual(list(self.bottle.iterdir()), [self.conf])

    def test_fake_launch(self):
        fake = Path(self.env["CX_BIN"]) / "cxstart"
        fake.parent.mkdir()
        fake.write_text('#!/bin/bash\nprintf "%s\\n" "$@"\n')
        fake.chmod(0o700)
        exe = self.bottle / "drive_c/Program Files (x86)/Steam/steam.exe"
        exe.parent.mkdir(parents=True)
        exe.touch()
        result = self.call("launch-game", "--launch", "101")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), ["--bottle", "Steam",
                         "C:/Program Files (x86)/Steam/steam.exe", "-applaunch", "101"])

    def test_reject_invalid_options(self):
        self.assertEqual(self.call("launch-game", "-other").returncode, 2)
        self.assertEqual(self.call("switch-renderer", "other", "--apply").returncode, 2)
        self.env["BOTTLE"] = "../escape"
        self.assertEqual(self.call("troubleshoot").returncode, 2)

    def test_backup_and_second_change(self):
        result = self.call("switch-renderer", "dxmt", "--apply")
        self.assertEqual(result.returncode, 0, result.stderr)
        backup = self.bottle / "cxbottle.conf.before-renderer"
        self.assertEqual(backup.read_bytes(), self.initial)
        self.assertEqual(backup.stat().st_mode & 0o077, 0)
        self.assertEqual(self.conf.read_text().count("dxmt"), 1)
        self.assertNotEqual(self.call("switch-renderer", "dxvk", "--apply").returncode, 0)
        self.assertEqual(backup.read_bytes(), self.initial)

    def test_ambiguous_files(self):
        line = '"CX_GRAPHICS_BACKEND" = "dxmt"\n'
        with self.assertRaises(ValueError):
            renderer.update(line * 2, "wined3d")
        self.assertIn('"dxvk"\r\n', renderer.update('[EnvironmentVariables]\r\n' + line.replace("\n", "\r\n"), "dxvk"))

    def test_quiet_diagnostics(self):
        self.conf.write_text('unrelated = "demo-private-value"\n')
        result = self.call("troubleshoot")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(str(self.base), result.stdout + result.stderr)
        self.assertNotIn("demo-private-value", result.stdout + result.stderr)

    def test_wrong_section_and_comments_remain_unchanged(self):
        for text in ('[Other]\n"CX_GRAPHICS_BACKEND" = "dxmt"\n',
                     '[EnvironmentVariables]\n[Other]\n"CX_GRAPHICS_BACKEND" = "dxmt"\n',
                     '[EnvironmentVariables]\n"CX_GRAPHICS_BACKEND" = "dxmt" # "keep this"\n'):
            self.conf.write_text(text)
            self.assertNotEqual(self.call("switch-renderer", "dxvk", "--apply").returncode, 0)
            self.assertEqual(self.conf.read_text(), text)
            self.assertFalse((self.bottle / "cxbottle.conf.before-renderer").exists())
            self.assertIn("Default or unrecognized", self.call("troubleshoot").stdout)

    def test_indented_setting(self):
        self.conf.write_text('[EnvironmentVariables]\n    "CX_GRAPHICS_BACKEND" = "dxmt"\n')
        self.assertIn("Recognized renderer setting", self.call("troubleshoot").stdout)
        self.assertEqual(self.call("switch-renderer", "dxvk", "--apply").returncode, 0)
        self.assertIn('    "CX_GRAPHICS_BACKEND" = "dxvk"', self.conf.read_text())
