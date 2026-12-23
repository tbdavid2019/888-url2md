#!/usr/bin/env python3
"""Unit tests for Moli upstream release updater and install-moli.sh contract."""

from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import shutil
import struct
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
UPDATER_PATH = ROOT / "scripts/update-moli-release.py"


def load_updater():
    spec = importlib.util.spec_from_file_location("update_moli_release", UPDATER_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def make_elf_tarball(machine: int) -> tuple[bytes, str]:
    """Build a minimal 64-bit little-endian ELF tarball and return (bytes, sha256)."""
    elf = bytearray(64)
    elf[0:4] = b"\x7fELF"
    elf[4] = 2  # 64-bit
    elf[5] = 1  # little-endian
    struct.pack_into("<H", elf, 18, machine)
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        info = tarfile.TarInfo("moli-pkg/moli")
        info.size = len(elf)
        info.mode = 0o755
        tar.addfile(info, io.BytesIO(bytes(elf)))
    payload = buf.getvalue()
    return payload, hashlib.sha256(payload).hexdigest()


class UpdateMoliReleaseTest(unittest.TestCase):
    def setUp(self) -> None:
        self.updater = load_updater()

    def test_extract_old_checksums_supports_two_and_four_space_indents(self) -> None:
        installer = (ROOT / "scripts/install-moli.sh").read_text(encoding="utf-8")
        two_space = self.updater.extract_old_checksums(installer)
        self.assertEqual(set(two_space.keys()), {"amd64", "arm64"})
        for digest in two_space.values():
            self.assertRegex(digest, r"^[0-9a-f]{64}$")

        four_space = installer.replace("\n  ", "\n    ")
        self.assertEqual(self.updater.extract_old_checksums(four_space), two_space)

    def test_pinned_version_matches_repo_installer(self) -> None:
        installer = (ROOT / "scripts/install-moli.sh").read_text(encoding="utf-8")
        tag = self.updater.pinned_version(installer)
        self.assertRegex(tag, r"^v\d+\.\d+\.\d+$")

    def test_release_version_rejects_prerelease_and_draft(self) -> None:
        self.assertEqual(
            self.updater.release_version({"tag_name": "v1.2.3", "draft": False, "prerelease": False}),
            ("v1.2.3", (1, 2, 3)),
        )
        with self.assertRaises(ValueError):
            self.updater.release_version({"tag_name": "v1.2.3", "draft": False, "prerelease": True})
        with self.assertRaises(ValueError):
            self.updater.release_version({"tag_name": "v1.2.3-rc1", "draft": False, "prerelease": False})

    def test_main_updates_real_repo_file_formats_on_mocked_release(self) -> None:
        installer_src = (ROOT / "scripts/install-moli.sh").read_text(encoding="utf-8")
        current_tag = self.updater.pinned_version(installer_src)
        parts = [int(p) for p in current_tag[1:].split(".")]
        next_tag = f"v{parts[0]}.{parts[1]}.{parts[2] + 1}"

        amd64_tar, amd64_sha = make_elf_tarball(62)
        arm64_tar, arm64_sha = make_elf_tarball(183)
        release_json = json.dumps({
            "tag_name": next_tag,
            "draft": False,
            "prerelease": False,
            "assets": [
                {"name": "moli-x86_64-unknown-linux-gnu.tar.gz"},
                {"name": "moli-aarch64-unknown-linux-gnu.tar.gz"},
            ],
        }).encode("utf-8")

        def fake_request(url: str) -> bytes:
            if url == self.updater.API_URL:
                return release_json
            raise AssertionError(f"Unexpected request URL: {url}")

        class FakeResponse:
            def __init__(self, data: bytes) -> None:
                self._stream = io.BytesIO(data)
                self.headers = {"Content-Length": str(len(data))}

            def read(self, size: int = -1) -> bytes:
                return self._stream.read(size)

            def __enter__(self) -> "FakeResponse":
                return self

            def __exit__(self, *_args: object) -> None:
                return None

        def fake_urlopen(req, timeout=60):
            url = req.full_url
            if url.endswith("moli-x86_64-unknown-linux-gnu.tar.gz"):
                return FakeResponse(amd64_tar)
            if url.endswith("moli-aarch64-unknown-linux-gnu.tar.gz"):
                return FakeResponse(arm64_tar)
            raise AssertionError(f"Unexpected download URL: {url}")

        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            for rel in (
                "scripts/install-moli.sh",
                "package.json",
                "package-lock.json",
                "README.md",
                "docs/decisions/ADR-003-moli-chrome-fallback.md",
                "CHANGELOG.md",
            ):
                dest = tmp_root / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / rel, dest)

            with (
                mock.patch.object(self.updater, "INSTALLER", tmp_root / "scripts/install-moli.sh"),
                mock.patch.object(self.updater, "PACKAGE", tmp_root / "package.json"),
                mock.patch.object(self.updater, "LOCKFILE", tmp_root / "package-lock.json"),
                mock.patch.object(self.updater, "README", tmp_root / "README.md"),
                mock.patch.object(self.updater, "ADR", tmp_root / "docs/decisions/ADR-003-moli-chrome-fallback.md"),
                mock.patch.object(self.updater, "CHANGELOG", tmp_root / "CHANGELOG.md"),
                mock.patch.object(self.updater, "request", side_effect=fake_request),
                mock.patch.object(self.updater, "urlopen", side_effect=fake_urlopen),
                mock.patch.object(self.updater.platform, "system", return_value="Darwin"),
                mock.patch.dict(self.updater.os.environ, {}, clear=False),
            ):
                self.updater.os.environ.pop("MOLI_BASELINE_PIN", None)
                self.updater.main()

            updated_installer = (tmp_root / "scripts/install-moli.sh").read_text(encoding="utf-8")
            self.assertIn(f"/download/{next_tag}/", updated_installer)
            self.assertEqual(
                self.updater.extract_old_checksums(updated_installer),
                {"amd64": amd64_sha, "arm64": arm64_sha},
            )
            updated_readme = (tmp_root / "README.md").read_text(encoding="utf-8")
            self.assertEqual(updated_readme.count(f"Moli {next_tag}"), 2)
            updated_adr = (tmp_root / "docs/decisions/ADR-003-moli-chrome-fallback.md").read_text(encoding="utf-8")
            self.assertIn(f"Docker bundles Moli {next_tag}", updated_adr)
            self.assertIn(f"https://github.com/lexmount/moli/tree/{next_tag}", updated_adr)
            updated_pkg = json.loads((tmp_root / "package.json").read_text(encoding="utf-8"))
            self.assertNotEqual(updated_pkg["version"], json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["version"])


if __name__ == "__main__":
    unittest.main()
