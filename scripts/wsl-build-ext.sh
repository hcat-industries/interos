#!/bin/bash
cd /mnt/c/Users/gabzh/.config/freebuff-desktop/local-projects/7c2bf09b-26f1-4dd3-a394-af367ede9b6f/inter-dock || exit 1
echo "== compile schemas"
glib-compile-schemas --strict schemas/ && echo "schemas ok"
echo "== compile stylesheet"
sassc --omit-map-comment _stylesheet.scss stylesheet.css && echo "stylesheet ok ($(wc -l < stylesheet.css) lines)"
echo "== check pin helper settings"
chmod +x helpers/inter-dock-pin
GSETTINGS_SCHEMA_DIR=$PWD/schemas python3 helpers/inter-dock-pin --list && echo "helper list ok"
GSETTINGS_BACKEND=memory GSETTINGS_SCHEMA_DIR=$PWD/schemas python3 - <<'EOF'
import gi
gi.require_version('Gio', '2.0')
from gi.repository import Gio
src = Gio.SettingsSchemaSource.new_from_directory('schemas', None, False)
schema = src.lookup('org.gnome.shell.extensions.inter-dock', True)
s = Gio.Settings.new_full(schema, None, None)
print('pinned-files default:', s.get_strv('pinned-files'))
print('show-workspace-icon default:', s.get_boolean('show-workspace-icon'))
s.set_strv('pinned-files', ['file:///home/user/Documents/example.pdf'])
print('pinned-files set:', s.get_strv('pinned-files'))
EOF
