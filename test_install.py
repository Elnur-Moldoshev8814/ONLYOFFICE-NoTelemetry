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
                     "ascdocumentscore.dll", "libcef.dll", "platforms/qwindows.dll",
                     "Qt5Core.dll", "Qt5Widgets.dll", "Qt5Gui.dll", "Qt5PrintSupport.dll",
                     "Qt5Network.dll", "Qt5Svg.dll", "Qt5OpenGL.dll", "converter/DoctRenderer.config",
                     "editors/sdkjs/common/Native/native.js", "editors/sdkjs/common/Native/jquery_native.js",
                     "editors/sdkjs/word/sdk-all.js", "editors/sdkjs/slide/sdk-all.js", "editors/sdkjs/cell/sdk-all.js",
                     "editors/web-apps/apps/documenteditor/main/code.js",
                     "editors/web-apps/apps/spreadsheeteditor/main/code.js",
                     "editors/web-apps/apps/presentationeditor/main/code.js",
                     "editors/web-apps/vendor/xregexp/xregexp-all-min.js"):
            target = self.src / name
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_bytes(b"mock")
        from unittest.mock import patch
        self.runtime = patch("linux_runtime.check_linux")
        self.runtime.start()
        self.addCleanup(self.runtime.stop)
        for module in ("plugins/access/libhttp_plugin.dll", "plugins/access/libfilesystem_plugin.dll",
                       "plugins/misc/libaudioscrobbler_plugin.dll", "vlc/plugins/access/libftp_plugin.so",
                       "vlc/plugins/services_discovery/libupnp_plugin.so", "plugins/plugins.dat"):
            (self.src / module).parent.mkdir(exist_ok=True, parents=True)
            (self.src / module).touch()
        self.page = self.src / "index.html"
        self.page.write_text('<head></head><script>/* office-templates */</script>', encoding="utf8")

    @unittest.skipUnless(os.name == "nt", "Separate native Linux runtime tests")
    def test_cli_templates(self):
        import subprocess
        import sys
        for answer, selected in (("ДА", True), ("д", True), ("нет", False), ("", False)):
            destination = self.root / ("answer-" + answer)
            output = subprocess.run(
                [sys.executable, "-X", "utf8", str(Path(__file__).with_name("install.py")),
                 str(self.src), str(destination)],
                input=answer + "\n", capture_output=True, encoding="utf-8", check=True)
            self.assertIn("Включить?", output.stdout)
            self.assertEqual((destination / "online-templates.enabled").exists(), selected)

    def test_archive(self):
        from bundle import bundle
        import tarfile
        import zipfile
        artifact = bundle(self.src, self.root)
        with (zipfile.ZipFile(artifact) if os.name == "nt" else tarfile.open(artifact)) as archive:
            names = archive.namelist() if os.name == "nt" else archive.getnames()
            self.assertTrue({"setup.py", "install.py", "editor/index.html"}.issubset(names))
            self.assertNotIn("editor/online-templates.enabled", names)
            self.assertIn("editor/plugins/access/libfilesystem_plugin.dll", names)
            self.assertFalse(any("plugin" in n and "." in n and "filesystem" not in n for n in names))
        with self.assertRaises(FileExistsError):
            bundle(self.src, self.root)

    def test_both_modes(self):
        for online in (False, True):
            dst = self.root / str(online)
            self.assertTrue(install(self.src, dst, online).is_file())
            html = (dst / "index.html").read_text("utf8")
            self.assertIn('content="online"' if online else 'content="offline"', html)
            self.assertEqual((dst / "online-templates.enabled").exists(), online)
            self.assertTrue((dst / "plugins/access/libfilesystem_plugin.dll").exists())
            self.assertFalse((dst / "plugins/misc/libaudioscrobbler_plugin.dll").exists())
            self.assertFalse((dst / "vlc/plugins/access/libftp_plugin.so").exists())
            self.assertNotIn("<meta", self.page.read_text("utf8"))
            with self.assertRaises(ValueError):
                install(self.src, dst, not online)

    def test_reject_embedded_plugin(self):
        config = self.src / "editors/sdkjs-plugins/store/ai/config.json"
        config.parent.mkdir(parents=True)
        config.touch()
        with self.assertRaises(ValueError):
            install(self.src, self.root / "dst", False)

    def test_reject_empty_assets(self):
        (self.src / "editors/web-apps/vendor/xregexp/xregexp-all-min.js").write_bytes(b"")
        with self.assertRaises(ValueError):
            install(self.src, self.root / "dst", True)

    def test_reject_preset_mode(self):
        self.page.write_text('<head><meta name="office-templates" content="online"></head>', encoding="utf8")
        with self.assertRaises(ValueError):
            install(self.src, self.root / "dst", False)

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
