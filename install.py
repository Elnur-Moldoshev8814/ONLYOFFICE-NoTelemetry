"""Install a compiled Desktop Editors tree into a new directory without replacing another copy."""
import argparse
import os
from pathlib import Path
import shutil
import tempfile


def configure_page(html, online):
    if html.count("<head>") != 1 or "office-templates" not in html:
        raise ValueError("Missing template control. Rebuild the patched start page.")
    mode = "online" if online else "offline"
    tag = f'<meta name="office-templates" content="{mode}">'
    return html.replace("<head>", "<head>\n    " + tag, 1)


def omit(path):
    """Allow local VLC playback without discovery, tracking, URL or capture modules."""
    parts = path.parts
    if parts[:1] == ("bearer",):
        return True
    if parts[:1] == ("plugins",):
        parts = parts[1:]
    elif parts[:2] == ("vlc", "plugins"):
        parts = parts[2:]
    else:
        return False
    if not parts:
        return False
    if parts[0] in {"plugins.dat", "services_discovery", "access_output", "stream_out",
                    "logger", "keystore", "lua", "meta_engine", "control", "misc",
                    "stream_extractor", "renderer_discovery"}:
        return True
    if len(parts) < 2:
        return False
    module = parts[-1].split("_plugin.")[0]
    if parts[0] == "access":
        return module not in {"libfilesystem", "libaccess_imem", "libattachment", "libimem",
                              "libaccess_concat", "libidummy", "libtimecode"}
    return module in {"libadaptive", "libhds", "liblive555", "liblua", "libpodcast",
                      "libaudioscrobbler", "libnetsync", "libfingerprinter", "libchromecast"}


def validate(source):
    windows = os.name == "nt"
    suffix = ".exe" if windows else ""
    required = [name + suffix for name in ("DesktopEditors", "editors_helper", "converter/x2t")]
    if windows:
        required.extend(["editors.exe", "ascdocumentscore.dll", "libcef.dll", "platforms/qwindows.dll",
                         "Qt5Core.dll", "Qt5Widgets.dll", "Qt5Gui.dll", "Qt5PrintSupport.dll",
                         "Qt5Network.dll", "Qt5Svg.dll", "Qt5OpenGL.dll"])
    required.extend(["converter/DoctRenderer.config", "editors/web-apps/vendor/xregexp/xregexp-all-min.js",
                     "editors/sdkjs/common/Native/native.js", "editors/sdkjs/common/Native/jquery_native.js"])
    required.extend(f"editors/sdkjs/{kind}/sdk-all.js" for kind in ("word", "slide", "cell"))
    required.extend(f"editors/web-apps/apps/{kind}editor/main/code.js"
                    for kind in ("document", "spreadsheet", "presentation"))
    for file in required + ["index.html"]:
        if not (source / file).is_file() or not (source / file).stat().st_size:
            raise ValueError(f"Missing {file}. Provide a compiled Desktop Editors folder.")
    for subdir in ["editors/sdkjs", "editors/web-apps"]:
        if not (source / subdir).is_dir() or not any((source / subdir).rglob("*.js")):
            raise ValueError(f"Missing {subdir}")
    for pattern in ["updatesvc.exe", "addon.html", "providers/**/config.json",
                    "editors/sdkjs-plugins/**/config.json", "online-templates.enabled"]:
        if any(source.glob(pattern)):
            raise ValueError(f"Unexpected component {pattern}. Use a clean build.")
    html = (source / "index.html").read_text("utf-8")
    if '<meta name="office-templates"' in html:
        raise ValueError("Use the original build without a preset catalog mode.")
    configure_page(html, False)
    return html


def install(source, destination, online):
    source = source.resolve(strict=True)
    destination = destination.resolve()
    if destination.exists() or destination.is_relative_to(source):
        raise ValueError("Choose a new directory outside the source tree.")
    windows = os.name == "nt"
    page = configure_page(validate(source), online)
    if not windows:
        from linux_runtime import check_linux
        check_linux(source)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        root = Path(tmp) / "office"
        def skip(directory, names):
            base = Path(directory).relative_to(source)
            return [name for name in names if omit(base / name)]
        shutil.copytree(source, root, symlinks=True, ignore=skip)
        if (root / "index.html").is_symlink():
            raise ValueError("Invalid start page")
        (root / "index.html").write_text(page, encoding="utf-8")
        if online:
            (root / "online-templates.enabled").touch(exist_ok=False)
        if not windows:
            launcher = root / "start-offline.sh"
            with launcher.open("x", encoding="utf-8") as f:
                f.write('#!/bin/sh\ncd "$(dirname "$0")" || exit 1\n'
                        'export LD_LIBRARY_PATH="$PWD"\nexec ./DesktopEditors "$@"\n')
            launcher.chmod(0o755)
        root.rename(destination)
    return destination / ("DesktopEditors.exe" if windows else "start-offline.sh")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--templates", choices=["on", "off"])
    args = parser.parse_args()
    mode = args.templates
    if mode is None:
        print("Online templates open in your browser only after a click.")
        print("Р С›Р Р…Р В»Р В°Р в„–Р Р…-РЎв‚¬Р В°Р В±Р В»Р С•Р Р…РЎвЂ№ Р С•РЎвЂљР С”РЎР‚РЎвЂ№Р Р†Р В°РЎР‹РЎвЂљРЎРѓРЎРЏ Р Р† Р В±РЎР‚Р В°РЎС“Р В·Р ВµРЎР‚Р Вµ РЎвЂљР С•Р В»РЎРЉР С”Р С• Р С—Р С• Р Р…Р В°Р В¶Р В°РЎвЂљР С‘РЎР‹.")
        mode = "on" if input("Enable / Р вЂ™Р С”Р В»РЎР‹РЎвЂЎР С‘РЎвЂљРЎРЉ? [y/N] ").strip().lower() in {"y", "yes", "Р Т‘", "Р Т‘Р В°"} else "off"
    print(install(args.source, args.destination, mode == "on"))
