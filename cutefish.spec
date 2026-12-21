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

# The nightly tarballs carry no .git metadata, so the "fallback to git" paths
# in upstream CMake would bake in "git" as the version string.
%global cmake_common -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=%{_prefix} -DCMAKE_CXX_STANDARD=17 -DGIT_BRANCH=main -DGIT_COMMIT_HASH=%{version} -DCMAKE_SKIP_INSTALL_RPATH=ON

# The GUI subpackages carry almost no ELF binaries; their QML/plugins payload
# is what makes the desktop.  Auto-requires would only add noise.
%global __requires_exclude_from ^%{_datadir}/.*$

Name:           cutefish
Version:        %{version}
Release:        1^%{nightly_date}git%{nightly_run}%{?dist}
Summary:        Cutefish desktop environment (nightly snapshot)

License:        GPL-2.0-or-later AND GPL-3.0-or-later AND BSD-3-Clause AND MIT AND LGPL-3.0-or-later
URL:            https://github.com/cutefishos
# Single-monorepo source.  .github/fetch-sources.sh packs the 21 repos (at the
# commits pinned in sources.lock) into this tarball, and the nightly workflow
# publishes it as a GitHub release asset before the Copr build runs.
Source0:        cutefish-%{version}.tar.gz
# Lockfile that records the 21 upstream commits this source snapshot was cut
# from.  Not used during the build, carried for traceability.
Source1:        sources.lock
# Monolithic packages v0.8 (0.8-2) as a local APT repo layout (main/ + *.deb),
# downloaded by scripts/fetch-sources.sh so the build does not need the
# network.  Its deb payloads are unpacked into the monorepo layout here in
# %%prep; the git sources below overlay the actively-maintained components.
Source2:        cutefish-monolithic-v0.8.tar.gz
Source3:        skia-m124-optional.tar.gz
# The kscreenlocker build depends on X11 headers and KScreen headers that no
# other component pulls in.
BuildRequires:  pkgconfig(xcb-keysyms)
BuildRequires:  libkscreen-qt5-devel
BuildRequires:  kf5-kdeclarative-devel
BuildRequires:  kf5-kconfigwidgets-devel
BuildRequires:  kf5-kdbusaddons-devel
BuildRequires:  kf5-kxmlgui-devel
BuildRequires:  kf5-solid-devel
BuildRequires:  pkgconfig(x11)
BuildRequires:  pkgconfig(xcb)
BuildRequires:  pkgconfig(xcb-icccm)
BuildRequires:  pkgconfig(xcb-image)
BuildRequires:  pkgconfig(xcb-keysyms)
BuildRequires:  pkgconfig(xcb-composite)
BuildRequires:  pkgconfig(xcb-randr)
BuildRequires:  pkgconfig(xcb-shm)
BuildRequires:  pkgconfig(xcb-util)
BuildRequires:  pkgconfig(xcb-dpms)
BuildRequires:  pkgconfig(xcb-xfixes)
BuildRequires:  pkgconfig(xcb-sync)
BuildRequires:  pkgconfig(xcb-damage)
BuildRequires:  pkgconfig(sm)
BuildRequires:  pkgconfig(xtst)
BuildRequires:  pkgconfig(xcursor)
BuildRequires:  pkgconfig(xfixes)
BuildRequires:  pkgconfig(xext)
BuildRequires:  pkgconfig(xdamage)
BuildRequires:  pkgconfig(xft)
BuildRequires:  pkgconfig(fontconfig)
BuildRequires:  pkgconfig(freetype2)
BuildRequires:  pkgconfig(harfbuzz)
BuildRequires:  pkgconfig(libcanberra)
BuildRequires:  pkgconfig(libpulse)
BuildRequires:  pkgconfig(libpipewire-0.3)
BuildRequires:  pkgconfig(libcap)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(gbm)
BuildRequires:  pkgconfig(egl)
BuildRequires:  pkgconfig(epoxy)
BuildRequires:  pkgconfig(xkbcommon)
BuildRequires:  pkgconfig(xkbfile)
BuildRequires:  pkgconfig(libinput)
BuildRequires:  pkgconfig(udev)
BuildRequires:  pkgconfig(libudev)
BuildRequires:  pkgconfig(libseat)
BuildRequires:  pkgconfig(libxcvt)
BuildRequires:  pkgconfig(libdisplay-info)
BuildRequires:  pkgconfig(liblcms2)
BuildRequires:  pkgconfig(wayland-server)
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  pkgconfig(wayland-cursor)
BuildRequires:  pkgconfig(wayland-egl)
BuildRequires:  pkgconfig(wayland-protocols)
BuildRequires:  pkgconfig(wayland-scanner)
BuildRequires:  pkgconfig(polkit-qt5-1)
BuildRequires:  pkgconfig(polkit-agent-1)
BuildRequires:  pkgconfig(dbusmenu-qt5)
BuildRequires:  pkgconfig(libqtxdg)
BuildRequires:  pkgconfig(libstatgrab)
BuildRequires:  pkgconfig(libnm)
BuildRequires:  pkgconfig(libcurl)
BuildRequires:  pkgconfig(libpng)
BuildRequires:  pkgconfig(pam)
BuildRequires:  pkgconfig(zlib)
BuildRequires:  pkgconfig(icu-uc)
BuildRequires:  pkgconfig(openssl)
# kwin-effect-rounded-corners reads the X11 decoration geometry from the
# app's _NET_WM_WINDOW_TYPE/_GTK_FRAME_EXTENTS on the xcb connection.
BuildRequires:  qt5-qtbase-private-devel
BuildRequires:  qt5-qtx11extras-devel
BuildRequires:  libxcb-devel
# kscreenlocker needs the greeter's PAM service dir
BuildRequires:  pam-devel
# cutefish-screenshot reads the global cursor image for the "include cursor"
# toggle via xcb_xfixes_get_cursor_image.
BuildRequires:  pkgconfig(xcb-xfixes)
BuildRequires:  pkgconfig(xcb-image)
# The daemon's XSettings manager talks to the X server directly (fonts, DPI,
# theme names) over xcb/xcb-icccm.
BuildRequires:  pkgconfig(xcb-icccm)
BuildRequires:  pkgconfig(xcb-util)
# mpv so the video player's Qt wrapper can link against it.
BuildRequires:  pkgconfig(mpv)
# terminal: libghostty-vt (staged, below) is a Zig-built static archive that
# needs the zig toolchain plus pandoc for its terminfo manpage.
BuildRequires:  zig
BuildRequires:  pandoc
# sddm-theme: the login greeter QML imports QtMultimedia for the animated
# wave/video background.
BuildRequires:  qt5-qtmultimedia-devel
# terminal: real PTY + process control (replaces the old stub terminal).
BuildRequires:  qt5-qtbase-private-devel
# cutefish-computer-use: a Rust Tauri sidecar that drives Qt/GTK4 apps over
# D-Bus/AT-SPI2.  The .cargo/config.toml in the source replaces crates.io
# with /usr/share/cargo/registry (a Debian path), so the build drops it and
# resolves crates from crates.io at build time.
BuildRequires:  rust
BuildRequires:  cargo
BuildRequires:  pkgconfig(atspi-2)
BuildRequires:  pkgconfig(glib-2.0)
# filemanager: thumbnailers and kio-extras metadata (thumbnail.desktop) come
# from kio-extras; taglib for audio metadata.
BuildRequires:  pkgconfig(taglib)
BuildRequires:  kf5-kio-devel
BuildRequires:  kf5-solid-devel
BuildRequires:  systemd-rpm-macros

