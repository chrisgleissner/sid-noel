#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "$0")/.." && pwd)
image=${1:-"$root/build/music.reu"}
image=$(realpath -e -- "$image")
build_id=$(python3 - "$image" <<'PY'
from pathlib import Path
import sys

with Path(sys.argv[1]).open("rb") as image:
    header = image.read(256)
if len(header) != 256 or header[:9] != b"SIDNOEL1\x01":
    sys.exit("Expected a complete SIDNOEL1 v1 header")
print(int.from_bytes(header[25:29], "little"))
PY
)
cd -- "$root"
mkdir -p build
64tass --cbm-prg --long-branch -Wall -D "expected_id=$build_id" -o build/sidnoel.prg native/player.s
cp native/sidnoel.cfg build/sidnoel.cfg
if [[ ! "$image" -ef build/sidnoel.reu ]]; then
    cp -- "$image" build/sidnoel.reu
fi
