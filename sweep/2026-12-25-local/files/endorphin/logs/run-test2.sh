#!/bin/bash
set -u
cd ~/workspace/endorphin
export WINEPREFIX=~/workspace/endorphin/wineprefix
export WINEDLLOVERRIDES="mscoree,mshtml="
export WINEDEBUG=-all
WINE=~/workspace/endorphin/tools/wine-12.0-rc2-amd64-wow64/bin/wine
Xvfb :97 -screen 0 1280x900x24 -ac -nolisten tcp > logs/xvfb2.log 2>&1 &
XVFB_PID=$!
sleep 2
export DISPLAY=:97
timeout 90 $WINE wineboot --init > logs/wineboot2.log 2>&1
echo "wineboot exit=$?"
cd ~/workspace/endorphin/extracted/app/bin
$WINE endorphin.exe > ~/workspace/endorphin/logs/endorphin-run2.log 2>&1 &
sleep 30
ffmpeg -y -f x11grab -video_size 1280x900 -i :97 -frames:v 1 ~/workspace/endorphin/endorphin-first-run.png > ~/workspace/endorphin/logs/screenshot2.log 2>&1
echo "screenshot exit=$?"
ls -l ~/workspace/endorphin/endorphin-first-run.png 2>/dev/null
~/workspace/endorphin/tools/wine-12.0-rc2-amd64-wow64/bin/wineserver -k 2>/dev/null
sleep 2
kill $XVFB_PID 2>/dev/null