# The desktop stack is x86_64-only in practice (kwin/libinput forks, Qt 5
# private headers, the prebuilt kwin-x11 plumbing).  Other arches can be added
# once someone actually builds them.
ExclusiveArch:  x86_64

Requires:       %{name}-core = %{version}-%{release}
Requires:       %{name}-daemon = %{version}-%{release}
Requires:       %{name}-filemanager = %{version}-%{release}
Requires:       %{name}-terminal = %{version}-%{release}
Requires:       %{name}-screenshot = %{version}-%{release}
Requires:       %{name}-launcher = %{version}-%{release}
Requires:       %{name}-dock = %{version}-%{release}
Requires:       %{name}-statusbar = %{version}-%{release}
Requires:       %{name}-settings = %{version}-%{release}
Requires:       %{name}-icons = %{version}-%{release}
# Legacy (kded-based) qt-plugins; only built when --with qtplugins is set.
%{?_with_qtplugins:Requires:       %{name}-qt-plugins = %{version}-%{release}}
Requires:       %{name}-kwin-plugins = %{version}-%{release}
Requires:       %{name}-wallpapers = %{version}-%{release}
Requires:       %{name}-gtk-themes = %{version}-%{release}
Requires:       %{name}-sddm-theme = %{version}-%{release}
Requires:       %{name}-updator = %{version}-%{release}
Requires:       %{name}-debinstaller = %{version}-%{release}
Requires:       %{name}-screenlocker = %{version}-%{release}
Requires:       %{name}-cursor-themes = %{version}-%{release}
Requires:       %{name}-plymouth = %{version}-%{release}
Requires:       %{name}-appmotor = %{version}-%{release}
Requires:       %{name}-calculator = %{version}-%{release}
Requires:       %{name}-calendar = %{version}-%{release}
Requires:       %{name}-computer-use = %{version}-%{release}
Requires:       %{name}-disk-utility = %{version}-%{release}
Requires:       %{name}-texteditor = %{version}-%{release}
Requires:       %{name}-videoplayer = %{version}-%{release}
Requires:       %{name}-preview = %{version}-%{release}
Requires:       %{name}-clock = %{version}-%{release}
Requires:       %{name}-compositor = %{version}-%{release}
Requires:       %{name}-l10n = %{version}-%{release}

