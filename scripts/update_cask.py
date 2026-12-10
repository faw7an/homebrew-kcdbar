#!/usr/bin/env python3
"""Update a cask from architecture-specific build artifacts."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
from pathlib import Path

from generate_cask_table import generate


def _replace_arch_block(source: str, stanza: str, digest: str, url: str) -> str:
    lines = source.splitlines(keepends=True)
    pattern = re.compile(rf"^(?P<indent>[ \t]*){re.escape(stanza)}\s+do\s*$")
    starts = [i for i, line in enumerate(lines) if pattern.match(line.rstrip("\r\n"))]
    if len(starts) != 1:
        raise ValueError(f"expected exactly one `{stanza} do` block, found {len(starts)}")
    start = starts[0]
    indent = pattern.match(lines[start].rstrip("\r\n")).group("indent")
    close = next(
        (i for i in range(start + 1, len(lines)) if lines[i].rstrip("\r\n") == f"{indent}end"),
        None,
    )
    if close is None:
        raise ValueError(f"unterminated `{stanza} do` block")
    block = lines[start + 1 : close]
    sha_indexes = [i for i, line in enumerate(block) if re.match(r"^[ \t]*sha256\s+", line)]
    url_indexes = [i for i, line in enumerate(block) if re.match(r"^[ \t]*url\s+", line)]
    if len(sha_indexes) != 1 or len(url_indexes) != 1:
        raise ValueError(f"`{stanza}` must contain one sha256 and one url")
    block[sha_indexes[0]] = re.sub(
        r"(^[ \t]*sha256\s+)[\"'][^\"']+[\"']",
        rf'\1"{digest}"', block[sha_indexes[0]], count=1,
    )
    block[url_indexes[0]] = re.sub(
        r"(^[ \t]*url\s+)[\"'][^\"']+[\"']",
        rf'\1"{url}"', block[url_indexes[0]], count=1,
    )
    lines[start + 1 : close] = block
    return "".join(lines)


def update_cask(
    *, root: Path, cask: str, version: str, tap_repository: str,
    asset_map: dict[str, str], artifacts_dir: Path, release_tag: str,
) -> list[Path]:
    if not re.fullmatch(r"[a-z0-9][a-z0-9@+._-]*", cask):
        raise ValueError("invalid cask name")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.+_-]*", version):
        raise ValueError("invalid version")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", tap_repository):
        raise ValueError("tap repository must be owner/repository")
    if not re.fullmatch(r"[A-Za-z0-9_.@+-]+", release_tag):
        raise ValueError("invalid release tag")
    if not asset_map:
        raise ValueError("asset map must not be empty")

    cask_path = root / "Casks" / f"{cask}.rb"
    source = cask_path.read_text()
    version_lines = list(re.finditer(r'(?m)^[ \t]*version\s+["\'][^"\']+["\']\s*$', source))
    if len(version_lines) != 1:
        raise ValueError("cask must contain exactly one version stanza")
    source = re.sub(
        r'(?m)^[ \t]*version\s+["\'][^"\']+["\']\s*$',
        f'  version "{version}"', source, count=1,
    )

    publish_dir = artifacts_dir / "publish"
    publish_dir.mkdir(parents=True, exist_ok=True)
    published = []
    for stanza, filename in sorted(asset_map.items()):
        if not re.fullmatch(r"on_[a-z0-9_]+", stanza):
            raise ValueError(f"invalid architecture stanza: {stanza}")
        if Path(filename).name != filename or filename in ("", ".", ".."):
            raise ValueError(f"asset must be a simple filename: {filename}")
        asset_path = artifacts_dir / filename
        if not asset_path.is_file():
            raise ValueError(f"artifact not found: {asset_path}")
        digest_state = hashlib.sha256()
        with asset_path.open("rb") as asset_file:
            for chunk in iter(lambda: asset_file.read(1024 * 1024), b""):
                digest_state.update(chunk)
        digest = digest_state.hexdigest()
        asset_url = f"https://github.com/{tap_repository}/releases/download/{release_tag}/{filename}"
        source = _replace_arch_block(source, stanza, digest, asset_url)
        output = publish_dir / filename
        shutil.copyfile(asset_path, output)
        published.append(output)

    cask_path.write_text(source)
    generate(root, tap_repository)
    return published


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--artifacts-dir", type=Path, required=True)
    parser.add_argument("--tap-repository", required=True)
    parser.add_argument("--cask", required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--release-tag", required=True)
    parser.add_argument("--asset-map", required=True, help='JSON, e.g. {"on_arm":"App-arm64.dmg"}')
    args = parser.parse_args()
    try:
        asset_map = json.loads(args.asset_map)
        if not isinstance(asset_map, dict) or not all(
            isinstance(k, str) and isinstance(v, str) for k, v in asset_map.items()
        ):
            raise ValueError("asset map must be a JSON object of stanza-to-filename strings")
        published = update_cask(
            root=args.root,
            cask=args.cask,
            version=args.version,
            tap_repository=args.tap_repository,
            asset_map=asset_map,
            artifacts_dir=args.artifacts_dir,
            release_tag=args.release_tag,
        )
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    for path in published:
        print(path)


if __name__ == "__main__":
    main()
