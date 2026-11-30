#!/usr/bin/env python3
"""Build an exact-source Antigravity Marketplace ZIP; never authenticate or submit.

Google hosts partner plugins as its own ZIP. The Antigravity app renders a
plugin's root README.md on the plugin page, so this package carries the
manifest, MCP config, skills, logo and licenses, and no README.
"""

import argparse
import hashlib
import json
import re
from datetime import date
from pathlib import Path

import check_release_metadata as metadata
from build_microsoft_package import archive_bytes
from prepare_marketplace_bundle import encoded, read_package, verify_source

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = "https://antigravity.google/schemas/v1/plugin.json"
LOGO = "assets/logo.svg"


def package_files(files, version):
    """Select the Antigravity plugin layout from the release export."""
    manifest = json.loads(files[".antigravity-plugin/plugin.json"])
    if manifest.get("version") != version:
        raise ValueError("Antigravity manifest version differs from the release")
    config = json.loads(files["mcp_config.json"])
    if set(config.get("mcpServers", {})) != {"rootly"}:
        raise ValueError("Antigravity MCP config must declare only the rootly server")
    selected = {
        "plugin.json": encoded({"$schema": SCHEMA, **manifest, "logo": LOGO}),
        "mcp_config.json": files["mcp_config.json"],
        LOGO: files[manifest["logo"]],
        "LICENSE": files["LICENSE"],
        "NOTICE": files["NOTICE"],
    }
    skills = {name: content for name, content in files.items() if name.startswith("skills/")}
    if not any(name.endswith("/SKILL.md") for name in skills):
        raise ValueError("Antigravity package has no skills")
    selected.update(skills)
    return selected


def prepare(export, tag, candidate, output, *, preview=False, expected=None, root=ROOT):
    if not re.fullmatch(r"[0-9a-f]{40}", candidate):
        raise ValueError("Require the exact 40-character candidate SHA")
    _, files, _, _, _ = read_package(export, tag)
    verify_source(files, candidate, root)
    if not preview:
        sections = metadata.changelog_sections(files["CHANGELOG.md"].decode())
        if not sections or sections[0][0] != tag[1:] or sections[0][1] == "unreleased":
            raise ValueError("Require dated release metadata; use --preview")
        date.fromisoformat(sections[0][1])
        if not expected or not re.fullmatch(r"[0-9a-f]{64}", expected):
            raise ValueError("Require the reviewed Antigravity ZIP SHA-256")
    selected = package_files(files, tag[1:])
    archive = archive_bytes(selected)
    digest = hashlib.sha256(archive).hexdigest()
    if expected is not None and digest != expected:
        raise ValueError("Antigravity ZIP differs from the reviewed artifact")
    suffix = f"preview-{candidate[:12]}" if preview else tag
    name = f"rootly-antigravity-{suffix}.zip"
    inventory = {
        "stage": "preview" if preview else "release-preparation",
        "candidate_sha": candidate, "version": tag[1:],
        "archive": name, "sha256": digest, "source_archive_sha256": export["sha256"],
        "files": {path: hashlib.sha256(content).hexdigest()
                  for path, content in sorted(selected.items())},
        "provider_validation": "pending", "submitted": False,
    }
    output.mkdir(parents=True, exist_ok=False)
    (output / name).write_bytes(archive)
    (output / (name + ".sha256")).write_text(f"{digest}  {name}\n")
    (output / (name.removesuffix(".zip") + "-inventory.json")).write_bytes(encoded(inventory))
    (output / "README.md").write_text(
        ("PREVIEW — NOT A RELEASE. Do not submit.\n" if preview
         else "RELEASE PREPARATION — NOT SUBMITTED.\n")
        + f"Candidate: {candidate}\nAntigravity ZIP: {name}\nSHA-256: {digest}\n"
        + "Unzip, then run `agy plugin validate <dir>` and `agy plugin install <dir>`.\n"
        + "Sending the ZIP to Google is manual and needs explicit authorization.\n"
    )
    return inventory, output / name


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export", type=Path, required=True)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--expected-sha256")
    args = parser.parse_args()
    inventory, archive = prepare(
        json.loads(args.export.read_text()), args.tag, args.candidate, args.output,
        preview=args.preview, expected=args.expected_sha256,
    )
    print(json.dumps({"archive": str(archive), "sha256": inventory["sha256"]}))


if __name__ == "__main__":
    main()
