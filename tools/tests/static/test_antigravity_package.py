"""Antigravity Marketplace ZIP layout. These do not run Antigravity or submit."""

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/scripts"))
import build_antigravity_package as antigravity
import build_microsoft_package as microsoft
import export_release


class AntigravityPackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.template = export_release.release_files()

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.root = self.directory / "source"
        self.root.mkdir()
        self.files = dict(self.template)
        self.version = self.files["VERSION"].decode().strip()
        self.tag = "v" + self.version
        for name, content in self.files.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        self.git("init", "-q")
        self.git("add", ".")
        self.git("commit", "-qm", "test: package fixture")
        self.candidate = self.git("rev-parse", "HEAD")
        inventory = {name: hashlib.sha256(content).hexdigest()
                     for name, content in self.files.items()}
        files = {**self.files, "release-inventory.json": json.dumps(inventory).encode()}
        archive = self.directory / "export.zip"
        archive.write_bytes(microsoft.archive_bytes({f"rootly/{n}": c for n, c in files.items()}))
        self.export = {"archive": str(archive),
                       "sha256": hashlib.sha256(archive.read_bytes()).hexdigest()}
        self.output = self.directory / "antigravity"

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", *args],
            cwd=self.root, stderr=subprocess.DEVNULL, text=True,
        ).strip()

    def built(self):
        inventory, archive = antigravity.prepare(
            self.export, self.tag, self.candidate, self.output, preview=True, root=self.root)
        with zipfile.ZipFile(archive) as bundle:
            return inventory, archive, {name: bundle.read(name) for name in bundle.namelist()}

    def test_layout_has_no_readme_and_matches_catalog_shape(self):
        _, _, actual = self.built()
        top = {name.split("/", 1)[0] for name in actual}
        self.assertEqual(top, {"plugin.json", "mcp_config.json", "assets", "skills",
                               "LICENSE", "NOTICE"})
        self.assertFalse(any(name.lower().endswith("readme.md") and "/" not in name
                             for name in actual))
        for name, content in actual.items():
            if name.startswith("skills/"):
                self.assertEqual(content, self.files[name])

    def test_manifest_points_at_bundled_logo_and_release_version(self):
        _, _, actual = self.built()
        manifest = json.loads(actual["plugin.json"])
        self.assertEqual(manifest["$schema"], antigravity.SCHEMA)
        self.assertEqual(manifest["version"], self.version)
        self.assertIn(manifest["logo"], actual)
        self.assertEqual(actual[manifest["logo"]], self.files["assets/antigravity/logo.svg"])
        config = json.loads(actual["mcp_config.json"])
        self.assertEqual(set(config["mcpServers"]["rootly"]), {"serverUrl"})

    def test_reproducible_bytes_and_preview_inventory(self):
        inventory, archive, actual = self.built()
        self.assertEqual(archive.read_bytes(), microsoft.archive_bytes(actual))
        self.assertEqual(inventory["sha256"], hashlib.sha256(archive.read_bytes()).hexdigest())
        self.assertEqual(inventory["candidate_sha"], self.candidate)
        self.assertFalse(inventory["submitted"])
        self.assertIn("PREVIEW", (self.output / "README.md").read_text())

    def test_release_mode_requires_reviewed_checksum(self):
        with self.assertRaises(ValueError):
            antigravity.prepare(self.export, self.tag, self.candidate, self.output,
                                root=self.root)


if __name__ == "__main__":
    unittest.main()
