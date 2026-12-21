# Nightly snapshot of the Cutefish desktop environment, built from the 21
# github.com/cutefishos repositories in one source package.  See README.md
# and sources.lock for the list and the upstream commit each one tracks.
%global         forgeurl https://github.com/cutefishos
%global         version 0.1.0
%global         release_date 20241111

# Lockfile the sources were built from.  The build does not read this; it is
# parsed by .github/update-upstream-pins.sh, which regenerates this spec's
# Source lines, SHA256 checksums and %prep moves to match it.
%global         sources_lock %(pwd)/sources.lock

# Kwindowsystem, polkit-qt-1 and kscreenlocker are all published as 5.x for
# Plasma 5 (polkit-qt-1 0.114.0 is the last of that line).  The GitHub org
# mirrors carry no Qt 6/KF6 ports, so these use the last matching upstream
# release tarballs, not git snapshots.
%global         kwindowsystem_version 5.116.0
%global         polkit_qt1_version 0.114.0
%global         kscreenlocker_version 5.27.11

# Build against a known-good libghostty-vt commit instead of tip.  Upstream
# named this 1.3.0-dev, so the leading "v" is our own packaging tag, not
# ghostty's.
%global         ghostty_vt_version 1.3.0
%global         ghostty_vt_commit 169ea1946a3a96ca946d0cb17d8456943a5dfdb4

# cutefish-qt-plugins is a Qt platform theme (and widget style) that still
# depends on KDE Frameworks 5.  Fedora 40+ ships KF6 only, so the default
# build drops it.  The default build never touches this commit.
%global         qtplugins_version 0.5
%global         qtplugins_commit 0.5-11-gcdf5da8

# One staged sysroot for the whole build.  Every subproject installs here and
# every later subproject builds against what is already here, so the
# intra-Cutefish dependencies resolve without touching the real system.
%global         stage %{_builddir}/%{name}-%{version}-stage

# The nightly tarballs carry no .git metadata, so the "fallback to git" paths
# in upstream CMake would bake in "git" as the version string.
%global         cmake_common -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=%{_prefix} -DCMAKE_CXX_STANDARD=17 -DGIT_BRANCH=main -DGIT_COMMIT_HASH=%{version} -DCMAKE_SKIP_INSTALL_RPATH=ON

# The GUI subpackages carry almost no ELF binaries; their QML/plugins payload
# is what makes the desktop.  Auto-requires would only add noise.
%global         __requires_exclude_from ^%{_datadir}/.*$

Name:           cutefish
Version:        %{version}
Release:        1.%{release_date}%{?dist}
Summary:        Cutefish desktop environment

