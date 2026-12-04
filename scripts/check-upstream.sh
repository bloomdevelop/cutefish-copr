#!/usr/bin/env bash
# Fast check: compare upstream default-branch HEADs against the committed
# sources.lock. Prints per-package status and whether anything moved.
#
# Usage: scripts/check-upstream.sh [--quiet]
# Output: "CHANGED <pkg>..." or "UNCHANGED", plus changed=<true|false> on
# $GITHUB_OUTPUT when running in Actions.
set -Eeuo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
lock=$here/sources.lock
org=cutefishos
repos=(
    cutefish-toolkit=cutefish-toolkit cutefish-framework=cutefish-framework
    cutefish-qt-plugins=qt-plugins cutefish-icons=icons cutefish-core=cutefish-core
    cutefish-dm=cutefish-dm cutefish-filemanager=filemanager cutefish-terminal=terminal
    xdg-desktop-portal-cutefish=xdg-desktop-portal-cutefish cutefish-settings=settings
    cutefish-system-monitor=system-monitor cutefish-text-editor=text-editor
    cutefish-video-player=video-player cutefish-calendar=calendar
    cutefish-calculator=calculator cutefish-preview=preview cutefish-clock=clock
    cutefish-disk-utility=disk-utility cutefish-computer-use=cutefish-computer-use
    cutefish-compositor=cutefish-compositor cutefish-wallpapers=wallpapers
)
declare -A prev=()
if [[ -f $lock ]]; then
  while read -r pkg _repo sha; do
    [[ -n ${pkg:-} && ${pkg:0:1} != '#' ]] || continue
    prev[$pkg]=$sha
  done < "$lock"
fi
changed_pkgs=()
for entry in "${repos[@]}"; do
  pkg=${entry%%=*}; repo=${entry#*=}
  sha=$(git ls-remote "https://github.com/$org/$repo.git" HEAD | cut -f1)
  if [[ ${prev[$pkg]:-} != "$sha" ]]; then
    changed_pkgs+=("$pkg")
    [[ ${1:-} == --quiet ]] || echo "CHANGED $pkg ${prev[$pkg]:-none} -> $sha"
  fi
done
if [[ ${#changed_pkgs[@]} -eq 0 ]]; then
  echo "UNCHANGED"
  [[ -n ${GITHUB_OUTPUT:-} ]] && echo "changed=false" >> "$GITHUB_OUTPUT"
  [[ -n ${GITHUB_OUTPUT:-} ]] && echo "packages=" >> "$GITHUB_OUTPUT"
else
  [[ -n ${GITHUB_OUTPUT:-} ]] && echo "changed=true" >> "$GITHUB_OUTPUT"
  [[ -n ${GITHUB_OUTPUT:-} ]] && echo "packages=${changed_pkgs[*]}" >> "$GITHUB_OUTPUT"
fi
