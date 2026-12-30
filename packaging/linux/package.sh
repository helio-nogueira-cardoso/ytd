#!/usr/bin/env bash
# Usage: package.sh VERSION
# Turns the PyInstaller folder in dist/ytd into .deb, .rpm, .AppImage and .tar.gz.
# Needs dpkg-deb, rpmbuild and curl.
set -euo pipefail
version=$1
arch=$(uname -m)
case $arch in
    x86_64) debarch=amd64; tool_sha=ed4ce84f0d9caff66f50bcca6ff6f35aae54ce8135408b3fa33abfc3cb384eb0 ;;
    aarch64) debarch=arm64; tool_sha=f0837e7448a0c1e4e650a93bb3e85802546e60654ef287576f46c71c126a9158 ;;
    *) echo "Unsupported architecture: $arch" >&2; exit 1 ;;
esac
here=$(pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

# Fonts must come from the system: an old bundled fontconfig cannot read the
# configuration of newer distros and the window fails to open.
rm -f dist/ytd/_internal/lib{fontconfig,freetype,expat,uuid,png16,brotlicommon,brotlidec}.so*

# Files shared by .deb and .rpm
root=$work/root
mkdir -p "$root/opt" "$root/usr/bin" "$root/usr/share/applications" \
    "$root/usr/share/icons/hicolor/256x256/apps" "$root/usr/share/icons/hicolor/scalable/apps"
cp -a dist/ytd "$root/opt/ytd"
ln -s /opt/ytd/ytd "$root/usr/bin/ytd"
install -m644 packaging/linux/ytd.desktop "$root/usr/share/applications/ytd.desktop"
install -m644 packaging/ytd-256.png "$root/usr/share/icons/hicolor/256x256/apps/ytd.png"
install -m644 packaging/ytd.svg "$root/usr/share/icons/hicolor/scalable/apps/ytd.svg"
chmod -R u+rwX,go+rX,go-w "$root"

# .deb
cp -a "$root" "$work/deb"
mkdir "$work/deb/DEBIAN"
cat > "$work/deb/DEBIAN/control" <<EOF
Package: ytd
Version: $version
Section: video
Priority: optional
Architecture: $debarch
Depends: libc6 (>= 2.35), libx11-6, libxext6, libxrender1, libfontconfig1, libfreetype6
Installed-Size: $(du -sk "$root" | cut -f1)
Maintainer: Hélio Nogueira Cardoso <helio-nogueira-cardoso@users.noreply.github.com>
Homepage: https://github.com/helio-nogueira-cardoso/ytd
Description: Small desktop YouTube downloader
 Paste a URL and get the best MP4. Bundles yt-dlp and ffmpeg.
EOF
chmod 755 "$work/deb/DEBIAN"
dpkg-deb -Zxz --root-owner-group --build "$work/deb" "dist/ytd_${version}_${debarch}.deb"

# .rpm (the app is prebuilt: no stripping, no automatic dependency scan)
cat > "$work/ytd.spec" <<EOF
%global debug_package %{nil}
%global __os_install_post %{nil}
%global _build_id_links none
%global _binary_payload w10.zstdio
Name: ytd
Version: $version
Release: 1
Summary: Small desktop YouTube downloader
License: LicenseRef-Unspecified
URL: https://github.com/helio-nogueira-cardoso/ytd
AutoReqProv: no
Requires: libc.so.6(GLIBC_2.35)(64bit), libX11.so.6()(64bit), libXext.so.6()(64bit), libXrender.so.1()(64bit), libfontconfig.so.1()(64bit), libfreetype.so.6()(64bit)
%description
Paste a URL and get the best MP4. Bundles yt-dlp and ffmpeg.
%install
cp -a $root/. %{buildroot}/
%files
%defattr(-,root,root,-)
/opt/ytd
/usr/bin/ytd
/usr/share/applications/ytd.desktop
/usr/share/icons/hicolor/256x256/apps/ytd.png
/usr/share/icons/hicolor/scalable/apps/ytd.svg
EOF
rpmbuild -bb --quiet --define "_topdir $work/rpm" --define "_rpmdir $work/rpms" "$work/ytd.spec"
cp "$work"/rpms/*/ytd-*.rpm "dist/ytd-$version-1.$arch.rpm"

# .AppImage
app=$work/YTD.AppDir
cp -a dist/ytd "$app"
install -m644 packaging/linux/ytd.desktop "$app/ytd.desktop"
install -m644 packaging/ytd-256.png "$app/ytd.png"
ln -s ytd.png "$app/.DirIcon"
ln -s ytd "$app/AppRun"
curl -fsSL -o "$work/appimagetool" \
    "https://github.com/AppImage/appimagetool/releases/download/1.9.1/appimagetool-$arch.AppImage"
echo "$tool_sha  $work/appimagetool" | sha256sum -c -
chmod +x "$work/appimagetool"
(cd "$work" && ARCH=$arch APPIMAGE_EXTRACT_AND_RUN=1 ./appimagetool --no-appstream "$app" "$here/dist/YTD-$version-$arch.AppImage")

tar -C dist -czf "dist/ytd-$version-linux-$arch.tar.gz" ytd