%description
CutefishOS is a Linux desktop environment built on Qt and KDE Frameworks 5,
with a macOS-like layout (global menu, dock, top bar) and its own file
manager, settings center, terminal, launcher and screenshot tool.

This package is a convenience metapackage that pulls in the whole desktop.

%package core
Summary:        Core session and shared library for the Cutefish desktop
Requires:       dbus-x11
Requires:       polkit
Requires:       xorg-x11-xinit
# The session xinitrc execs ck-xdg-desktop-portal (a small wrapper that starts
# the portal + the cutefish backend) and runs qdbus for the logout shortcut.
Requires:       cutefish-xdg-desktop-portal
Requires:       qt5-qttools
%description core
The session starter (startcutefish), the cutefish-session D-Bus service, the
shared libcutefish library, and the Xsession/lightdm desktop entry.

%package daemon
Summary:        System daemon for the Cutefish desktop
Requires:       %{name}-core = %{version}-%{release}
%description daemon
The cutefish-daemon service (settings, power, network, theming) and the
cutefish-notificationd notification daemon.

%package filemanager
Summary:        File manager for the Cutefish desktop
Requires:       %{name}-core = %{version}-%{release}
%description filemanager
The Cutefish file manager, desktop folder view, and the
libcutefishmimetype/fm shared libraries.

%package terminal
Summary:        Terminal emulator for the Cutefish desktop
Requires:       %{name}-core = %{version}-%{release}
%description terminal
The Cutefish terminal emulator (Qt 5 + QMLTermWidget).

%package screenshot
Summary:        Screenshot tool for the Cutefish desktop
Requires:       %{name}-core = %{version}-%{release}
%description screenshot
The Cutefish screenshot utility.

%package launcher
Summary:        Full-screen application launcher for the Cutefish desktop
Requires:       %{name}-core = %{version}-%{release}
%description launcher
The Cutefish full-screen application launcher.

%package dock
Summary:        Application dock for the Cutefish desktop
Requires:       %{name}-core = %{version}-%{release}
%description dock
The Cutefish application dock.

%package statusbar
Summary:        Top status bar for the Cutefish desktop
Requires:       %{name}-core = %{version}-%{release}
%description statusbar
The Cutefish top panel (status bar, system tray, clock, control center entry).

%package settings
Summary:        Settings center for the Cutefish desktop
Requires:       %{name}-core = %{version}-%{release}
%description settings
The Cutefish settings application and its QML modules.

%package icons
Summary:        Crule icon theme for the Cutefish desktop
BuildArch:      noarch
%description icons
The Crule icon theme shipped with Cutefish.

%package qt-plugins
Summary:        Qt platform theme and widget style for the Cutefish desktop
Requires:       %{name}-core = %{version}-%{release}
# The platform theme dlopen()s the qgtk3 platformtheme plugin by soname at
# runtime (QLibrary, no DT_NEEDED) to read GTK fonts/colors.  Without it the
# theme silently degrades to the stock Qt look.
Requires:       qt5-qtbase-gui%{?_isa}
%description qt-plugins
Qt platform theme and widget style plugins that apply the Cutefish look and
feel (fonts, icons, palette, decorations) to Qt applications.

%package kwin-plugins
Summary:        KWin window decorations and effects for the Cutefish desktop
# The build is disabled (no plugins left to compile) and the subpackage ships
# no files.  Mark it noarch so the empty payload is valid.
BuildArch:      noarch
# Drag the old arch-specific build off upgrades.
Obsoletes:      %{name}-kwin-plugins < %{version}-%{release}
%description kwin-plugins
KWin plugins for the Cutefish desktop: the "ChromeOS" window decoration and
the rounded-corners effect.

%package wallpapers
Summary:        Default wallpapers for the Cutefish desktop
BuildArch:      noarch
%description wallpapers
The default wallpaper set shipped with Cutefish.

%package gtk-themes
Summary:        GTK themes for the Cutefish desktop
Requires:       %{name}-core = %{version}-%{release}
%description gtk-themes
GTK 2/3 themes that match the Cutefish light and dark appearance.

%package sddm-theme
Summary:        SDDM login theme for the Cutefish desktop
BuildArch:      noarch
Requires:       sddm
%description sddm-theme
The Cutefish SDDM login/greeter theme.

%package updator
Summary:        System update tool for the Cutefish desktop
Requires:       %{name}-core = %{version}-%{release}
%description updator
The Cutefish updater application (CutefishUpdator).

%package debinstaller
Summary:        Debian package installer helper for the Cutefish desktop
Requires:       %{name}-core = %{version}-%{release}
Requires:       dpkg
%description debinstaller
A small helper that installs local .deb packages by extracting their data
payload directly.  (It does not use APT; dpkg-deb is the only runtime
dependency.)

