#!/usr/bin/env python3
"""Check and apply compatible weekly Node.js and npm upstream updates."""

from __future__ import annotations

import json
import os
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "package.json"
LOCKFILE = ROOT / "package-lock.json"
DOCKERFILE = ROOT / "Dockerfile"
NVMRC = ROOT / ".nvmrc"
CHANGELOG = ROOT / "CHANGELOG.md"

NODE_INDEX_URL = "https://nodejs.org/dist/index.json"
DOCKER_NODE_TAG_URL = "https://hub.docker.com/v2/repositories/library/node/tags/{tag}"
PINNED_OVERRIDES = {"tar"}


def fetch_json(url: str, timeout: int = 30) -> Any:
    req = Request(url, headers={"User-Agent": "888-url2md-upstream-updater"})
    with urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def docker_tag_exists(tag: str, timeout: int = 20) -> bool:
    url = DOCKER_NODE_TAG_URL.format(tag=tag)
    req = Request(url, headers={"User-Agent": "888-url2md-upstream-updater"})
    try:
        with urlopen(req, timeout=timeout) as response:
            return response.status == 200
    except HTTPError as exc:
        if exc.code == 404:
            return False
        raise


def parse_semver(version: str) -> tuple[int, int, int, str] | None:
    match = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?", version.strip())
    if not match:
        return None
    return (
        int(match.group(1)),
        int(match.group(2)),
        int(match.group(3)),
        match.group(4) or "",
    )


def split_spec(spec: str) -> tuple[str, str] | None:
    stripped = spec.strip()
    if stripped.startswith(("^", "~")):
        prefix, raw = stripped[0], stripped[1:]
    else:
        prefix, raw = "", stripped
    if parse_semver(raw) is None:
        return None
    return prefix, raw


