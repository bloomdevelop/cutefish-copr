# Nightly snapshot of the Cutefish desktop environment, built from the 21
# github.com/cutefishos repositories in one source package.  See README.md.
#
# One source package, one build per night: the components are built in
# dependency order and installed into subpackages.  Skia, PDFium, libghostty-vt
# and the pinned Zig toolchain are fetched during %build (Copr allows network access).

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
# Fedora PAM stacks: upstream cutefish-dm ships Debian common-* includes.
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
Patch1:         0002-cutefish-qt-plugins-qt6.11.patch
Patch2:         0003-cutefish-qt-plugins-menu-bar.patch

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
Summary:        MCP server for agent apps to see and use the Cutefish desktop
License:        BSD-3-Clause
Requires:       %{name}-compositor = %{version}-%{release}
%description computer-use
An MCP server that lets agent apps see the Cutefish desktop and use its
pointer and keyboard over the cutefish_computer_control_v1 and
ext_image_copy_capture protocols. The compositor asks the user for consent
and the user can stop the agent at any time.

%package compositor
Summary:        Cutefish Wayland compositor
License:        GPL-3.0-or-later
Requires:       %{name}-toolkit = %{version}-%{release}
Requires:       %{name}-framework = %{version}-%{release}
Requires:       pam
Requires:       systemd
Requires:       xorg-x11-server-Xwayland
%description compositor
The Cutefish Wayland compositor and window manager, with its lock screen
authentication helper.

%package wallpapers
Summary:        Cutefish wallpapers and avatars
License:        GPL-3.0-or-later
%description wallpapers
The default Cutefish wallpapers and account avatars.

%package l10n
Summary:        Translations for the Cutefish desktop
License:        GPL-3.0-or-later AND LGPL-3.0-or-later
%description l10n
Translations for all Cutefish components.

%package desktop
Summary:        Complete Cutefish desktop environment
License:        GPL-3.0-or-later
Requires:       %{name}-toolkit = %{version}-%{release}
Requires:       %{name}-framework = %{version}-%{release}
Requires:       %{name}-qt-plugins = %{version}-%{release}
Requires:       %{name}-icons = %{version}-%{release}
Requires:       %{name}-core = %{version}-%{release}
Requires:       %{name}-dm = %{version}-%{release}
Requires:       %{name}-filemanager = %{version}-%{release}
Requires:       %{name}-terminal = %{version}-%{release}
Requires:       xdg-desktop-portal-cutefish = %{version}-%{release}
Requires:       %{name}-settings = %{version}-%{release}
Requires:       %{name}-system-monitor = %{version}-%{release}
Requires:       %{name}-text-editor = %{version}-%{release}
Requires:       %{name}-video-player = %{version}-%{release}
Requires:       %{name}-calendar = %{version}-%{release}
Requires:       %{name}-calculator = %{version}-%{release}
Requires:       %{name}-preview = %{version}-%{release}
Requires:       %{name}-clock = %{version}-%{release}
Requires:       %{name}-disk-utility = %{version}-%{release}
Requires:       %{name}-compositor = %{version}-%{release}
Requires:       %{name}-wallpapers = %{version}-%{release}
Requires:       %{name}-l10n = %{version}-%{release}
Requires:       xdg-desktop-portal
Requires:       xdg-desktop-portal-gtk
Requires:       xdg-user-dirs
Requires:       pipewire
Requires:       pipewire-pulseaudio
Requires:       wireplumber
Requires:       NetworkManager
Requires:       bluez
Requires:       upower
Requires:       udisks2
Requires:       fuse3
Requires:       adwaita-icon-theme
%description desktop
Meta package that installs the complete Cutefish desktop environment and the
runtime services it expects on Fedora.

%prep
%setup -q -c -T -n %{name}-%{version}

for tarball in %{_sourcedir}/cutefish-*-%{version}.tar.gz %{_sourcedir}/xdg-*-%{version}.tar.gz; do
    [ -e "$tarball" ] || continue
    tar -xzf "$tarball"
