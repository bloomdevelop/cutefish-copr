# Nightly snapshot of the Cutefish desktop environment, built from the 21
# github.com/cutefishos repositories in one source package.  See README.md.
#
# One source package, one build per night: the components are built in
# dependency order and installed into subpackages.  Skia, PDFium, libghostty-vt
# and the pinned Zig toolchain are fetched during %build (CopR allows network access).

%global version 0.1.0

# Rewritten by scripts/make-nightly-srpm.sh before rpmbuild -bs.
%global nightly_date 19700101
%global nightly_run 0

# debuginfo for Skia + PDFium is several GB per nightly build.
%global debug_package %{nil}

# %build installs every component as it goes, because the next component needs
# the previous one's headers and libraries.  %{buildroot} cannot be used for
# that: rpmbuild deletes it right before %install.  Stage the tree elsewhere
# and copy it into %{buildroot} from %install.
%global stage %{_builddir}/%{name}-%{version}-stage

Name:           cutefish
Version:        %{version}
Release:        1.%{nightly_date}.%{nightly_run}%{?dist}
Summary:        Cutefish desktop environment (nightly snapshot)
License:        GPL-3.0-or-later AND LGPL-3.0-or-later AND MIT AND BSD-3-Clause
URL:            https://github.com/cutefishos
Source0:        cutefish-toolkit-%{version}.tar.gz
Source1:        cutefish-framework-%{version}.tar.gz
Source2:        cutefish-qt-plugins-%{version}.tar.gz
Source3:        cutefish-icons-%{version}.tar.gz
Source4:        cutefish-core-%{version}.tar.gz
Source5:        cutefish-dm-%{version}.tar.gz
Source6:        cutefish-filemanager-%{version}.tar.gz
Source7:        cutefish-terminal-%{version}.tar.gz
Source8:        xdg-desktop-portal-cutefish-%{version}.tar.gz
Source9:        cutefish-settings-%{version}.tar.gz
Source10:       cutefish-system-monitor-%{version}.tar.gz
Source11:       cutefish-text-editor-%{version}.tar.gz
Source12:       cutefish-video-player-%{version}.tar.gz
Source13:       cutefish-calendar-%{version}.tar.gz
Source14:       cutefish-calculator-%{version}.tar.gz
Source15:       cutefish-preview-%{version}.tar.gz
Source16:       cutefish-clock-%{version}.tar.gz
Source17:       cutefish-disk-utility-%{version}.tar.gz
Source18:       cutefish-compositor-%{version}.tar.gz
Source19:       cutefish-wallpapers-%{version}.tar.gz
# Fedora PAM stacks; upstream cutefish-dm ships Debian common-* includes.
Source20:       cutefish-dm.pam
Source21:       cutefish-dm-greeter.pam
Source22:       cutefish-dm.tmpfiles.conf
# Auth/password substack so pam_oo7 runs after password-auth's
# "sufficient" pam_unix, as gdm-password does; without it the login
# keyring never unlocks and GOA finds no credentials.
Source23:       cutefish-dm-auth-substack
# libghostty-vt for cutefish-terminal (static, private pkg-config name so it
# never collides with a distro libghostty-vt). Version pinned in
# scripts/fetch-sources.sh, same as packaging/debian/cutefish-ghostty-vt/upstream.
%global ghostty_vt_version 1.0.1
Source24:       libghostty-vt-1.0.1.tar.gz
Source25:       libghostty-vt-1.0.1-deps.tar.gz
# MCP server that lets agents drive the desktop, after the user consents.
Source26:       cutefish-computer-use-%{version}.tar.gz
# Local fixes that are not upstream yet.
Patch0:         0001-cutefish-core-session-target.patch
Patch1:         0003-cutefish-qt-plugins-menu-bar.patch
Patch2:         0004-cutefish-toolkit-plist-map-members.patch
Patch3:         0005-cutefish-filemanager-dsstore-plist-map-members.patch

# Keep in sync with scripts/fetch-sources.sh and the Source list above.

