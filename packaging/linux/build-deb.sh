#!/usr/bin/env bash
# Usage: build-deb.sh VERSION  (expects the PyInstaller folder in dist/ytd)
set -euo pipefail
version=$1
root=$(mktemp -d)
mkdir -p "$root/DEBIAN" "$root/opt" "$root/usr/bin" "$root/usr/share/applications" \
    "$root/usr/share/icons/hicolor/256x256/apps" "$root/usr/share/icons/hicolor/scalable/apps"
cp -a dist/ytd "$root/opt/ytd"
ln -s /opt/ytd/ytd "$root/usr/bin/ytd"
install -m644 packaging/linux/ytd.desktop "$root/usr/share/applications/ytd.desktop"
install -m644 packaging/ytd-256.png "$root/usr/share/icons/hicolor/256x256/apps/ytd.png"
install -m644 packaging/ytd.svg "$root/usr/share/icons/hicolor/scalable/apps/ytd.svg"
cat > "$root/DEBIAN/control" <<EOF
Package: ytd
Version: $version
Section: video
Priority: optional
Architecture: amd64
Depends: libc6 (>= 2.39), libx11-6, libxext6, libxrender1, libfontconfig1
Installed-Size: $(du -sk "$root/opt" | cut -f1)
Maintainer: Hélio Nogueira Cardoso <helio-nogueira-cardoso@users.noreply.github.com>
Homepage: https://github.com/helio-nogueira-cardoso/ytd
Description: Small desktop YouTube downloader
 Paste a URL and get the best MP4. Bundles yt-dlp and ffmpeg.
EOF
chmod -R u+rwX,go+rX,go-w "$root"
dpkg-deb --root-owner-group --build "$root" "dist/ytd_${version}_amd64.deb"
rm -rf "$root"