done

patch -p1 -d cutefish-core-%{version} \
    < %{_sourcedir}/0001-cutefish-core-session-target.patch
patch -p1 -d cutefish-qt-plugins-%{version} \
    < %{_sourcedir}/0002-cutefish-qt-plugins-qt6.11.patch
patch -p1 -d cutefish-qt-plugins-%{version} \
    < %{_sourcedir}/0003-cutefish-qt-plugins-menu-bar.patch

# Upstream ships Debian PAM stacks; use the Fedora ones instead.
cp %{SOURCE20} cutefish-dm-%{version}/data/cutefish-dm.pam
cp %{SOURCE21} cutefish-dm-%{version}/data/cutefish-dm-greeter.pam

# DM must also conflict with kmsconvt@tty1: kmscon never gets the VT under
# the DM, segfaults, and its OnFailure=getty@tty1 would otherwise stop the DM
# via Conflicts=getty@tty1 and SIGKILL the whole session (KillMode=mixed stays).
sed -i -e 's/^Conflicts=getty@tty1.service$/Conflicts=getty@tty1.service kmsconvt@tty1.service/' \
  -e 's/^After=getty@tty1.service systemd-user-sessions.service systemd-logind.service$/After=getty@tty1.service kmsconvt@tty1.service systemd-user-sessions.service systemd-logind.service/' \
  cutefish-dm-%{version}/data/cutefish-dm.service
grep -q 'kmsconvt@tty1.service' cutefish-dm-%{version}/data/cutefish-dm.service

# Lock-screen auth (cutefish-auth): use password-auth instead of system-auth
# so a typed password does not wait ~32s on pam_fprintd before pam_unix.
# Fingerprint stays on the separate cutefish-auth-fingerprint stack.
if [ -f cutefish-compositor-%{version}/data/cutefish-auth-fedora ]; then
  sed -i -e 's/^auth[[:space:]]\+include[[:space:]]\+system-auth/auth        include      password-auth/' \
    cutefish-compositor-%{version}/data/cutefish-auth-fedora
  grep -q 'pam_nologin' cutefish-compositor-%{version}/data/cutefish-auth-fedora || \
    sed -i '1i auth     requisite  pam_nologin.so' cutefish-compositor-%{version}/data/cutefish-auth-fedora
fi

%build
# The components find each other through the staging tree until %install.
rm -rf %{stage}
build_one() {
    local src=$1
    shift
    cmake -S "$src" -B "build/$src" \
        -DCMAKE_BUILD_TYPE=Release \
        -DCMAKE_INSTALL_PREFIX=%{_prefix} \
        -DCMAKE_INSTALL_LIBDIR=%{_lib} \
        -DCMAKE_INSTALL_LIBEXECDIR=%{_libexecdir} \
        -DCMAKE_PREFIX_PATH="%{stage}%{_prefix};%{stage}%{_libdir}" \
        -DCMAKE_C_FLAGS="%{optflags}" \
        -DCMAKE_CXX_FLAGS="%{optflags}" \
        -DBUILD_TESTING=OFF "$@"
    cmake --build "build/$src" --parallel %{_smp_build_ncpus}
    DESTDIR=%{stage} cmake --install "build/$src"
}

# Skia and PDFium are not vendored; their pinned revisions are fetched here.
(cd cutefish-toolkit-%{version} && ./scripts/fetch-skia.sh)
(cd cutefish-framework-%{version} && ./scripts/fetch-pdfium.sh)

