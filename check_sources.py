"""Run after prepare.py. Check the edited paths and syntax without running upstream code."""
from pathlib import Path
import json
import subprocess
import sys
from prepare import prepare

root = Path(sys.argv[1]).resolve()
prepare(root, verify=True)


def require(test, reason):
    if not test:
        raise SystemExit(reason)


def source(name):
    return (root / name).read_text("utf-8")


sdk = "desktop-sdk/ChromiumBasedEditors/lib/src/"
ui = "desktop-apps/common/loginpage/src/"
for path in ("sdkjs/common/docscoapi.js", "sdkjs/common/editorscommon.js"):
    subprocess.run(["node", "--check", str(root / path)], check=True)
require("'type': 'clientLog'" not in source("sdkjs/common/docscoapi.js"), "log sender")
require("api.CoAuthoringApi.sendClientLog(" not in source("sdkjs/common/editorscommon.js"), "log bridge")
for file in (root / "web-apps/build").glob("*.json"):
    if file.name in {"documenteditor.json", "pdfeditor.json", "spreadsheeteditor.json",
                     "presentationeditor.json", "appforms.json", "visioeditor.json"}:
        require("common/Analytics" not in str(json.loads(file.read_text("utf-8"))), file.name)
require("CPluginsManager::DisableAI();" in source(sdk + "applicationmanager_p.h"), "AI setting")
require("onlyoffice-proxy" in source(sdk + "cefview.cpp") and
        "return RV_CANCEL;" in source(sdk + "cefview.cpp"), "network filter")
require("m_pInternal->DownloadFile()" not in source(
    "core/Common/Network/FileTransporter/src/FileTransporter_private.h"), "file transport")
for token in ("updatesvc.exe", "copy_marketplace_plugin", "copy_sdkjs_plugins",
              "onlyoffice.github.io", "loginpage/providers"):
    require(token not in source("build_tools/scripts/deploy_desktop.py"), token)
panel = source(ui + "routes/templates/index.jsx")
for token in ("<iframe", "fetch(", "https://", "http://"):
    require(token not in panel, token)
require('command("open:template", "external")' in panel, "catalog command")
for token in ('path: "/clouds', 'path: "/ai', 'initAiPanel();', 'initPortals();'):
    require(token not in source(ui + "app.jsx"), token)
pri = source("desktop-sdk/ChromiumBasedEditors/lib/ascdocumentscore.pri")
require("CONFIG += disable_addon_mode" in pri and "DEFINES += USE_ADDON_MODE" not in pri, "SDK add-on mode")
bootstrap = source("build_tools/make.py")
for token in ("URL_WEBAPPS_HELP", "DESKTOP_URL_UPDATES_", '"updmodule"'):
    require(token not in bootstrap, token)
native = source("desktop-apps/win-linux/src/cascapplicationmanagerwrapper.cpp")
start = native.index('pData->get_Param() == L"external"')
handler = native[start:native.index("return true;", start)]
require('QFile::exists(QCoreApplication::applicationDirPath() + "/online-templates.enabled")' in handler
        and 'QDesktopServices::openUrl(QUrl("https://templates.onlyoffice.com/"))' in handler,
        "native template opt-in")
backend = source("core/Common/Network/FileTransporter/src/FileTransporter_curl.cpp")
require("class COfflineTransport" in backend and "transport_external.h" not in backend
        and "curl_easy_perform" not in backend, "Linux transfer backend")
print("Source checks passed")