%package screenlocker
Summary:        Screen locker for the Cutefish desktop
Requires:       %{name}-core = %{version}-%{release}
%description screenlocker
The Cutefish screen locker (lock screen, greeter and helper).

%package cursor-themes
Summary:        Cursor themes for the Cutefish desktop
BuildArch:      noarch
%description cursor-themes
Nordzy cursor themes packaged for the Cutefish desktop.

%package plymouth
Summary:        Plymouth boot splash for the Cutefish desktop
BuildArch:      noarch
Requires:       plymouth
%description plymouth
A Plymouth boot splash theme that shows the Cutefish logo on a black
background.

%package appmotor
Summary:        Application launch accelerator for the Cutefish desktop
Requires:       %{name}-core = %{version}-%{release}
%description appmotor
cutefish-appmotor, a small booster that preloads common Qt/QML bits to make
Cutefish QML apps start faster.

%package calculator
Summary:        Calculator for the Cutefish desktop
Requires:       %{name}-core = %{version}-%{release}
%description calculator
The Cutefish calculator.

%package calendar
Summary:        Calendar for the Cutefish desktop
Requires:       %{name}-core = %{version}-%{release}
%description calendar
The Cutefish calendar.

%package texteditor
Summary:        Text editor for the Cutefish desktop
Requires:       %{name}-core = %{version}-%{release}
%description texteditor
The Cutefish text editor.

%package videoplayer
Summary:        Video player for the Cutefish desktop
Requires:       %{name}-core = %{version}-%{release}
%description videoplayer
The Cutefish video player.

%package preview
Summary:        Preview utility for the Cutefish desktop
Requires:       %{name}-core = %{version}-%{release}
%description preview
The Cutefish preview app.

%package clock
Summary:        Clock for the Cutefish desktop
Requires:       %{name}-core = %{version}-%{release}
%description clock
The Cutefish clock.

%package disk-utility
Summary:        Disk utility for the Cutefish desktop
Requires:       %{name}-core = %{version}-%{release}
%description disk-utility
The Cutefish disk utility.

%package computer-use
Summary:        Computer-use sidecar for the Cutefish desktop
Requires:       %{name}-core = %{version}-%{release}
%description computer-use
cutefish-computer-use, a Rust/Tauri sidecar that lets an agent drive
Qt/GTK4 apps over D-Bus and AT-SPI2.

%package compositor
Summary:        Wayland compositor and display manager for the Cutefish desktop
Requires:       %{name}-core = %{version}-%{release}
%description compositor
The Cutefish Wayland compositor (cutefish-compositor, cutefish-displayctl,
cutefish-screenshot for the native session).

%package wallpapers
Summary:        Wallpapers for the Cutefish desktop
BuildArch:      noarch
%description wallpapers
The default Cutefish wallpaper collection.

%package l10n
Summary:        Translations for the Cutefish desktop
BuildArch:      noarch
%description l10n
Translation files for the Cutefish desktop components.

%prep
%setup -q -n cutefish-%{version}

# Unpack the extra source tarballs that sit next to the main snapshot.
mkdir -p _extras
tar -xzf %{SOURCE26} -C _extras
mv _extras/cutefish-computer-use-* cutefish-computer-use-%{version}

