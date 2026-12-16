#!/bin/bash
export DEBIAN_FRONTEND=noninteractive
apt-get install -y -qq sassc gjs >/tmp/apt3.log 2>&1 && echo "apt3 ok" || tail -10 /tmp/apt3.log
command -v sassc gjs
python3 - <<'EOF'
import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gtk, Adw
print('GTK', Gtk.get_major_version(), Gtk.get_minor_version(), Gtk.get_micro_version())
print('Adw', Adw.get_major_version(), Adw.get_minor_version(), Adw.get_micro_version())
p = Gtk.CssProvider()
try:
    p.load_from_data(b'.a { color: red; }')
    print('load_from_data(bytes) ok')
except Exception as e:
    print('load_from_data(bytes) failed:', e)
EOF
