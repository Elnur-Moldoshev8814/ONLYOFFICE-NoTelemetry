from pathlib import Path
import subprocess
import sys
from install import configure_page
from prepare import git, LOCK, HERE


root = Path(sys.argv[1]).resolve()
if len(sys.argv) == 2:
    for repo, subdir in [("desktop-apps", "common/loginpage"), ("core-fonts", "opensans")]:
        folder = root / repo
        folder.mkdir(parents=True)
        git(folder, "init", "-q")
        git(folder, "remote", "add", "origin", f"https://github.com/ONLYOFFICE/{repo}.git")
        git(folder, "sparse-checkout", "init", "--cone")
        git(folder, "sparse-checkout", "set", subdir)
        git(folder, "fetch", "--filter=blob:none", "--depth=1", "origin", LOCK[repo])
        git(folder, "checkout", "--detach", LOCK[repo])
    git(root / "desktop-apps", "apply", "--include=common/loginpage/*",
        str(HERE / "patches/desktop-apps.patch"))
    npm = "npm.cmd" if sys.platform == "win32" else "npm"
    for args in (["install", "--ignore-scripts", "--no-fund", "--no-audit"], ["run", "build"]):
        subprocess.run([npm, *args], cwd=root / "desktop-apps/common/loginpage", check=True)
import tempfile
page = (root / "desktop-apps/common/loginpage/deploy/index.html").read_text("utf8")
with tempfile.TemporaryDirectory() as tmp:
    for mode in ("off", "on"):
        (Path(tmp) / (mode + ".html")).write_text(configure_page(page, mode == "on"), encoding="utf8")
    subprocess.run(["node", str(HERE / "check-ui.cjs")], cwd=tmp, check=True)
