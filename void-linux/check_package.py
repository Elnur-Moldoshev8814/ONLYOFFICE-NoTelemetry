"""Container-only packaging test. No synthetic archive is distributed."""
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from test_install import InstallTests

fixture = InstallTests()
try:
    fixture.setUp()
    for name in ("DesktopEditors", "editors_helper", "converter/x2t"):
        shutil.copy2("/tmp/check-transfer", fixture.src / name)
    for mode in ("off", "on"):
        repo = fixture.root / mode
        subprocess.run([sys.executable, "void-linux/package.py", str(fixture.src),
                        str(repo), "--templates", mode], check=True)
        subprocess.run(["xbps-install", "-y", "--repository=" + str(repo),
                        "office-local"], check=True)
        subprocess.run(["office-local"], check=True, timeout=20)
        marker = Path("/usr/lib/office-local/online-templates.enabled")
        assert marker.exists() == (mode == "on")
        subprocess.run(["xbps-remove", "-y", "office-local"], check=True)
        assert not marker.exists() and not Path("/usr/bin/office-local").exists()
finally:
    fixture.doCleanups()
