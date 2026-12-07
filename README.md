<div align="center">

# 🎄 Christmas After Dark

**A fireside evening of carols, played and drawn live by the Commodore 64 Ultimate**

[![Latest release](https://img.shields.io/github/v/release/chrisgleissner/sid-noel?label=release&sort=semver&display_name=tag)](https://github.com/chrisgleissner/sid-noel/releases/latest)
[![Download](https://img.shields.io/badge/download-christmas--after--dark.zip-brightgreen)](https://github.com/chrisgleissner/sid-noel/releases/latest/download/christmas-after-dark.zip)
[![CI](https://github.com/chrisgleissner/sid-noel/actions/workflows/ci.yml/badge.svg)](https://github.com/chrisgleissner/sid-noel/actions/workflows/ci.yml)
[![codecov](https://codecov.io/gh/chrisgleissner/sid-noel/graph/badge.svg)](https://codecov.io/gh/chrisgleissner/sid-noel)

<img src="art/out/upic/scene-still-x4.png" width="768" alt="The scene on screen: a fireplace with candles, a decorated Christmas tree, two armchairs and a window onto a snowy night">

[Getting Started](#-getting-started) · [The Carols](#-what-you-are-hearing) · [How It Works](#-how-the-magic-works) · [For Programmers](#-for-programmers)

</div>

---

**Pull up a chair. The fire is lit, the snow is falling, and your C64 Ultimate is about to play for you.**

*Christmas After Dark* is 45 minutes of carols for ten SID chips, with a fireside scene that fills the whole
screen: dancing flames, flickering candles, a decorated tree and a snowy window. When the last carol fades, the
first one begins again, so your Christmas evening lasts as long as you like. The C64 Ultimate does it all by
itself, and you can have it playing in a few minutes. Here is how.

## 🚀 Getting Started

There are only three steps. First, gather your things.

### 🧰 What you will need

- A **Commodore 64 Ultimate**. This is the machine the program was made and tested on. An Ultimate 64 may work,
  but has not been tried.
- A **PAL** display with sound. Good speakers or headphones are well worth it.
- A **USB stick** or SD card.

You do not need any physical SID chips, and there is nothing to compile.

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
| U64 Specific Settings | System Mode | PAL |
| U64 Specific Settings | CPU Speed | 64 |
| U64 Specific Settings | Turbo Control | C64U Turbo Registers |

The program loads the sound settings from `sidnoel.cfg` itself. The picture also needs firmware with palette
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
carol is set the traditional way, so you can sing along. One round lasts about 45 minutes (44 min 34 s).

| Part | Starts | Carols | Style |
| --- | --- | --- | --- |
| 🔥 Embers | 0:00 | Jingle Bells, Deck the Halls | A music box and a flute over a harp |
| 🏡 Hearth | 3:17 | Good King Wenceslas, O Tannenbaum | A harmonium chorale, then a waltz |
| ⭐ Noel | 8:02 | The First Noel, Hark! The Herald Angels Sing | Canons for a consort of viols |
| 🪟 Window | 13:13 | We Wish You a Merry Christmas, Jolly Old Saint Nicholas | A clockwork tune handed between voices, in 5/4 |
| 🔔 Bells | 18:07 | Carol of the Bells, Ding Dong Merrily on High | A carillon, then a recorder consort |
| 🍷 Wassail | 22:53 | God Rest Ye Merry Gentlemen, I Saw Three Ships | A march over a very deep bass, then a jig |
| 🌌 Holy Night | 27:32 | O Holy Night | A solo aria that grows into a choir |
| 👼 Gloria | 32:32 | Angels We Have Heard on High | A trumpet answered by two violins |
| 🕯️ Faithful | 37:17 | O Come, All Ye Faithful, Away in a Manger | A cathedral organ, then a quiet organ trio |
| 🌙 Return | 42:11 | Silent Night, Joy to the World | A guitar lullaby and a music-box goodnight |

Eight of the ten SIDs are the Ultimate's built-in UltiSIDs, and they carry the whole performance. If you have real
SIDs in the two sockets, they add extra width and echo.

How can a Commodore 64 do all of this at once? Let us peek behind the curtain.

## ✨ How the Magic Works

- 🎼 **The music** was written as Python scores and turned into a list of SID register writes, one for every video
  frame. The list lives in the RAM Expansion Unit (REU). Fifty times a second, a small player passes the next
  entry to the SID chips. Every sound you hear is made by the C64.
- 🖼️ **The picture** is 384 x 256 pixels in 16 colours, drawn with Aleksi Eeben's *uPic* technique. The normal
  display is switched off, and the processor, running at 64 MHz, changes the border colour once for every pixel,
  in step with the TV beam. Changing the palette makes the firelight and the tree's lights glow without
  redrawing anything. The tree carries a string of 56 single-pixel LEDs in four colours (red, warm white,
  yellow and orange) that fade slowly in and out, two colours at a time, and its baubles mirror the fire.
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
render of the music also needs [SIDWave](https://github.com/chrisgleissner/sidwave) checked out next to this
repository (or set `SIDWAVE_DIR`), and building the C64 program needs the [64tass](https://tass64.sourceforge.net)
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
- The composers of the carols. All melodies are traditional or in the public domain; the arrangements are new.

---

<div align="center">

🎄 *Merry Christmas, and READY.* 🎄

</div>