License:        GPL-2.0-or-later AND GPL-3.0-or-later AND BSD-3-Clause AND MIT AND LGPL-3.0-or-later
URL:            %{forgeurl}
# Single-monorepo source.  .github/fetch-sources.sh packs the 21 repos (at the
# commits pinned in sources.lock) into this tarball, and the nightly workflow
# publishes it as a GitHub release asset before the Copr build runs.
Source0:        cutefish-%{version}.tar.gz
Source26:       cutefish-computer-use-%{version}.tar.gz
# sources.lock is the single source of truth for the 21 upstream commits this
# snapshot was cut from.  .github/fetch-sources.sh reads it; the spec does not.
Source1:        sources.lock
# Cutefish is a Qt 5 desktop.  On Fedora 40+ the qmake-qt5 binary is just
# "qmake" (the qt5-qtbase-devel package), not "qmake-qt5".
Patch0:         patches/0001-cutefish-kwin-qmake-qt5.patch
# libcutefish reads the real screen size from KWin's display config
# (applyConfig -> onPrimaryScreenChanged -> screenGeometryChanged).  KWin's
# effect/overview path only ever called setVirtualDesktop / setCurrentDesktop
# and never applyConfig, so primaryScreenChanged() stayed empty and
# screenGeometry() returned the hardcoded 0,0,1920x1080 default.  The dock
# then anchored itself to that fictitious 1920x1080 box instead of the real
# output, which put it in the top-left corner.  Apply the config on startup
# and whenever the output layout changes so screenGeometry() tracks reality.
Patch1:         patches/0002-cutefish-kwin-screen-geometry.patch
# Two small build fixes for cutefish-core on gcc 14 / glibc 2.40:
#  - qcolor.h is used but never included in brightness.cpp (Qt 5.15's other
#    headers used to pull it in implicitly; gcc 14 is stricter).
#  - <sys/sysmacros.h> is no longer pulled in by <sys/types.h> on glibc 2.40,
#    so major() is undeclared in udevmanager.cpp.
Patch2:         patches/0003-cutefish-core-gcc14.patch
# Cutefish's debian/changelog version (0.8) sorts below the real libkscreen
# 5.27.x sonames that Fedora ships (libKF5Screen.so.8 / libKF5ScreenDpms.so.8).
# Leaving the 0.8.0 "compat" .so files in the package makes dnf prefer this
# package over Fedora's libkscreen and breaks KDE Plasma on upgrade.  Build
# the library so cutefish-settings can link against it, but do not install or
# ship those compat sonames.
Patch3:         patches/0004-cutefish-screen-drop-compat-so.patch
# cutefish-daemon still used the old org.freedesktop.Notifications
# IconData (iiibiiay) row stride, which rendered notification icons garbled
# (wrong colors / stride) on modern desktops.  Port it to the canonical
# stride formula (width * channels, rounded up to 4).  Keep this until the
# upstream daemon repo is fixed.
Patch4:         patches/0005-cutefish-daemon-notification-icon-stride.patch
# cutefish-kwin's bundled libinput fork still reads pressure the wlroots 0.12
# way (libinput_event_tablet_tool_get_pressure) and its QPainter code mixes
# the Qt 5 "QPoint() + ..." form with QRegion unions in ways gcc 14 rejects.
# Backport the pressure-axis fix and make the region arithmetic explicit.
Patch5:         patches/0006-cutefish-kwin-tablet-pressure-and-qpainter.patch
# cutefish-videoplayer is a Qt 5 app whose CMake file still used the Qt 6
# find_package(Qt6 ...) / Qt6:: / Qt6LinguistTools names, which meant the
# build never actually found Qt and failed.  Point it at Qt 5 instead.
Patch6:         patches/0007-cutefish-videoplayer-qt5-port.patch
# makeLoaders() in cutefish-gtk-themes reset every loader to 0 and never
# assigned the freshly built one.  The preview widget then dereferenced a null
# loader and segfaulted as soon as a theme was drawn (the window opened, then
# crashed).  Return the loader and its refcount like the original code did.
Patch7:         patches/0008-cutefish-gtk-themes-null-loader.patch
# The Qt platform theme dlopen()s libqgtk3.so at runtime (pure QLibrary, no
# DT_NEEDED), so a plain rpm auto-requires never picked it up.  Without this
# the theme silently falls back to the stock Qt appearance instead of the
# Cutefish GTK look.
Patch8:         patches/0009-cutefish-qtplugins-require-qgtk3.patch
# kscreenlocker (Plasma 5.27.11, KF5) is built against KF6 on this host.  The
# port is mechanical: KScreenLocker::KScreenLocker -> ScreenSaver::KScreenLocker
# targets, ECM/Qt/KF 5.27/5.100 -> 6.0, and a few KF6 header moves.
Patch9:         patches/0010-cutefish-kscreenlocker-kf6-port.patch
# cutefish-settings built ok, but at runtime it left warnings and a dead page:
#  - the "Default Applications" page used a SettingsUI/SettingsModel/...
#    QML module that was never installed, so clicking it produced a
#    "module SettingsUI is not installed" error and a blank page.
#  - every page did `import QtQuick.Layouts 1.0` (and History/effects imported
#    QtGraphicalEffects 1.0); Qt 6 ships these as unversioned modules, so
#    each page logged a "not installed" warning on load.
#  - saving from the Appearance page logged "TypeError: Cannot read property
#    'devicePixelRatio' of null" because it read Screen.devicePixelRatio
#    without guarding against a null Screen.
# These are all small QML/packaging fixes.
Patch10:        patches/0011-cutefish-settings-qml-fixes.patch
# cutefish-screenlocker authenticates through the system PAM "login" stack.
# On Fedora that stack includes pam_selinux.so close/open, which needs the
# caller to be root and tears down / restores the SELinux context around the
# session; running it as the unprivileged locker makes unlock fail.  Point the
# locker at a small, Fedora-specific "cutefish-auth" PAM service instead and
# install it.  (This is the packaging-side half; the matching .cpp change is
# in the patch below.)
Patch11:        patches/0012-cutefish-screenlocker-auth.patch
# The lock screen's PM/greeter UI, frameless/fullscreen lock window wiring
# and cutefish-auth PAM hookup.  Without this the locker is the bare
# authenticating view with no session buttons and no working Fedora auth.
Patch12:        patches/0013-lockscreen-pm-ui-and-auth.patch
# The 0.8 screen-brightness slider called brightnessctl (not shipped, not
# our backend) and libcutefish's setValue() only emitted a D-Bus signal, so
# the slider moved but the backlight never changed.  Make the slider write
# through the real D-Bus SetBrightness method and make the backend apply it.
Patch13:        patches/0014-brightness-slider-writes-dbus.patch
# Make the Qt/KDE file dialog the default (QT_QPA_PLATFORMTHEME=cutefish) and
# drop the X11 startup gate so the session can start on Wayland.
Patch14:        patches/0015-session-defaults-qt6-wayland.patch
# The top bar's "Control Center" button (and its Wi-Fi/Bluetooth/Battery/
# Dark-mode quick toggles) called DBus methods that the running daemon never
# registered, so clicks logged "No such method" and did nothing.  Expose a
# real Toggle/Show/Hide control interface on the daemon.
Patch15:        patches/0016-statusbar-control-center-dbus.patch
# The default-dock list hard-codes the pre-rename app IDs (cutefish-*, plus
# the terminal's old org.gnome.Ptyxis ID), so a fresh profile pins launchers
# that do not match any shipped .desktop file.  Update the defaults to the
# IDs this package actually installs.
Patch16:        patches/0017-dock-default-app-ids.patch
# polkit-qt-1 0.114.0 (the last Qt 5 release) still uses the old
# _detail_json / _detail_json_escape D-Bus names that the current polkit
# agent API has replaced, so the agent crashes on startup.  Port the two
# call sites to the new names.
Patch17:        patches/0018-polkit-qt1-dbus-detail-json.patch
# Port cutefish-statusbar, cutefish-dock and cutefish-launcher from the
# KF5 KWindowSystem API to the KF6 API (NET::OnAllDesktops ->
# NET::AllDesktops, plus the matching header/cmake moves).
Patch18:        patches/0019-statusbar-dock-launcher-kf6-kwindowsystem.patch
# The desktop session never registered an xdg-desktop-portal backend, so
# Flatpak and portal-using apps (screen sharing, file picker, settings) had
# no portal to talk to.  Ship the cutefish.portal descriptor and a
# portal.conf that points every interface at it.
Patch19:        patches/0020-xdg-desktop-portal-cutefish.patch
# The launcher reads its icon index from an on-disk cache and never rebuilt
# it when the (now XDG-merged) application dirs changed, so it showed a
# stale/empty app grid.  Rebuild the cache when it is stale and log the
# XDG dirs it scans.
Patch20:        patches/0021-launcher-rebuild-stale-icon-cache.patch
# Qt 6 port of the screenshot tool: the old Qt 5 grabWindow() / X11 path does
# not work on a Wayland session.  Use the Qt 6 screen-grab API instead.
Patch21:        patches/0022-screenshot-qt6-port.patch
# compositor: the bundled wlr-randr fork only applied mode/scale/pos and
# never sent wl_output::name/description or xdg-output metadata, so
# Qt 6 clients (the launcher, dock, statusbar) could not match a wl_output
# to an xdg-output and never mapped their layer surfaces.  Emit the
# wlroots-0.19-style output metadata and xdg-output fields.
Patch22:        patches/0023-compositor-wlr-randr-output-metadata.patch
# debinstaller: install a .deb by extracting its data payload directly
# (dpkg-deb path) instead of routing through APT, which is not the native
# package manager on Fedora and pulled in the wrong dependency chain.
Patch23:        patches/0024-debinstaller-deb-extract-not-apt.patch
# settings: the Wallpaper page never loaded the built-in wallpaper list and
# always fell back to a solid colour, because the wallpaper model was not
# wired to the installed wallpaper directory.
Patch24:        patches/0025-settings-wallpaper-model-and-defaults.patch
# compositor: honour the stored screen transform so rotated displays come up
# with the correct orientation instead of always defaulting to normal.
Patch25:        patches/0026-compositor-honour-screen-transform.patch
# kwin-plugins: rework the rounded-corners effect to a shader that samples
# the real window texture, so corners clip the actual pixels instead of
# painting an opaque mask over them.
Patch26:        patches/0027-kwin-rounded-corners-real-shader.patch
# screenshot: make the capture button actually save the shot (it used to
# grab but never commit the file) and open the saved image afterwards.
Patch27:        patches/0028-screenshot-save-and-open-captured-image.patch
# screenshot: rework the region-selection interaction (rubber-band drag,
# handles, confirm/cancel) so a partial-screen capture works reliably.
Patch28:        patches/0029-screenshot-region-selection-rework.patch
# texteditor: port SyntaxHighlighter to the KSyntaxHighlighting 6 / KF6
# API, which renamed the repository/definition classes and changed the
# highlight() signature.
Patch29:        patches/0030-texteditor-ksyntaxhighlighting6-port.patch
# videoplayer: the player bound to /dev/dri/renderD128 and, when no monitor
# was attached (a VM / headless session), fell back to llvmpipe software GL
# which fails to render.  Let it pick the right render node and survive the
# headless case.
Patch30:        patches/0031-videoplayer-hwdec-and-headless-gl.patch
# debinstaller: "Install" was a no-op for store URLs because the handler
# only recognised local .deb paths; accept http(s) store links and hand them
# to the fetch+extract path.
Patch31:        patches/0032-debinstaller-store-url-install.patch
# sddm-theme: ship a Cutefish-branded SDDM login theme (QML + assets) so the
# display-manager greeter matches the desktop instead of the distro default.
Patch32:        patches/0033-sddm-theme.patch
# sddm-theme: after a successful login the greeter stayed painted over the
# session (black/grey screen) until SDDM switched VTs.  Hide the greeter
# once the session starts.
Patch33:        patches/0034-sddm-hide-greeter-after-login.patch
# updater: overhaul the update UI (progress, error states, reboot prompt) so
# it is usable end-to-end instead of a silent one-shot button.
Patch34:        patches/0035-updater-ui-overhaul.patch
# Plymouth: show the Cutefish boot logo on a black background instead of the
# OEM/distro splash, so boot and shutdown branding match the desktop.
Patch35:        patches/0036-plymouth-black-bg-logo-only.patch
# daemon: a second, later notification-icon stride fix (see Patch4) that
# also covers the image-data path used by some apps; keep both.
Patch36:        patches/0037-notification-icon-stride.patch
# dock+daemon: wire the real "do not disturb" flag through the daemon and
# expose it to the dock toggle, so the quick toggle actually suppresses
# notifications instead of only flipping its own icon.
Patch37:        patches/0038-dock-daemon-dnd-toggle.patch
# core+daemon: xsettingsd races the session on X11 and wins the XSETTINGS
# owner, breaking GTK theme propagation.  Make the daemon own XSETTINGS and
# gate xsettingsd behind the session.  Also drop the hardcoded font defaults
# so the Settings font choice is what actually applies.
Patch38:        patches/0039-core-daemon-xsettings-fonts.patch
# daemon: "Night mode always on" was never applied at startup, so the colour
# temperature reset on every login.  Re-apply the saved night-mode state when
# the daemon starts.
Patch39:        patches/0040-night-mode-apply-on-startup.patch
# statusbar: show a real battery percentage label next to the icon instead of
# only the glyph, so the charge level is readable at a glance.
Patch40:        patches/0041-statusbar-battery-percentage.patch
# launcher: place the power/session action buttons in a visible footer row
# instead of hiding them behind an overflow menu that was easy to miss.
Patch41:        patches/0042-launcher-power-buttons-bottom-row.patch
# filemanager: the desktop view ignored the configured icon size and
# grid spacing, so icons always rendered at the built-in default.
# Honour the desktop icon-size/spacing settings.
Patch42:        patches/0043-filemanager-desktop-icon-size.patch
# settings: the Display page exposed no primary-monitor selector and no
# output-enable toggle, so multi-head layout could not be configured.
# Add primary-output selection and an enabled/disabled switch per output.
Patch43:        patches/0044-settings-display-primary-and-toggle.patch
# icons: ship the Nordzy cursor theme (sources are fetched as Source28-31)
# and set it as the default cursor theme.
Patch44:        patches/0045-icons-cursor-nordzy-default.patch
# settings: offer the Nordzy cursor theme in the cursor picker (and fall
# back to it when the configured theme is missing).
Patch45:        patches/0046-settings-cursor-theme-nordzy.patch
# lockscreen: dim and turn off the screen after the idle timeout instead of
# leaving the backlight on indefinitely while locked.
Patch46:        patches/0047-lockscreen-dim-and-turn-off-display.patch
# daemon: watching application dirs with a plain QFileSystemWatcher missed
# file replacements (atomic save) and left the app list stale.  Switch to a
# recursive/inotify watch so add/remove/replace all refresh the menu.
Patch47:        patches/0048-daemon-appmenu-filesystemwatcher.patch
# session: xsettingsd and the Cutefish XSETTINGS manager fought over the
# same selection; ship an xsettingsd.conf that defers to the daemon and
# drop the competing owner.
Patch48:        patches/0049-session-xsettingsd-conf-and-drop-xsettings.patch
# core: default to the Qt 6 platform plugin path and theme names that this
# Fedora build actually ships.
Patch49:        patches/0050-core-default-qt6-platformtheme.patch
# launcher: grow the app grid to fill the available screen instead of
# capping it at a small fixed size.
Patch50:        patches/0051-launcher-expand-grid.patch
# settings: the CSD window lost its rounded corners; restore the radius and
# the drop shadow on the settings window.
Patch51:        patches/0052-settings-rounded-corners.patch
# filemanager: resolve folder/drive icons through the icon theme instead of
# a hardcoded name, so themed icon packs apply to the sidebar and desktop.
Patch52:        patches/0053-filemanager-icon-resolution.patch
# statusbar: add a power-menu popup (shutdown/reboot/logout/lock) to the bar
# instead of requiring the launcher for session actions.
Patch53:        patches/0054-statusbar-power-menu.patch
# daemon: resolve themed notification/application icons by name instead of
# only accepting absolute paths, so icons from the active theme show up.
Patch54:        patches/0055-daemon-icon-name-resolution.patch
# screenshot: capture the cursor image and composite it into the saved
# screenshot when "include cursor" is enabled.
Patch55:        patches/0056-screenshot-cursor-image.patch
# lockscreen: guard the PAM conversation against null prompts / retries so a
# cancelled or failed conversation cannot crash the locker.
Patch56:        patches/0057-lockscreen-null-guard-pam.patch
# dock+core+launcher+statusbar: run the dock/launcher/statusbar under a
# Wayland session (layer-shell) instead of assuming X11, and drop the X11
# WM_CLASS hack that is invalid on Wayland.
Patch57:        patches/0058-dock-core-launcher-statusbar-wayland.patch
# screenshot: only launch the screenshot tool on a real key press, not on
# auto-repeat, so holding PrintScreen does not spawn a pile of instances.
Patch58:        patches/0059-screenshot-hold-key-launch-only.patch
# core: emit a startup-ready signal once the session is up so dependent
# services can wait for a ready desktop instead of racing it.
Patch59:        patches/0060-core-startup-ready-signal.patch
# qt-plugins+core: enable server-side decoration negotiation and make the
# window-decoration plugin advertise SSD support.
Patch60:        patches/0061-qt-plugins-core-ssd-decoration.patch
# daemon: make the xsettingsd font settings take effect (apply the configured
# font family/size to the XSETTINGS properties the daemon owns).
Patch61:        patches/0062-daemon-xsettingsd-fonts-effective.patch
# launcher: ship a minimal, working app grid that loads the real applications
# instead of the broken/empty grid.
Patch62:        patches/0063-launcher-minimal-working-app-grid.patch
# statusbar: use nmcli for the Wi-Fi toggle so the quick toggle works even
# when the NetworkManager D-Bus API is not reachable from the bar process.
Patch63:        patches/0064-statusbar-wifi-nmcli-toggle.patch
# statusbar: render the power popup as a proper translucent card instead of
# a solid opaque rectangle.
Patch64:        patches/0065-statusbar-power-popup-translucent-card.patch
# dock: add a drag-and-drop launch target that accepts dropped .desktop
# files and URLs to pin a new launcher.
Patch65:        patches/0066-dock-drag-and-drop-launcher.patch
# daemon: port the notification icon/handling to the current code path so
# notifications display and dismiss correctly.
Patch66:        patches/0067-daemon-notification-port.patch
# filemanager: generate thumbnails for images/PDFs in the file manager view
# instead of showing generic icons.
Patch67:        patches/0068-filemanager-thumbnails.patch
# dock: round the corners of the dock surface to match the desktop's corner
# radius.
Patch68:        patches/0069-dock-rounded-corners.patch
# kwin-plugins: let the rounded-corners shader read the actual framebuffer
# texture so the blur/rounded corners composite correctly on real windows.
Patch69:        patches/0070-kwin-rounded-corners-real-texture.patch
# compositor: fix build and install-path issues introduced by the earlier
# compositor patches so the compositor compiles cleanly on Fedora.
Patch70:        patches/0071-compositor-build-and-install-fixes.patch
# This package drops the kwin-plugins build entirely.  The rounded-corners
# effect was removed upstream from the nightly source, and with no effect
# left to build the kwin-plugins subpackage is just an empty shell.  Keep
# the old patch files in the tree for reference, but do not apply them.
# The compositor also needs the matching "no kwin-plugins dependency" guard.
Patch71:        patches/0072-compositor-guard-missing-kwin-plugins.patch

