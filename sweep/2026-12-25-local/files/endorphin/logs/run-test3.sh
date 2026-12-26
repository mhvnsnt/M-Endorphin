#!/bin/bash
set -u
export WINEPREFIX=~/workspace/endorphin/wineprefix
export WINEDLLOVERRIDES="mscoree,mshtml="
export WINEDEBUG=err+all
WINE=~/workspace/endorphin/tools/wine-12.0-rc2-amd64-wow64/bin/wine
Xvfb :97 -screen 0 1280x900x24 -ac -nolisten tcp > ~/workspace/endorphin/logs/xvfb3.log 2>&1 &
XVFB_PID=$!
sleep 2
export DISPLAY=:97
cd ~/workspace/endorphin/extracted/app/bin
timeout 45 $WINE ./endorphin.exe > ~/workspace/endorphin/logs/endorphin-run3.log 2>&1 &
sleep 35
ffmpeg -y -f x11grab -video_size 1280x900 -i :97 -frames:v 1 ~/workspace/endorphin/endorphin-first-run.png > ~/workspace/endorphin/logs/screenshot3.log 2>&1
echo "screenshot exit=$?"
~/workspace/endorphin/tools/wine-12.0-rc2-amd64-wow64/bin/wineserver -k 2>/dev/null
sleep 2
kill $XVFB_PID 2>/dev/null
ls -l ~/workspace/endorphin/endorphin-first-run.png
