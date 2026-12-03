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

| Package | Upstream repo | HEAD (synced 2026-12-03) |
| --- | --- | --- |
| `cutefish-toolkit` | [cutefish-toolkit](https://github.com/cutefishos/cutefish-toolkit) | [8c0cd5434f50](https://github.com/cutefishos/cutefish-toolkit/commit/8c0cd5434f509170e7c503ea5065cba84ed6e63e) |
| `cutefish-framework` | [cutefish-framework](https://github.com/cutefishos/cutefish-framework) | [c738f9b2bc5d](https://github.com/cutefishos/cutefish-framework/commit/c738f9b2bc5d6e58b0ff0d79b7269daa32602aeb) |
| `cutefish-qt-plugins` | [qt-plugins](https://github.com/cutefishos/qt-plugins) | [8d79992d3776](https://github.com/cutefishos/qt-plugins/commit/8d79992d37764b6e487b7e7a16c83eab6f4b69ee) |
| `cutefish-icons` | [icons](https://github.com/cutefishos/icons) | [79e92537a2c6](https://github.com/cutefishos/icons/commit/79e92537a2c67d7023db9fd9395b36f09de18218) |
| `cutefish-core` | [cutefish-core](https://github.com/cutefishos/cutefish-core) | [77e849021064](https://github.com/cutefishos/cutefish-core/commit/77e849021064a511b96d846bfedd5c57e2c4bddb) |
| `cutefish-dm` | [cutefish-dm](https://github.com/cutefishos/cutefish-dm) | [36abaf4a7e44](https://github.com/cutefishos/cutefish-dm/commit/36abaf4a7e44430b0c3306330d7f80baa55bc052) |
| `cutefish-filemanager` | [filemanager](https://github.com/cutefishos/filemanager) | [ba47a020a02a](https://github.com/cutefishos/filemanager/commit/ba47a020a02ac4234579883cf6762e4f43af3457) |
| `cutefish-terminal` | [terminal](https://github.com/cutefishos/terminal) | [58a2ab6c6b2a](https://github.com/cutefishos/terminal/commit/58a2ab6c6b2a3e24f3fdc05b6310903b45b59113) |
| `xdg-desktop-portal-cutefish` | [xdg-desktop-portal-cutefish](https://github.com/cutefishos/xdg-desktop-portal-cutefish) | [ae7c5f93b1ac](https://github.com/cutefishos/xdg-desktop-portal-cutefish/commit/ae7c5f93b1acc627926f0a5bf4dcbf4e8badfbc7) |
| `cutefish-settings` | [settings](https://github.com/cutefishos/settings) | [e0ce505035b0](https://github.com/cutefishos/settings/commit/e0ce505035b0f88676ea6c92812e417317f80202) |
| `cutefish-system-monitor` | [system-monitor](https://github.com/cutefishos/system-monitor) | [c7a537fee1c9](https://github.com/cutefishos/system-monitor/commit/c7a537fee1c9919cbc7e58bddde178e628aad6b2) |
| `cutefish-text-editor` | [text-editor](https://github.com/cutefishos/text-editor) | [82f8b81b1bd2](https://github.com/cutefishos/text-editor/commit/82f8b81b1bd22fccd59b78ffc0f299b8e5200378) |
| `cutefish-video-player` | [video-player](https://github.com/cutefishos/video-player) | [b31015e3083f](https://github.com/cutefishos/video-player/commit/b31015e3083f56a001e932ecda0aa68f51ec0478) |
| `cutefish-calendar` | [calendar](https://github.com/cutefishos/calendar) | [06ea29d7ba11](https://github.com/cutefishos/calendar/commit/06ea29d7ba11701e0092c9ae272f3b4a3424881f) |
| `cutefish-calculator` | [calculator](https://github.com/cutefishos/calculator) | [a9e2b182a56f](https://github.com/cutefishos/calculator/commit/a9e2b182a56f2eaa7a18460a19f24b46304fa451) |
| `cutefish-preview` | [preview](https://github.com/cutefishos/preview) | [49734177b4d1](https://github.com/cutefishos/preview/commit/49734177b4d1a48f4beec2bfc8093670596224ce) |
| `cutefish-clock` | [clock](https://github.com/cutefishos/clock) | [b7344db54bd3](https://github.com/cutefishos/clock/commit/b7344db54bd386ef144e27862a0cb3e6588559b6) |
| `cutefish-disk-utility` | [disk-utility](https://github.com/cutefishos/disk-utility) | [8ee56769aaab](https://github.com/cutefishos/disk-utility/commit/8ee56769aaabef8173c092f20455f9cda97c1c04) |
| `cutefish-computer-use` | [cutefish-computer-use](https://github.com/cutefishos/cutefish-computer-use) | [785bf14844d4](https://github.com/cutefishos/cutefish-computer-use/commit/785bf14844d4e9e7b816f6a8bd29949a0b3b3e7b) |
| `cutefish-compositor` | [cutefish-compositor](https://github.com/cutefishos/cutefish-compositor) | [13e23ea86126](https://github.com/cutefishos/cutefish-compositor/commit/13e23ea86126afd20c6bfd948ab5a725ea3e76a1) |
| `cutefish-wallpapers` | [wallpapers](https://github.com/cutefishos/wallpapers) | [d0e37fb7e9a6](https://github.com/cutefishos/wallpapers/commit/d0e37fb7e9a6498b0d5f31c51a7df3facbae15c9) |

Synced 2026-12-03. `scripts/fetch-sources.sh` packages default-branch HEAD each nightly, so hashes move daily.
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
