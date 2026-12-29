#!/bin/sh
set -eu
root=$(cd "$1" && pwd)
src="$root/Common/Network/FileTransporter/src"
gfx="$root/DesktopEditor/graphics"
g++ -std=c++17 -pthread -O1 -DLINUX -D_LINUX -D__LINUX__ -DUSE_EXTERNAL_TRANSPORT \
    -I"$src" "$src/FileTransporter_curl.cpp" "$gfx/BaseThread.cpp" \
    "$gfx/TemporaryCS.cpp" "$gfx/BaseThreadMonitor.cpp" \
    "$(dirname "$0")/transport.cpp" -o "$2"
