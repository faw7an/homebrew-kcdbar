from __future__ import annotations

import hashlib
import tempfile
import unittest
from pathlib import Path

from generate_cask_table import generate
from update_cask import update_cask


class CaskAutomationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "Casks").mkdir()
        (self.root / "README.md").write_text(
            "# Test tap\n\n<!-- CASK_TABLE_START -->\n<!-- CASK_TABLE_END -->\n"
        )
        (self.root / "Casks" / "demo.rb").write_text(
            '''cask "demo" do
  version "1.0.0"
  on_arm do
    sha256 "old-arm"
    url "https://example.invalid/old-arm.dmg"
  end
  on_intel do
    sha256 "old-intel"
    url "https://example.invalid/old-intel.dmg"
  end
  name "Demo"
  desc "A demo application"
  homepage "https://example.invalid/demo"
  app "Demo.app"
end
'''
        )
        self.artifacts = self.root / "artifacts"
        self.artifacts.mkdir()
        (self.artifacts / "demo-arm64.dmg").write_bytes(b"arm artifact")
        (self.artifacts / "demo-intel.dmg").write_bytes(b"intel artifact")

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_updates_version_checksums_urls_and_generated_catalogue(self) -> None:
        published = update_cask(
            root=self.root,
            cask="demo",
            version="2.0.0",
            tap_repository="faw7an/homebrew-kcdbar",
            asset_map={"on_arm": "demo-arm64.dmg", "on_intel": "demo-intel.dmg"},
            artifacts_dir=self.artifacts,
            release_tag="brew-demo-2.0.0",
        )

        cask = (self.root / "Casks" / "demo.rb").read_text()
        readme = (self.root / "README.md").read_text()
        self.assertIn('version "2.0.0"', cask)
        self.assertIn(hashlib.sha256(b"arm artifact").hexdigest(), cask)
        self.assertIn(hashlib.sha256(b"intel artifact").hexdigest(), cask)
        self.assertIn(
            "https://github.com/faw7an/homebrew-kcdbar/releases/download/"
            "brew-demo-2.0.0/demo-arm64.dmg",
            cask,
        )
        self.assertIn("brew install --cask faw7an/kcdbar/demo", readme)
        self.assertEqual([p.name for p in published], ["demo-arm64.dmg", "demo-intel.dmg"])
        self.assertEqual((published[0]).read_bytes(), b"arm artifact")

    def test_catalogue_lists_every_cask_in_name_order(self) -> None:
        (self.root / "Casks" / "alpha.rb").write_text(
            'cask "alpha" do\n  desc "First app"\n  homepage "https://example.invalid/alpha"\nend\n'
        )
        generate(self.root, "faw7an/homebrew-kcdbar")
        readme = (self.root / "README.md").read_text()
        self.assertLess(readme.index("[`alpha`]"), readme.index("[`demo`]"))

    def test_rejects_missing_artifact_without_modifying_cask(self) -> None:
        before = (self.root / "Casks" / "demo.rb").read_text()
        with self.assertRaisesRegex(ValueError, "artifact not found"):
            update_cask(
                root=self.root,
                cask="demo",
                version="2.0.0",
                tap_repository="faw7an/homebrew-kcdbar",
                asset_map={"on_arm": "missing.dmg"},
                artifacts_dir=self.artifacts,
                release_tag="brew-demo-2.0.0",
            )
        self.assertEqual((self.root / "Casks" / "demo.rb").read_text(), before)


if __name__ == "__main__":
    unittest.main()
