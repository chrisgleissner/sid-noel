#!/usr/bin/env bash
# Package the Christmas After Dark release: PRG, REU image, loader configuration,
# user README, SHA256SUMS and a zip archive. Host only; touches no hardware.
# Usage: tools/package_release.sh [SCENE.reu [SCENE.prg [OUTDIR]]]
# Defaults: build/upic/scene.reu, build/upic/scene.prg, capture/out/release/package
# Result:   OUTDIR/sid-noel/{sidnoel.prg,sidnoel.reu,sidnoel.cfg,README.md,SHA256SUMS}
#           OUTDIR/christmas-after-dark.zip
set -euo pipefail
root=$(cd -- "$(dirname -- "$0")/.." && pwd)
reu=$(realpath -e -- "${1:-$root/build/upic/scene.reu}")
prg=$(realpath -e -- "${2:-$root/build/upic/scene.prg}")
out=$(realpath -m -- "${3:-$root/capture/out/release/package}")
cfg="$root/native/sidnoel.cfg"
[ -f "$cfg" ] || { echo "missing $cfg" >&2; exit 1; }

stage="$out/sid-noel"
zipfile="$out/christmas-after-dark.zip"
rm -rf -- "$stage" "$zipfile"
mkdir -p -- "$stage"
# The loader looks for exactly these names (native/upic/upic.s).
cp -- "$prg" "$stage/sidnoel.prg"
cp -- "$reu" "$stage/sidnoel.reu"
cp -- "$cfg" "$stage/sidnoel.cfg"
cp -- "$root/music/samples/PROVENANCE.md" "$stage/PROVENANCE.md"

# Describe the image from its 256-byte header (magic, frame count). A file without a
# valid header (for example a dummy) is packaged with a warning.
info=$(python3 - "$stage/sidnoel.reu" <<'PY'
import sys
from pathlib import Path
path = Path(sys.argv[1])
with path.open("rb") as f:
    h = f.read(256)
size = path.stat().st_size
if len(h) == 256 and h[:8] == b"SIDNOEL1" and h[8] in (1, 2):
    frames = int.from_bytes(h[9:12], "little")
    seconds = frames / 50.124542
    print(f"ok {size} {frames} {seconds:.0f} {int.from_bytes(h[25:29], 'little'):08x}")
else:
    print(f"bad {size} 0 0 00000000")
PY
)
read -r status size frames seconds build_id <<< "$info"
if [ "$status" = ok ]; then
    duration=$(printf '%d min %02d s' $((seconds / 60)) $((seconds % 60)))
    image_line="This REU image holds $frames music frames ($duration at 50.125 Hz). Build id: $build_id."
else
    echo "warning: REU has no SIDNOEL1 v1/v2 header; packaging anyway" >&2
    duration="unknown"
    image_line="This REU image has no valid SIDNOEL1 header (dummy or damaged file); it will not play."
fi
size_mb=$(python3 -c "print(f'{$size/1048576:.1f}')")

cat > "$stage/README.md" <<README
# Christmas After Dark

## What this is

A calm Christmas evening for a Commodore 64 Ultimate. It is a circular carol cycle of about 45 minutes
for ten SID sound chips, played live by the C64 while a full-screen fireplace picture is animated on the
same machine: flames, flickering candles, falling snow and gently glowing tree lights. The picture uses the
uPic technique (384x256 pixels, 16 colours, no border), PAL 50 Hz only. The music loops without a seam and
runs until you stop it. No host computer is needed. Release 1.0.2 adds a few real recorded sounds
(bells, a harp, a choir), played by the Ultimate's built-in sampler from the REU; without the sampler the
music is complete as it is.

$image_line

## Requirements

- A Commodore 64 Ultimate. This is the only machine on which the release was developed and verified.
- An Ultimate 64 or Ultimate 64 Elite should work on the 64 MHz turbo path (select "U64 Turbo Registers"
  instead of "C64U Turbo Registers" below). This is untested. An Ultimate 64 has one SID socket fewer
  than ten SIDs need, so expect nine SIDs; the music is arranged so that nothing essential is lost.
- Other machines, NTSC video and emulators are untested and not supported. uPic is PAL only.
- A PAL video mode, 16 MB REU enabled, the Command Interface (UCI) enabled, and a USB stick or SD card.

## Settings

With firmware 1.2.1 or newer there is nothing to set: running sidnoel.prg applies sidnoel.cfg from the same
folder. The changes are not saved to flash.

With older firmware, set items 1 and 2 in the Ultimate menu (F2):

1. C64 and Cartridge Settings: RAM Expansion Unit enabled, REU Size 16 MB, Command Interface enabled.
2. U64 Specific Settings: System Mode PAL, CPU Speed 64, Turbo Control "C64U Turbo Registers".
   Without turbo the picture cannot be drawn.
3. SID configuration for ten SIDs. sidnoel.cfg contains these values and the program applies them itself:

   | Section | Item | Value |
   | --- | --- | --- |
   | SID Addressing | Auto Address Mirroring | Disabled |
   | SID Addressing | UltiSID Range Split | 1/4 (A7,A8) |
   | SID Addressing | UltiSID 1 Address | \$D400 |
   | SID Addressing | UltiSID 2 Address | \$D420 |
   | SID Addressing | SID Socket 1 Address | \$D440 |
   | SID Addressing | SID Socket 2 Address | \$D460 |
   | SID Addressing | Ext DualSID Range Split | Off |
   | Audio Mixer | Pan UltiSID 1 | Left 3 |
   | Audio Mixer | Pan UltiSID 2 | Right 3 |
   | Audio Mixer | Pan Socket 1 / Socket 2 | Center |
   | Audio Mixer | Vol UltiSid 1 / 2, Vol Socket 1 / 2 | -2 dB |
   | Audio Mixer | Pan Sampler L / R | Left 3 / Right 3 |
   | Audio Mixer | Vol Sampler L / R | -6 dB |
   | C64 and Cartridge Settings | Map Ultimate Audio \$DF20-DFFF | Enabled (optional) |

   The two UltiSIDs provide eight SIDs by range split (\$D400 to \$D5A0). The two socket SIDs are the
   ninth and tenth.