build_one cutefish-toolkit-%{version}
build_one cutefish-framework-%{version}
build_one cutefish-qt-plugins-%{version}
build_one cutefish-icons-%{version}
build_one cutefish-core-%{version}
build_one cutefish-dm-%{version}
build_one cutefish-filemanager-%{version}
# cutefish-terminal needs pkg-config module cutefish-ghostty-vt (libghostty-vt
# static). Fedora ships zig 0.16, but libghostty-vt 1.0.1 needs zig 0.17.x, so
# fetch the pinned Zig release (same as packaging/debian/cutefish-ghostty-vt/zig).
# Copr allows network access during %build.
{
set -e
ZIG_VERSION=0.17.1
case "$(uname -m)" in
  x86_64) ZIG_URL="https://ziglang.org/download/${ZIG_VERSION}/zig-x86_64-linux-${ZIG_VERSION}.tar.xz"
          ZIG_SHA256="3581863e3cbcfd0fce0efc682ce7e9e93da96668a977791d356a26d2a7e9b17a" ;;
  aarch64) ZIG_URL="https://ziglang.org/download/${ZIG_VERSION}/zig-aarch64-linux-${ZIG_VERSION}.tar.xz"
           ZIG_SHA256="a1546d5646eb184437918d6635ca6b762a0e889eac09cef720ee7a1ed3fe7795" ;;
  *) echo "unsupported arch $(uname -m) for pinned Zig" >&2; exit 1 ;;
esac
if command -v zig >/dev/null 2>&1 && zig version 2>/dev/null | grep -q "^0\.17\."; then
  ZIG=zig
else
  echo "fetching pinned Zig ${ZIG_VERSION}"
  curl -fsSL --retry 3 --retry-delay 2 -o /tmp/zig.tar.xz "$ZIG_URL"
  echo "$ZIG_SHA256  /tmp/zig.tar.xz" | sha256sum --check
  rm -rf /tmp/zigdist
  mkdir -p /tmp/zigdist
  tar -xJf /tmp/zig.tar.xz -C /tmp/zigdist --strip-components=1
  ZIG=/tmp/zigdist/zig
  "$ZIG" version
fi
rm -rf /tmp/ghostty-vt /tmp/ghostty-vt-deps
mkdir -p /tmp/ghostty-vt /tmp/ghostty-vt-deps
tar -xzf "%{_sourcedir}/libghostty-vt-%{ghostty_vt_version}.tar.gz" -C /tmp/ghostty-vt --strip-components=1
tar -xzf "%{_sourcedir}/libghostty-vt-%{ghostty_vt_version}-deps.tar.gz" -C /tmp/ghostty-vt-deps --strip-components=1
# Zig's cache must start empty, otherwise a stale archive can crash the build
# with "reached unreachable code".
export ZIG_GLOBAL_CACHE_DIR=$(mktemp -d)
(cd /tmp/ghostty-vt && DESTDIR="%{stage}" "$ZIG" build \
  --prefix "%{_prefix}" --prefix-lib-dir "%{_lib}" \
  --system /tmp/ghostty-vt-deps \
  -Doptimize=ReleaseFast -Dcpu=baseline)
rm -rf "$ZIG_GLOBAL_CACHE_DIR"
# Provide the private pkg-config name cutefish-terminal looks for.
# Write it ourselves instead of reusing upstream's libghostty-vt-static.pc:
# that file puts the absolute archive path in Libs, and CMake hands an
# absolute /path/lib.a to the compiler as a raw link flag, which lands
# *before* the objects on the command line.  GNU ld then never pulls the
# archive's members in, so cutefish-terminal fails with "undefined
# reference" to every ghostty_* symbol even though the library is there.
# -L/-l land in the normal library list (after the objects) instead, and
# the private archive name keeps -l from picking the shared library that
# upstream also installs beside it.
STAGE_PKGCONFIG="%{stage}%{_libdir}/pkgconfig"
mkdir -p "$STAGE_PKGCONFIG"
install -m 644 "%{stage}%{_libdir}/libghostty-vt.a" \
    "%{stage}%{_libdir}/libcutefish-ghostty-vt.a"
cat > "$STAGE_PKGCONFIG/cutefish-ghostty-vt.pc" <<'PC_EOF'
prefix=%{stage}%{_prefix}
libdir=${prefix}/%{_lib}
includedir=${prefix}/include

