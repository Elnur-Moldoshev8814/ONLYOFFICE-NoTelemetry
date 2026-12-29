"""Create a local Void glibc XBPS repository from a trusted compiled Linux tree."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from install import install


def package(source, output, online):
    arch = subprocess.check_output(["xbps-uhelper", "arch"], text=True).strip()
    if arch != "x86_64":
        raise SystemExit("The desktop payload requires Void x86_64 glibc.")
    output = output.resolve()
    if output.is_relative_to(source.resolve()) or output.exists():
        raise ValueError("Choose a new repository directory outside the input.")
    output.parent.mkdir(parents=True, exist_ok=True)
    pkg = "office-local-10.0.0_1"
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        root = Path(tmp) / "root"
        repo = Path(tmp) / "repo"
        repo.mkdir()
        app = root / "usr/lib/office-local"
        install(source, app, online)
        cmd = root / "usr/bin/office-local"
        cmd.parent.mkdir(parents=True)
        cmd.write_text('#!/bin/sh\nexec /usr/lib/office-local/start-offline.sh "$@"\n')
        cmd.chmod(0o755)
        entry = root / "usr/share/applications/office-local.desktop"
        entry.parent.mkdir(parents=True)
        entry.write_text("[Desktop Entry]\nType=Application\nName=Office Local\n"
                         "Exec=office-local %F\nTerminal=false\nCategories=Office;\n")
        docs = root / "usr/share/doc/office-local"
        docs.mkdir(parents=True)
        for name in ("LICENSE", "README.md", "UPSTREAM.md", "sources.json"):
            shutil.copy2(HERE.parent / name, docs)
        shutil.copytree(HERE.parent / "notices", docs / "notices")
        desc = "Local desktop editors" + (" with browser catalog" if online else " offline")
        subprocess.run(["xbps-create", "-A", arch, "-n", pkg, "-s", desc,
                        "-l", "AGPL-3.0-only", "-D", "glibc>=0", str(root)],
                       cwd=repo, check=True)
        archive = next(repo.glob("*.xbps"))
        subprocess.run(["xbps-rindex", "-a", archive.name], cwd=repo, check=True)
        repo.rename(output)
        return output / archive.name


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--templates", choices=("off", "on"), default="off")
    opts = parser.parse_args()
    print(package(opts.source, opts.output, opts.templates == "on"))
