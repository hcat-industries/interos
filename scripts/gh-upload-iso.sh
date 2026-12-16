#!/bin/bash
# Upload the ISO in dist/ as a GitHub release asset.
# Usage: gh-upload-iso.sh <release_id> <iso_file>
set -e
RELEASE_ID="$1"
ISO="$2"
NAME="$(basename "$ISO")"
TOKEN=$(printf 'protocol=https\nhost=github.com\n\n' | git credential fill | sed -n 's/^password=//p')
if [ -z "$TOKEN" ]; then echo "no GitHub token"; exit 1; fi
echo "uploading $NAME to release $RELEASE_ID ..."
curl -sS --fail-with-body -X POST \
  -H "Authorization: Bearer $TOKEN" \
  -H "Accept: application/vnd.github+json" \
  -H "Content-Type: application/x-iso9660-image" \
  --data-binary @"$ISO" \
  "https://uploads.github.com/repos/hcat-industries/interos/releases/${RELEASE_ID}/assets?name=${NAME}" \
  -o upload-result.json -w "http=%{http_code} time=%{time_total}s size=%{size_upload}\n"
python3 -c "import json;d=json.load(open('upload-result.json'));print('asset id',d.get('id'),'name',d.get('name'),'size',d.get('size'),'url',d.get('browser_download_url'),'state',d.get('state'))" 2>/dev/null || cat upload-result.json
