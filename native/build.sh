#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "$0")/.." && pwd)
image=${1:-"$root/build/music.reu"}
image=$(realpath -e -- "$image")
defines=$(python3 - "$image" <<'PY'
from pathlib import Path
import sys

with Path(sys.argv[1]).open("rb") as image:
    header = image.read(256)
if len(header) != 256 or header[:9] != b"SIDNOEL1\x01":
    sys.exit("Expected a complete SIDNOEL1 v1 header")
graphics_offset = int.from_bytes(header[18:21], "little")
graphics_length = int.from_bytes(header[21:24], "little")
animation = bool(graphics_length)
format_tag = header[29:33]
detail_sprites = animation and format_tag in (b"ANM2", b"ANM3", b"ANM4")
cycle3 = animation and format_tag in (b"ANM3", b"ANM4")
if animation:
    stream_offset = int.from_bytes(header[12:15], "little")
    sizes = {b"ANM1": (0x10000, 0x810000), b"ANM2": (0x810000,), b"ANM3": (0x810000,),
             b"ANM4": (0x810000,)}
    if (graphics_offset != 0x10000
            or graphics_length not in sizes.get(format_tag, ())
            or graphics_offset + graphics_length > stream_offset):
        sys.exit("Unsupported animation layout")
values = dict(expected_id=int.from_bytes(header[25:29], "little"),
              animation=int(animation), graphics_length=graphics_length,
              detail_sprites=int(detail_sprites), cycle3=int(cycle3),
              animation_tag=int.from_bytes(format_tag, "little"),
              graphics_id=int.from_bytes(header[33:37], "little"),
              stream_sum=header[24], border_index=0)
print(" ".join(f"{key}={value}" for key, value in values.items()))
PY
)
cd -- "$root"
mkdir -p build
read -r -a definitions <<< "$defines"
assembler_args=()
for definition in "${definitions[@]}"; do
    assembler_args+=(-D "$definition")
done
64tass -D "fli_probe=${SIDNOEL_FLI_PROBE:-0}" --cbm-prg --long-branch -Wall "${assembler_args[@]}" -o build/sidnoel.prg native/player.s
cp native/sidnoel.cfg build/sidnoel.cfg
if [[ ! "$image" -ef build/sidnoel.reu ]]; then
    cp -- "$image" build/sidnoel.reu
fi