BuildRequires:  cmake
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  clang
BuildRequires:  ninja-build
BuildRequires:  git-core
BuildRequires:  curl
BuildRequires:  xz
BuildRequires:  unzip
BuildRequires:  python3
BuildRequires:  make
BuildRequires:  pkgconf-pkg-config
BuildRequires:  gettext
BuildRequires:  systemd-rpm-macros
BuildRequires:  qt6-qtbase-devel
BuildRequires:  qt6-qtbase-private-devel
BuildRequires:  qt6-qtdeclarative-devel
BuildRequires:  qt6-qttools-devel
BuildRequires:  wayland-devel
BuildRequires:  wayland-protocols-devel
BuildRequires:  libglvnd-devel
BuildRequires:  libxkbcommon-devel
BuildRequires:  mesa-libGLES-devel
BuildRequires:  systemd-devel
BuildRequires:  fontconfig-devel
BuildRequires:  freetype-devel
BuildRequires:  harfbuzz-devel
BuildRequires:  libicu-devel
BuildRequires:  expat-devel
BuildRequires:  libpng-devel
BuildRequires:  libjpeg-turbo-devel
BuildRequires:  zlib-ng-compat-devel
BuildRequires:  libwebp-devel
BuildRequires:  libtiff-devel
BuildRequires:  libheif-devel
BuildRequires:  libjxl-devel
BuildRequires:  pipewire-devel
BuildRequires:  lcms2-devel
BuildRequires:  openjpeg-devel
BuildRequires:  highway-devel
BuildRequires:  abseil-cpp-devel
BuildRequires:  ffmpeg-free-devel
BuildRequires:  libva-devel
BuildRequires:  mesa-libgbm-devel
BuildRequires:  libdrm-devel
BuildRequires:  libinput-devel
BuildRequires:  libseat-devel
BuildRequires:  libxcb-devel
BuildRequires:  libarchive-devel
BuildRequires:  fuse3-devel
BuildRequires:  libmtp-devel
BuildRequires:  libsmbclient-devel
BuildRequires:  libssh-devel
BuildRequires:  libzip-devel
BuildRequires:  bzip2-devel
BuildRequires:  xz-devel
BuildRequires:  lzfse-devel
BuildRequires:  libXcursor-devel
BuildRequires:  pcre2-devel
BuildRequires:  pam-devel
BuildRequires:  libxcrypt-devel
BuildRequires:  mpv-devel
BuildRequires:  libcurl-devel
BuildRequires:  libical-devel
BuildRequires:  gtest-devel
BuildRequires:  librsvg2-devel
BuildRequires:  gtk-update-icon-cache
BuildRequires:  dbus-tools
BuildRequires:  rust
BuildRequires:  cargo

%description
Cutefish is a desktop environment built with Qt 6 and Wayland.  This source
package builds the complete environment from the current upstream branches:
the compositor, toolkit and framework libraries, the display manager, and the
core applications.

This is a nightly snapshot, rebuilt from upstream HEAD every day.

%package toolkit
Summary:        Cutefish toolkit library
License:        BSD-3-Clause AND LGPL-3.0-or-later
Requires:       fontconfig
%description toolkit
Base C++ library of the Cutefish desktop (files, JSON, D-Bus, platform
integration), with Skia linked in for rendering.

%package framework
Summary:        Cutefish client libraries and PDF support
License:        LGPL-3.0-or-later
Requires:       %{name}-toolkit = %{version}-%{release}
Requires:       fontconfig
%description framework
D-Bus client libraries for accounts, appearance, audio, Bluetooth, display,
NetworkManager, PackageKit, power profiles, timedate and UPower, plus file
utilities and PDF rendering.

%package qt-plugins
Summary:        Cutefish Qt 6 platform theme and image format plugins
License:        LGPL-3.0-or-later
Requires:       %{name}-toolkit = %{version}-%{release}
Requires:       %{name}-framework = %{version}-%{release}
%description qt-plugins
Qt 6 platform theme and image format plugins used by the Cutefish
applications.

%package icons
Summary:        Cutefish icon theme
License:        GPL-3.0-or-later
Requires:       hicolor-icon-theme
%description icons
The Cutefish icon theme.

