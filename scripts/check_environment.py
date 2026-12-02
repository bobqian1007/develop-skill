"""Check the control worktree before using develop-skill."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def run(root, *command):
    try:
        result = subprocess.run(
            command,
            cwd=root,
            env={**os.environ, "DO_NOT_TRACK": "1"},
            capture_output=True,
            text=True,
            timeout=30,
        )
    except FileNotFoundError as error:
        raise ValueError(f"{command[0]} is required on PATH.") from error
    except subprocess.TimeoutExpired as error:
        raise ValueError(f"{' '.join(command)} timed out.") from error
    if result.returncode:
        detail = "\n".join(
            output.strip() for output in (result.stderr, result.stdout) if output.strip()
        )
        raise ValueError(f"{' '.join(command)} failed. {detail}")
    return result.stdout


def change_status(root, config, change):
    if change:
        return json.loads(run(root, "openspec", "status", "--change", change, "--json"))

    # Let OpenSpec select its default schema in an isolated copy of the config.
    with tempfile.TemporaryDirectory(prefix="develop-skill-") as temporary:
        probe = Path(temporary)
        openspec = probe / "openspec"
        openspec.mkdir()
        shutil.copy2(config, openspec / config.name)
        schemas = config.parent / "schemas"
        if schemas.is_dir():
            shutil.copytree(schemas, openspec / "schemas")
        run(probe, "openspec", "new", "change", "develop-skill-preflight")
        return json.loads(
            run(probe, "openspec", "status", "--change", "develop-skill-preflight", "--json")
        )


def require_text(path):
    if not path.is_file() or not path.read_text(encoding="utf-8").strip():
        raise ValueError(f"Expected a readable, non-empty file at {path}.")


def check(change):
    try:
        git_root = run(Path.cwd(), "git", "rev-parse", "--show-toplevel").strip()
    except ValueError as error:
        raise ValueError(
            f"Run the check from the AI coding control worktree. {error}"
        ) from error
    root = Path(git_root).resolve()
    for marker in (
        "AGENTS.md",
        "knowledge/index.md",
        "repositories/index.md",
        "knowledge/technology/multi-repo-change-workflow.md",
    ):
        if not (root / marker).is_file():
            raise ValueError(
                f"{root} is missing {marker}. Run the check from the AI coding control worktree."
            )
    print(f"Workspace: {root}")

    config = root / "openspec/config.yaml"
    if not config.exists():
        config = config.with_suffix(".yml")
    require_text(config)
    context = json.loads(run(root, "openspec", "context", "--json"))
    planning_root = context.get("root") or {}
    if not planning_root.get("path") or Path(planning_root["path"]).resolve() != root:
        raise ValueError(f"OpenSpec must resolve the control worktree as its root. Check {config}.")

    status = change_status(root, config, change)
    schema = status["schemaName"]
    artifacts = status["artifactPaths"]
    if (
        artifacts.get("tech-design", {}).get("outputPath") != "tech-design.md"
        or "tech-design" not in status["applyRequires"]
    ):
        target = f"change {change}" if change else str(config)
        raise ValueError(
            f"{target} uses {schema}. Select a schema that requires tech-design.md before apply, "
            "such as develop-driven."
        )
    run(root, "openspec", "schema", "validate", schema, "--json")
    templates = json.loads(run(root, "openspec", "templates", "--schema", schema, "--json"))
    default_template = Path(templates["tech-design"]["path"])
    require_text(default_template)
    print(f"OpenSpec: {schema} ({config})")

    development = root / "knowledge/technology/develop"
    technology = root / "knowledge/technology"
    rules = development / "coding-rules"
    legacy_rules = technology / "coding-rules"
    rule_files = sorted(path for path in rules.rglob("*.md") if path != rules / "README.md")
    if not rule_files and legacy_rules.is_dir():
        rule_files = sorted(
            path for path in legacy_rules.rglob("*.md") if path != legacy_rules / "README.md"
        )
        if rule_files or not rules.is_dir():
            rules = legacy_rules
    if not rules.is_dir():
        raise ValueError(f"Create the coding rules directory at {rules}.")
    if rule_files:
        for path in rule_files:
            require_text(path)
            print(f"Coding rules: {path.relative_to(root)}")
    else:
        print(f"Coding rules: no project rule files under {rules.relative_to(root)}.")

    custom_template = development / "tech-design.md"
    if not custom_template.exists() and not custom_template.is_symlink():
        custom_template = technology / "templates/tech-design.md"
    if custom_template.exists() or custom_template.is_symlink():
        require_text(custom_template)
        print(f"Technical design template: custom ({custom_template.relative_to(root)})")
    else:
        print(f"Technical design template: OpenSpec default ({default_template})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--change", help="Check the recorded schema of an existing change.")
    args = parser.parse_args()
    try:
        check(args.change)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"Environment check failed: {error}\n")


if __name__ == "__main__":
    main()