# Apply patches (in order).  Each is idempotent-friendly (plain -p1).
%patch -P 0 -p1 -d cutefish-kwin-0.1.0
%patch -P 1 -p1 -d cutefish-kwin-0.1.0
%patch -P 2 -p1 -d cutefish-core-0.1.0
%patch -P 3 -p1 -d cutefish-screen-0.1.0
%patch -P 4 -p1 -d cutefish-daemon-0.1.0
%patch -P 5 -p1 -d cutefish-kwin-0.1.0
%patch -P 6 -p1 -d cutefish-videoplayer-0.1.0
%patch -P 7 -p1 -d cutefish-gtk-themes-0.1.0
%patch -P 8 -p1 -d cutefish-qt-plugins-0.1.0
%patch -P 9 -p1 -d cutefish-kscreenlocker-0.1.0
%patch -P 10 -p1 -d cutefish-settings-0.1.0
%patch -P 11 -p1 -d cutefish-screenlocker-0.1.0
%patch -P 12 -p1 -d cutefish-screenlocker-0.1.0
%patch -P 13 -p1 -d cutefish-core-0.1.0
%patch -P 14 -p1 -d cutefish-core-0.1.0
%patch -P 15 -p1 -d cutefish-daemon-0.1.0
%patch -P 16 -p1 -d cutefish-dock-0.1.0
%patch -P 17 -p1 -d cutefish-polkit-agent-0.1.0
%patch -P 18 -p1 -d cutefish-statusbar-0.1.0
%patch -P 19 -p1 -d cutefish-xdg-desktop-portal-0.1.0
%patch -P 20 -p1 -d cutefish-launcher-0.1.0
%patch -P 21 -p1 -d cutefish-screenshot-0.1.0
%patch -P 22 -p1 -d cutefish-compositor-0.1.0
%patch -P 23 -p1 -d cutefish-debinstaller-0.1.0
%patch -P 24 -p1 -d cutefish-settings-0.1.0
%patch -P 25 -p1 -d cutefish-compositor-0.1.0
%patch -P 26 -p1 -d cutefish-kwin-plugins-0.1.0
%patch -P 27 -p1 -d cutefish-screenshot-0.1.0
%patch -P 28 -p1 -d cutefish-screenshot-0.1.0
%patch -P 29 -p1 -d cutefish-texteditor-0.1.0
%patch -P 30 -p1 -d cutefish-videoplayer-0.1.0
%patch -P 31 -p1 -d cutefish-debinstaller-0.1.0
%patch -P 32 -p1 -d cutefish-sddm-theme-0.1.0
%patch -P 33 -p1 -d cutefish-sddm-theme-0.1.0
%patch -P 34 -p1 -d cutefish-updator-0.1.0
%patch -P 35 -p1 -d cutefish-plymouth-0.1.0
%patch -P 36 -p1 -d cutefish-daemon-0.1.0
%patch -P 37 -p1 -d cutefish-dock-0.1.0
%patch -P 38 -p1 -d cutefish-core-0.1.0
%patch -P 39 -p1 -d cutefish-daemon-0.1.0
%patch -P 40 -p1 -d cutefish-statusbar-0.1.0
%patch -P 41 -p1 -d cutefish-launcher-0.1.0
%patch -P 42 -p1 -d cutefish-filemanager-0.1.0
%patch -P 43 -p1 -d cutefish-settings-0.1.0
%patch -P 44 -p1 -d cutefish-icons-0.1.0
%patch -P 45 -p1 -d cutefish-settings-0.1.0
%patch -P 46 -p1 -d cutefish-screenlocker-0.1.0
%patch -P 47 -p1 -d cutefish-daemon-0.1.0
%patch -P 48 -p1 -d cutefish-core-0.1.0
%patch -P 49 -p1 -d cutefish-core-0.1.0
%patch -P 50 -p1 -d cutefish-launcher-0.1.0
%patch -P 51 -p1 -d cutefish-settings-0.1.0
%patch -P 52 -p1 -d cutefish-filemanager-0.1.0
%patch -P 53 -p1 -d cutefish-statusbar-0.1.0
%patch -P 54 -p1 -d cutefish-daemon-0.1.0
%patch -P 55 -p1 -d cutefish-screenshot-0.1.0
%patch -P 56 -p1 -d cutefish-screenlocker-0.1.0
%patch -P 57 -p1 -d cutefish-dock-0.1.0
%patch -P 58 -p1 -d cutefish-screenshot-0.1.0
%patch -P 59 -p1 -d cutefish-core-0.1.0
%patch -P 60 -p1 -d cutefish-qt-plugins-0.1.0
%patch -P 61 -p1 -d cutefish-daemon-0.1.0
%patch -P 62 -p1 -d cutefish-launcher-0.1.0
%patch -P 63 -p1 -d cutefish-statusbar-0.1.0
%patch -P 64 -p1 -d cutefish-statusbar-0.1.0
%patch -P 65 -p1 -d cutefish-dock-0.1.0
%patch -P 66 -p1 -d cutefish-daemon-0.1.0
%patch -P 67 -p1 -d cutefish-filemanager-0.1.0
%patch -P 68 -p1 -d cutefish-dock-0.1.0
%patch -P 69 -p1 -d cutefish-kwin-plugins-0.1.0
%patch -P 70 -p1 -d cutefish-compositor-0.1.0
%patch -P 71 -p1 -d cutefish-compositor-0.1.0


%build
# Leave every subproject's own build/ dir intact (some carry generated
# sources) and use a throwaway _build dir for the out-of-source cmake pass.
# %%{?_smp_mflags} is not defined on all rpm macros versions, so hardcode.
jobs="$(getconf _NPROCESSORS_ONLN 2>/dev/null || echo 1)"

# Several subprojects install pkg-config files that still point at /usr
# (or at an absolute builddir staging path) even when we pass a staged
# DESTDIR/prefix.  Rewrite those in place so later cmake/pkg-config calls
# resolve headers and libs from the staged sysroot, not the host.
fix_pc_prefix() {
    local pcdir="$1" prefix="$2"
    [ -d "$pcdir" ] || return 0
    while IFS= read -r -d '' pc; do
        sed -i \
            -e "s|^prefix=.*|prefix=${prefix}|" \
            -e "s|^exec_prefix=.*|exec_prefix=\${prefix}|" \
            -e "s|^libdir=.*|libdir=\${prefix}/%{_lib}|" \
            -e "s|^includedir=.*|includedir=\${prefix}/include|" \
            "$pc"
    done < <(find "$pcdir" -type f -name '*.pc' -print0)
}

