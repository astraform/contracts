#!/usr/bin/env python3
"""Exercise contract packaging against isolated partner manifests."""

import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile


class ContractPackagingTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="contract-packaging-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.output = self.root / "out"
        self.script = self.root / "scripts" / "package-remote-domain-contract.sh"
        self.script.parent.mkdir()
        shutil.copy2(Path(__file__).with_name(self.script.name), self.script)

    def package(self, bundle, entries):
        prefix = f"{bundle}/v1"
        manifest = {"partnerContents": [f"{prefix}/{entry}" for entry in entries]}
        (self.root / prefix / "manifest.json").write_text(json.dumps(manifest))
        options = [] if bundle == "remote-domain" else ["--bundle", bundle]
        return subprocess.run(
            ["bash", self.script, *options, self.output],
            cwd=self.root, capture_output=True, text=True, check=False,
        )

    def test_only_manifest_files_are_staged_and_archived(self):
        for bundle, name in [("remote-domain", "remote-domain.v1"), ("platform-api", "platform-api")]:
            with self.subTest(bundle=bundle):
                source = self.root / bundle / "v1"
                samples = source / "profiles/bank"
                samples.mkdir(parents=True)
                (source / "VERSION").write_bytes(b"1.0.0\n")
                (samples / "a.json").write_bytes(b'{"a":1}')
                (samples / "b.json").write_bytes(b'{"b":2}')
                (samples / "notes.txt").write_bytes(b"unlisted")
                (source / "extra.json").write_bytes(b"unlisted")

                result = self.package(bundle, ["manifest.json", "VERSION", "profiles/bank/*.json"])
                self.assertEqual(result.returncode, 0, result.stderr)
                expected = {
                    entry: (source / entry).read_bytes()
                    for entry in ("manifest.json", "VERSION", "profiles/bank/a.json", "profiles/bank/b.json")
                }
                stage = self.output / name
                self.assertEqual({
                    file.relative_to(stage).as_posix(): file.read_bytes()
                    for file in stage.rglob("*") if file.is_file()
                }, expected)
                with ZipFile(self.output / f"{name}.zip") as archive:
                    self.assertCountEqual(archive.namelist(), [f"{name}/{entry}" for entry in expected])
                    for entry, data in expected.items():
                        self.assertEqual(archive.read(f"{name}/{entry}"), data)

    def test_invalid_entries_leave_no_partial_bundle(self):
        source = self.root / "remote-domain/v1"
        source.mkdir(parents=True)
        (source / "VERSION").write_bytes(b"1.0.0\n")
        outside = source.parent / "outside.json"
        outside.write_bytes(b"{}")
        (source / "link.json").symlink_to(outside)
        invalid = ("missing.json", "missing/*.json", "../outside.json", "link.json")
        cases = [["manifest.json", "VERSION", entry] for entry in invalid]
        for entries in [[], *cases]:
            with self.subTest(entries=entries):
                result = self.package("remote-domain", entries)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse((self.output / "remote-domain.v1.zip").exists())
                stage = self.output / "remote-domain.v1"
                self.assertFalse(any(file.is_file() for file in stage.rglob("*")))


if __name__ == "__main__":
    unittest.main()
