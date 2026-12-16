#!/bin/bash
echo "== log tail"
tail -c 500 /srv/interos-build/lb-build.log 2>/dev/null | tr '\r' '\n' | grep -v '^$' | tail -4
echo "== processes"
ps aux | grep -E 'apt-get|dpkg|lb |mksquashfs|xorriso|lhs' | grep -v grep | awk '{print $11, $12, $13}' | head -5
echo "== sizes"
du -sh /srv/interos-build/builder/build/chroot 2>/dev/null
ls -lh /srv/interos-build/builder/build/*.iso 2>/dev/null
ls -lh /srv/interos-build/builder/build/binary/*.iso 2>/dev/null
echo "== bg wrapper"
cat /tmp/codebuff-iso-status 2>/dev/null