# A tiny, audited PAM stack for the screen locker (see Patch12).  It is a
# Source, not a generated file, so it stays reviewable in git.
Source20:       cutefish-screenlocker-auth.pam
# Same idea for the polkit agent: it authenticates as the invoking desktop
# user (like the screen locker), so it needs the same small stack, not the
# full "login" service (which drags in pam_selinux and fails unprivileged).
Source21:       cutefish-polkit-agent-auth.pam
# Logind drop-in: keep the power key working so our daemon can offer
# shutdown/reboot/logout, but never let logind suspend on lid close - that
# is how the VM "pauses" and appears to freeze.
Source22:       cutefish-dm.conf
# The compositor is a native Wayland compositor (wlroots/Qt).  /usr/bin/startx
# is the X11 session launcher, so Xwayland-only environments (like some
# nested VM setups) cannot exec it.  This wrapper execs the compositor
# directly; SDDM's Xsession still sources the profile for us.
Source23:       cutefish-xsession
# Nordzy-cursors source (MIT).  The build generates the cursor theme from
# these SVGs; we ship the generated theme, not a prebuilt binary blob.
Source28:       nordzy-cursors-%{nordzy_cursors_version}.tar.gz
Source29:       nordzy-cursors-catppuccin-mocha-%{nordzy_catppuccin_version}.tar.gz
Source30:       nordzy-cursors-hyprcursors-catppuccin-mocha-%{nordzy_catppuccin_version}.tar.gz
Source31:       cutefish-kscreenlocker-cache-dir.conf

