#!/usr/bin/env python3
"""Unit tests for automated weekly Node.js and npm upstream updater."""

from __future__ import annotations

import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
UPDATER_PATH = ROOT / "scripts/update-upstream-deps.py"


def load_updater():
    spec = importlib.util.spec_from_file_location("update_upstream_deps", UPDATER_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class UpdateUpstreamDepsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.updater = load_updater()

    def test_find_latest_node_in_major_ignores_other_majors_and_prereleases(self) -> None:
        entries = [
            {"version": "v27.1.0"},
            {"version": "v26.16.0-rc.1"},
            {"version": "v26.15.1"},
            {"version": "v26.16.2"},
            {"version": "v24.10.0"},
        ]
        self.assertEqual(self.updater.find_latest_node_in_major(26, entries), "26.16.2")

    def test_is_compatible_update_respects_semver_and_constraints(self) -> None:
        # Same major update
        self.assertEqual(
            self.updater.is_compatible_update("koa", "^", "3.3.1", "3.3.1", "3.4.0", None),
            (True, None),
        )
        # Skip major bump
        self.assertEqual(
            self.updater.is_compatible_update("puppeteer", "^", "26.3.0", "26.3.0", "27.0.0", None),
            (False, "26.3.0 -> 27.0.0"),
        )
        # Skip 0.x minor bump
        self.assertEqual(
            self.updater.is_compatible_update("xpath", "^", "0.1.0", "0.1.0", "0.2.0", None),
            (False, "0.1.0 -> 0.2.0"),
        )
        # Follow civkit 0.10.x prerelease track
        self.assertEqual(
            self.updater.is_compatible_update(
                "civkit", "^", "0.10.6-c771ad5", "0.10.6-c771ad5", "0.10.7-abc1234", None
            ),
            (True, None),
        )
        # Respect TypeScript ceiling from @typescript-eslint/parser
        self.assertEqual(
            self.updater.is_compatible_update(
                "typescript", "^", "6.0.3", "6.0.3", "7.1.2", (6, 1, 0)
            ),
            (False, "6.0.3 -> 7.1.2 (peer <6.1.0)"),
        )

    def test_main_updates_node_npm_and_changelog_standalone(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            for rel in ("package.json", "package-lock.json", "Dockerfile", ".nvmrc", "CHANGELOG.md"):
                dest = tmp_root / rel
                shutil.copy2(ROOT / rel, dest)

            def fake_fetch_json(url: str, timeout: int = 30):
                self.assertEqual(url, self.updater.NODE_INDEX_URL)
                return [{"version": "v26.99.0"}, {"version": "v27.0.0"}]

            def fake_npm_view_latest(pkg: str) -> str:
                if pkg == "koa":
                    return "3.9.0"
                if pkg == "puppeteer":
                    return "27.0.0"
                if pkg == "typescript":
                    return "7.1.2"
                if pkg == "tar":
                    return "8.2.3"
                if pkg == "stream-json":
                    return "3.9.9"
                lock = json.loads((tmp_root / "package-lock.json").read_text(encoding="utf-8"))
                pkg_meta = lock.get("packages", {}).get(f"node_modules/{pkg}", {})
                if pkg_meta.get("version"):
                    return pkg_meta["version"]
                pkg_json = json.loads((tmp_root / "package.json").read_text(encoding="utf-8"))
                raw = pkg_json.get("overrides", {}).get(pkg, "1.0.0")
                return raw.lstrip("^~")

            def fake_run(cmd, cwd=None, check=True, capture_output=False, text=False, timeout=300):
                self.assertEqual(cmd, ["npm", "install"])
                return mock.Mock(returncode=0)

            with (
                mock.patch.object(self.updater, "ROOT", tmp_root),
                mock.patch.object(self.updater, "PACKAGE", tmp_root / "package.json"),
                mock.patch.object(self.updater, "LOCKFILE", tmp_root / "package-lock.json"),
                mock.patch.object(self.updater, "DOCKERFILE", tmp_root / "Dockerfile"),
                mock.patch.object(self.updater, "NVMRC", tmp_root / ".nvmrc"),
                mock.patch.object(self.updater, "CHANGELOG", tmp_root / "CHANGELOG.md"),
                mock.patch.object(self.updater, "fetch_json", side_effect=fake_fetch_json),
                mock.patch.object(self.updater, "docker_tag_exists", return_value=True),
                mock.patch.object(self.updater, "npm_view_latest", side_effect=fake_npm_view_latest),
                mock.patch.object(
                    self.updater, "typescript_ceiling_from_eslint_parser", return_value=(6, 1, 0)
                ),
                mock.patch.object(self.updater.subprocess, "run", side_effect=fake_run),
                mock.patch.dict(self.updater.os.environ, {"MOLI_CHANGED": "false"}, clear=False),
            ):
                self.updater.os.environ.pop("GITHUB_OUTPUT", None)
                self.updater.os.environ.pop("GITHUB_STEP_SUMMARY", None)
                self.updater.main()

            self.assertEqual((tmp_root / ".nvmrc").read_text(encoding="utf-8").strip(), "26.99.0")
            self.assertIn("FROM node:26.99.0 AS base", (tmp_root / "Dockerfile").read_text(encoding="utf-8"))
            updated_pkg = json.loads((tmp_root / "package.json").read_text(encoding="utf-8"))
            self.assertEqual(updated_pkg["dependencies"]["koa"], "^3.9.0")
            self.assertEqual(updated_pkg["dependencies"]["puppeteer"], "^26.3.0")
            self.assertEqual(updated_pkg["devDependencies"]["typescript"], "^6.0.3")
            self.assertEqual(updated_pkg["overrides"]["tar"], "7.5.24")
            self.assertEqual(updated_pkg["overrides"]["stream-json"], "3.9.9")
            changelog = (tmp_root / "CHANGELOG.md").read_text(encoding="utf-8")
            self.assertIn(f"## [{updated_pkg['version']}]", changelog)
            self.assertIn("`koa`", changelog)
            self.assertIn("26.99.0", changelog)

    def test_merges_into_existing_moli_changelog_section_when_moli_changed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            for rel in ("package.json", "package-lock.json", "Dockerfile", ".nvmrc", "CHANGELOG.md"):
                shutil.copy2(ROOT / rel, dest := tmp_root / rel)

            pkg = json.loads((tmp_root / "package.json").read_text(encoding="utf-8"))
            calver = "2099.01.05.1"
            pkg["version"] = calver
            (tmp_root / "package.json").write_text(json.dumps(pkg, indent=2) + "\n", encoding="utf-8")
            changelog_text = (tmp_root / "CHANGELOG.md").read_text(encoding="utf-8")
            moli_entry = (
                f"## [{calver}] - 2099-01-05 - Moli 上游版本更新 (Moli Upstream Update)\n\n"
                "### Updated\n- 固定 Moli 1.9.9。\n\n"
            )
            (tmp_root / "CHANGELOG.md").write_text(
                changelog_text.replace("\n## [", f"\n{moli_entry}## [", 1),
                encoding="utf-8",
            )

            with (
                mock.patch.object(self.updater, "ROOT", tmp_root),
                mock.patch.object(self.updater, "PACKAGE", tmp_root / "package.json"),
                mock.patch.object(self.updater, "LOCKFILE", tmp_root / "package-lock.json"),
                mock.patch.object(self.updater, "DOCKERFILE", tmp_root / "Dockerfile"),
                mock.patch.object(self.updater, "NVMRC", tmp_root / ".nvmrc"),
                mock.patch.object(self.updater, "CHANGELOG", tmp_root / "CHANGELOG.md"),
                mock.patch.object(self.updater, "update_node_runtime", return_value=("26.15.1", "26.16.0")),
                mock.patch.object(
                    self.updater,
                    "update_npm_packages",
                    return_value=([("dependencies", "koa", "3.3.1", "3.3.2")], []),
                ),
                mock.patch.dict(self.updater.os.environ, {"MOLI_CHANGED": "true"}, clear=False),
            ):
                self.updater.os.environ.pop("GITHUB_OUTPUT", None)
                self.updater.os.environ.pop("GITHUB_STEP_SUMMARY", None)
                self.updater.main()

            merged_pkg = json.loads((tmp_root / "package.json").read_text(encoding="utf-8"))
            self.assertEqual(merged_pkg["version"], calver)
            merged_changelog = (tmp_root / "CHANGELOG.md").read_text(encoding="utf-8")
            self.assertEqual(merged_changelog.count(f"## [{calver}]"), 1)
            self.assertIn("固定 Moli 1.9.9。", merged_changelog)
            self.assertIn("Node.js 執行環境", merged_changelog)
            self.assertIn("`koa` (`3.3.1` → `3.3.2`)", merged_changelog)


if __name__ == "__main__":
    unittest.main()
