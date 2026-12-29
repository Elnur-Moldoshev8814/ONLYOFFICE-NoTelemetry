"""Quick CI check: fetch just the changed originals from their pinned revisions."""
import concurrent.futures
import json
from pathlib import Path
import re
import subprocess
import tempfile
import urllib.request

root = Path(__file__).resolve().parent
sources = json.loads((root / "sources.json").read_text("utf8"))


def fetch(data):
    repo, target, name = data
    if Path(name).anchor or ".." in Path(name).parts:
        raise ValueError(name)
    file = target / name
    if not file.is_relative_to(target):
        raise ValueError(name)
    file.parent.mkdir(parents=True, exist_ok=True)
    url = f"https://raw.githubusercontent.com/ONLYOFFICE/{repo}/{sources[repo]}/{name}"
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=45) as stream:
                file.write_bytes(stream.read())
            return
        except OSError:
            if attempt == 2:
                raise


with tempfile.TemporaryDirectory() as tmp:
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        for patch in sorted((root / "patches").glob("*.patch")):
            repo = patch.stem
            folder = Path(tmp) / repo
            folder.mkdir()
            paths = re.findall(r"^--- a/(.+)$", patch.read_text("utf8"), re.M)
            if not paths:
                raise ValueError(repo)
            list(pool.map(fetch, ((repo, folder, path) for path in paths)))
            subprocess.run(["git", "apply", "--check", str(patch)], cwd=folder, check=True)
            print(repo, len(paths), "OK")