Name: cutefish-ghostty-vt
Description: libghostty-vt, static, for building Cutefish
Version: %{ghostty_vt_version}
Cflags: -I${includedir} -DGHOSTTY_STATIC
Libs: -L${libdir} -lcutefish-ghostty-vt -lm
PC_EOF
export PKG_CONFIG_PATH="%{stage}%{_libdir}/pkgconfig:%{stage}%{_datadir}/pkgconfig:${PKG_CONFIG_PATH:-}"
pkg-config --modversion cutefish-ghostty-vt
}
build_one cutefish-terminal-%{version}
build_one xdg-desktop-portal-cutefish-%{version}
build_one cutefish-settings-%{version}
build_one cutefish-system-monitor-%{version}
build_one cutefish-text-editor-%{version}
build_one cutefish-video-player-%{version}
build_one cutefish-calendar-%{version}
build_one cutefish-calculator-%{version}
build_one cutefish-preview-%{version}
build_one cutefish-clock-%{version}
build_one cutefish-disk-utility-%{version}
build_one cutefish-compositor-%{version} \
    -DCUTEFISH_PAM_CONFIG=%{_builddir}/%{name}-%{version}/cutefish-compositor-%{version}/data/cutefish-auth-fedora
build_one cutefish-wallpapers-%{version}

# cutefish-computer-use is Rust, not CMake.  Its .cargo/config.toml replaces
# crates.io with Debian's /usr/share/cargo/registry, which does not exist on
# Fedora, so drop it and let cargo resolve the crates (Copr allows network).
(cd cutefish-computer-use-%{version} && \
    rm -rf .cargo && \
    CARGO_HOME="$PWD/../cargo-home" CARGO_NET_OFFLINE=false \
    cargo build --release && \
    install -Dm755 target/release/cutefish-computer-use \
        "%{stage}%{_bindir}/cutefish-computer-use")

%install
# Everything was installed into %{stage} by %build; rpmbuild emptied
# %{buildroot} before this section, so it has to be filled from there.
cp -a %{stage}/. %{buildroot}/

# libghostty-vt is a private, static build dependency of cutefish-terminal
# (which links it in), not something this package should ship or that any
# other package should see.
rm -rf %{buildroot}%{_includedir}/ghostty \
       %{buildroot}%{_libdir}/libghostty-vt.a \
       %{buildroot}%{_libdir}/libghostty-vt.so* \
       %{buildroot}%{_libdir}/libcutefish-ghostty-vt.a \
       %{buildroot}%{_libdir}/pkgconfig/libghostty-vt*.pc \
       %{buildroot}%{_libdir}/pkgconfig/cutefish-ghostty-vt.pc \
       %{buildroot}%{_libdir}/cmake/ghostty-vt

install -d %{buildroot}%{_prefix}/lib/tmpfiles.d
install -m 644 %{SOURCE22} \
    %{buildroot}%{_prefix}/lib/tmpfiles.d/cutefish-dm.conf

# The PAM substack has no upstream equivalent, so unlike the two stacks
# replaced inside the source tree it is installed directly.
install -m 644 %{SOURCE23} \
    %{buildroot}%{_sysconfdir}/pam.d/cutefish-dm-auth-substack

# Each component installs its own gettext domain (cutefish-toolkit,
# cutefish-core, ...), so match all of them instead of just `cutefish`.
%find_lang %{name} --all-name

%pre dm
getent group cutefish-greeter >/dev/null || groupadd -r cutefish-greeter
getent passwd cutefish-greeter >/dev/null || \
    useradd -r -g cutefish-greeter -d /var/lib/cutefish-greeter \
        -s /sbin/nologin -c 'Cutefish greeter' -m cutefish-greeter

%post core
# The systemd macros take the complete unit list on one line: RPM ends a macro
# invocation at the newline, so shell line continuations would turn the
# remaining units into stray commands in the scriptlet.
%systemd_post cutefish-applications-folder.service cutefish-locales.service cutefish-privacy.service

