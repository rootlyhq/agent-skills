"""Tests for check_structure.py, using a copy of this repository's files."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_structure  # noqa: E402

ROOT = HERE.parents[1]


class StructureTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="plugin-structure-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        for name in check_structure.candidates(ROOT):
            source = ROOT / name
            if source.is_file() and not source.is_symlink():
                target = self.root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, target)
        self.git("init", "-q")
        self.git("add", ".")

    def git(self, *args):
        return subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", *args],
                              cwd=self.root, check=True, capture_output=True, text=True).stdout

    def problems(self, commits=None):
        return check_structure.problems_for(self.root, commits)

    def assert_problem(self, fragment, commits=None):
        problems = self.problems(commits)
        self.assertTrue(any(fragment in problem for problem in problems), problems)

    def test_current_tree_passes(self):
        self.assertEqual(self.problems(), [])

    def test_planted_tools_directory_fails(self):
        (self.root / "tools/scripts").mkdir(parents=True)
        (self.root / "tools/scripts/build.py").write_text("print('build')\n")
        self.assert_problem("tools: not an allowed top-level entry")

    def test_manifest_version_mismatch_fails(self):
        path = self.root / ".cursor-plugin/plugin.json"
        manifest = json.loads(path.read_text())
        manifest["version"] = "0.0.1"
        path.write_text(json.dumps(manifest))
        self.assert_problem(".cursor-plugin/plugin.json: version")

    def test_marketplace_must_resolve_to_the_root(self):
        path = self.root / ".claude-plugin/marketplace.json"
        catalog = json.loads(path.read_text())
        catalog["plugins"][0]["source"] = "./plugins/rootly"
        path.write_text(json.dumps(catalog))
        self.assert_problem("plugin source must be './'")

    def test_missing_skill_entry_fails(self):
        skill = next(path for path in sorted((self.root / "skills").iterdir()) if path.is_dir())
        (skill / "SKILL.md").unlink()
        self.assert_problem(f"skills/{skill.name}: missing SKILL.md")

    def test_skill_name_must_match_its_directory(self):
        entry = self.root / "skills/on-call/SKILL.md"
        entry.write_text(entry.read_text().replace("name: on-call", "name: oncall", 1))
        self.assert_problem("frontmatter name must be 'on-call'")

    def test_missing_referenced_path_fails(self):
        shutil.rmtree(self.root / "adapters/cursor/commands")
        self.assert_problem("referenced path './adapters/cursor/commands/'")

    def test_missing_path_in_a_manifest_array_fails(self):
        path = self.root / ".devin-plugin/plugin.json"
        manifest = json.loads(path.read_text())
        manifest["skills"] = ["./skills/", "./missing-skill/"]
        path.write_text(json.dumps(manifest))
        self.assert_problem(".devin-plugin/plugin.json: referenced path './missing-skill/' does not exist")

    def test_missing_path_in_a_nested_manifest_object_fails(self):
        path = self.root / ".devin-plugin/plugin.json"
        manifest = json.loads(path.read_text())
        manifest["hooks"] = {"session": [{"commands": "./adapters/missing/"}]}
        path.write_text(json.dumps(manifest))
        self.assert_problem("referenced path './adapters/missing/' does not exist")

    def test_microsoft_tool_description_must_exist(self):
        (self.root / "adapters/microsoft/toolDescription.json").unlink()
        self.assert_problem("mcpToolDescription.file file 'adapters/microsoft/toolDescription.json' does not exist")

    def test_microsoft_icons_must_exist(self):
        for icon in ("color", "outline"):
            with self.subTest(icon=icon):
                path = self.root / f"assets/microsoft/{icon}.png"
                content = path.read_bytes()
                path.unlink()
                self.assert_problem(f"icons.{icon} file 'assets/microsoft/{icon}.png' does not exist")
                path.write_bytes(content)

    def test_microsoft_skill_folders_must_exist(self):
        path = self.root / "adapters/microsoft/manifest.json"
        manifest = json.loads(path.read_text())
        manifest["agentSkills"].append({"folder": "./skills/missing-skill"})
        path.write_text(json.dumps(manifest))
        self.assert_problem("'./skills/missing-skill' is not a skill folder")

    def test_mcp_urls_must_agree(self):
        path = self.root / "mcp_config.json"
        config = json.loads(path.read_text())
        config["mcpServers"]["rootly"]["serverUrl"] = "https://mcp.rootly.com/mcp"
        path.write_text(json.dumps(config))
        self.assert_problem("MCP URL differs")

    def test_broken_relative_link_fails(self):
        (self.root / "docs/extra.md").write_text("See [missing](missing.md).\n")
        self.assert_problem("docs/extra.md: broken link missing.md")

    def test_symlink_fails(self):
        (self.root / "docs/link.md").symlink_to(self.root / "README.md")
        self.assert_problem("docs/link.md: symlinks are not allowed")

    def test_credential_and_home_path_patterns_fail(self):
        (self.root / "docs/notes.md").write_text("token ghp_" + "a" * 30 + "\n")
        self.assert_problem("docs/notes.md: credential pattern on line 1")
        (self.root / "docs/notes.md").write_text("see /" + "Users/someone/file.md\n")
        self.assert_problem("docs/notes.md: home-directory path on line 1")

    def test_commit_subjects_follow_the_convention(self):
        self.git("commit", "-qm", "chore: baseline")
        (self.root / "docs/extra.md").write_text("Extra.\n")
        self.git("add", ".")
        self.git("commit", "-qm", "Add extra doc.")
        self.assert_problem("expected 'type(scope): summary'", commits="HEAD^!")
        self.assertEqual(check_structure.subject_problems("docs(install): clarify devin setup"), [])
        self.assertTrue(check_structure.subject_problems("docs: Clarify setup"))


if __name__ == "__main__":
    unittest.main()