# The staged tree is also what the runtime linker must see while the next
# subproject's cmake "try_run" probes execute freshly-built binaries.
export PKG_CONFIG_PATH="%{stage}%{_libdir}/pkgconfig:%{stage}%{_datadir}/pkgconfig:${PKG_CONFIG_PATH:-}"
export LD_LIBRARY_PATH="%{stage}%{_libdir}${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export LDFLAGS="-L%{stage}%{_libdir} ${LDFLAGS:-}"
export CMAKE_PREFIX_PATH="%{stage}%{_prefix}:%{stage}%{_libdir}/cmake${CMAKE_PREFIX_PATH:+:$CMAKE_PREFIX_PATH}"

build_one() {
    local src="$1"; shift
    rm -rf "$src/_build"
    cmake -S "$src" -B "$src/_build" -G Ninja \
        %{cmake_common} \
        -DCMAKE_PREFIX_PATH="%{stage}%{_prefix};%{stage}%{_libdir}/cmake" \
        -DCMAKE_INSTALL_RPATH="%{stage}%{_libdir}" \
        -DCMAKE_BUILD_RPATH="%{stage}%{_libdir}" \
        -DCMAKE_LIBRARY_PATH="%{stage}%{_libdir}" \
        -DCMAKE_INCLUDE_PATH="%{stage}/usr/include" \
        -DCMAKE_EXE_LINKER_FLAGS="-L%{stage}%{_libdir} -Wl,-rpath-link,%{stage}%{_libdir}" \
        -DCMAKE_SHARED_LINKER_FLAGS="-L%{stage}%{_libdir} -Wl,-rpath-link,%{stage}%{_libdir}" \
        -DCMAKE_MODULE_LINKER_FLAGS="-L%{stage}%{_libdir} -Wl,-rpath-link,%{stage}%{_libdir}" \
        "$@"
    cmake --build "$src/_build" -- -j"$jobs"
    DESTDIR="%{stage}" cmake --install "$src/_build"
    fix_pc_prefix "%{stage}%{_libdir}/pkgconfig" "%{stage}%{_prefix}"
    fix_pc_prefix "%{stage}%{_datadir}/pkgconfig" "%{stage}%{_prefix}"
    export PKG_CONFIG_PATH="%{stage}%{_libdir}/pkgconfig:%{stage}%{_datadir}/pkgconfig:${PKG_CONFIG_PATH:-}"
    export LD_LIBRARY_PATH="%{stage}%{_libdir}${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
    export LDFLAGS="-L%{stage}%{_libdir} ${LDFLAGS:-}"
    export CMAKE_PREFIX_PATH="%{stage}%{_prefix}:%{stage}%{_libdir}/cmake${CMAKE_PREFIX_PATH:+:$CMAKE_PREFIX_PATH}"
}

# Dependency order, deepest first.
build_one fishui-%{version}
# libcutefish is the shared runtime (with the QML module FishUI) that every
# other Cutefish component links to; it must land in the staged sysroot before
# anything else is built.
build_one libcutefish-%{version}
# cutefish-kwin installs its development headers under /usr/include/kwin,
# which is the same path Fedora's kwin-devel owns.  Dropping them into the
# staged sysroot lets every in-tree KWin plugin build against the staged
# headers first (and fail) before it can find the real system ones.  Only
# the runtime pieces are needed by later components.
build_one cutefish-kwin-%{version}
rm -rf %{stage}/usr/include/kwin \
       %{stage}/usr/include/kwin-x11 \
       %{stage}/usr/include/cutefish-kwin

build_one cutefish-audio-daemon-%{version}
build_one cutefish-system-backend-%{version}
build_one cutefish-networkmanager-%{version}
build_one cutefish-bluetooth-daemon-%{version}
build_one cutefish-polkit-agent-%{version}
build_one cutefish-xdg-desktop-portal-%{version}
build_one cutefish-plymouth-%{version}
build_one cutefish-sddm-theme-%{version}
build_one cutefish-core-%{version}
build_one cutefish-daemon-%{version}
build_one cutefish-appmotor-%{version}
build_one cutefish-filemanager-%{version}
# cutefish-screenshot ships a D-Bus service/desktop file that binds the
# PrintScreen key.  The compositor provides the same binding natively, so
# drop the conflicting service/desktop from the screenshot package and let
# the compositor own the key.
build_one cutefish-screenshot-%{version}
rm -f %{stage}%{_datadir}/dbus-1/services/org.cutefish.Screenshot.service \
      %{stage}%{_datadir}/applications/cutefish-screenshot.desktop

build_one cutefish-launcher-%{version}
build_one cutefish-dock-%{version}
build_one cutefish-statusbar-%{version}
build_one cutefish-settings-%{version}
build_one cutefish-updator-%{version}
build_one cutefish-debinstaller-%{version}
build_one cutefish-icons-%{version}
build_one cutefish-gtk-themes-%{version}
build_one cutefish-cursor-themes-%{version}
build_one cutefish-screenlocker-%{version} \
    -DCUTEFISH_PAM_SERVICE=cutefish-auth
