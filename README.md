# cutefish-copr

> [!NOTE]
> This is nightly build, which resolves the latest commit from `HEAD` (per repository), so there's a good chance
> it may break anything, if it's related to packaging, please file an issue in here (and not blame Cutefish developers!).
>
> Additionally, if it still broken I may set the `CUTEFISH_PINNED` to 1 until fixes are in place.

Builds the [Cutefish](https://github.com/cutefishos) desktop environment as
Fedora RPMs and submits a fresh snapshot to a Copr project every day at
00:00 UTC.

One source package (`cutefish.spec`) contains all 21 upstream repositories and
produces one subpackage per component. `scripts/fetch-sources.sh` resolves the
default-branch HEAD of each repository, so a nightly run packages whatever
upstream shipped that day.

## Available packages

| Package | Upstream repo | HEAD (synced 2026-12-08) |
| --- | --- | --- |
| `cutefish-toolkit` | [cutefish-toolkit](https://github.com/cutefishos/cutefish-toolkit) | [b1e01a36d464](https://github.com/cutefishos/cutefish-toolkit/commit/b1e01a36d464fd36b8c542e32ad7bc40abb8eff8) |
| `cutefish-framework` | [cutefish-framework](https://github.com/cutefishos/cutefish-framework) | [a8890fd4cd54](https://github.com/cutefishos/cutefish-framework/commit/a8890fd4cd5472095a1f84dbaeec8ab5a0395f2c) |
| `cutefish-qt-plugins` | [qt-plugins](https://github.com/cutefishos/qt-plugins) | [8d79992d3776](https://github.com/cutefishos/qt-plugins/commit/8d79992d37764b6e487b7e7a16c83eab6f4b69ee) |
| `cutefish-icons` | [icons](https://github.com/cutefishos/icons) | [79e92537a2c6](https://github.com/cutefishos/icons/commit/79e92537a2c67d7023db9fd9395b36f09de18218) |
| `cutefish-core` | [cutefish-core](https://github.com/cutefishos/cutefish-core) | [701303e492d6](https://github.com/cutefishos/cutefish-core/commit/701303e492d6a5fe37de44e012a18b4a10c9544b) |
| `cutefish-dm` | [cutefish-dm](https://github.com/cutefishos/cutefish-dm) | [8236a7e72c68](https://github.com/cutefishos/cutefish-dm/commit/8236a7e72c68de4d9013330dd0223f784130732d) |
| `cutefish-filemanager` | [filemanager](https://github.com/cutefishos/filemanager) | [3cef14022604](https://github.com/cutefishos/filemanager/commit/3cef1402260428b572666b17d7f379775c6b1334) |
| `cutefish-terminal` | [terminal](https://github.com/cutefishos/terminal) | [cb93f8da5857](https://github.com/cutefishos/terminal/commit/cb93f8da58578b8570c22292cf7a7d9ce4cd9d7f) |
| `xdg-desktop-portal-cutefish` | [xdg-desktop-portal-cutefish](https://github.com/cutefishos/xdg-desktop-portal-cutefish) | [ae7c5f93b1ac](https://github.com/cutefishos/xdg-desktop-portal-cutefish/commit/ae7c5f93b1acc627926f0a5bf4dcbf4e8badfbc7) |
| `cutefish-settings` | [settings](https://github.com/cutefishos/settings) | [8ae1dab99823](https://github.com/cutefishos/settings/commit/8ae1dab9982391e96d665b80e285d4f21401d79a) |
| `cutefish-system-monitor` | [system-monitor](https://github.com/cutefishos/system-monitor) | [1d8f7eb6d197](https://github.com/cutefishos/system-monitor/commit/1d8f7eb6d1970cc29c56eb646b5eae86021b926a) |
| `cutefish-text-editor` | [text-editor](https://github.com/cutefishos/text-editor) | [e11715d8dc5a](https://github.com/cutefishos/text-editor/commit/e11715d8dc5a63f360148089faacc176b2923571) |
| `cutefish-video-player` | [video-player](https://github.com/cutefishos/video-player) | [09620b8ecbd9](https://github.com/cutefishos/video-player/commit/09620b8ecbd9d95f9c2caccc3228ddacac3b77a5) |
| `cutefish-calendar` | [calendar](https://github.com/cutefishos/calendar) | [b57b824d19a5](https://github.com/cutefishos/calendar/commit/b57b824d19a56ecefb1b60aa19c7d0ac2d42f32c) |
| `cutefish-calculator` | [calculator](https://github.com/cutefishos/calculator) | [e863c4f5cad8](https://github.com/cutefishos/calculator/commit/e863c4f5cad804da4ee2b27d7dc54d27c5b4aabd) |
| `cutefish-preview` | [preview](https://github.com/cutefishos/preview) | [d2e9a35d5c5b](https://github.com/cutefishos/preview/commit/d2e9a35d5c5b0f508f588f4dabcad32714876cca) |
| `cutefish-clock` | [clock](https://github.com/cutefishos/clock) | [03bb56fd4640](https://github.com/cutefishos/clock/commit/03bb56fd4640ae546a377d487c193ae0d0b3d7d8) |
| `cutefish-disk-utility` | [disk-utility](https://github.com/cutefishos/disk-utility) | [d0f7bfe98837](https://github.com/cutefishos/disk-utility/commit/d0f7bfe9883759099824729763852e17da8e56c1) |
| `cutefish-computer-use` | [cutefish-computer-use](https://github.com/cutefishos/cutefish-computer-use) | [785bf14844d4](https://github.com/cutefishos/cutefish-computer-use/commit/785bf14844d4e9e7b816f6a8bd29949a0b3b3e7b) |
| `cutefish-compositor` | [cutefish-compositor](https://github.com/cutefishos/cutefish-compositor) | [0c964ce506af](https://github.com/cutefishos/cutefish-compositor/commit/0c964ce506af7d7657c05e1f21ea62afcc044f1c) |
| `cutefish-wallpapers` | [wallpapers](https://github.com/cutefishos/wallpapers) | [d0e37fb7e9a6](https://github.com/cutefishos/wallpapers/commit/d0e37fb7e9a6498b0d5f31c51a7df3facbae15c9) |

Synced 2026-12-08. `scripts/fetch-sources.sh` packages default-branch HEAD each nightly, so hashes move daily.
- `cutefish-desktop` (meta-package, no upstream repo)
- `cutefish-l10n` (localisations, built from all repos)


Clock and Disk Utility, and the rest of the changes in this nightly, are
covered in the [Cutefish update announcement](https://x.com/cutefishos/status/2127568341166633244).

### Unavailable package

| Package                 | Description                                                                                | Notes                                                                                                                                                                                                                                                                                                                                                                                                                    |
| ----------------------- | ------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `reef`                  | Part of cutefish that lets you run macOS application                                       | Not open sourced yet, check for [reason why](https://cutefish.org/blog/running-mac-apps/#is-it-open-source:~:text=Not%20for%20now.%20This%20is%20a%20large%20investment%20and%20a%20feature%20that%20sets%20Cutefish%20apart%2C%20and%20it%20needs%20to%20be%20protected%20while%20it%20grows.%20Opening%20it%20later%20is%20possible%2C%20for%20example%20once%20community%20sponsorship%20can%20sustain%20the%20work.) |

## Patches and Fedora-specific files

This COPR contains Fedora-specific files/patches in order to be usable without intetionally breaking it:

- `patches/0001-cutefish-core-session-target.patch`: installs
  `cutefish-session.target` and starts it (and Fedora's `oo7` secret service)
  from the session launcher.
- `patches/0002-cutefish-qt-plugins-qt6.11.patch`: Qt 6.11 removed the
  per-window theme-change call, this is needed to build against Fedora 45's Qt.
- `patches/0004-cutefish-toolkit-plist-map-members.patch`: current
  libstdc++ rejects toolkit's `plist::Value` because its
  `vector<pair<string, Value>>` member instantiates an incomplete
  `pair` while `Value` is still being defined; the patch stores the
  dictionary members in a `map` instead.
- `patches/0005-cutefish-filemanager-dsstore-plist-map-members.patch`:
  same libstdc++ incomplete-`pair` issue as 0004, in filemanager's
  `dsstore.cpp` self-contained `PlistValue`; store its dictionary
  members in a `map` instead of a `vector` of pairs.
- `patches/0003-cutefish-qt-plugins-menu-bar.patch`: the platform theme
  exports each window's menu bar to the shell from a D-Bus connection of its
  own, so applications whose session bus stops delivering calls (Krita) still
  show their menus in the top bar.
- `sources/copr-sources/cutefish-dm*.pam`: Fedora PAM stacks replacing
  upstream's Debian `common-*` includes.
- `sources/copr-sources/cutefish-dm-auth-substack`: auth/password substack
  for `cutefish-dm`, mirroring `gdm-password-auth-substack`. `password-auth`'s
  `pam_unix` is `sufficient`, so with a plain `include` the stack ends at
  `pam_unix` and the `pam_oo7` lines after it never run, the login keyring
  then stays locked and GNOME Online Accounts finds no credentials after
  login. Inside a substack the `sufficient` only ends the substack and the
  `pam_oo7` lines are reached.
- `sources/copr-sources/cutefish-dm.tmpfiles.conf`, `/run/cutefish-dm` and
  `/var/lib/cutefish-dm`: with the same permissions as GDM's directories.

SELinux contexts for the display manager are applied in the `%post` scriptlet
of `cutefish-dm`, mirroring what a manual Fedora install has to do.