%package core
Summary:        Cutefish session manager and services
License:        GPL-3.0-or-later
Requires:       %{name}-toolkit = %{version}-%{release}
Requires:       %{name}-framework = %{version}-%{release}
Requires:       %{name}-compositor = %{version}-%{release}
Requires:       accountsservice
Requires:       polkit
Requires:       dbus
Requires:       fontconfig
Requires:       rsms-inter-fonts
Recommends:     oo7-daemon
Requires(post):  systemd
Requires(preun): systemd
Requires(postun): systemd
%description core
The Cutefish wayland session, the user services it starts, plus the
applications-folder, locales, privacy and polkit agent services.

%package dm
Summary:        Cutefish display manager
License:        GPL-3.0-or-later
Requires:       %{name}-toolkit = %{version}-%{release}
Requires:       %{name}-compositor = %{version}-%{release}
Requires:       pam
Requires:       pam_oo7
Requires:       systemd
Requires(post):  policycoreutils-python-utils
Requires(post):  policycoreutils
Requires(post):  systemd
Requires(pre):   shadow-utils
Requires(preun): systemd
Requires(postun): systemd
%description dm
The Cutefish login screen.  It runs the compositor in greeter mode as the
unprivileged cutefish-greeter user.

%package filemanager
Summary:        Cutefish file manager
License:        GPL-3.0-or-later
Requires:       %{name}-toolkit = %{version}-%{release}
Requires:       %{name}-framework = %{version}-%{release}
Recommends:     udisks2
Recommends:     gvfs
%description filemanager
The Cutefish file manager, its daemon, mount service and preview service.

%package terminal
Summary:        Cutefish terminal emulator
License:        GPL-3.0-or-later
Requires:       %{name}-toolkit = %{version}-%{release}
Requires:       %{name}-framework = %{version}-%{release}
%description terminal
The Cutefish terminal emulator.

%package -n xdg-desktop-portal-cutefish
Summary:        Cutefish backend for xdg-desktop-portal
License:        LGPL-3.0-or-later
Requires:       cutefish-toolkit = %{version}-%{release}
Requires:       cutefish-framework = %{version}-%{release}
Requires:       xdg-desktop-portal
%description -n xdg-desktop-portal-cutefish
The Cutefish implementation of the xdg-desktop-portal interfaces (screenshot,
screen cast, file chooser, wallpaper, settings).

%package settings
Summary:        Cutefish settings application
License:        GPL-3.0-or-later
Requires:       %{name}-toolkit = %{version}-%{release}
Requires:       %{name}-framework = %{version}-%{release}
%description settings
The Cutefish control center.

%package system-monitor
Summary:        Cutefish system monitor
License:        GPL-3.0-or-later
Requires:       %{name}-toolkit = %{version}-%{release}
Requires:       %{name}-framework = %{version}-%{release}
%description system-monitor
The Cutefish system monitor.

%package text-editor
Summary:        Cutefish text editor
License:        GPL-3.0-or-later
Requires:       %{name}-toolkit = %{version}-%{release}
Requires:       %{name}-framework = %{version}-%{release}
%description text-editor
The Cutefish text editor.

%package video-player
Summary:        Cutefish video player
License:        GPL-3.0-or-later
Requires:       %{name}-toolkit = %{version}-%{release}
Requires:       %{name}-framework = %{version}-%{release}
Requires:       mpv-libs
%description video-player
The Cutefish video player, using mpv for playback.

%package calendar
Summary:        Cutefish calendar
License:        GPL-3.0-or-later
Requires:       %{name}-toolkit = %{version}-%{release}
Requires:       %{name}-framework = %{version}-%{release}
%description calendar
The Cutefish calendar and its reminder service.

%package calculator
Summary:        Cutefish calculator
License:        GPL-3.0-or-later
Requires:       %{name}-toolkit = %{version}-%{release}
Requires:       %{name}-framework = %{version}-%{release}
%description calculator
The Cutefish calculator.

%package preview
Summary:        Cutefish preview application
License:        GPL-3.0-or-later
Requires:       %{name}-toolkit = %{version}-%{release}
Requires:       %{name}-framework = %{version}-%{release}
%description preview
The Cutefish document and image preview application.

%package clock
Summary:        Cutefish clock
License:        BSD-3-Clause
Requires:       %{name}-toolkit = %{version}-%{release}
Requires:       tzdata
%description clock
World clock, alarms, stopwatch and timers, with a small session service that
rings alarms and timers while the window is closed.

