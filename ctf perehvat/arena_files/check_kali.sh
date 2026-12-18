#!/usr/bin/env bash
set -u
cd -- "$(dirname -- "$0")"
fail=0
for app in python3 sha256sum; do
 if command -v "$app" >/dev/null 2>&1; then printf '[OK] %s\n' "$app"; else printf '[НУЖЕН] %s\n' "$app"; fail=1; fi
done
if command -v python3 >/dev/null 2>&1; then
 if python3 -c 'from PIL import Image, ImageChops' >/dev/null 2>&1; then echo '[OK] Pillow'; else echo '[НУЖЕН] Pillow: преподавателю заранее установить python3-pil'; fail=1; fi
fi
for app in exiftool file unzip; do
 if command -v "$app" >/dev/null 2>&1; then printf '[OK, необязательный] %s\n' "$app"; else printf '[АЛЬТЕРНАТИВА] %s — можно использовать tools.py\n' "$app"; fi
done
[ "$fail" -eq 0 ] && echo 'Среда готова. Откройте игру в браузере.'
exit "$fail"
