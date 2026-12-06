#!/usr/bin/env bash
# Rewrite the Available packages table in README.md from a sources.lock.
# Usage: scripts/update-readme-pins.sh [LOCK] [DATE]
set -Eeuo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
lock=${1:-$here/build/sources/sources.lock}
date=${2:-$(date -u +%F)}
readme=$here/README.md
python3 - "$lock" "$date" "$readme" <<'PY'
import sys
lock_path, date, readme_path = sys.argv[1:4]
pins = {}
with open(lock_path) as f:
    for line in f:
        p = line.split()
        if len(p) >= 3 and not p[0].startswith('#'):
            pins[p[0]] = (p[1], p[2])
with open(readme_path) as f:
    text = f.read()
lines = text.splitlines(keepends=False)
out = []
i = 0
n = len(lines)
while i < n:
    line = lines[i]
    # match a table row starting with | `pkg` |
    if line.startswith('| `'):
        pkg = line.split('`')[1]
        if pkg in pins:
            repo, sha = pins[pkg]
            if len(sha) == 40:
                row = f"| `{pkg}` | [{repo}](https://github.com/cutefishos/{repo}) | [{sha[:12]}](https://github.com/cutefishos/{repo}/commit/{sha}) |"
                out.append(row)
                i += 1
                continue
    # sync header / footer lines
    import re
    if re.match(r'\| Package \| Upstream repo \| HEAD \(synced .*\) \|', line):
        out.append(f"| Package | Upstream repo | HEAD (synced {date}) |")
        i += 1
        continue
    if line.startswith('Synced ') and 'fetch-sources.sh' in line:
        out.append(f"Synced {date}. `scripts/fetch-sources.sh` packages default-branch HEAD each nightly, so hashes move daily.")
        i += 1
        continue
    out.append(line)
    i += 1
# append rows for pinned packages missing from the table (new upstream repos)
existing = set()
for line in out:
    if line.startswith('| `'):
        try:
            existing.add(line.split('`')[1])
        except IndexError:
            pass
missing = [pkg for pkg in pins if len(pins[pkg][1]) == 40 and pkg not in existing]
if missing:
    # insert before the Synced footer line if present, else at end of table
    insert_at = next((idx for idx, line in enumerate(out) if line.startswith('Synced ')), len(out))
    for pkg in sorted(missing):
        repo, sha = pins[pkg]
        row = f"| `{pkg}` | [{repo}](https://github.com/cutefishos/{repo}) | [{sha[:12]}](https://github.com/cutefishos/{repo}/commit/{sha}) |"
        out.insert(insert_at, row)
        insert_at += 1
    print(f"added missing README rows: {' '.join(sorted(missing))}", file=sys.stderr)
with open(readme_path, 'w') as f:
    f.write('\n'.join(out) + '\n')
print(f"updated README pins from {lock_path} ({len(pins)} entries, {date})")
PY
