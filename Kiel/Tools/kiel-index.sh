#!/bin/bash
# Kiel Commander - folder index export (CSV with SHA-256)
# Part of Kiel Commander, a modified version of Nimble Commander.
# Subject to GNU General Public License version 3.
#
# Usage:  kiel-index.sh <folder>
# Writes  <folder>/YYYY-MM-DD_Index_<foldername>.csv
#
# Format: UTF-8 with BOM, ';' separator (opens directly in German Excel).
# Columns: Nr;Pfad;Datei;Groesse_Bytes;Geaendert;SHA256
# Skipped: hidden files and folders (.*), "_md" folders, _akte.json,
#          earlier *_Index_*.csv files.
# Compatible with macOS /bin/bash 3.2 and Linux.

set -u

if [ $# -lt 1 ] || [ ! -d "$1" ]; then
    echo "Usage: $(basename "$0") <folder>" >&2
    exit 1
fi

root=$(cd "$1" && pwd)
name=$(basename "$root")
today=$(date +%Y-%m-%d)
out="$root/${today}_Index_${name}.csv"

if command -v shasum >/dev/null 2>&1; then
    sha() { shasum -a 256 "$1" | cut -d' ' -f1; }
else
    sha() { sha256sum "$1" | cut -d' ' -f1; }
fi

if stat -f '%z' / >/dev/null 2>&1; then          # BSD/macOS stat
    meta() { stat -f '%z;%Sm' -t '%Y-%m-%dT%H:%M:%S' "$1"; }
else                                              # GNU stat
    meta() { s=$(stat -c '%s' "$1"); m=$(date -r "$1" +%Y-%m-%dT%H:%M:%S); echo "$s;$m"; }
fi

csv() {  # quote a CSV field: wrap in "..." and double inner quotes
    printf '"%s"' "$(printf '%s' "$1" | sed 's/"/""/g')"
}

tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT

( cd "$root" && find . \
      \( -name '.?*' -o -name '_md' \) -prune -o \
      -type f ! -name '_akte.json' ! -name '*_Index_*.csv' -print ) \
  | sed 's|^\./||' | LC_ALL=C sort > "$tmp"

total=$(wc -l < "$tmp" | tr -d ' ')
{
    printf '\357\273\277'   # UTF-8 BOM
    echo 'Nr;Pfad;Datei;Groesse_Bytes;Geaendert;SHA256'
    n=0
    while IFS= read -r rel; do
        n=$((n + 1))
        f="$root/$rel"
        dir=$(dirname "$rel"); [ "$dir" = "." ] && dir=""
        printf '%s;%s;%s;%s;%s\n' "$n" "$(csv "$dir")" "$(csv "$(basename "$rel")")" \
            "$(meta "$f")" "$(sha "$f")"
        [ $((n % 50)) -eq 0 ] && echo "  $n / $total" >&2
    done < "$tmp"
} > "$out"

echo "Index written: $out ($total files)"
