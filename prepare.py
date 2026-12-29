"""Fetch exact public ONLYOFFICE component revisions and apply the offline changes."""
import argparse
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
LOCK = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))


def git(folder, *args, check=True):
    return subprocess.run(["git", "-c", "core.autocrlf=false", "-c", "core.longpaths=true",
                           "-C", str(folder), *args], check=check, capture_output=not check)


def prepare(root, verify=False):
    root.mkdir(parents=True, exist_ok=True)
    for repo, rev in LOCK.items():
        target = root / repo
        if not target.exists() and not verify:
            target.mkdir()
            git(target, "init", "-q")
            git(target, "remote", "add", "origin", f"https://github.com/ONLYOFFICE/{repo}.git")
        if not (target / ".git").exists():
            raise SystemExit(f"Missing checkout: {target}")
        commit = git(target, "rev-parse", "--verify", "HEAD", check=False)
        if commit.returncode and not verify:
            git(target, "fetch", "--depth=1", "origin", rev)
            git(target, "checkout", "--detach", rev)
            commit = git(target, "rev-parse", "HEAD", check=False)
        if commit.stdout.decode().strip() != rev:
            raise SystemExit(f"Unexpected revision for {repo}. Use a new source directory.")
        patch = HERE / "patches" / (repo + ".patch")
        if patch.is_file():
            reverse = git(target, "apply", "--reverse", "--check", str(patch), check=False)
            if reverse.returncode:
                if verify:
                    raise SystemExit(f"Changes missing or inconsistent: {repo}")
                git(target, "apply", "--check", str(patch))
                git(target, "apply", str(patch))
            git(target, "apply", "--reverse", "--check", str(patch))
        print(repo, rev[:12], "OK", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    prepare(args.directory.resolve(), args.verify)
