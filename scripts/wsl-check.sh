#!/bin/bash
for t in qemu-system-x86_64 lb debootstrap xorriso convert magick sassc glib-compile-schemas gjs; do
  if command -v "$t" >/dev/null 2>&1; then echo "$t: ok ($(command -v $t))"; else echo "$t: MISSING"; fi
done
python3 -c "import PIL; print('PIL', PIL.__version__)" 2>&1 | tail -1
python3 -c "import gi; print('gi ok')" 2>&1 | tail -1
apt-get install -y -qq python3-pil imagemagick sassc glib-compile-schemas >/tmp/apt2.log 2>&1 && echo "apt2 ok" || tail -10 /tmp/apt2.log
python3 -c "import PIL; print('PIL now', PIL.__version__)" 2>&1 | tail -1
command -v convert && convert -version | head -1