%package disk-utility
Summary:        Cutefish disk utility
License:        BSD-3-Clause
Requires:       %{name}-toolkit = %{version}-%{release}
Requires:       udisks2
Requires:       polkit
Recommends:     btrfs-progs
Recommends:     dosfstools
Recommends:     e2fsprogs
Recommends:     exfatprogs
Recommends:     ntfsprogs
Recommends:     xfsprogs
%description disk-utility
Lists the disks, volumes and disk images, and mounts, erases, partitions,
checks and repairs them through UDisks2.

%package computer-use
Summary:        MCP server that lets agents drive the Cutefish desktop
License:        GPL-3.0-or-later
Requires:       %{name}-core = %{version}-%{release}
Requires:       %{name}-compositor = %{version}-%{release}
Requires:       accountsservice
%description computer-use
A D-Bus-activated MCP server (stdin/stdout, no daemon) that exposes the
desktop to agents: screenshots, input, accessibility, window and app
control.  Every session requires explicit user consent; the compositor owns
the input and can stop it at any time.

%package compositor
Summary:        Cutefish Wayland compositor
License:        GPL-3.0-or-later
Requires:       %{name}-toolkit = %{version}-%{release}
Requires:       %{name}-framework = %{version}-%{release}
Requires:       %{name}-qt-plugins = %{version}-%{release}
%description compositor
The Cutefish Wayland compositor, based on Hyprland.  It is the cutefish
session and also runs the login greeter.

%package wallpapers
Summary:        Cutefish default wallpapers
License:        CC-BY-SA-4.0
BuildArch:      noarch
%description wallpapers
The default wallpapers shipped with the Cutefish desktop.

%prep
mkdir -p _src
tar -C _src -xzf %{SOURCE0}
tar -C _src -xzf %{SOURCE1}
tar -C _src -xzf %{SOURCE2}
tar -C _src -xzf %{SOURCE3}
tar -C _src -xzf %{SOURCE4}
tar -C _src -xzf %{SOURCE5}
tar -C _src -xzf %{SOURCE6}
tar -C _src -xzf %{SOURCE7}
tar -C _src -xzf %{SOURCE8}
tar -C _src -xzf %{SOURCE9}
tar -C _src -xzf %{SOURCE10}
tar -C _src -xzf %{SOURCE11}
tar -C _src -xzf %{SOURCE12}
tar -C _src -xzf %{SOURCE13}
tar -C _src -xzf %{SOURCE14}
tar -C _src -xzf %{SOURCE15}
tar -C _src -xzf %{SOURCE16}
tar -C _src -xzf %{SOURCE17}
tar -C _src -xzf %{SOURCE18}
tar -C _src -xzf %{SOURCE19}
tar -C _src -xzf %{SOURCE26}

# Unpack the vendored libghostty-vt and its Zig dependency cache into the
# terminal source tree, so the terminal build can point CMake at them.
mkdir -p _src/cutefish-terminal-%{version}/_deps
tar -C _src/cutefish-terminal-%{version}/_deps -xzf %{SOURCE24}
tar -C _src/cutefish-terminal-%{version}/_deps -xzf %{SOURCE25}

# Remove the broken cutefish-screenshot target from core's CMake (it builds a
# D-Bus stub against a private portal interface that is not shipped).  The
# screenshot binary is provided by xdg-desktop-portal-cutefish instead.
sed -i '/add_subdirectory(screenshot)/d' _src/cutefish-core-%{version}/CMakeLists.txt

patch -d _src/cutefish-core-%{version} -p1 < %{PATCH0}
patch -d _src/cutefish-qt-plugins-%{version} -p1 < %{PATCH1}
patch -d _src/cutefish-toolkit-%{version} -p1 < %{PATCH2}
patch -d _src/cutefish-filemanager-%{version} -p1 < %{PATCH3}

%build
set -euo pipefail
export CFLAGS="%{optflags}"
export CXXFLAGS="%{optflags}"
export LDFLAGS="%{?__global_ldflags}"

STAGE="%{stage}"
rm -rf "$STAGE"
mkdir -p "$STAGE"

