#!/usr/bin/env python3
"""Generate the Homebrew cask catalogue in README.md."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

START = "<!-- CASK_TABLE_START -->"
END = "<!-- CASK_TABLE_END -->"


def cask_rows(root: Path, tap_repository: str) -> list[str]:
    owner, repository = tap_repository.split("/", 1)
    tap_name = repository[len("homebrew-") :] if repository.startswith("homebrew-") else repository
    rows = ["| Cask | Description | Platform | Install |", "|---|---|---|---|"]
    files = sorted((root / "Casks").glob("*.rb"))
    for path in files:
        source = path.read_text()
        name_match = re.search(r'^\s*cask\s+["\']([^"\']+)["\']', source, re.MULTILINE)
        desc_match = re.search(r'^\s*desc\s+["\']([^"\']+)["\']', source, re.MULTILINE)
        homepage_match = re.search(r'^\s*homepage\s+["\']([^"\']+)["\']', source, re.MULTILINE)
        name = name_match.group(1) if name_match else path.stem
        description = desc_match.group(1) if desc_match else "No description"
        description = description.replace("|", "\\|")
        homepage = homepage_match.group(1) if homepage_match else ""
        cask_cell = f"[`{name}`]({homepage})" if homepage else f"`{name}`"
        archs = []
        if re.search(r'^\s*on_arm\s+do\s*$', source, re.MULTILINE):
            archs.append("Apple Silicon")
        if re.search(r'^\s*on_intel\s+do\s*$', source, re.MULTILINE):
            archs.append("Intel")
        platform = "macOS" + (f" ({', '.join(archs)})" if archs else "")
        install = f"brew install --cask {owner}/{tap_name}/{name}"
        rows.append(f"| {cask_cell} | {description} | {platform} | `{install}` |")
    if not files:
        rows.append("| _None_ | _No casks available_ | _N/A_ | _N/A_ |")
    return rows


def generate(root: Path, tap_repository: str) -> bool:
    readme_path = root / "README.md"
    readme = readme_path.read_text()
    start = readme.find(START)
    end = readme.find(END)
    if start < 0 or end < 0 or end < start:
        # A reusable caller can target another tap that maintains its own README.
        return False
    replacement = "\n".join([START, *cask_rows(root, tap_repository), END])
    updated = readme[:start] + replacement + readme[end + len(END) :]
    if updated == readme:
        return False
    readme_path.write_text(updated)
    return True


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--tap-repository", required=True)
    args = parser.parse_args()
    if "/" not in args.tap_repository:
        parser.error("--tap-repository must be owner/repository")
    changed = generate(args.root, args.tap_repository)
    print("Updated cask catalogue." if changed else "Cask catalogue is current.")


if __name__ == "__main__":
    main()