The eight UltiSIDs alone are a complete performance. The two socket SIDs only add stereo width and echo.
If you have no physical SIDs in the sockets, nothing essential is missing. The same holds for the sampler:
the program checks for it at start; if the Ultimate Audio mapping is off or the firmware has no sampler, the
recordings are skipped and the SID music plays unchanged.

## Load and run

1. Copy the folder \`sid-noel\` (sidnoel.prg, sidnoel.reu, sidnoel.cfg) to the root of a USB stick or SD card.
   The loader finds it as /USB0/sid-noel/ to /USB3/sid-noel/ or /SD/sid-noel/, or in the directory it was
   started from.
2. With firmware older than 1.2.1, make the settings above.
3. In the Ultimate file browser, select sidnoel.prg and choose Run. The program checks the REU, loads
   sidnoel.reu ($size_mb MB) into it, tests that all ten SIDs answer, and starts.
4. If a check fails, the program stops with a message instead of playing.

Playback repeats indefinitely. To stop, reset the machine or select another program.

## Skipping between songs

The cycle has ten parts (songs). While the picture plays, keys on the C64 keyboard skip between them. The
loading screen shows the same keys.

| Go to | Keys |
| --- | --- |
| Next song | SPACE, F7, or CRSR LEFT/RIGHT (cursor right) |
| Previous song | F1, the left-arrow key at the top left, or SHIFT + CRSR LEFT/RIGHT (cursor left) |

The notes fade out within about a tenth of a second, and after a short pause the chosen song starts from its
beginning. The cycle wraps: next after the tenth song is the first, previous before the first is the
tenth. Each key press skips once; a held key does not repeat. The snow takes new weather for the new song.
While a joystick in port 1 or 2 is moved or its button held, the keys are ignored.

| Song | Starts at | Carols |
| --- | --- | --- |
| 1 Embers | 0:00 | Jingle Bells, Deck the Halls |
| 2 Hearth | 3:25 | Good King Wenceslas, O Tannenbaum |
| 3 Noel | 7:58 | The First Noel, Hark! The Herald Angels Sing |
| 4 Window | 13:25 | We Wish You a Merry Christmas, Jolly Old St Nicholas |
| 5 Bells | 18:27 | Carol of the Bells, Ding Dong Merrily on High |
| 6 Wassail | 23:02 | God Rest Ye Merry Gentlemen, I Saw Three Ships |
| 7 Holy Night | 27:40 | O Holy Night |
| 8 Gloria | 32:41 | Angels We Have Heard on High |
| 9 Faithful | 37:14 | O Come All Ye Faithful, Away in a Manger |
| 10 Return | 42:10 | Silent Night, Joy to the World |

## Files

| File | Purpose |
| --- | --- |
| sidnoel.prg | Player and uPic engine |
| sidnoel.reu | Music stream, picture data and the sample bank, loaded into the REU |
| sidnoel.cfg | Machine, SID and mixer settings listed above |
| PROVENANCE.md | Source, licence and edits of every recorded sound |
| SHA256SUMS | Checksums; verify with \`sha256sum -c SHA256SUMS\` |

## Credits

- Arrangements, composition and C64 programming: the author of this release.
- uPic full-screen picture technique: Aleksi Eeben (https://csdb.dk/release/?id=263889). The engine here is an
  independent implementation of the published timing description.
- SIDWave music toolchain (version 0.12, which also compiles the sampler hits).
- Recorded sounds (sources, licences and edits are listed in PROVENANCE.md in this folder):
  University of Iowa Electronic Music Studios, Musical Instrument Samples (free to use without restrictions):
  crotale, glockenspiel, guitar, tambourine, wood block. Freesound, CC0 1.0: HMTSCCSound (low bell), brittgym98
  (handbell), PhonosUPF (harp pluck), ShangusBurger (choir "ooh"). Wikimedia Commons, CC0 1.0: gsb1039 (clock
  chime), The Midnite Wolf (sleigh bells).
- Carols (all traditional or public domain): Jingle Bells (J. Pierpont), Deck the Halls, Good King Wenceslas,
  O Tannenbaum, The First Noel, Hark! The Herald Angels Sing (Mendelssohn), We Wish You a Merry Christmas,
  Jolly Old St Nicholas, Carol of the Bells / Shchedryk (Leontovych), Ding Dong Merrily on High,
  God Rest Ye Merry Gentlemen, I Saw Three Ships, O Holy Night (Adam), Angels We Have Heard on High,
  O Come All Ye Faithful, Away in a Manger (Kirkpatrick),
  Silent Night (Gruber), Joy to the World. The arrangements are original.
README

( cd -- "$stage" && sha256sum sidnoel.prg sidnoel.reu sidnoel.cfg README.md PROVENANCE.md > SHA256SUMS && sha256sum -c --quiet SHA256SUMS )

python3 - "$out" "$zipfile" <<'PY'
import sys, zipfile
from pathlib import Path
out, target = Path(sys.argv[1]), Path(sys.argv[2])
with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted((out / "sid-noel").iterdir()):
        info = zipfile.ZipInfo(f"sid-noel/{p.name}", (2026, 12, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o644 << 16
        z.writestr(info, p.read_bytes())
PY
echo "package: $stage"
echo "archive: $zipfile"
