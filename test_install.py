"""Offline smoke tests using a synthetic payload, without invoking the editor."""
import os
from pathlib import Path
import tempfile
import unittest
from install import install


class InstallTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.src = self.root / "build"
        for name in ("DesktopEditors.exe", "editors.exe", "editors_helper.exe",
                     "converter/x2t.exe", "DesktopEditors", "editors_helper", "converter/x2t",
                     "editors/sdkjs/local.js", "editors/web-apps/local.js"):
            target = self.src / name
            target.parent.mkdir(exist_ok=True, parents=True)
            target.touch()
        self.page = self.src / "index.html"
        self.page.write_text('<head></head><script>/* office-templates */</script>', encoding="utf8")

    def test_both_modes(self):
        for online in (False, True):
            dst = self.root / str(online)
            self.assertTrue(install(self.src, dst, online).is_file())
            html = (dst / "index.html").read_text("utf8")
            self.assertIn('content="online"' if online else 'content="offline"', html)
            self.assertEqual((dst / "online-templates.enabled").exists(), online)
            self.assertNotIn("<meta", self.page.read_text("utf8"))
            with self.assertRaises(ValueError):
                install(self.src, dst, not online)

    def test_reject_unpatched_build(self):
        self.page.write_text("<head></head>", encoding="utf8")
        with self.assertRaises(ValueError):
            install(self.src, self.root / "target", False)

    def test_reject_updater(self):
        (self.src / "updatesvc.exe").touch()
        with self.assertRaises(ValueError):
            install(self.src, self.root / "target", True)

    def test_missing_converter(self):
        file = self.src / ("converter/x2t.exe" if os.name == "nt" else "converter/x2t")
        file.unlink()
        with self.assertRaises(ValueError):
            install(self.src, self.root / "target", False)


if __name__ == "__main__":
    unittest.main()