def npm_view_latest(package_name: str) -> str:
    result = subprocess.run(
        ["npm", "view", package_name, "version"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
    )
    return result.stdout.strip()


def npm_view_json(package_spec: str, field: str) -> Any:
    result = subprocess.run(
        ["npm", "view", package_spec, field, "--json"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
    )
    text = result.stdout.strip()
    return json.loads(text) if text else None


def find_latest_node_in_major(major: int, index_entries: list[dict[str, Any]]) -> str | None:
    best_tuple: tuple[int, int, int] | None = None
    best_version: str | None = None
    prefix = f"v{major}."
    for entry in index_entries:
        raw = str(entry.get("version", ""))
        if not raw.startswith(prefix):
            continue
        parsed = parse_semver(raw)
        if not parsed or parsed[3]:
            continue
        ver_tuple = parsed[:3]
        if best_tuple is None or ver_tuple > best_tuple:
            best_tuple = ver_tuple
            best_version = f"{parsed[0]}.{parsed[1]}.{parsed[2]}"
    return best_version


def update_node_runtime() -> tuple[str, str] | None:
    current = NVMRC.read_text(encoding="utf-8").strip()
    parsed_current = parse_semver(current)
    if not parsed_current or parsed_current[3]:
        raise ValueError(f"Unsupported .nvmrc version: {current!r}")
    major = parsed_current[0]

    index_entries = fetch_json(NODE_INDEX_URL)
    latest = find_latest_node_in_major(major, index_entries)
    if not latest:
        return None
    parsed_latest = parse_semver(latest)
    assert parsed_latest is not None
    if parsed_latest[:3] <= parsed_current[:3]:
        return None
    if not docker_tag_exists(latest):
        print(f"Skipping Node.js {latest}: Docker Hub tag node:{latest} not published yet")
        return None

    dockerfile = DOCKERFILE.read_text(encoding="utf-8")
    expected_from = f"FROM node:{current} AS base"
    if dockerfile.count(expected_from) != 1:
        raise ValueError(f"Expected one {expected_from!r} in Dockerfile")
    DOCKERFILE.write_text(
        dockerfile.replace(expected_from, f"FROM node:{latest} AS base", 1),
        encoding="utf-8",
    )
    NVMRC.write_text(f"{latest}\n", encoding="utf-8")
    return current, latest


def typescript_ceiling_from_eslint_parser(parser_version: str) -> tuple[int, int, int] | None:
    """Return exclusive upper bound from @typescript-eslint/parser peerDependencies.typescript."""
    try:
        peers = npm_view_json(f"@typescript-eslint/parser@{parser_version}", "peerDependencies")
    except (subprocess.SubprocessError, json.JSONDecodeError):
        return (6, 1, 0)
    if not isinstance(peers, dict):
        return (6, 1, 0)
    ts_range = str(peers.get("typescript", ""))
    match = re.search(r"<\s*(\d+)\.(\d+)\.(\d+)", ts_range)
    if match:
        return (int(match.group(1)), int(match.group(2)), int(match.group(3)))
    return None


def is_compatible_update(
    package_name: str,
    prefix: str,
    current_base: str,
    locked_version: str | None,
    latest: str,
    ts_upper_bound: tuple[int, int, int] | None,
) -> tuple[bool, str | None]:
    """Return (should_update, skipped_major_reason)."""
    cur = parse_semver(current_base)
    lat = parse_semver(latest)
    if not cur or not lat:
        return False, None

    if lat[3]:
        # Prerelease-suffixed packages (e.g. civkit 0.10.6-c771ad5): only follow
        # updates when the current spec itself tracks a prerelease tag in the
        # same 0.minor (or same major >= 1).
        if not cur[3]:
            return False, None
        same_track = (
            (cur[0] == 0 and lat[0] == 0 and lat[1] == cur[1])
            or (cur[0] >= 1 and lat[0] == cur[0])
        )
        if not same_track:
            return False, f"{current_base} -> {latest} (prerelease track)"
        if latest != (locked_version or current_base) and lat[:3] >= cur[:3]:
            return True, None
        return False, None

    if package_name == "typescript" and ts_upper_bound is not None:
        if lat[:3] >= ts_upper_bound:
            bound_str = ".".join(map(str, ts_upper_bound))
            return False, f"{locked_version or current_base} -> {latest} (peer <{bound_str})"

    if prefix == "~":
        if lat[:2] != cur[:2]:
            return False, f"{locked_version or current_base} -> {latest}"
    elif cur[0] == 0:
        if lat[:2] != cur[:2]:
            return False, f"{locked_version or current_base} -> {latest}"
    elif lat[0] != cur[0]:
        return False, f"{locked_version or current_base} -> {latest}"

    baseline = parse_semver(locked_version) if locked_version else cur
    if baseline and lat[:3] > baseline[:3]:
        return True, None
    return False, None


def next_calver(current: str) -> str:
    today = datetime.now(timezone.utc).strftime("%Y.%m.%d")
    match = re.fullmatch(r"(\d{4}\.\d{2}\.\d{2})\.(\d+)", current)
    revision = int(match.group(2)) + 1 if match and match.group(1) == today else 1
    return f"{today}.{revision}"


def update_npm_packages() -> tuple[list[tuple[str, str, str, str]], list[tuple[str, str]]]:
    package = json.loads(PACKAGE.read_text(encoding="utf-8"))
    lock = json.loads(LOCKFILE.read_text(encoding="utf-8"))
    lock_packages: dict[str, Any] = lock.get("packages", {})

    updated: list[tuple[str, str, str, str]] = []
    skipped_majors: list[tuple[str, str]] = []

    # Resolve target @typescript-eslint/parser version first so TypeScript respects its peer range.
    parser_spec = package.get("devDependencies", {}).get("@typescript-eslint/parser", "")
    parser_version = split_spec(parser_spec)[1] if split_spec(parser_spec) else ""
    try:
        latest_parser = npm_view_latest("@typescript-eslint/parser")
        if parser_spec:
            parsed_p = split_spec(parser_spec)
            if parsed_p:
                ok_p, _ = is_compatible_update(
                    "@typescript-eslint/parser", parsed_p[0], parsed_p[1], parser_version, latest_parser, None
                )
                if ok_p:
                    parser_version = latest_parser
    except subprocess.SubprocessError:
        pass
    ts_upper_bound = typescript_ceiling_from_eslint_parser(parser_version) if parser_version else (6, 1, 0)

    for section in ("dependencies", "devDependencies"):
        deps = package.get(section, {})
        for pkg_name, spec in list(deps.items()):
            split = split_spec(spec)
            if not split:
                continue
            prefix, base = split
            locked_ver = lock_packages.get(f"node_modules/{pkg_name}", {}).get("version")
            latest = npm_view_latest(pkg_name)
            should_update, skipped = is_compatible_update(
                pkg_name, prefix, base, locked_ver, latest, ts_upper_bound
            )
            if skipped:
                skipped_majors.append((pkg_name, skipped))
            if should_update:
                deps[pkg_name] = f"{prefix}{latest}"
                updated.append((section, pkg_name, locked_ver or base, latest))

    overrides = package.get("overrides", {})
    for pkg_name, spec in list(overrides.items()):
        if not isinstance(spec, str) or pkg_name in PINNED_OVERRIDES:
            if pkg_name in PINNED_OVERRIDES and isinstance(spec, str):
                latest = npm_view_latest(pkg_name)
                if latest != spec:
                    skipped_majors.append((f"override:{pkg_name}", f"{spec} -> {latest} (pinned for node-pre-gyp)"))
            continue
        split = split_spec(spec)
        if not split:
            continue
        prefix, base = split
        latest = npm_view_latest(pkg_name)
        should_update, skipped = is_compatible_update(
            pkg_name, prefix, base, base, latest, ts_upper_bound
        )
        if skipped:
            skipped_majors.append((f"override:{pkg_name}", skipped))
        if should_update:
            overrides[pkg_name] = f"{prefix}{latest}"
            updated.append(("overrides", pkg_name, base, latest))

    if updated:
        PACKAGE.write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        subprocess.run(["npm", "install"], cwd=ROOT, check=True, timeout=300)

    return updated, skipped_majors


def format_changelog_bullets(
    node_change: tuple[str, str] | None,
    npm_changes: list[tuple[str, str, str, str]],
) -> list[str]:
    bullets: list[str] = []
    if node_change:
        bullets.append(
            f"- **Node.js 執行環境 (`{node_change[0]}` → `{node_change[1]}`)**：自動更新 `Dockerfile` 基底映像與 `.nvmrc` 至 `{node_change[1]}`。"
        )
    if npm_changes:
        grouped: dict[str, list[str]] = {"dependencies": [], "devDependencies": [], "overrides": []}
        for sec, pkg, old_v, new_v in npm_changes:
            grouped.setdefault(sec, []).append(f"`{pkg}` (`{old_v}` → `{new_v}`)")
        if grouped["dependencies"]:
            bullets.append(f"- **NPM 正式相依自動更新**：{', '.join(grouped['dependencies'])}。")
        if grouped["devDependencies"]:
            bullets.append(f"- **NPM 開發相依自動更新**：{', '.join(grouped['devDependencies'])}。")
        if grouped["overrides"]:
            bullets.append(f"- **NPM overrides 自動更新**：{', '.join(grouped['overrides'])}。")
    return bullets


def update_calver_and_changelog(
    moli_changed: bool,
    node_change: tuple[str, str] | None,
    npm_changes: list[tuple[str, str, str, str]],
) -> str:
    package = json.loads(PACKAGE.read_text(encoding="utf-8"))
    lock = json.loads(LOCKFILE.read_text(encoding="utf-8"))

    if moli_changed:
        calver = package["version"]
        lock["version"] = calver
        lock["packages"][""]["version"] = calver
        LOCKFILE.write_text(json.dumps(lock, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        bullets = format_changelog_bullets(node_change, npm_changes)
        if bullets:
            changelog = CHANGELOG.read_text(encoding="utf-8")
            marker = f"## [{calver}]"
            idx = changelog.find(marker)
            if idx == -1:
                raise ValueError(f"Expected existing CHANGELOG section for {calver}")
            next_idx = changelog.find("\n## [", idx + len(marker))
            insert_block = "\n".join(bullets) + "\n"
            if next_idx == -1:
                changelog = changelog.rstrip() + "\n" + insert_block
            else:
                changelog = changelog[:next_idx] + insert_block + changelog[next_idx:]
            CHANGELOG.write_text(changelog, encoding="utf-8")
        return calver

    old_calver = package["version"]
    calver = next_calver(old_calver)
    package["version"] = calver
    lock["version"] = calver
    lock["packages"][""]["version"] = calver
    PACKAGE.write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    LOCKFILE.write_text(json.dumps(lock, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    bullets = format_changelog_bullets(node_change, npm_changes)
    en_parts: list[str] = []
    if node_change:
        en_parts.append(f"Node.js {node_change[0]} -> {node_change[1]}")
    if npm_changes:
        en_parts.append(f"{len(npm_changes)} npm package(s)")
    en_summary = f"- Automated weekly upstream update: {', '.join(en_parts)}."
    title = f"## [{calver}] - {today} - 每週上游套件與執行環境自動更新 (Weekly Upstream Update)"
    entry = f"{title}\n\n### Updated\n" + "\n".join(bullets) + f"\n{en_summary}\n\n"
    changelog = CHANGELOG.read_text(encoding="utf-8")
    changelog = changelog.replace("\n## [", f"\n{entry}## [", 1)
    CHANGELOG.write_text(changelog, encoding="utf-8")
    return calver


def write_output(name: str, value: str) -> None:
    output_path = os.environ.get("GITHUB_OUTPUT")
    if output_path:
        with open(output_path, "a", encoding="utf-8") as handle:
            handle.write(f"{name}={value}\n")


def write_summary(
    moli_changed: bool,
    node_change: tuple[str, str] | None,
    npm_changes: list[tuple[str, str, str, str]],
    skipped_majors: list[tuple[str, str]],
    calver: str,
) -> None:
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    lines = ["### Weekly Upstream Update Check", ""]
    if moli_changed:
        lines.append("- **Moli**: updated in this run")
    if node_change:
        lines.append(f"- **Node.js**: `{node_change[0]}` -> `{node_change[1]}`")
    else:
        lines.append("- **Node.js**: up to date within major 26")
    if npm_changes:
        lines.append(f"- **NPM updates ({len(npm_changes)})**:")
        for sec, pkg, old_v, new_v in npm_changes:
            lines.append(f"  - `{sec}` `{pkg}`: `{old_v}` -> `{new_v}`")
    else:
        lines.append("- **NPM updates**: none within compatible semver tracks")
    if calver:
        lines.append(f"- **CalVer**: `{calver}`")
    if skipped_majors:
        lines.append("")
        lines.append("#### Skipped Major / Pinned Upstream Releases")
        for pkg, desc in skipped_majors:
            lines.append(f"- `{pkg}`: `{desc}`")
    text = "\n".join(lines) + "\n"
    print(text)
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as handle:
            handle.write(text)


def main() -> None:
    moli_changed = os.environ.get("MOLI_CHANGED", "").lower() == "true"
    node_change = update_node_runtime()
    npm_changes, skipped_majors = update_npm_packages()

    any_changed = moli_changed or bool(node_change) or bool(npm_changes)
    calver = ""
    if node_change or npm_changes:
        calver = update_calver_and_changelog(moli_changed, node_change, npm_changes)
    elif moli_changed:
        calver = json.loads(PACKAGE.read_text(encoding="utf-8"))["version"]

    write_output("changed", "true" if any_changed else "false")
    if calver:
        write_output("calver", calver)
    write_output("node_changed", "true" if node_change else "false")
    write_output("npm_changed_count", str(len(npm_changes)))
    write_output("skipped_majors_count", str(len(skipped_majors)))
    write_summary(moli_changed, node_change, npm_changes, skipped_majors, calver)


if __name__ == "__main__":
    main()
