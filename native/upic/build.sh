#!/usr/bin/env bash
# Build the uPic engine PRG for a UPC1 REU image.
# Usage: native/upic/build.sh IMAGE.reu [OUTPUT.prg]
# SIDNOEL_UPIC_TEST=1 builds the U1 feasibility variant. SIDNOEL_KEY_INJECT=1 builds a hardware test variant
# whose key scan also reads keys written over REST to key_inject (native/upic/keys.s); never for release.
set -euo pipefail
root=$(cd -- "$(dirname -- "$0")/../.." && pwd)
image=$(realpath -e -- "$1")
output=$(realpath -m -- "${2:-$root/build/upic/sidnoel.prg}")
defines=$(python3 - "$image" <<'PY'
from pathlib import Path
import sys

with Path(sys.argv[1]).open("rb") as image:
    header = image.read(256)
if len(header) != 256 or header[:8] != b"SIDNOEL1" or header[8] not in (1, 2):
    sys.exit("Expected a complete SIDNOEL1 v1 or v2 header")
if header[29:33] != b"UPC1":
    sys.exit("Expected a UPC1 uPic image (art/upic.py)")
graphics_offset = int.from_bytes(header[18:21], "little")
graphics_length = int.from_bytes(header[21:24], "little")
stream_offset = int.from_bytes(header[12:15], "little")
if graphics_offset != 0x10000 or graphics_offset + graphics_length > stream_offset or graphics_length % 256:
    sys.exit("Unsupported uPic layout")
values = dict(expected_id=int.from_bytes(header[25:29], "little"),
              graphics_length=graphics_length,
              graphics_id=int.from_bytes(header[33:37], "little"),
              stream_sum=header[24])
print(" ".join(f"{key}={value}" for key, value in values.items()))
PY
)
mkdir -p "$(dirname -- "$output")"
read -r -a definitions <<< "$defines"
args=()
for definition in "${definitions[@]}"; do
    args+=(-D "$definition")
done
cd -- "$root/native/upic"
64tass -D "upic_test=${SIDNOEL_UPIC_TEST:-0}" -D "key_inject_test=${SIDNOEL_KEY_INJECT:-0}" --cbm-prg --long-branch -Wall "${args[@]}" \
    -L "${output%.prg}.lst" -l "${output%.prg}.sym" -o "$output" upic.s
echo "$output"