%preun core
%systemd_preun cutefish-applications-folder.service cutefish-locales.service cutefish-privacy.service

%postun core
%systemd_postun_with_restart cutefish-applications-folder.service cutefish-locales.service cutefish-privacy.service

%post dm
install -d -m 700 -o cutefish-greeter -g cutefish-greeter \
    /var/lib/cutefish-greeter
systemd-tmpfiles --create %{_prefix}/lib/tmpfiles.d/cutefish-dm.conf >/dev/null 2>&1 || :
%systemd_post cutefish-dm.service
# Give the DM the SELinux domain Fedora uses for display managers, as GDM,
# LightDM and SDDM have.  Without it pam_selinux cannot transition the
# greeter into the user's session domain.
if command -v selinuxenabled >/dev/null 2>&1 && selinuxenabled; then
    fcontext() {
        semanage fcontext -a -t "$2" "$1" 2>/dev/null ||
            semanage fcontext -m -t "$2" "$1" 2>/dev/null || :
    }
    fcontext '/usr/bin/cutefish-dm' 'xdm_exec_t'
    fcontext '/run/cutefish-dm(/.*)?' 'xdm_var_run_t'
    fcontext '/var/lib/cutefish-dm(/.*)?' 'xdm_var_lib_t'
    fcontext '/var/lib/cutefish-greeter(/.*)?' 'xdm_var_lib_t'
    restorecon -R /usr/bin/cutefish-dm /var/lib/cutefish-dm \
        /var/lib/cutefish-greeter 2>/dev/null || :
fi

%preun dm
%systemd_preun cutefish-dm.service

%postun dm
%systemd_postun_with_restart cutefish-dm.service

%files
%license cutefish-toolkit-%{version}/LICENSE

%files toolkit
%license cutefish-toolkit-%{version}/LICENSE
%{_libdir}/libcutefish-toolkit*
# The toolkit installs two public header trees: the UI headers under
# /usr/include/cutefish-toolkit and, since the upstream rename, the base
# library's headers under /usr/include/cutefish-toolkit-base.
%{_includedir}/cutefish-toolkit/
%{_includedir}/cutefish-toolkit-base/
%{_libdir}/cmake/CutefishToolkit/

%files framework
%license cutefish-framework-%{version}/LICENSE
%{_libdir}/libcutefish-*-client.so*
%{_libdir}/libcutefish-files*.so*
%{_libdir}/libcutefish-pdf.so*
%{_includedir}/cutefish/
%{_libdir}/cmake/CutefishClients/
%{_libdir}/cmake/CutefishFiles/
%{_libdir}/cmake/CutefishPdf/

%files qt-plugins
%license cutefish-qt-plugins-%{version}/LICENSE
%{_libdir}/libcutefish-qt-scrolling*.so
%{_libdir}/qt6/plugins/platformthemes/libcutefishplatformtheme.so
%{_libdir}/qt6/plugins/imageformats/libqsvg-rsvg.so
%{_libdir}/qt6/plugins/imageformats/libqheif.so
%{_libdir}/qt6/plugins/imageformats/libqjxl.so

%files icons
%license cutefish-icons-%{version}/LICENSE
%{_datadir}/icons/Cutefish/

