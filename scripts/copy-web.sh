#!/usr/bin/env bash
# Copy the game into Capacitor webDir (www/) for the app build.
# App-only changes (the game file itself is not edited):
#  1) window.APP276=1  -> release app: debug URL options (fresh/dev/god/auto/speed...) are ignored
#  2) Jua font from Google Fonts CDN -> local fonts/Jua-app.woff2 (offline, no CDN)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WWW="$ROOT/www"
SRC_HTML="$ROOT/test_v137_m2.html"
SRC_ASSETS="$ROOT/assets"
[[ -f "$SRC_HTML" ]] || { echo "Missing $SRC_HTML" >&2; exit 1; }
[[ -d "$SRC_ASSETS" ]] || { echo "Missing $SRC_ASSETS" >&2; exit 1; }
rm -rf "$WWW"; mkdir -p "$WWW"
cp -a "$SRC_ASSETS" "$WWW/assets"
for d in art art2 art6; do [[ -d "$ROOT/$d" ]] || { echo "Missing $ROOT/$d" >&2; exit 1; }; cp -a "$ROOT/$d" "$WWW/$d"; done  # 게임이 쓰는 그림 폴더 (전에는 빠져 있었음)
cp -a "$ROOT/fonts/Jua-app.woff2" "$WWW/assets/fonts/Jua-app.woff2"
cp -a "$ROOT/fonts/Jua-OFL.txt" "$WWW/assets/fonts/OFL-Jua.txt"
python3 - "$SRC_HTML" "$WWW/index.html" <<'PY'
import sys,re
s=open(sys.argv[1],encoding='utf-8').read()
def one(a,b):
    global s
    assert s.count(a)==1,(a[:80],s.count(a)); s=s.replace(a,b)
one('<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>','')
m=re.findall(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com/css2\?family=Jua[^"]*">',s); assert len(m)==1
one(m[0],'<style>@font-face{font-family:Jua;src:url(assets/fonts/Jua-app.woff2) format("woff2");font-display:swap}</style>')
i=s.index('<script'); s=s[:i]+'<script>window.APP276=1;</script>'+s[i:]
assert 'fonts.googleapis' not in s and 'fonts.gstatic' not in s
open(sys.argv[2],'w',encoding='utf-8').write(s)
PY
grep -q 'window.APP276=1' "$WWW/index.html"
echo "Copied game -> www/ (index.html $(wc -c < "$WWW/index.html") bytes + assets/, APP276 + local Jua)"
