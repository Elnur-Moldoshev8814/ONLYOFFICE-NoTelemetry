from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import sys
from unittest.mock import patch
from linux_runtime import check_linux


@unittest.skipUnless(sys.platform.startswith("linux"), "Linux only")
class RuntimeTests(unittest.TestCase):
    def test_runtime(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("DesktopEditors", "editors_helper", "converter/x2t"):
                target = root / name
                target.parent.mkdir(exist_ok=True)
                shutil.copy2(shutil.which("true") or sys.executable, target)
            if list(Path("/lib").glob("ld-musl-*.so.1")) and not Path("/lib64/ld-linux-x86-64.so.2").is_file():
                with self.assertRaisesRegex(ValueError, "glibc"):
                    check_linux(root)
            else:
                check_linux(root)
                with patch("linux_runtime.subprocess.run",
                           return_value=subprocess.CompletedProcess([], 0, "libMissing.so => not found", "")):
                    with self.assertRaisesRegex(ValueError, "libMissing"):
                        check_linux(root)