export PKG_CONFIG_PATH="$STAGE%{_libdir}/pkgconfig:${PKG_CONFIG_PATH:-}"
export CMAKE_PREFIX_PATH="$STAGE%{_prefix}:${CMAKE_PREFIX_PATH:-}"
export LD_LIBRARY_PATH="$STAGE%{_libdir}:${LD_LIBRARY_PATH:-}"

# A pinned Zig toolchain for libghostty-vt.  The tarball is the official
# release for the builder's architecture; its sha256 is the published one.
ZIG_VER=0.17.1
case "$(uname -m)" in
  x86_64)  ZIG_ARCH=x86_64-linux;   ZIG_SHA256=3581863e3cbcfd0fce0efc682ce7e9e93da96668a977791d356a26d2a7e9b17a ;;
  aarch64) ZIG_ARCH=aarch64-linux;  ZIG_SHA256=a1546d5646eb184437918d6635ca6b762a0e889eac09cef720ee7a1ed3fe7795 ;;
  *) echo "unsupported architecture: $(uname -m)" >&2; exit 1 ;;
esac
curl -fL --retry 3 -o "zig-${ZIG_ARCH}-${ZIG_VER}.tar.xz" \
  "https://ziglang.org/download/${ZIG_VER}/zig-${ZIG_ARCH}-${ZIG_VER}.tar.xz"
echo "${ZIG_SHA256}  zig-${ZIG_ARCH}-${ZIG_VER}.tar.xz" | sha256sum -c -
tar -C "$PWD" -xf "zig-${ZIG_ARCH}-${ZIG_VER}.tar.xz"
export PATH="$PWD/zig-${ZIG_ARCH}-${ZIG_VER}:$PATH"
# Zig needs its stdlib dir; the tarball ships it as <toolchain>/lib.
ZIG_TOOLCHAIN_LIB="$PWD/zig-${ZIG_ARCH}-${ZIG_VER}/lib"
zig version

cmake_build() {
  local src="$1"; shift
  local b="$src/build"
  cmake -S "$src" -B "$b" -G Ninja \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX=%{_prefix} \
    -DCMAKE_INSTALL_LIBDIR=%{_lib} \
    -DCMAKE_C_COMPILER=clang \
    -DCMAKE_CXX_COMPILER=clang++ \
    -DCMAKE_CXX_FLAGS="${CXXFLAGS} -stdlib=libstdc++" \
    -DCMAKE_EXE_LINKER_FLAGS="${LDFLAGS} -stdlib=libstdc++" \
    -DCMAKE_SHARED_LINKER_FLAGS="${LDFLAGS} -stdlib=libstdc++" \
    -DBUILD_TESTING=OFF \
    "$@"
  # BUILD_TESTING=OFF by default: this nightly has no %check, and several
  # components' tests hard-require tools absent from the mock root at
  # configure time (dbus-run-session; broke COPR 11583030 and 11623691).
  cmake --build "$b" -j"$(nproc)"
  DESTDIR="$STAGE" cmake --install "$b"
}

# Skia and PDFium are not vendored in the tarballs; their pinned revisions
# are fetched here (Copr builds have network access). Dropped by 85733b4,
# which broke COPR builds from 2026-12-23 ("Skia is missing").
(cd _src/cutefish-toolkit-%{version} && ./scripts/fetch-skia.sh)
(cd _src/cutefish-framework-%{version} && ./scripts/fetch-pdfium.sh)

# 1. cutefish-toolkit (ships Skia; other components link against it)
cmake_build _src/cutefish-toolkit-%{version} -DBUILD_TESTING=OFF

# 2. cutefish-framework
cmake_build _src/cutefish-framework-%{version} -DBUILD_TESTING=OFF

# 3. cutefish-qt-plugins
cmake_build _src/cutefish-qt-plugins-%{version}

# 4. cutefish-icons
cmake_build _src/cutefish-icons-%{version}

# 5. cutefish-compositor (Hyprland-based)
cmake_build _src/cutefish-compositor-%{version}

# 6. cutefish-core
cmake_build _src/cutefish-core-%{version} \
  -DDESKTOP_COMPONENTS_DIR=%{_datadir}/cutefish/components

