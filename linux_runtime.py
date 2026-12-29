"""Check the runtime required by a trusted Linux x86-64 build before copying it."""
import os
from pathlib import Path
import platform
import shutil
import subprocess


def check_linux(folder):
    if platform.machine() != "x86_64":
        raise ValueError("This package requires Linux x86_64.")
    if not Path("/lib64/ld-linux-x86-64.so.2").is_file() and not Path("/lib/ld-linux-x86-64.so.2").is_file():
        raise ValueError("This editor needs glibc. On Void musl use a Void glibc environment.")
    if not shutil.which("ldd"):
        raise ValueError("Install ldd to check shared libraries.")
    targets = [folder / x for x in ("DesktopEditors", "editors_helper", "converter/x2t")]
    targets.extend(folder.glob("**/libqxcb.so"))
    targets.extend(folder.glob("libcef.so"))
    failures = []
    for path in targets:
        if path in targets[:3] and not os.access(path, os.X_OK):
            failures.append(f"{path.name} missing execute permission")
            continue
        env = dict(os.environ, LC_ALL="C", LD_LIBRARY_PATH=os.pathsep.join(map(str, (path.parent, folder))))
        result = subprocess.run(["ldd", str(path)], capture_output=True, text=True, env=env)
        output = (result.stdout + result.stderr).strip()
        missing = [line.strip() for line in output.splitlines() if "not found" in line]
        if result.returncode or missing:
            failures.append(path.name + " — " + (", ".join(missing) or output))
    if failures:
        raise ValueError("Missing Linux dependencies\n" + "\n".join(failures))
