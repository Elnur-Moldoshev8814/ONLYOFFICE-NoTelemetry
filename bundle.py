"""Bundle a clean compiled desktop distribution and its offline installer."""
from pathlib import Path
import argparse
import os
import tarfile
import zipfile

from install import omit, validate

HERE = Path(__file__).resolve().parent


def bundle(folder, out, setup=None):
    folder = folder.resolve(strict=True)
    out = out.resolve()
    if out.is_relative_to(folder):
        raise ValueError("Choose a destination outside the compiled tree")
    validate(folder)
    files = [(HERE / name, name) for name in
             ("install.py", "setup.py", "linux_runtime.py", "LICENSE", "README.md", "UPSTREAM.md", "sources.json")]
    if setup:
        if os.name != "nt" or not setup.is_file():
            raise ValueError("A Windows setup executable is required.")
        files.append((setup, "Install.exe"))
    files.append((folder, "editor"))
    for name in ("patches", "notices", "prepare.py", "check_sources.py", "build.py", "verify_patches.py",
                 "smoke.py", "bundle.py", "test_install.py", "test_runtime.py"):
        files.append((HERE / name, "source/" + name))
    for name in ("install.py", "setup.py", "linux_runtime.py", "sources.json", "README.md",
                 "UPSTREAM.md", "LICENSE"):
        files.append((HERE / name, "source/" + name))
    windows = os.name == "nt"
    archive = out / ("OfficeLocal-windows-x64.zip" if windows else "OfficeLocal-linux-x64.tar.gz")
    out.mkdir(parents=True, exist_ok=True)
    if archive.exists():
        raise FileExistsError(archive)
    for path in folder.rglob("*"):
        if path.is_symlink() and (windows or path.readlink().is_absolute() or
                                  not path.resolve(strict=True).is_relative_to(folder)):
            raise ValueError(f"Unsupported link: {path}")
    temp = archive.with_suffix(archive.suffix + ".part")
    with temp.open("xb") as stream:
        if windows:
            with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED, compresslevel=3) as z:
                for path, name in files:
                    z.write(path, name)
                    if path.is_dir():
                        for child in path.rglob("*"):
                            if not omit(child.relative_to(path)):
                                z.write(child, Path(name) / child.relative_to(path))
        else:
            with tarfile.open(fileobj=stream, mode="w:gz", compresslevel=3) as tar:
                for path, name in files:
                    def filter_entry(info):
                        item = Path(info.name)
                        if item.parts[0] == "editor" and omit(item.relative_to("editor")):
                            return None
                        return info
                    tar.add(path, arcname=name, filter=filter_entry)
    temp.rename(archive)
    return archive


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiled", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--setup", type=Path)
    args = parser.parse_args()
    print(bundle(args.compiled, args.output, args.setup))