# 7. cutefish-dm
cmake_build _src/cutefish-dm-%{version}

# 8. cutefish-filemanager
# BUILD_TESTING=OFF: upstream tests require dbus-run-session (dbus-tools,
# added above) and the nightly build does not run %check; broke COPR 11583030.
cmake_build _src/cutefish-filemanager-%{version} -DBUILD_TESTING=OFF

# 9. libghostty-vt (static, vendored Zig build) then cutefish-terminal
GHOSTTY_DIR="$PWD/_src/cutefish-terminal-%{version}/_deps/libghostty-vt-%{ghostty_vt_version}"
pushd "$GHOSTTY_DIR"
ZIG_GLOBAL_CACHE_DIR="$PWD/../zig-cache" \
ZIG_LIB_DIR="$ZIG_TOOLCHAIN_LIB" \
zig build -Doptimize=ReleaseFast -Dapp-runtime=none -Demit-lib-vt
# Assemble a private pkg-config file the terminal can consume.
mkdir -p "$PWD/stage/lib/pkgconfig"
cat > "$PWD/stage/lib/pkgconfig/cutefish-ghostty-vt.pc" <<'PC'
prefix=@PREFIX@
libdir=${prefix}/stage/lib
includedir=@PREFIX@/include

Name: cutefish-ghostty-vt
Description: Ghostty VT library (vendored for cutefish-terminal)
Version: @VER@
Libs: -L${libdir} -lghostty-vt
Cflags: -I${includedir}
PC
sed -i "s|@PREFIX@|$GHOSTTY_DIR|g; s|@VER@|%{ghostty_vt_version}|g" "$PWD/stage/lib/pkgconfig/cutefish-ghostty-vt.pc"
# zig build puts the static lib under zig-out/lib (or lib/<triple>/); link it
# where the .pc advertises.
ln -sf "$PWD/zig-out/lib/libghostty-vt.a" "$PWD/stage/lib/libghostty-vt.a" 2>/dev/null || true
find "$PWD/zig-out" -name 'libghostty-vt.a' -exec ln -sf {} "$PWD/stage/lib/libghostty-vt.a" \;
popd
export PKG_CONFIG_PATH="$GHOSTTY_DIR/stage/lib/pkgconfig:${PKG_CONFIG_PATH:-}"
cmake_build _src/cutefish-terminal-%{version}

# 10. xdg-desktop-portal-cutefish
cmake_build _src/xdg-desktop-portal-cutefish-%{version}

# 11. cutefish-settings
cmake_build _src/cutefish-settings-%{version}

# 12. cutefish-system-monitor
cmake_build _src/cutefish-system-monitor-%{version}

# 13. cutefish-text-editor
cmake_build _src/cutefish-text-editor-%{version}

# 14. cutefish-video-player
cmake_build _src/cutefish-video-player-%{version}

# 15. cutefish-calendar
cmake_build _src/cutefish-calendar-%{version}

# 16. cutefish-calculator
cmake_build _src/cutefish-calculator-%{version}

# 17. cutefish-preview
cmake_build _src/cutefish-preview-%{version}

# 18. cutefish-clock (Qt 6 port, staged in _src)
cmake_build _src/cutefish-clock-%{version}

# 19. cutefish-disk-utility (Qt 6 port, staged in _src)
cmake_build _src/cutefish-disk-utility-%{version}

# 20. cutefish-wallpapers (noarch data)
cmake_build _src/cutefish-wallpapers-%{version}

# 21. cutefish-computer-use (Rust/Cargo, D-Bus-activated MCP server)
pushd _src/cutefish-computer-use-%{version}
cargo build --release --locked --offline 2>/dev/null || cargo build --release
install -Dm0755 target/release/cutefish-computer-use "$STAGE%{_libexecdir}/cutefish-computer-use"
install -Dm0644 data/org.cutefish.ComputerUse1.service "$STAGE%{_datadir}/dbus-1/services/org.cutefish.ComputerUse1.service"
install -Dm0644 data/cutefish-computer-use.desktop "$STAGE%{_datadir}/applications/cutefish-computer-use.desktop"
popd

