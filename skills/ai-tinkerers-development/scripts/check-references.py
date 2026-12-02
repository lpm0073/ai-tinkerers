#!/usr/bin/env python3
"""Check the references between this repository's manifests, which the JSON Schema checks can't see.

The pre-commit hooks validate each manifest against its kind's schema, one file at a time. Nothing checks
that a name one manifest refers to is the name of another manifest here, so a rename that misses one
reference passes every hook and then fails when a platform applies the manifests. This script checks:

- every manifest has apiVersion, kind and metadata.name, and no status section;
- no two manifests of the same kind share a name;
- each manifest sits in the folder for its kind, and its file is named after metadata.name
  (underscores become hyphens), e.g. the SqlConnection aitinkerers_catalog_db is
  connections/aitinkerers-catalog-db.yaml;
- a SqlConnection's password and an ApiConnection's apiKey name a Secret here;
- a SqlPlugin's connection names a SqlConnection here, and an ApiPlugin's an ApiConnection;
- every plugin an LLMClient lists is a plugin here;
- a template (*.yaml.tpl) uses only the placeholders that Smarter fills in.

usage, from the repository root, after make init:
    venv/bin/python skills/ai-tinkerers-development/scripts/check-references.py [manifest folder]

The manifest folder defaults to src/ when it exists, otherwise the repository root. Exit code 1 means
an error was found; warnings alone exit 0.
"""

import re
import subprocess
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("PyYAML is missing. Run make init, then run this script with venv/bin/python.")
    sys.exit(2)

# The folder that holds each kind.
FOLDER_KINDS = {
    "secrets": {"Secret"},
    "connections": {"SqlConnection", "ApiConnection"},
    "plugins": {"SqlPlugin", "ApiPlugin"},
    "llm-clients": {"LLMClient"},
}

# The placeholders that smarter/lib/manifest/template.py fills in.
KNOWN_PLACEHOLDERS = {"environment_platform_scheme", "environment_platform_domain"}

PLACEHOLDER_PATTERN = re.compile(r"\$\{([^}]*)\}")


def repository_root() -> Path:
    """Return the root of the git repository that holds this script."""
    script_folder = Path(__file__).resolve().parent
    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        cwd=script_folder,
        capture_output=True,
        text=True,
        check=True,
    )
    root = result.stdout.strip()
    return Path(root)


def manifest_files(manifest_root: Path) -> list[Path]:
    """Return the manifest files in the kind folders under manifest_root."""
    files = []
    for folder_name in FOLDER_KINDS:
        folder = manifest_root / folder_name
        if not folder.is_dir():
            continue
        for path in sorted(folder.rglob("*")):
            name = path.name
            is_manifest = name.endswith(".yaml") or name.endswith(".yml") or name.endswith(".yaml.tpl")
            if path.is_file() and is_manifest:
                files.append(path)
    return files


def file_stem(path: Path) -> str:
    """Return the file name without .yaml, .yml or .yaml.tpl."""
    name = path.name
    for suffix in (".yaml.tpl", ".yaml", ".yml"):
        if name.endswith(suffix):
            return name[: -len(suffix)]
    return name


def shown(path: Path, root: Path) -> Path:
    """Return path relative to root when it is inside root, so that messages stay short."""
    if path.is_relative_to(root):
        return path.relative_to(root)
    return path


def main() -> int:
    """Check every manifest, print what was found, and return the exit code."""
    root = repository_root()
    if len(sys.argv) > 1:
        manifest_root = Path(sys.argv[1]).resolve()
    elif (root / "src").is_dir():
        manifest_root = root / "src"
    else:
        manifest_root = root

    errors: list[str] = []
    warnings: list[str] = []
    manifests: dict[tuple[str, str], Path] = {}
    loaded: list[tuple[Path, dict]] = []

    for path in manifest_files(manifest_root):
        relative = shown(path, root)
        text = path.read_text(encoding="utf-8")

        if path.name.endswith(".tpl"):
            for placeholder in PLACEHOLDER_PATTERN.findall(text):
                if placeholder not in KNOWN_PLACEHOLDERS:
                    errors.append(f"{relative}: unknown template placeholder ${{{placeholder}}}")

        try:
            document = yaml.safe_load(text)
        except yaml.YAMLError as error:
            errors.append(f"{relative}: not valid YAML: {error}")
            continue
        if not isinstance(document, dict):
            errors.append(f"{relative}: not a manifest (no top-level mapping)")
            continue

        kind = document.get("kind")
        metadata = document.get("metadata") or {}
        name = metadata.get("name")
        if not document.get("apiVersion") or not kind or not name:
            errors.append(f"{relative}: needs apiVersion, kind and metadata.name")
            continue
        if "status" in document:
            errors.append(f"{relative}: has a status section, which is runtime state: remove it")

        key = (kind, name)
        if key in manifests:
            errors.append(f"{relative}: {kind} {name} is also defined in {shown(manifests[key], root)}")
        manifests[key] = path
        loaded.append((path, document))

        folder_name = path.relative_to(manifest_root).parts[0]
        if kind not in FOLDER_KINDS[folder_name]:
            errors.append(f"{relative}: a {kind} doesn't belong in {folder_name}/")

        expected_stem = name.replace("_", "-")
        if file_stem(path) != expected_stem:
            warnings.append(f"{relative}: {kind} {name} would be named {expected_stem}{path.name[len(file_stem(path)):]}")

    def require(path: Path, kinds: tuple[str, ...], name, what: str) -> None:
        """Record an error unless a manifest of one of kinds is named name."""
        relative = shown(path, root)
        if not name:
            errors.append(f"{relative}: {what} is missing")
            return
        for kind in kinds:
            if (kind, name) in manifests:
                return
        errors.append(f"{relative}: {what} is {name}, but there is no {' or '.join(kinds)} of that name")

    for path, document in loaded:
        kind = document["kind"]
        spec = document.get("spec") or {}
        connection = spec.get("connection") or {}

        if kind == "SqlConnection":
            require(path, ("Secret",), connection.get("password"), "spec.connection.password")
        elif kind == "ApiConnection":
            require(path, ("Secret",), connection.get("apiKey"), "spec.connection.apiKey")
        elif kind == "SqlPlugin":
            require(path, ("SqlConnection",), spec.get("connection"), "spec.connection")
        elif kind == "ApiPlugin":
            require(path, ("ApiConnection",), spec.get("connection"), "spec.connection")
        elif kind == "LLMClient":
            plugins = spec.get("plugins") or []
            for plugin_name in plugins:
                require(path, ("SqlPlugin", "ApiPlugin"), plugin_name, "a plugin in spec.plugins")

    for warning in warnings:
        print(f"warning: {warning}")
    for error in errors:
        print(f"error: {error}")
    print(f"{len(loaded)} manifests in {shown(manifest_root, root)}: {len(errors)} errors, {len(warnings)} warnings")

    if errors:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
