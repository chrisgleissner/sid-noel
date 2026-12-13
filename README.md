<div align="center">

# 🎄 Christmas After Dark

**A fireside evening of carols, played and drawn live by the Commodore 64 Ultimate**

[![Latest release](https://img.shields.io/github/v/release/chrisgleissner/sid-noel?label=release&sort=semver&display_name=tag)](https://github.com/chrisgleissner/sid-noel/releases/latest)
[![Download](https://img.shields.io/badge/download-christmas--after--dark.zip-brightgreen)](https://github.com/chrisgleissner/sid-noel/releases/latest/download/christmas-after-dark.zip)
[![CI](https://github.com/chrisgleissner/sid-noel/actions/workflows/ci.yml/badge.svg)](https://github.com/chrisgleissner/sid-noel/actions/workflows/ci.yml)
[![codecov](https://codecov.io/gh/chrisgleissner/sid-noel/graph/badge.svg)](https://codecov.io/gh/chrisgleissner/sid-noel)

<a href="https://www.youtube.com/watch?v=g9mdQ4DlqmE"><img src="docs/images/video-frame.png" width="768" alt="A frame of the video, recorded from the C64 Ultimate with the CRT look: a fireplace with candles, a decorated Christmas tree, two armchairs and a window onto a snowy night"></a>

▶️ **[Watch the full 4.5-hour version on YouTube](https://www.youtube.com/watch?v=g9mdQ4DlqmE)**

[Getting Started](#-getting-started) · [The Carols](#-what-you-are-hearing) · [How It Works](#-how-the-magic-works) · [For Programmers](#-for-programmers)

</div>

---

**Pull up a chair. The fire is lit, the snow is falling, and your C64 Ultimate is about to play for you.**

*Christmas After Dark* is 45 minutes of carols for ten SID chips, with a fireside scene that fills the whole
screen: dancing flames, flickering candles, a decorated tree and a snowy window. When the last carol fades, the
first one begins again, so your Christmas evening lasts as long as you like. The C64 Ultimate does it all by
itself, and you can have it playing in a few minutes. Here is how.

### What you will hear and see

- **The music.** 18 traditional carols, newly arranged in the idiom of the best C64 music and spread over ten SIDs:
  fast chord arpeggios, evolving pulse widths, filter sweeps on single notes, slurs and glides, SID drums, and
  phrases passed between left and right. The melodies stay traditional and singable, and each carol has its own
  instruments and tempo.
- **Real recorded sounds, sparingly.** The Ultimate's built-in sampler plays 12 short recordings (bells, a
  tambourine, a wood block, a guitar note, a harp note, a choir "ooh") from the REU, 15 times in the whole cycle.
  They add attacks that a SID cannot make and never carry a melody. Without the sampler the music is complete.
- **The room.** The fireplace is the only light. The walls and the rug brighten and dim with the fire, and wood,
  stone, fabric and the tree keep their own warm colours. The window is the only cool part of the picture: a round
  moon high over snowy firs, with snow drifting past.
- **The candles.** Each flame sways gently and stands nearly still in calm air. When the wind outside draws air
  through the window, the flames lean towards it and flicker, then settle again. The wax glows with the fire.

## 🚀 Getting Started

There are only three steps. First, gather your things.

### 🧰 What you will need

- A **Commodore 64 Ultimate**. This is the machine the program was made and tested on. An Ultimate 64 may work,
  but has not been tried.
- A **PAL** display with sound. Good speakers or headphones are well worth it.
- A **USB stick** or SD card.

You do not need any physical SID chips, and there is nothing to compile. The program also uses the Ultimate
Audio sampler (the mapping `Map Ultimate Audio $DF20-DFFF`), which the shipped `sidnoel.cfg` enables. The program
checks for the sampler when it starts. If the mapping is off or your firmware has no sampler, the recordings are
skipped and the SID music plays unchanged.

### 📦 Step 1: Fetch the program

Download [christmas-after-dark.zip](https://github.com/chrisgleissner/sid-noel/releases/latest/download/christmas-after-dark.zip)
and unzip it. Copy the folder `sid-noel` to the top level of your stick or card. Inside are three files:
`sidnoel.prg`, `sidnoel.reu` and `sidnoel.cfg`. Please keep their names, as the program looks for them. With the files in place, plug the stick into your
Ultimate.

### 🔧 Step 2: Prepare your machine

**Firmware 1.2.1 or newer:** there is nothing to do. When you run the program, your Ultimate reads
`sidnoel.cfg` from the same folder and applies the settings for you.

<details>
<summary><b>Older firmware:</b> set these by hand</summary>
<br>

| Menu | Setting | Value |
| --- | --- | --- |
| C64 and Cartridge Settings | RAM Expansion Unit | Enabled |
| C64 and Cartridge Settings | REU Size | 16 MB |
| C64 and Cartridge Settings | Command Interface | Enabled |
| C64 and Cartridge Settings | Map Ultimate Audio $DF20-DFFF | Enabled (optional: without it the recordings are skipped) |
| U64 Specific Settings | System Mode | PAL |
| U64 Specific Settings | CPU Speed | 64 |
| U64 Specific Settings | Turbo Control | C64U Turbo Registers |

The program loads the sound settings from `sidnoel.cfg` itself, including the sampler's volume and pan. The picture also needs firmware with palette
control; the program tells you if yours is too old.

</details>

### 🔥 Step 3: Light the fire

In the file browser, open `sid-noel`, select `sidnoel.prg` and choose **Run**. The program loads its REU image,
sets up the sound, and checks that all ten SIDs answer. Then the room appears and the music begins.

Now sit back. When you are ready to say goodnight, simply reset the machine.

### ⏭️ Skip to another part

While the picture plays, the C64 keyboard moves between the ten parts of the music (listed below). The loading
screen shows the keys too.

| Go to | Keys |
| --- | --- |
| The next part | <kbd>SPACE</kbd>, <kbd>F7</kbd> or <kbd>CRSR ⇔</kbd> (cursor right) |
| The previous part | <kbd>F1</kbd>, <kbd>←</kbd> (the arrow key at the top left) or <kbd>SHIFT</kbd> + <kbd>CRSR ⇔</kbd> (cursor left) |

The music fades out briefly and the chosen part starts from its beginning. After the last part comes the first,
and before the first comes the last. Each press moves one part; holding a key down does not repeat. The snow
changes its weather to suit the new part. Leave the joysticks alone while you press the keys: a moved joystick
makes the program ignore the keyboard for that moment.

### 💡 If the fire will not light

The program tells you on screen when a check fails. Check your firmware version and the settings in Step 2, and make sure that all
three files are in the `sid-noel` folder. The `README.md` inside the zip lists every sound setting in detail.

## 🎶 What You Are Hearing

While you sit by the fire, the music takes you on a journey in ten parts. Each part has its own style, and every
carol keeps its traditional tune, so you can sing along. One round lasts about 45 minutes (45 min 39 s).

| Part | Starts | Carols | Style |
| --- | --- | --- | --- |
| 🔥 Embers | 0:00 | Jingle Bells, Deck the Halls | A gently swinging sleigh ride, then a Renaissance dance band |
| 🏡 Hearth | 3:25 | Good King Wenceslas, O Tannenbaum | A folk band by the fire, then a chamber waltz |
| ⭐ Noel | 7:58 | The First Noel, Hark! The Herald Angels Sing | Canons for a consort of viols, then a chorale with a gospel lilt |
| 🪟 Window | 13:25 | We Wish You a Merry Christmas, Jolly Old Saint Nicholas | A clockwork hocket in 5/4, then a toy-shop march |
| 🔔 Bells | 18:27 | Carol of the Bells, Ding Dong Merrily on High | A carillon, then change ringing |
| 🍷 Wassail | 23:02 | God Rest Ye Merry Gentlemen, I Saw Three Ships | A march over a very deep bass, then an Irish jig |
| 🌌 Holy Night | 27:40 | O Holy Night | A solo aria that grows into a choir |
| 👼 Gloria | 32:41 | Angels We Have Heard on High | Radiant counterpoint and a dialogue of instruments |
| 🕯️ Faithful | 37:14 | O Come, All Ye Faithful, Away in a Manger | Cathedral organ and two choirs, then a chamber trio with harp |
| 🌙 Return | 42:10 | Silent Night, Joy to the World | A lullaby, then a restrained hymn and a music-box goodnight |

Eight of the ten SIDs are the Ultimate's built-in UltiSIDs, and they carry the whole performance. If you have real
SIDs in the two sockets, they add extra width and echo.

How can a Commodore 64 do all of this at once? Let us peek behind the curtain.

## ✨ How the Magic Works

- 🎼 **The music** was written as Python scores and turned into a list of SID register writes, one for every video
  frame. The list lives in the RAM Expansion Unit (REU). Fifty times a second, a small player passes the next
  entry to the SID chips. Every sound you hear is made by the C64 Ultimate: the SIDs, plus a few short recordings
  that its sampler plays from a 1.2 MB bank in the REU.
- 🖼️ **The picture** is 384 x 256 pixels in 16 colours, drawn with Aleksi Eeben's *uPic* technique. The normal
  display is switched off, and the processor, running at 64 MHz, changes the border colour once for every pixel,
  in step with the TV beam. Changing the palette makes the firelight and the tree's lights glow without
  redrawing anything. The tree carries a string of 56 single-pixel LEDs in four colours (red, warm white,
  yellow and orange) that fade slowly in and out, two colours at a time, and its baubles mirror the fire.
- 🕯️ **The candles** follow a small physical model: a draught from the window, driven by the wind the snow
  shows, reaches the candles one after the other, and each flame sways on its own slow rhythm.
- 🔥 **The fire** is streamed from the REU in short pieces, chosen at random, so it never falls into a fixed loop.
- ❄️ **The snow** is a little weather system: 104 flakes at four distances, carried by wind and eddies. Showers
  come and go, and grow a touch heavier when the music is full.
- 💾 **The memory** is tight. The picture alone takes 48 KB of the C64's 64 KB, so nearly everything else waits in
  the 16 MB REU until it is needed.

Curious to know more? [How Christmas After Dark works](docs/TECHNICAL.md) explains it all, with memory maps, the
timing of a single frame, the physics of the snow, and how the recording was checked frame by frame. And if you
would rather try things with your own hands, read on.

## 💻 For Programmers

Want to look under the lid or build it yourself? You need Python 3.12 or newer and Node 20 or newer. A full
render of the music also needs [SIDWave](https://github.com/chrisgleissner/sidwave) 0.12 or newer (language 1.7, with
Ultimate Audio sampler support) checked out next to this repository (or set `SIDWAVE_DIR`), and building the C64 program needs the [64tass](https://tass64.sourceforge.net)
assembler.

```bash
./build.sh install     # set up a virtual environment and the development tools
./build.sh ci          # run lint and tests
./build.sh render      # compose the music and render build/cycle.reu
./build.sh preview     # listen on your computer: writes build/cycle.wav
./build.sh package     # build the release package (needs the scene image, see docs/HANDOVER.md)
```

| Folder | Contents |
| --- | --- |
| `music/` | The scores, one module per part |
| `tools/` | Renderer, previews, checks and packaging |
| `art/` | The fireside scene, the fire and the snow model |
| `native/` | The 6502 programs |
| `capture/` | Recording, checking and video export |
| `tests/` | The test suite |
| `docs/` | Documentation; contributors start with [AGENTS.md](AGENTS.md) |

## ❤️ With Thanks

- **Aleksi Eeben**, for the [uPic](https://csdb.dk/release/?id=263889) picture technique.
- **Commodore** and **Gideon's Logic**, for the C64 Ultimate and the Ultimate family.
- **SIDWave** (version 0.12), the music compiler and SID tracer by the same author, which also compiles the
  sampler hits.
- The people who recorded the sounds used for the sampler. Every file is listed with its source, licence and
  edits in [music/samples/PROVENANCE.md](music/samples/PROVENANCE.md):
  - **University of Iowa Electronic Music Studios**, Musical Instrument Samples (Lawrence Fritts and staff), which
    "may be downloaded and used for any projects, without restrictions": crotale, glockenspiel, guitar,
    tambourine and wood block.
  - **Freesound**, published under CC0 1.0: HMTSCCSound (low bell), brittgym98 (handbell), PhonosUPF (harp pluck) and
    ShangusBurger (choir "ooh").
  - **Wikimedia Commons**, published under CC0 1.0: gsb1039 (clock chime, a copy of the Freesound upload) and
    The Midnite Wolf (sleigh bells).
- The composers of the carols. All melodies are traditional or in the public domain; the arrangements are new.

---

<div align="center">

🎄 *Merry Christmas, and READY.* 🎄

</div>