# Install the PAM stacks / tmpfiles the Fedora build needs.
install -Dm0644 %{SOURCE20} "$STAGE%{_sysconfdir}/pam.d/cutefish-dm"
install -Dm0644 %{SOURCE21} "$STAGE%{_sysconfdir}/pam.d/cutefish-dm-greeter"
install -Dm0644 %{SOURCE22} "$STAGE%{_tmpfilesdir}/cutefish-dm.conf"
install -Dm0644 %{SOURCE23} "$STAGE%{_sysconfdir}/pam.d/cutefish-dm-auth-substack"

%install
mkdir -p %{buildroot}
cp -a %{stage}/. %{buildroot}/

# The staged tree contains static libraries and the vendored Skia headers
# that only the in-tree components need at build time; do not ship them.
rm -rf %{buildroot}%{_includedir}/skia
rm -f  %{buildroot}%{_libdir}/libcutefishskia.a
rm -f  %{buildroot}%{_libdir}/libcutefishcrypto_static.a
rm -f  %{buildroot}%{_libdir}/libcutefishksvg_static.a

%post core
%systemd_post cutefish-polkit-agent.service cutefish-privacy.service cutefish-applications-folder.service cutefish-locales.service

%preun core
%systemd_preun cutefish-polkit-agent.service cutefish-privacy.service cutefish-applications-folder.service cutefish-locales.service

%postun core
%systemd_postun cutefish-polkit-agent.service cutefish-privacy.service cutefish-applications-folder.service cutefish-locales.service

%pre dm
getent group cutefish-greeter >/dev/null || groupadd -r cutefish-greeter
getent passwd cutefish-greeter >/dev/null || \
  useradd -r -g cutefish-greeter -d /var/lib/cutefish-greeter -s /sbin/nologin \
    -c "Cutefish Greeter" cutefish-greeter
exit 0

%post dm
%systemd_post cutefish-dm.service
# Make the shipped PAM stacks the active ones (same recipe as gdm's post).
%{_sbindir}/update-alternatives --install %{_sysconfdir}/pam.d/cutefish-dm \
  cutefish-dm %{_sysconfdir}/pam.d/cutefish-dm 50
%{_sbindir}/update-alternatives --set cutefish-dm %{_sysconfdir}/pam.d/cutefish-dm || :

%preun dm
%systemd_preun cutefish-dm.service

%postun dm
if [ $1 -eq 0 ] ; then
  %{_sbindir}/update-alternatives --remove cutefish-dm %{_sysconfdir}/pam.d/cutefish-dm || :
fi
%systemd_postun cutefish-dm.service

%files toolkit
%license _src/cutefish-toolkit-%{version}/LICENSE
%{_libdir}/libcutefish*.so.*
%{_libdir}/libicutefish*.so.*
%{_libdir}/qt6/qml/Cutefish/

%files framework
%{_libdir}/libCutefish*.so.*

%files qt-plugins
%{_libdir}/qt6/plugins/platformthemes/libcutefishplatformtheme.so
%{_libdir}/qt6/plugins/platformthemes/libqxdgdesktopportal.so
%{_libdir}/qt6/plugins/styles/libcutefishstyle.so
%{_libdir}/qt6/plugins/imageformats/libheif.so
%{_libdir}/qt6/plugins/imageformats/libjxl.so

%files icons
%{_datadir}/icons/Crule/

%files core
%{_bindir}/cutefish-*
%{_bindir}/startcutefish
%{_datadir}/cutefish-*/
%{_datadir}/cutefish/
%{_datadir}/xsessions/cutefish-xsession.desktop
%{_datadir}/wayland-sessions/cutefish.desktop
%{_datadir}/polkit-1/actions/org.cutefish.brightness.pkexec.policy
%{_datadir}/polkit-1/actions/org.cutefish.locale.pkexec.policy
%{_datadir}/polkit-1/actions/org.cutefish.screen.pkexec.policy
%{_userunitdir}/cutefish-session.target
%{_userunitdir}/cutefish-*.service
%{_userunitdir}/cutefish-*.target
%config(noreplace) %{_sysconfdir}/cutefish/locale.conf

