#!/bin/bash
EDGE="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
for f in "$@"; do
  dims=$(python -c "
import re,sys
s=open('$f.html',encoding='utf-8').read()
m=re.search(r'<svg[^>]*width=\"(\d+)\" height=\"(\d+)\"',s)
print(m.group(1)+','+m.group(2))")
  "$EDGE" --headless --disable-gpu --screenshot="D:/Users/15278/Desktop/test/.report//$f.png" --window-size=$dims --force-device-scale-factor=2 "file:///D:/Users/15278/Desktop/test/.report/$f.html" 2>/dev/null
done
ls -la *.png | awk '{print $5, $9}'
