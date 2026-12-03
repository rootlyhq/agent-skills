#!/usr/bin/env python3
"""Check the plugin's structure with the standard library only.

This repository holds the plugin itself. Rootly maintainers' build tooling
generates and fully checks it; this script is the self-contained public check
that runs on every push and pull request, including forks.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NAME = "rootly"
TOP_LEVEL = {
    ".agents", ".antigravity-plugin", ".claude-plugin", ".cursor-plugin", ".devin-plugin",
    ".github", ".gitignore", ".mcp.json", ".release-please-manifest.json",
    "CHANGELOG.md", "LICENSE", "NOTICE", "README.md", "VERSION",
    "adapters", "assets", "docs", "mcp.json", "mcp_config.json", "plugin.json",
    "release-please-config.json", "skills",
}
MANIFESTS = (
    "plugin.json", ".claude-plugin/plugin.json", ".cursor-plugin/plugin.json",
    ".devin-plugin/plugin.json", ".antigravity-plugin/plugin.json",
)
# Manifest keys whose string values are plugin-root-relative paths.
PATH_KEYS = {"skills", "commands", "agents", "hooks", "mcpServers", "logo", "composerIcon"}
MCP_FILES = {".mcp.json": "url", "mcp.json": "url", "mcp_config.json": "serverUrl"}
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
CREDENTIAL = re.compile(
    r"-----BEGIN (?:RSA |OPENSSH |EC |DSA )?PRIVATE KEY-----"
    r"|(?:ghp_|gho_|ghs_|github_pat_|sk-proj-|xox[abprs]-)[A-Za-z0-9_\-]{20,}"
    r"|AKIA[0-9A-Z]{16}"
)
# Written so this source does not itself contain a home-directory path.
HOME_PATH = re.compile(r"/User[s]/[^/\s]+/|/hom[e]/[^/\s]+/|[A-Z]:\\User[s]\\", re.IGNORECASE)
TEXT_SUFFIXES = {".md", ".json", ".yaml", ".yml", ".toml", ".svg", ".py", ""}
COMMIT_TYPES = ("feat", "fix", "docs", "refactor", "perf", "test", "build", "ci", "chore", "revert")
SUBJECT = re.compile(r"(?:%s)(?:\([a-z0-9-]+\))?!?: \S.*[^.]" % "|".join(COMMIT_TYPES))


def git(root, *args):
    return subprocess.run(["git", *args], cwd=root, check=True, capture_output=True, text=True).stdout


def candidates(root):
    """Tracked plus untracked, non-ignored files, like the publication scan."""
    output = git(root, "ls-files", "--cached", "--others", "--exclude-standard", "-z")
    names = (name for name in output.split("\0") if name)
    return sorted(name for name in names if (root / name).exists() or (root / name).is_symlink())


def load_json(root, name, problems):
    try:
        return json.loads((root / name).read_text())
    except (OSError, ValueError) as error:
        problems.append(f"{name}: unreadable JSON ({type(error).__name__})")
        return None


def check_layout(root, files, problems):
    top = {name.split("/", 1)[0] for name in files}
    for extra in sorted(top - TOP_LEVEL):
        problems.append(f"{extra}: not an allowed top-level entry")
    for missing in sorted(TOP_LEVEL - top):
        problems.append(f"{missing}: required top-level entry is missing")
    for name in files:
        if (root / name).is_symlink():
            problems.append(f"{name}: symlinks are not allowed")
    for line in git(root, "ls-files", "--stage").splitlines():
        if line.startswith(("120000", "160000")):
            problems.append(f"{line.split(chr(9), 1)[1]}: symlink or submodule entry")


def manifest_paths(value, path_valued=False):
    """Yield path strings under PATH_KEYS, including inside arrays and nested objects."""
    if isinstance(value, str):
        if path_valued and "://" not in value:
            yield value
    elif isinstance(value, dict):
        for key, child in value.items():
            yield from manifest_paths(child, key in PATH_KEYS)
    elif isinstance(value, list):
        for child in value:
            yield from manifest_paths(child, path_valued)


def microsoft_references(manifest):
    """Yield (field, repository path) for every file the Microsoft manifest references.

    The package places manifest.json, toolDescription.json and the icons at its
    root and keeps skills/ as is; in this repository those files live in
    adapters/microsoft/ and assets/microsoft/.
    """
    icons = manifest.get("icons")
    icons = icons if isinstance(icons, dict) else {}
    for kind in ("color", "outline"):
        name = icons.get(kind)
        yield f"icons.{kind}", f"assets/microsoft/{name}" if isinstance(name, str) and name else None
    skills = manifest.get("agentSkills")
    if not isinstance(skills, list) or not skills:
        yield "agentSkills", None
    for index, skill in enumerate(skills if isinstance(skills, list) else []):
        folder = skill.get("folder") if isinstance(skill, dict) else None
        yield f"agentSkills[{index}].folder", folder if isinstance(folder, str) and folder else None
    connectors = manifest.get("agentConnectors")
    for index, connector in enumerate(connectors if isinstance(connectors, list) else []):
        source = connector.get("toolSource", {}) if isinstance(connector, dict) else {}
        remote = source.get("remoteMcpServer", {}) if isinstance(source, dict) else {}
        description = remote.get("mcpToolDescription") if isinstance(remote, dict) else None
        if description is None:
            continue
        name = description.get("file") if isinstance(description, dict) else None
        field = f"agentConnectors[{index}].toolSource.remoteMcpServer.mcpToolDescription.file"
        yield field, f"adapters/microsoft/{name}" if isinstance(name, str) and name else None


def check_microsoft(root, manifest, version, problems):
    name = "adapters/microsoft/manifest.json"
    if manifest.get("version") != version:
        problems.append(f"{name}: version differs from VERSION")
    for field, relative in microsoft_references(manifest):
        if relative is None:
            problems.append(f"{name}: {field} is missing")
            continue
        path = root / relative
        if field.startswith("agentSkills"):
            if not (path / "SKILL.md").is_file():
                problems.append(f"{name}: {field} {relative!r} is not a skill folder")
        elif not path.is_file():
            problems.append(f"{name}: {field} file {relative!r} does not exist")
        elif relative.endswith(".json"):
            load_json(root, relative, problems)


def check_manifests(root, problems):
    version = (root / "VERSION").read_text().strip() if (root / "VERSION").is_file() else None
    if not version or not re.fullmatch(r"\d+\.\d+\.\d+", version):
        problems.append("VERSION: expected MAJOR.MINOR.PATCH")
    for name in MANIFESTS:
        manifest = load_json(root, name, problems)
        if manifest is None:
            continue
        if manifest.get("name") != NAME:
            problems.append(f"{name}: name must be {NAME!r}")
        if manifest.get("version") != version:
            problems.append(f"{name}: version {manifest.get('version')!r} differs from VERSION {version!r}")
        for relative in manifest_paths(manifest):
            if not (root / relative).exists():
                problems.append(f"{name}: referenced path {relative!r} does not exist")
    claude = load_json(root, ".claude-plugin/marketplace.json", problems)
    if claude is not None:
        if claude.get("metadata", {}).get("version") != version:
            problems.append(".claude-plugin/marketplace.json: metadata version differs from VERSION")
        entries = claude.get("plugins", [])
        if [entry.get("name") for entry in entries] != [NAME]:
            problems.append(".claude-plugin/marketplace.json: must list exactly the rootly plugin")
        for entry in entries:
            if entry.get("source") != "./":
                problems.append(".claude-plugin/marketplace.json: plugin source must be './'")
            if entry.get("version") != version:
                problems.append(".claude-plugin/marketplace.json: plugin version differs from VERSION")
    agents = load_json(root, ".agents/plugins/marketplace.json", problems)
    if agents is not None:
        entries = agents.get("plugins", [])
        if [entry.get("name") for entry in entries] != [NAME]:
            problems.append(".agents/plugins/marketplace.json: must list exactly the rootly plugin")
        for entry in entries:
            if entry.get("source", {}).get("path") != "./":
                problems.append(".agents/plugins/marketplace.json: plugin path must be './'")
    microsoft = load_json(root, "adapters/microsoft/manifest.json", problems)
    if microsoft is not None:
        check_microsoft(root, microsoft, version, problems)
    tracking = load_json(root, ".release-please-manifest.json", problems)
    if tracking and tracking.get(".") != version:
        problems.append(".release-please-manifest.json: version differs from VERSION")


def check_mcp(root, problems):
    urls = {}
    for name, key in MCP_FILES.items():
        config = load_json(root, name, problems)
        if config is None:
            continue
        servers = config.get("mcpServers", {})
        if set(servers) != {NAME}:
            problems.append(f"{name}: must declare only the rootly MCP server")
            continue
        urls[name] = servers[NAME].get(key)
    for skill in sorted((root / "skills").glob("*/agents/openai.yaml")):
        match = re.search(r'^\s+url: "([^"]+)"$', skill.read_text(), re.M)
        if match:
            urls[skill.relative_to(root).as_posix()] = match[1]
    if len(set(urls.values())) > 1:
        problems.append("MCP URL differs between " + ", ".join(sorted(urls)))
    for name, url in urls.items():
        if not url or not url.startswith("https://"):
            problems.append(f"{name}: MCP URL must be HTTPS")


def frontmatter_name(text):
    match = re.match(r"\A---\n(.*?)\n---\n", text, re.S)
    if not match:
        return None
    name = re.search(r"^name:\s*['\"]?([^'\"\n]+?)['\"]?\s*$", match[1], re.M)
    return name[1] if name else None


def check_links(root, document, problems):
    for target in LINK.findall(document.read_text()):
        if re.match(r"[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith("#"):
            continue
        path = target.split("#", 1)[0]
        if path and not (document.parent / path).exists():
            problems.append(f"{document.relative_to(root).as_posix()}: broken link {target}")


def check_skills(root, problems):
    skills = sorted(path for path in (root / "skills").iterdir() if path.is_dir()) \
        if (root / "skills").is_dir() else []
    if not skills:
        problems.append("skills: no skill directories")
    for skill in skills:
        entry = skill / "SKILL.md"
        if not entry.is_file():
            problems.append(f"skills/{skill.name}: missing SKILL.md")
            continue
        if frontmatter_name(entry.read_text()) != skill.name:
            problems.append(f"skills/{skill.name}/SKILL.md: frontmatter name must be {skill.name!r}")
        for document in sorted(skill.rglob("*.md")):
            check_links(root, document, problems)
    for document in [root / "README.md", *sorted((root / "docs").glob("*.md"))]:
        if document.is_file():
            check_links(root, document, problems)


def check_contents(root, files, problems):
    for name in files:
        path = root / name
        if path.is_symlink() or not path.is_file() or path.suffix not in TEXT_SUFFIXES:
            continue
        try:
            text = path.read_text()
        except (OSError, UnicodeDecodeError):
            problems.append(f"{name}: unreadable or non-UTF-8 text file")
            continue
        for pattern, label in ((CREDENTIAL, "credential pattern"), (HOME_PATH, "home-directory path")):
            for match in pattern.finditer(text):
                problems.append(f"{name}: {label} on line {text.count(chr(10), 0, match.start()) + 1}")


def subject_problems(subject):
    if len(subject) > 72:
        return [f"{subject!r}: subject is longer than 72 characters"]
    if not SUBJECT.fullmatch(subject):
        return [f"{subject!r}: expected 'type(scope): summary' with one of {', '.join(COMMIT_TYPES)}"]
    summary = subject.split(": ", 1)[1]
    if summary[:1].isupper() and not summary.split(" ", 1)[0].isupper():
        return [f"{subject!r}: summary starts with a capital letter"]
    return []


def check_commits(root, revisions, problems):
    output = git(root, "log", "--no-merges", "--format=%h%x1f%s", revisions)
    for line in output.splitlines():
        sha, subject = line.split("\x1f", 1)
        problems.extend(f"{sha} {problem}" for problem in subject_problems(subject))


def problems_for(root, commits=None):
    problems = []
    files = candidates(root)
    check_layout(root, files, problems)
    check_manifests(root, problems)
    check_mcp(root, problems)
    check_skills(root, problems)
    check_contents(root, files, problems)
    if commits:
        check_commits(root, commits, problems)
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--commits", help="Git revision range whose commit subjects to check")
    args = parser.parse_args()
    problems = problems_for(args.root.resolve(), args.commits)
    for problem in problems:
        print(problem, file=sys.stderr)
    print(f"{len(problems)} structure problem(s)" if problems else "Plugin structure is consistent.")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