%files dm
%{_sbindir}/cutefish-dm
%{_sbindir}/cutefish-dm-session
%{_bindir}/cutefish-dm-greeter
%{_libexecdir}/cutefish-dm-*
%{_unitdir}/cutefish-dm.service
%{_tmpfilesdir}/cutefish-dm.conf
%{_datadir}/cutefish-greeter/
%{_datadir}/cutefish-dm/
%{_datadir}/dbus-1/services/org.cutefish.Greeter*.service
%config(noreplace) %{_sysconfdir}/pam.d/cutefish-dm
%config(noreplace) %{_sysconfdir}/pam.d/cutefish-dm-greeter
%config(noreplace) %{_sysconfdir}/pam.d/cutefish-dm-auth-substack
%ghost %dir /var/lib/cutefish-greeter

%files filemanager
%{_bindir}/cutefish-filemanager
%{_bindir}/cutefish-filemanager-daemon
%{_bindir}/cutefish-mount
%{_libexecdir}/cutefish-preview
%{_libexecdir}/cutefish-pdf-thumbnailer
%{_libexecdir}/cutefish-video-thumbnailer
%{_datadir}/applications/cutefish-filemanager.desktop
%{_datadir}/applications/cutefish-preview.desktop
%{_datadir}/thumbnailers/cutefish-pdf.thumbnailer
%{_datadir}/thumbnailers/cutefish-video.thumbnailer
%{_userunitdir}/cutefish-filemanager-daemon.service
%{_userunitdir}/cutefish-mount.service
%{_userunitdir}/cutefish-preview.service

%files terminal
%{_bindir}/cutefish-terminal
%{_datadir}/applications/cutefish-terminal.desktop
%{_datadir}/cutefish-terminal/

%files -n xdg-desktop-portal-cutefish
%{_libexecdir}/xdg-desktop-portal-cutefish
%{_datadir}/dbus-1/services/org.freedesktop.impl.portal.desktop.cutefish.service
%{_datadir}/xdg-desktop-portal/portals/cutefish.portal
%{_datadir}/xdg-desktop-portal/cutefish-portals.conf
%{_datadir}/applications/cutefish-polkit-agent.desktop
%{_userunitdir}/xdg-desktop-portal-cutefish.service

%files settings
%{_bindir}/cutefish-settings
%{_datadir}/applications/cutefish-settings.desktop

%files system-monitor
%{_bindir}/cutefish-system-monitor
%{_datadir}/applications/cutefish-system-monitor.desktop

%files text-editor
%{_bindir}/cutefish-texteditor
%{_datadir}/applications/cutefish-texteditor.desktop

%files video-player
%{_bindir}/cutefish-videoplayer
%{_datadir}/applications/cutefish-videoplayer.desktop

%files calendar
%{_bindir}/cutefish-calendar
%{_libexecdir}/cutefish-calendar-reminder
%{_datadir}/applications/cutefish-calendar.desktop
%{_datadir}/dbus-1/services/org.cutefish.CalendarReminder.service
%{_userunitdir}/cutefish-calendar-reminder.service

%files calculator
%{_bindir}/cutefish-calculator
%{_datadir}/applications/cutefish-calculator.desktop

%files preview
%{_bindir}/cutefish-preview
%{_datadir}/applications/cutefish-preview-app.desktop

%files clock
%{_bindir}/cutefish-clock
%{_libexecdir}/cutefish-clock-service
%{_datadir}/applications/cutefish-clock.desktop
%{_datadir}/dbus-1/services/org.cutefish.Clock.service

%files disk-utility
%{_bindir}/cutefish-disk-utility
%{_datadir}/applications/cutefish-disk-utility.desktop

%files computer-use
%{_libexecdir}/cutefish-computer-use
%{_datadir}/applications/cutefish-computer-use.desktop
%{_datadir}/dbus-1/services/org.cutefish.ComputerUse1.service

%files compositor
%{_bindir}/cutefish-compositor
%{_bindir}/cutefish-gamma-control
%{_libdir}/libwlroots-0.19.so*
%{_libexecdir}/xdg-desktop-portal-wlr
%{_datadir}/xdg-desktop-portal/wlr-portals.conf
%{_datadir}/cutefish-compositor/
%{_sysconfdir}/xdg/cutefish-compositor/

%files wallpapers
%{_datadir}/backgrounds/cutefishos/

%changelog
%autochangelog