build_one cutefish-screen-%{version} \
    -DQT_MAJOR_VERSION=5
# libghostty-vt is a private, static build dependency of cutefish-terminal.
# It is built from the ghostty tarball with Zig and staged as a .a + .pc,
# but nothing from it is shipped (the .a is linked into the terminal, and
# the .pc / headers are removed after the terminal build).
(
    cd ghostty-%{ghostty_vt_commit}
    # The Zig build reads /proc and /sys; in a sandboxed build those are
    # restricted, so point Zig at a writable cache and avoid the host's
    # global cache dir.
    export ZIG_GLOBAL_CACHE_DIR="$PWD/.zig-global-cache"
    export ZIG_LOCAL_CACHE_DIR="$PWD/.zig-local-cache"
    mkdir -p "$ZIG_GLOBAL_CACHE_DIR" "$ZIG_LOCAL_CACHE_DIR"
    zig build -Doptimize=ReleaseFast -Dapp-runtime=none
    # `zig build` produces the static lib and headers under zig-out/.
    install -Dm644 zig-out/lib/libghostty-vt.a \
        "%{stage}%{_libdir}/libcutefish-ghostty-vt.a"
    mkdir -p "%{stage}%{_includedir}/ghostty"
    cp -a zig-out/include/. "%{stage}%{_includedir}/ghostty/"
    mkdir -p "%{stage}%{_libdir}/pkgconfig"
    cat > "%{stage}%{_libdir}/pkgconfig/cutefish-ghostty-vt.pc" <<'PC_EOF'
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
# above (which are patched into the source to read an absolute path), the
# agent's PAM service name is "cutefish-polkit-agent" and we ship the file
# here, next to the locker stack.
install -D -m 644 %{SOURCE21} \
    %{buildroot}%{_sysconfdir}/pam.d/cutefish-polkit-agent

# The session wrapper (Source23) is what SDDM's Xsession runs.  It execs the
# compositor directly instead of going through /usr/bin/startx.
install -D -m 755 %{SOURCE23} %{buildroot}%{_bindir}/cutefish-xsession

# kscreenlocker greeter cache dir (tmpfiles.d) - the locker wants a
# /var/lib/kscreenlocker directory to store its cache.
install -D -m 644 %{SOURCE31} \
    %{buildroot}%{_prefix}/lib/tmpfiles.d/kscreenlocker.conf

%ldconfig_scriptlets core
%ldconfig_scriptlets filemanager

%files
# metapackage

%files core
%license cutefish-core-%{version}/LICENSE
%{_bindir}/startcutefish
%{_bindir}/cutefish-xsession
%{_bindir}/cutefish-session
%{_bindir}/cutefish-settings
%{_bindir}/cutefish-notificationd
%{_bindir}/cutefish-polkit-agent
%{_bindir}/cutefish-xembedsniproxy
%{_bindir}/cutefish-gmenuproxy
%{_bindir}/cutefish-permission-survey
%{_bindir}/cutefish-shutdown
%{_libdir}/libcutefish.so.*
%{_libdir}/libcutefishmpris2.so
%{_libdir}/libcutefishmimetype.so
%{_libdir}/qt5/qml/Cutefish/
%{_datadir}/xsessions/cutefish-xsession.desktop
%{_datadir}/cutefish-session/
%{_sysconfdir}/xdg/autostart/cutefish-gmenuproxy.desktop
%{_sysconfdir}/xdg/autostart/cutefish-polkit-agent.desktop
%{_sysconfdir}/xdg/autostart/cutefish-shutdown.desktop
%{_sysconfdir}/xdg/autostart/cutefish-xembedsniproxy.desktop
%{_sysconfdir}/xdg/menus/cutefish-applications.menu
%{_sysconfdir}/pam.d/cutefish-polkit-agent
%{_prefix}/lib/tmpfiles.d/cutefish-dm.conf
%{_prefix}/lib/tmpfiles.d/kscreenlocker.conf

%files daemon
%license cutefish-daemon-%{version}/LICENSE
%{_bindir}/cutefish-daemon
%{_bindir}/cutefish-notificationd
%{_datadir}/dbus-1/services/org.cutefish.Notification.service
%{_datadir}/dbus-1/services/org.cutefish.Settings.service
%{_sysconfdir}/xdg/autostart/cutefish-daemon.desktop

%files filemanager
%license cutefish-filemanager-%{version}/LICENSE
%{_bindir}/cutefish-filemanager
%{_bindir}/cutefish-desktop
%{_libdir}/libcutefishmimetype.so
%{_libdir}/qt5/qml/Cutefish/FileManager/
%{_datadir}/applications/cutefish-filemanager.desktop
%{_sysconfdir}/xdg/autostart/cutefish-desktop.desktop

%files terminal
%license cutefish-terminal-%{version}/LICENSE
%{_bindir}/cutefish-terminal
%{_datadir}/applications/cutefish-terminal.desktop
%{_datadir}/cutefish-terminal/

%files screenshot
%license cutefish-screenshot-%{version}/LICENSE
%{_bindir}/cutefish-screenshot

%files launcher
%license cutefish-launcher-%{version}/LICENSE
%{_bindir}/cutefish-launcher

%files dock
%license cutefish-dock-%{version}/LICENSE
%{_bindir}/cutefish-dock

%files statusbar
%license cutefish-statusbar-%{version}/LICENSE
%{_bindir}/cutefish-statusbar
%{_libdir}/qt5/qml/Cutefish/StatusBar/

%files settings
%license cutefish-settings-%{version}/LICENSE
%{_bindir}/cutefish-settings
%{_datadir}/applications/cutefish-settings.desktop
%{_datadir}/cutefish-settings/

%files icons
%license cutefish-icons-%{version}/LICENSE
%{_datadir}/icons/Crule/
%{_datadir}/icons/Crule-dark/

%files qt-plugins
%license cutefish-qt-plugins-%{version}/LICENSE
%dir %{_libdir}/qt5
%dir %{_libdir}/qt5/plugins
%dir %{_libdir}/qt5/plugins/platformthemes
%dir %{_libdir}/qt5/plugins/styles
%{_libdir}/qt5/plugins/platformthemes/libcutefishplatformtheme.so
%{_libdir}/qt5/plugins/styles/libcutefishstyle.so

%files kwin-plugins
# No files.  The rounded-corners/cursor-deco KWin plugins were dropped from
# the nightly source and nothing replaces them yet.  The subpackage remains
# only as a metapackage anchor so upgrades from older snapshots that shipped
# the plugins pull the newer (empty) build cleanly.

%files wallpapers
%license cutefish-wallpapers-%{version}/LICENSE
%{_datadir}/backgrounds/cutefishos/

%files gtk-themes
%license cutefish-gtk-themes-%{version}/LICENSE
%{_datadir}/themes/Cutefish/
%{_datadir}/themes/Cutefish-dark/
%{_datadir}/themes/Cutefish-light/

%files sddm-theme
%license cutefish-sddm-theme-%{version}/LICENSE
%{_datadir}/sddm/themes/cutefish/

%files updator
%license cutefish-updator-%{version}/LICENSE
%{_bindir}/cutefish-updator
%{_datadir}/applications/cutefish-updator.desktop
%{_datadir}/cutefish-updator/

%files debinstaller
%license cutefish-debinstaller-%{version}/LICENSE
%{_bindir}/cutefish-debinstaller
%{_datadir}/applications/cutefish-debinstaller.desktop

%files screenlocker
%license cutefish-screenlocker-%{version}/LICENSE
%{_bindir}/cutefish-screenlocker
%{_libdir}/libcutefish-screenlocker.so
%{_datadir}/cutefish-screenlocker/
%{_sysconfdir}/pam.d/cutefish-auth

%files cursor-themes
%license COPYING.cursors
%{_datadir}/icons/Cutefish-light/
%{_datadir}/icons/Cutefish-dark/
%{_datadir}/icons/Nordzy-cursors*/

%files plymouth
%license cutefish-plymouth-%{version}/LICENSE
%{_datadir}/plymouth/themes/cutefish/

%files appmotor
%license cutefish-appmotor-%{version}/LICENSE
%{_bindir}/cutefish-appmotor
%{_libdir}/libcutefish-appmotor-interface.so*

%files calculator
%license cutefish-calculator-%{version}/LICENSE
%{_bindir}/cutefish-calculator
%{_datadir}/applications/cutefish-calculator.desktop

%files calendar
%license cutefish-calendar-%{version}/LICENSE
%{_bindir}/cutefish-calendar
%{_datadir}/applications/cutefish-calendar.desktop

%files texteditor
%license cutefish-texteditor-%{version}/LICENSE
%{_bindir}/cutefish-texteditor
%{_datadir}/applications/cutefish-texteditor.desktop

%files videoplayer
%license cutefish-videoplayer-%{version}/LICENSE
%{_bindir}/cutefish-videoplayer
%{_datadir}/applications/cutefish-videoplayer.desktop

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
%{_libexecdir}/cutefish-vdagentd
%{_unitdir}/cutefish-vdagentd.service
%{_datadir}/applications/cutefish-screenshot.desktop
%{_datadir}/applications/cutefish-overview.desktop
%{_datadir}/cutefish-compositor/
%{_datadir}/licenses/cutefish-compositor/

%files l10n
# translations land under /usr/share/*/translations in the components that
# install them; collected here by owning the common dirs.
# (No single component owns the top-level l10n dir exclusively.)

%changelog
- Nightly snapshot of the Cutefish desktop environment, packaged from the
  current upstream branches of the github.com/cutefishos repositories.
