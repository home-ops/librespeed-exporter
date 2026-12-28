import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
from release_assets import required_assets, validate_assets

FAKE_GH = """#!/bin/sh
printf '%s\\n' "$*" >> "$GH_LOG"
case "$1 $2" in
"release view") exit "$GH_VIEW_STATUS" ;;
"release list") printf '%s\\n' "$GH_PREVIOUS" ;;
esac
"""


class ReleaseAssetsTest(unittest.TestCase):
    def test_every_asset_is_required(self):
        names = required_assets("v1.0.14")
        self.assertTrue(validate_assets(names, "v1.0.14"))
        for name in names:
            self.assertFalse(validate_assets(names - {name}, "v1.0.14"), name)

    def test_older_cli_source_archives_may_stay_attached(self):
        names = required_assets("v1.0.15") | required_assets("v1.0.14")
        self.assertTrue(validate_assets(names, "v1.0.15"))


class PublishReleaseTest(unittest.TestCase):
    def publish(self, tag, exists, previous=""):
        with tempfile.TemporaryDirectory() as tmp:
            gh = Path(tmp, "gh")
            gh.write_text(FAKE_GH)
            gh.chmod(gh.stat().st_mode | stat.S_IXUSR)
            log = Path(tmp, "log")
            env = {
                "PATH": f"{tmp}{os.pathsep}{os.environ['PATH']}",
                "GH_LOG": str(log),
                "GH_VIEW_STATUS": "0" if exists else "1",
                "GH_PREVIOUS": previous,
                "RELEASE_TAG": tag,
                "VERSION": "1.2.3",
                "IMAGE": "example.test/exporter",
                "IMAGE_TAG": "1.2.3-build",
                "DIGEST": "sha256:abc",
                "GITHUB_SHA": "f" * 40,
                "GITHUB_REPOSITORY": "example/exporter",
            }
            subprocess.run(["bash", str(SCRIPTS / "publish-release.sh"), "asset"], env=env, check=True)
            return log.read_text()

    def test_version_gets_its_own_latest_release(self):
        log = self.publish("v1.2.3", exists=False, previous="v1.2.2")
        self.assertIn("release create v1.2.3 --verify-tag --latest", log)
        self.assertIn("--generate-notes --notes-start-tag v1.2.2 asset", log)

    def test_first_version_has_no_start_tag(self):
        log = self.publish("v1.2.3", exists=False)
        self.assertIn("--generate-notes asset", log)
        self.assertNotIn("--notes-start-tag", log)

    def test_rerun_keeps_edited_version_notes(self):
        log = self.publish("v1.2.3", exists=True)
        self.assertIn("release upload v1.2.3 --clobber asset", log)
        self.assertNotIn("release create", log)
        self.assertNotIn("release edit", log)

    def test_first_daily_build_is_a_prerelease(self):
        log = self.publish("daily", exists=False)
        self.assertIn("release create daily --prerelease --latest=false", log)

    def test_later_daily_builds_reuse_one_release(self):
        log = self.publish("daily", exists=True)
        self.assertIn("git/refs/tags/daily -f sha=" + "f" * 40, log)
        self.assertIn("release upload daily --clobber asset", log)
        self.assertNotIn("release create", log)


if __name__ == "__main__":
    unittest.main()
