"""Compile from pinned, modified sources. Requires the platform toolchain."""
import argparse
import os
import shutil
from pathlib import Path
import subprocess
import sys
from prepare import prepare
from install import configure_page

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("directory", type=Path)
ap.add_argument("--qt", type=Path, help="Qt directory containing msvc2019_64")
ap.add_argument("--vc", type=Path, help="Directory containing vcvarsall.bat")
opts = ap.parse_args()
root = opts.directory.resolve()
tools = root / "build_tools"
win = sys.platform == "win32"
os.environ.update(DEPOT_TOOLS_METRICS="0", DEPOT_TOOLS_WIN_TOOLCHAIN="0",
                  STORYBOOK_DISABLE_TELEMETRY="1", npm_config_audit="false")
if win:
    for tool in ("cl.exe", "perl.exe", "py.exe"):
        if not shutil.which(tool):
            ap.error(f"Missing {tool} on PATH")
    os.environ["PY_PYTHON3"] = f"{sys.version_info.major}.{sys.version_info.minor}"
    subprocess.run(["py", "-3", "-V"], check=True)
    if not opts.qt or not opts.vc:
        ap.error("Specify --qt and --vc from a Developer PowerShell")
    qt, vc = opts.qt.resolve(), opts.vc.resolve()
    for f in (qt / "msvc2019_64/bin/qmake.exe", vc / "vcvarsall.bat"):
        if not f.is_file():
            ap.error(f"Missing {f}")
elif not sys.platform.startswith("linux"):
    ap.error("Only Windows and Linux x64 are targeted")

prepare(root)
subprocess.run([sys.executable, str(Path(__file__).with_name("check_sources.py")), str(root)], check=True)
if win:
    subprocess.run([sys.executable, "configure.py", "--module", "desktop", "--update", "0",
                    "--platform", "win_64", "--vs-version", "2019",
                    "--vs-path", vc.as_posix(), "--qt-dir", qt.as_posix()], cwd=tools, check=True)
    subprocess.run([sys.executable, "make.py"], cwd=tools, check=True)
else:
    # The upstream automation installs dependencies and downloads its own Qt and sysroot.
    # --update=0 must follow its defaults to keep the patched sources.
    subprocess.run([sys.executable, "automate.py", "desktop", "--update=0", "--branch=master"],
                   cwd=tools / "tools/linux", check=True)
dist = tools / "out" / ("win_64/onlyoffice/DesktopEditors" if win else "linux_64/onlyoffice/desktopeditors")
configure_page((dist / "index.html").read_text("utf-8"), False)
print("Build output:", dist)

