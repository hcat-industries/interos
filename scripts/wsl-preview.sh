#!/bin/bash
# usage: wsl-preview.sh NAME  -> writes screenshots/preview-NAME.jpg at 1024 px wide
D=/mnt/c/Users/gabzh/.config/freebuff-desktop/local-projects/7c2bf09b-26f1-4dd3-a394-af367ede9b6f/screenshots
python3 - "$D/$1.png" "$D/preview-$1.jpg" <<'EOF'
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB')
w, h = im.size
nw = 1024
nh = round(h * nw / w)
im.resize((nw, nh), Image.LANCZOS).save(sys.argv[2], quality=72, optimize=True)
print(sys.argv[2], nw, nh)
EOF