%files core
%license cutefish-core-%{version}/LICENSE
%{_bindir}/cutefish-appruntime
%{_bindir}/cutefish-polkit-agent
%{_bindir}/cutefish-services
%{_bindir}/cutefish-session
%{_bindir}/cutefish-wayland-session
%{_libexecdir}/cutefish-applications-folder
%{_libexecdir}/cutefish-locales
%{_libexecdir}/cutefish-privacy
%{_libexecdir}/cutefish-screenrecorder
%{_prefix}/lib/modules-load.d/cutefish-ddc.conf
%{_prefix}/lib/udev/rules.d/60-cutefish-ddc.rules
%{_prefix}/lib/udev/rules.d/60-cutefish-privacy.rules
%{_prefix}/lib/systemd/system/cutefish-applications-folder.service
%{_prefix}/lib/systemd/system/cutefish-locales.service
%{_prefix}/lib/systemd/system/cutefish-privacy.service
%{_prefix}/lib/systemd/user/cutefish-session.target
%{_prefix}/lib/systemd/user/xdg-document-portal.service.d/cutefish-session.conf
%{_datadir}/applications/cutefish-mimeapps.list
%{_datadir}/cutefish-services/
%{_datadir}/dbus-1/system.d/org.cutefish.ApplicationsFolder.conf
%{_datadir}/dbus-1/system.d/org.cutefish.Locales.conf
%{_datadir}/dbus-1/system.d/org.cutefish.Privacy.conf
%{_datadir}/dbus-1/system-services/org.cutefish.ApplicationsFolder.service
%{_datadir}/dbus-1/system-services/org.cutefish.Locales.service
%{_datadir}/dbus-1/system-services/org.cutefish.Privacy.service
%{_datadir}/polkit-1/actions/org.cutefish.applications-folder.policy
%{_datadir}/polkit-1/actions/org.cutefish.locales.policy
%{_datadir}/polkit-1/actions/org.cutefish.privacy.policy
%{_datadir}/wayland-sessions/cutefish-wayland.desktop
%config(noreplace) %{_sysconfdir}/fonts/conf.d/56-cutefish-sans.conf

