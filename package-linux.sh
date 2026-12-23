#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
chmod 755 "$stage"
base="$stage/usr/share/atlas-beta"
mkdir -p "$stage/DEBIAN" "$stage/usr/bin" "$stage/usr/share/applications" "$stage/usr/share/doc/atlas-beta" "$base" dist
cat > "$stage/DEBIAN/control" <<'END'
Package: atlas-beta
Version: 0.8.1~beta1
Section: net
Priority: optional
Architecture: all
Maintainer: Atlas Desktop <atlas@example.invalid>
Depends: python3 (>= 3.10), python3-pyqt6 (>= 6.4), python3-pyqt6.qtwebengine (>= 6.4), libxcb-cursor0
Description: Atlas Beta, unofficial WhatsApp Web desktop client
 Independent desktop wrapper with themes and privacy controls.
END
cp main.py sidebar.py settings.py atlas_nebula.py atlas.png Inter*.ttf OFL.txt "$base/"
cp LICENSE "$stage/usr/share/doc/atlas-beta/copyright"
cp atlas-beta.desktop "$stage/usr/share/applications/"
printf '%s\n' '#!/bin/sh' 'exec /usr/bin/python3 -Es /usr/share/atlas-beta/main.py "$@"' > "$stage/usr/bin/atlas-beta"
chmod 755 "$stage/usr/bin/atlas-beta"
chmod -R u=rwX,go=rX "$stage"
dpkg-deb --root-owner-group --build "$stage" dist/atlas-beta_0.8.1-beta1_all.deb
