#!/bin/bash
set -u
cd ~/workspace/endorphin
export WINEPREFIX=~/workspace/endorphin/wineprefix
export WINEDLLOVERRIDES="mscoree,mshtml="
export WINEDEBUG=-all
WINE=~/workspace/endorphin/tools/wine-12.0-rc2-amd64-wow64/bin/wine
Xvfb :99 -screen 0 1280x900x24 > logs/xvfb.log 2>&1 &
XVFB_PID=$!
sleep 2
export DISPLAY=:99
# first boot of prefix
timeout 60 $WINE wineboot --init > logs/wineboot.log 2>&1
echo "wineboot exit=$?"
cd ~/workspace/endorphin/extracted/app/bin
$WINE endorphin.exe > ~/workspace/endorphin/logs/endorphin-run.log 2>&1 &
WINE_PID=$!
sleep 25
ffmpeg -y -f x11grab -video_size 1280x900 -i :99 -frames:v 1 ~/workspace/endorphin/endorphin-first-run.png > ~/workspace/endorphin/logs/screenshot.log 2>&1
echo "screenshot exit=$?"
ps aux | grep -i endorphin | grep -v grep | head -5
kill $WINE_PID 2>/dev/null
sleep 2
~/workspace/endorphin/tools/wine-12.0-rc2-amd64-wow64/bin/wineserver -k 2>/dev/null
kill $XVFB_PID 2>/dev/null
ls -l ~/workspace/endorphin/endorphin-first-run.png