%files dm
%license cutefish-dm-%{version}/LICENSE
%{_bindir}/cutefish-dm
%{_libexecdir}/cutefish-dm-helper
%{_libexecdir}/cutefish-dm-session
%{_prefix}/lib/systemd/system/cutefish-dm.service
%{_prefix}/lib/systemd/user/*/cutefish-dm.conf
%{_prefix}/lib/tmpfiles.d/cutefish-dm.conf
%{_datadir}/dbus-1/system.d/org.cutefish.DisplayManager.conf
%config(noreplace) %{_sysconfdir}/pam.d/cutefish-dm
%config(noreplace) %{_sysconfdir}/pam.d/cutefish-dm-auth-substack
%config(noreplace) %{_sysconfdir}/pam.d/cutefish-dm-greeter

%files filemanager
%license cutefish-filemanager-%{version}/LICENSE
%{_bindir}/cutefish-filemanager
%{_libexecdir}/cutefish-filemanager-daemon
%{_libexecdir}/cutefish-mountd
%{_datadir}/applications/cutefish-filemanager.desktop
%{_datadir}/dbus-1/services/org.cutefish.FileManager1.service
%{_datadir}/dbus-1/services/org.cutefish.FileOperations.service
%{_datadir}/dbus-1/services/org.cutefish.FilePreview.service
%{_datadir}/dbus-1/services/org.cutefish.Mounts1.service
%{_datadir}/polkit-1/rules.d/60-cutefish-filemanager.rules

%files terminal
%license cutefish-terminal-%{version}/LICENSE
%{_bindir}/cutefish-terminal
%{_datadir}/applications/cutefish-terminal.desktop
%{_datadir}/cutefish-terminal/

%files -n xdg-desktop-portal-cutefish
%license xdg-desktop-portal-cutefish-%{version}/LICENSE
%{_libexecdir}/xdg-desktop-portal-cutefish
%{_prefix}/lib/systemd/user/xdg-desktop-portal-cutefish.service
%{_datadir}/dbus-1/services/org.freedesktop.impl.portal.desktop.cutefish.service
%{_datadir}/xdg-desktop-portal/cutefish-portals.conf
%{_datadir}/xdg-desktop-portal/portals/cutefish.portal

%files settings
%license cutefish-settings-%{version}/LICENSE
%{_bindir}/cutefish-settings
%{_datadir}/applications/cutefish-settings.desktop
%{_datadir}/cutefish-settings/
%{_datadir}/polkit-1/rules.d/60-cutefish-datetime.rules
%{_datadir}/polkit-1/rules.d/60-cutefish-device-name.rules

%files system-monitor
%license cutefish-system-monitor-%{version}/LICENSE
%{_bindir}/cutefish-system-monitor
%{_datadir}/applications/cutefish-system-monitor.desktop

%files text-editor
%license cutefish-text-editor-%{version}/LICENSE
%{_bindir}/cutefish-text-editor
%{_datadir}/applications/cutefish-text-editor.desktop

%files video-player
%license cutefish-video-player-%{version}/LICENSE
%{_bindir}/cutefish-video-player
%{_datadir}/applications/cutefish-video-player.desktop

%files calendar
%license cutefish-calendar-%{version}/LICENSE
%{_bindir}/cutefish-calendar
%{_bindir}/cutefish-calendar-reminders
%{_datadir}/applications/cutefish-calendar.desktop
%config(noreplace) %{_sysconfdir}/xdg/autostart/cutefish-calendar-reminders.desktop

%files calculator
%license cutefish-calculator-%{version}/LICENSE
%{_bindir}/cutefish-calculator
%{_datadir}/applications/cutefish-calculator.desktop

%files preview
%license cutefish-preview-%{version}/LICENSE
%{_bindir}/cutefish-preview
%{_datadir}/applications/cutefish-preview.desktop

%files clock
%license cutefish-clock-%{version}/LICENSE
%{_bindir}/cutefish-clock
%{_bindir}/cutefish-clock-alarms
%{_datadir}/applications/cutefish-clock.desktop
%{_datadir}/dbus-1/services/org.cutefish.Clock.service
%{_datadir}/dbus-1/services/org.cutefish.ClockAlarms.service
%config(noreplace) %{_sysconfdir}/xdg/autostart/cutefish-clock-alarms.desktop

%files disk-utility
%license cutefish-disk-utility-%{version}/LICENSE
%{_bindir}/cutefish-disk-utility
%{_datadir}/applications/cutefish-disk-utility.desktop

%files computer-use
%license cutefish-computer-use-%{version}/LICENSE
%{_bindir}/cutefish-computer-use

%files compositor
# The upstream install already drops LICENSE and the protocol XML files into
# the licenses directory under /usr/share, so an extra license macro line
# would list the same file twice.
%{_bindir}/cutefish-compositor
%{_bindir}/cutefish-displayctl
%{_bindir}/cutefish-screenshot
%{_libexecdir}/cutefish-auth-helper
%{_datadir}/applications/cutefish-screenshot.desktop
%{_datadir}/applications/cutefish-overview.desktop
%{_datadir}/cutefish-compositor/
%{_datadir}/licenses/cutefish-compositor/
%config(noreplace) %{_sysconfdir}/pam.d/cutefish-auth
# Fingerprint half of the lock-screen stack; upstream installs it next to
# cutefish-auth. pam_fprintd is optional at run time, the helper only starts
# it when the module is present, so it is not a Requires.
%config(noreplace) %{_sysconfdir}/pam.d/cutefish-auth-fingerprint

%files wallpapers
%license cutefish-wallpapers-%{version}/LICENSE
%{_datadir}/backgrounds/cutefishos/
%{_datadir}/cutefish/avatars/

%files l10n -f %{name}.lang

%files desktop

%changelog
* Tue Dec 01 2026 Bloom Perez <valenplayer3000+code@gmail.com> - 0.1.0-1
- Add cutefish-computer-use to the nightly snapshot.

* Tue Dec 01 2026 Bloom Perez <valenplayer3000+code@gmail.com> - 0.1.0-1
- Add cutefish-clock and cutefish-disk-utility to the nightly snapshot.

* Tue Nov 17 2026 Bloom Perez <valenplayer3000+code@gmail.com> - 0.1.0-1
- Nightly snapshot of the Cutefish desktop environment, packaged from the
  current upstream branches of the github.com/cutefishos repositories.