# Nordzy cursor themes, built from source below (MIT).  Built in %build and
# installed into %{stage}; no prebuilt cursor blobs are shipped.
%global         nordzy_cursors_version 2.5.0
%global         nordzy_catppuccin_version 2.5.0

BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  cmake
BuildRequires:  ninja-build
BuildRequires:  make
BuildRequires:  extra-cmake-modules
BuildRequires:  pkgconf-pkg-config
BuildRequires:  qt5-qtbase-devel
BuildRequires:  qt5-qtbase-private-devel
BuildRequires:  qt5-qtquickcontrols2-devel
BuildRequires:  qt5-qttools-devel
BuildRequires:  qt5-qtx11extras-devel
BuildRequires:  qt5-qtmultimedia-devel
BuildRequires:  qt5-qtsensors-devel
BuildRequires:  qt5-qtxmlpatterns-devel
BuildRequires:  kf5-kcoreaddons-devel
BuildRequires:  kf5-kwindowsystem-devel
BuildRequires:  kf5-kglobalaccel-devel
BuildRequires:  kf5-ki18n-devel
BuildRequires:  kf5-kidletime-devel
BuildRequires:  kf5-kwayland-devel
BuildRequires:  kf5-plasma-devel
BuildRequires:  kf5-networkmanager-qt-devel
BuildRequires:  kf5-modemmanager-qt-devel
BuildRequires:  kf5-bluez-qt-devel
BuildRequires:  kf5-kio-devel
BuildRequires:  kf5-ksyntaxhighlighting-devel
BuildRequires:  kf5-kdecoration-devel
BuildRequires:  kf5-kguiaddons-devel
BuildRequires:  kf5-kconfig-devel
BuildRequires:  kf5-kcrash-devel
BuildRequires:  kf5-knotifications-devel
BuildRequires:  kf5-kdoctools-devel
BuildRequires:  kf5-kcmutils-devel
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
%autochangelog
