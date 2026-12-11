# Sample library provenance

## Summary

- Files: 28 mono WAV files, total 2857341 bytes (2.86 MB, limit 3 MB, bank limit 4 MB).
- 16-bit files are signed PCM. 8-bit files use the standard WAV encoding, which is unsigned (silence is 128); subtract 128 to get signed 8-bit.
- Licences used: (a) CC0 1.0 (Freesound uploads via preview, Wikimedia Commons files); (b) University of Iowa Electronic Music Studios Musical Instrument Samples, "may be downloaded and used for any projects, without restrictions" (not a CC licence; the exact wording is quoted in each entry).
- Sources by count: Iowa MIS 11 files, Freesound CC0 previews 13 files, Wikimedia Commons CC0 4 files (the Commons files are copies of Freesound CC0 uploads, except the sleigh bells).
- Freesound originals need a login. For the 13 Freesound entries only the lossy HQ preview MP3 (about 128 kbps) was available. The result is acceptable at the chosen rates (at most 32 kHz), but those files carry codec artefacts at very low level; the bank is only intended for sparse accents.
- No attribution is required by any licence used. Credit is still recorded here for each file.
- Excluded: Philharmonia Orchestra sound samples (licence forbids making the samples available "as is", which a public repository would do); Wikimedia Commons recordings under CC BY-SA (church bells by Pete w. View and Martin Thurnherr, music box notes by Luisalvaz, and others) to avoid share-alike obligations on the derived work; an archive.org "Firewood Crackling 4-14-2020" item marked only with a Public Domain Mark by an anonymous uploader (no evidence that the uploader made the recording); Freesound finger cymbals (preview truncates the ring) and other Freesound candidates not selected on quality. Public-domain recordings of carols were not used as samples.
- Gaps: no egg shaker or cabasa (only tambourine and sleigh bells), no true tubular bell (the chime is a layered tube bell, handbell and vibraphone clock chime), no finger cymbal (triangle and crotales cover the role), no pizzicato strings (plucked guitar and harp only), no soft bass drum other than the frame drum, no loopable sustained choir "aah" (one "ooh" with a baked loop crossfade).
- Processing pipeline for every file (script kept outside the repository): decode with ffmpeg, mix to mono (channel average), cut from 3 ms before the first sample above 8 percent of the local peak, remove DC (subtract mean), apply a 1.5 ms linear fade-in only when the first sample exceeded 2 percent of the peak (otherwise none), apply a raised-cosine fade-out as listed, resample with ffmpeg aresample (soxr, precision 28) when the rate changes, remove DC again, normalise the peak to -1 dBFS, round to the target bit depth without dither. Pitch was measured as the lowest spectral peak above 12 percent of the maximum magnitude in a Hann-windowed FFT of the first 0.9 s (choir: 2 s inside the sustain), with the cents deviation from A=440 equal temperament. Several Iowa recordings sit about 10 to 15 cents sharp.
- gain_db in library.json is a suggested trim: it brings the RMS of the 0.5 s after the loudest point to -20 dBFS, limited to the range -18 to 0 dB.
- Download date for all entries: 2026-12-07. Downloaded originals are not stored in the repository.

## Files

### bell_f3.wav

- Description: Large low bell, F3, single strike with a long decay (first 3.5 s of a 32 s recording).
- Source: https://freesound.org/people/HMTSCCSound/sounds/554655/
- Author: HMTSCCSound; title "bec low bell solo.wav"
- Licence: CC0 1.0 Universal (public domain dedication), https://creativecommons.org/publicdomain/zero/1.0/ (confirmed on the Freesound sound page on 2026-12-07)
- Download date: 2026-12-07
- Original format: Only the Freesound HQ preview was obtained (original download needs a login): MP3, about 128 kbps (stream bit rate as listed by ffprobe), 44100 Hz, stereo. Treated as lossy source; at the target rate of {rate} Hz the codec band limit (about 16 kHz or higher) has no audible effect.
- Modifications: source start 0.33 s, length 3.5 s; DC removed; fade-in none (attack did not click); fade-out 500 ms raised cosine; mono; 16000 Hz; 16-bit; peak normalised to -1 dBFS; 56000 frames, 112044 bytes.
- Measured pitch: 174.3 Hz, F3 -3 cents (nominal base_note F3)
- Loop points: none
- Intended use: Low bell toll, under-bass bell colour. Only a preview was obtained, so this is the lowest quality file in the bank.

### celesta_gs5.wav

- Description: Celesta, G#5, single note.
- Source: https://freesound.org/people/Macsat-Rd/sounds/420498/
- Author: Macsat-Rd; title "Medium G#.wav"
- Licence: CC0 1.0 Universal (public domain dedication), https://creativecommons.org/publicdomain/zero/1.0/ (confirmed on the Freesound sound page on 2026-12-07)
- Download date: 2026-12-07
- Original format: Only the Freesound HQ preview was obtained (original download needs a login): MP3, about 128 kbps (stream bit rate as listed by ffprobe), 48000 Hz, stereo. Treated as lossy source; at the target rate of {rate} Hz the codec band limit (about 16 kHz or higher) has no audible effect.
- Modifications: source start 0.012 s, length 2.2 s; DC removed; fade-in none (attack did not click); fade-out 300 ms raised cosine; mono; 22050 Hz; 16-bit; peak normalised to -1 dBFS; 48510 frames, 97064 bytes.
- Measured pitch: 835.4 Hz, G#5 +10 cents (nominal base_note G#5)
- Loop points: none
- Intended use: Soft bell-like keyboard note.

### chime_b2.wav

- Description: Low chime: the author layered tube bells, hand bells and vibraphone for a clock chime (B2 fundamental). First of four strikes.
- Source: https://commons.wikimedia.org/wiki/File:415061_gsb1039_clock-chime-tubebells-handbells-vibes.wav
- Author: gsb1039 (Freesound user), uploaded to Commons as a copy of Freesound sound 415061, https://freesound.org/people/gsb1039/sounds/415061/
- Licence: CC0 1.0 Universal, http://creativecommons.org/publicdomain/zero/1.0/deed.en (LicenseShortName CC0 in the Wikimedia Commons API metadata, checked 2026-12-07) (Freesound original is also CC0)
- Download date: 2026-12-07
- Original format: WAV, 16-bit PCM, 44.1 kHz, stereo; 19.0 s holding four chime strikes at 0, 4, 8 and 12 s. Commons SHA-1 recorded: 33fac1c696c073e1cfa812f616c5662ad61494c6
- Modifications: source start 0.0 s, length 3.8 s; DC removed; fade-in none (attack did not click); fade-out 250 ms raised cosine; mono; 22050 Hz; 16-bit; peak normalised to -1 dBFS; 83790 frames, 167624 bytes.
- Measured pitch: 124.0 Hz, B2 +7 cents (nominal base_note B2)
- Loop points: none
- Intended use: Low tolling bell, church/clock colour for slow carols.

### choir_ooh.wav

- Description: Group of singers on a sustained "ooh" vowel, near F3 (measured 172 Hz, about 25 cents flat of F3), spaced omni microphones, mixed to mono.
- Source: https://freesound.org/people/ShangusBurger/sounds/764342/
- Author: ShangusBurger; title "CRWDSing_U Ooh Vowel Sung Near F 02_ShaneVincent_GSC24_SpacedOmni-MK012.wav"
- Licence: CC0 1.0 Universal (public domain dedication), https://creativecommons.org/publicdomain/zero/1.0/ (confirmed on the Freesound sound page on 2026-12-07)
- Download date: 2026-12-07
- Original format: Only the Freesound HQ preview was obtained (original download needs a login): MP3, about 128 kbps (stream bit rate as listed by ffprobe), 48000 Hz, stereo. Treated as lossy source; at the target rate of {rate} Hz the codec band limit (about 16 kHz or higher) has no audible effect.
- Modifications: source start 0.667 s, length 6.8 s; DC removed; fade-in none (attack did not click); fade-out 500 ms raised cosine; mono; 16000 Hz; 16-bit; peak normalised to -1 dBFS; 108800 frames, 217644 bytes.
- Measured pitch: 172.1 Hz, F3 -25 cents (nominal base_note F3)
- Loop points: [33687, 78282] frames. Loop points were found by searching zero crossings (rising) near 2.0 s and 5.2 s for the best 30 ms waveform match (relative RMS mismatch 0.35, so the raw seam is audible). The last 250 ms before the loop end were therefore crossfaded (equal power) with the 250 ms preceding the loop start, so playback wraps from index 78281 to 33687 continuously (slope-continuous). The release after the loop end is unchanged.
- Intended use: Quiet sustained vowel pad under bells. Loop with the baked crossfade, see notes.

### crackle.wav

- Description: Fireplace crackle with irregular pops, 7 s window starting at 9.0 s of the 16.1 s preview (window chosen as the one with the highest pop to median level ratio).
- Source: https://freesound.org/people/WavJunction.com/sounds/512685/
- Author: WavJunction.com; title "Fireplace Crackles"
- Licence: CC0 1.0 Universal (public domain dedication), https://creativecommons.org/publicdomain/zero/1.0/ (confirmed on the Freesound sound page on 2026-12-07)
- Download date: 2026-12-07
- Original format: Only the Freesound HQ preview was obtained (original download needs a login): MP3, about 128 kbps (stream bit rate as listed by ffprobe), 48000 Hz, stereo. Treated as lossy source; at the target rate of {rate} Hz the codec band limit (about 16 kHz or higher) has no audible effect.
- Modifications: source start 9.0 s, length 7.0 s; DC removed; fade-in 30.0 ms linear; fade-out 100 ms raised cosine; mono; 16000 Hz; 8-bit; peak normalised to -1 dBFS; 112000 frames, 112044 bytes.
- Measured pitch: unpitched
- Loop points: none
- Intended use: Background crackle bed; may also be cut into single pops for sparse placement.

### crotale_c6.wav

- Description: Crotale, C6, ff, long shimmering ring.
- Source: https://theremin.music.uiowa.edu/sound%20files/MIS/Percussion/crotales/crotale.C6.ff.aif (member: crotale.C6.ff.aif); project page https://theremin.music.uiowa.edu/MIScrotales.html
- Author: Lawrence Fritts and University of Iowa Electronic Music Studios (recordist/editor staff listed on the MIS page)
- Licence: University of Iowa Electronic Music Studios Musical Instrument Samples (MIS). Licence: no formal licence text; the project page states: "Since 1997, these recordings have been freely available on this website and may be downloaded and used for any projects, without restrictions." Page: https://theremin.music.uiowa.edu/MIS.html (wording verified 2026-12-07). This is a permission without restrictions; it covers redistribution inside derived works including commercial video.
- Download date: 2026-12-07
- Original format: AIFF, 24-bit PCM, 44.1 kHz, stereo (two identical or near-identical channels, mixed to mono by ffmpeg -ac 1)
- Modifications: source start 0.277 s, length 2.6 s; DC removed; fade-in none (attack did not click); fade-out 350 ms raised cosine; mono; 32000 Hz; 16-bit; peak normalised to -1 dBFS; 83200 frames, 166444 bytes.
- Measured pitch: 1055.4 Hz, C6 +15 cents (nominal base_note C6)
- Loop points: none
- Intended use: Sparkling high accent, phrase ends.

### crotale_g6.wav

- Description: Crotale, G6, ff.
- Source: https://theremin.music.uiowa.edu/sound%20files/MIS/Percussion/crotales/crotale.G6.ff.aif (member: crotale.G6.ff.aif); project page https://theremin.music.uiowa.edu/MIScrotales.html
- Author: Lawrence Fritts and University of Iowa Electronic Music Studios (recordist/editor staff listed on the MIS page)
- Licence: University of Iowa Electronic Music Studios Musical Instrument Samples (MIS). Licence: no formal licence text; the project page states: "Since 1997, these recordings have been freely available on this website and may be downloaded and used for any projects, without restrictions." Page: https://theremin.music.uiowa.edu/MIS.html (wording verified 2026-12-07). This is a permission without restrictions; it covers redistribution inside derived works including commercial video.
- Download date: 2026-12-07
- Original format: AIFF, 24-bit PCM, 44.1 kHz, stereo (two identical or near-identical channels, mixed to mono by ffmpeg -ac 1)
- Modifications: source start 0.208 s, length 2.2 s; DC removed; fade-in none (attack did not click); fade-out 300 ms raised cosine; mono; 32000 Hz; 16-bit; peak normalised to -1 dBFS; 70400 frames, 140844 bytes.
- Measured pitch: 1592.8 Hz, G6 +27 cents (nominal base_note G6)
- Loop points: none
- Intended use: Second crotale pitch.

### framedrum_lo.wav

- Description: Frame drum single hit, low (fundamental about 62 Hz).
- Source: https://freesound.org/people/cabled_mess/sounds/345636/
- Author: cabled_mess; title "Frame drum_oneshot_RAW_13.wav"
- Licence: CC0 1.0 Universal (public domain dedication), https://creativecommons.org/publicdomain/zero/1.0/ (confirmed on the Freesound sound page on 2026-12-07)
- Download date: 2026-12-07
- Original format: Only the Freesound HQ preview was obtained (original download needs a login): MP3, about 128 kbps (stream bit rate as listed by ffprobe), 48000 Hz, mono. Treated as lossy source; at the target rate of {rate} Hz the codec band limit (about 16 kHz or higher) has no audible effect.
- Modifications: source start 0.0 s, length 1.3 s; DC removed; fade-in none (attack did not click); fade-out 250 ms raised cosine; mono; 16000 Hz; 8-bit; peak normalised to -1 dBFS; 20800 frames, 20844 bytes.
- Measured pitch: 62.3 Hz, B1 +15 cents (spectral peak, not a clear pitch, base_note null)
- Loop points: none
- Intended use: Soft low pulse, drum under bells.

### ghanta_b5.wav

- Description: Ghanta (brass ritual bell) struck with a leather mallet, strike at 1.82 s.
- Source: https://commons.wikimedia.org/wiki/File:274316_the-very-real-horst_ghanta-leather-mallet-2015-05-16.wav
- Author: the_very_Real_Horst, original https://freesound.org/people/the_very_Real_Horst/sounds/274316/
- Licence: CC0 1.0 Universal, http://creativecommons.org/publicdomain/zero/1.0/deed.en (LicenseShortName CC0 in the Wikimedia Commons API metadata, checked 2026-12-07) (Freesound original is also CC0)
- Download date: 2026-12-07
- Original format: WAV, 16-bit PCM, 48 kHz, stereo; 45.3 s with several strikes. Commons SHA-1: c622b275d3e9a4ec49378c2819b309d9b205565b
- Modifications: source start 1.815 s, length 3.0 s; DC removed; fade-in none (attack did not click); fade-out 400 ms raised cosine; mono; 32000 Hz; 16-bit; peak normalised to -1 dBFS; 96000 frames, 192044 bytes.
- Measured pitch: 1014.4 Hz, B5 +46 cents (nominal base_note B5)
- Loop points: none
- Intended use: Resonant bell with a long ring, accents and cadences.

### glock_c6.wav

- Description: Orchestra bells (glockenspiel), brass mallet, C6 strike.
- Source: https://theremin.music.uiowa.edu/sound%20files/MIS/Percussion/Bells/bells.brass.zip (member: bells.brass.C6B6.aif, strike at 0.72 s); project page https://theremin.music.uiowa.edu/MISBells.html
- Author: Lawrence Fritts and University of Iowa Electronic Music Studios (recordist/editor staff listed on the MIS page)
- Licence: University of Iowa Electronic Music Studios Musical Instrument Samples (MIS). Licence: no formal licence text; the project page states: "Since 1997, these recordings have been freely available on this website and may be downloaded and used for any projects, without restrictions." Page: https://theremin.music.uiowa.edu/MIS.html (wording verified 2026-12-07). This is a permission without restrictions; it covers redistribution inside derived works including commercial video.
- Download date: 2026-12-07
- Original format: AIFF, 24-bit PCM, 44.1 kHz, stereo (two identical or near-identical channels, mixed to mono by ffmpeg -ac 1)
- Modifications: source start 0.723 s, length 2.0 s; DC removed; fade-in 1.5 ms linear; fade-out 250 ms raised cosine; mono; 32000 Hz; 16-bit; peak normalised to -1 dBFS; 64000 frames, 128044 bytes.
- Measured pitch: 1055.2 Hz, C6 +14 cents (nominal base_note C6)
- Loop points: none
- Intended use: Bright bell accent, melody doubling, repitchable with the rate divider.

### glock_g6.wav

- Description: Orchestra bells (glockenspiel), brass mallet, G6 strike.
- Source: https://theremin.music.uiowa.edu/sound%20files/MIS/Percussion/Bells/bells.brass.zip (member: bells.brass.C6B6.aif, G6 strike at 92.29 s); project page https://theremin.music.uiowa.edu/MISBells.html
- Author: Lawrence Fritts and University of Iowa Electronic Music Studios (recordist/editor staff listed on the MIS page)
- Licence: University of Iowa Electronic Music Studios Musical Instrument Samples (MIS). Licence: no formal licence text; the project page states: "Since 1997, these recordings have been freely available on this website and may be downloaded and used for any projects, without restrictions." Page: https://theremin.music.uiowa.edu/MIS.html (wording verified 2026-12-07). This is a permission without restrictions; it covers redistribution inside derived works including commercial video.
- Download date: 2026-12-07
- Original format: AIFF, 24-bit PCM, 44.1 kHz, stereo (two identical or near-identical channels, mixed to mono by ffmpeg -ac 1)
- Modifications: source start 92.293 s, length 2.0 s; DC removed; fade-in 1.5 ms linear; fade-out 250 ms raised cosine; mono; 32000 Hz; 16-bit; peak normalised to -1 dBFS; 64000 frames, 128044 bytes.
- Measured pitch: 1581.3 Hz, G6 +15 cents (nominal base_note G6)
- Loop points: none
- Intended use: Second glockenspiel pitch so repitching stays small.

### guitar_g3.wav

- Description: Plucked guitar string, G3, mf.
- Source: https://theremin.music.uiowa.edu/sound%20files/MIS/Piano_Other/guitar/Guitar.mono.1644.1.zip (member: 1644mono/Guitar.mf.sulG.G3B3.aif, first note (open G string, G3)); project page https://theremin.music.uiowa.edu/MISGuitar.html
- Author: Lawrence Fritts and University of Iowa Electronic Music Studios (recordist/editor staff listed on the MIS page)
- Licence: University of Iowa Electronic Music Studios Musical Instrument Samples (MIS). Licence: no formal licence text; the project page states: "Since 1997, these recordings have been freely available on this website and may be downloaded and used for any projects, without restrictions." Page: https://theremin.music.uiowa.edu/MIS.html (wording verified 2026-12-07). This is a permission without restrictions; it covers redistribution inside derived works including commercial video.
- Download date: 2026-12-07
- Original format: AIFF, 16-bit PCM, 44.1 kHz, mono
- Modifications: source start 0.012 s, length 2.5 s; DC removed; fade-in 1.5 ms linear; fade-out 350 ms raised cosine; mono; 22050 Hz; 16-bit; peak normalised to -1 dBFS; 55125 frames, 110294 bytes.
- Measured pitch: 193.1 Hz, G3 -26 cents (nominal base_note G3)
- Loop points: none
- Intended use: Plucked-string accent, pizzicato-like.

### handbell_g6.wav

- Description: Plastic handbell, G6, single ring.
- Source: https://freesound.org/people/brittgym98/sounds/533561/
- Author: brittgym98; title "Plastic Handbell: G"
- Licence: CC0 1.0 Universal (public domain dedication), https://creativecommons.org/publicdomain/zero/1.0/ (confirmed on the Freesound sound page on 2026-12-07)
- Download date: 2026-12-07
- Original format: Only the Freesound HQ preview was obtained (original download needs a login): MP3, about 128 kbps (stream bit rate as listed by ffprobe), 44100 Hz, stereo. Treated as lossy source; at the target rate of {rate} Hz the codec band limit (about 16 kHz or higher) has no audible effect.
- Modifications: source start 0.367 s, length 2.4 s; DC removed; fade-in 1.5 ms linear; fade-out 350 ms raised cosine; mono; 32000 Hz; 16-bit; peak normalised to -1 dBFS; 76800 frames, 153644 bytes.
- Measured pitch: 1568.8 Hz, G6 +1 cents (nominal base_note G6)
- Loop points: none
- Intended use: Handbell tone for bell-choir lines.

### harp_ds2.wav

- Description: Low harp string pluck, D#2.
- Source: https://freesound.org/people/PhonosUPF/sounds/490841/
- Author: PhonosUPF; title "harp pluck grave"
- Licence: CC0 1.0 Universal (public domain dedication), https://creativecommons.org/publicdomain/zero/1.0/ (confirmed on the Freesound sound page on 2026-12-07)
- Download date: 2026-12-07
- Original format: Only the Freesound HQ preview was obtained (original download needs a login): MP3, about 128 kbps (stream bit rate as listed by ffprobe), 44100 Hz, mono. Treated as lossy source; at the target rate of {rate} Hz the codec band limit (about 16 kHz or higher) has no audible effect.
- Modifications: source start 0.039 s, length 2.2 s; DC removed; fade-in 1.5 ms linear; fade-out 300 ms raised cosine; mono; 16000 Hz; 16-bit; peak normalised to -1 dBFS; 35200 frames, 70444 bytes.
- Measured pitch: 78.1 Hz, D#2 +8 cents (nominal base_note D#2)
- Loop points: none
- Intended use: Low pluck with natural body.

### harp_ds4.wav

- Description: Harp string pluck, D#4 (first pluck only; the recording holds a second pluck after about 1.5 s).
- Source: https://freesound.org/people/PhonosUPF/sounds/490979/
- Author: PhonosUPF; title "harp pluck 3"
- Licence: CC0 1.0 Universal (public domain dedication), https://creativecommons.org/publicdomain/zero/1.0/ (confirmed on the Freesound sound page on 2026-12-07)
- Download date: 2026-12-07
- Original format: Only the Freesound HQ preview was obtained (original download needs a login): MP3, about 128 kbps (stream bit rate as listed by ffprobe), 44100 Hz, mono. Treated as lossy source; at the target rate of {rate} Hz the codec band limit (about 16 kHz or higher) has no audible effect.
- Modifications: source start 0.085 s, length 1.45 s; DC removed; fade-in 1.5 ms linear; fade-out 120 ms raised cosine; mono; 22050 Hz; 16-bit; peak normalised to -1 dBFS; 31973 frames, 63990 bytes.
- Measured pitch: 311.6 Hz, D#4 +2 cents (nominal base_note D#4)
- Loop points: none
- Intended use: Harp pluck, arpeggio colour.

### musicbox_fs6.wav

- Description: Music box comb note, F#6.
- Source: https://freesound.org/people/thomasjaunism/sounds/218459/
- Author: thomasjaunism; title "Music box note"
- Licence: CC0 1.0 Universal (public domain dedication), https://creativecommons.org/publicdomain/zero/1.0/ (confirmed on the Freesound sound page on 2026-12-07)
- Download date: 2026-12-07
- Original format: Only the Freesound HQ preview was obtained (original download needs a login): MP3, about 128 kbps (stream bit rate as listed by ffprobe), 48000 Hz, mono. Treated as lossy source; at the target rate of {rate} Hz the codec band limit (about 16 kHz or higher) has no audible effect.
- Modifications: source start 0.0 s, length 2.2 s; DC removed; fade-in none (attack did not click); fade-out 300 ms raised cosine; mono; 22050 Hz; 16-bit; peak normalised to -1 dBFS; 48510 frames, 97064 bytes.
- Measured pitch: 1486.3 Hz, F#6 +7 cents (nominal base_note F#6)
- Loop points: none
- Intended use: Delicate plink, second pitch.

### musicbox_g5.wav

- Description: Music box comb note, G5.
- Source: https://freesound.org/people/moodyfingers/sounds/732943/
- Author: moodyfingers; title "Hand Crank Music Box [G5 Note]"
- Licence: CC0 1.0 Universal (public domain dedication), https://creativecommons.org/publicdomain/zero/1.0/ (confirmed on the Freesound sound page on 2026-12-07)
- Download date: 2026-12-07
- Original format: Only the Freesound HQ preview was obtained (original download needs a login): MP3, about 128 kbps (stream bit rate as listed by ffprobe), 44100 Hz, stereo. Treated as lossy source; at the target rate of {rate} Hz the codec band limit (about 16 kHz or higher) has no audible effect.
- Modifications: source start 0.155 s, length 2.2 s; DC removed; fade-in none (attack did not click); fade-out 300 ms raised cosine; mono; 22050 Hz; 16-bit; peak normalised to -1 dBFS; 48510 frames, 97064 bytes.
- Measured pitch: 796.6 Hz, G5 +28 cents (nominal base_note G5)
- Loop points: none
- Intended use: Delicate plink, lullaby colour.

### piano_c4.wav

- Description: Grand piano C4, mf, single note.
- Source: https://theremin.music.uiowa.edu/sound%20files/MIS/Piano_Other/piano/Piano.mf.C4.aiff (member: Piano.mf.C4.aiff); project page https://theremin.music.uiowa.edu/MISpiano.html
- Author: Lawrence Fritts and University of Iowa Electronic Music Studios (recordist/editor staff listed on the MIS page)
- Licence: University of Iowa Electronic Music Studios Musical Instrument Samples (MIS). Licence: no formal licence text; the project page states: "Since 1997, these recordings have been freely available on this website and may be downloaded and used for any projects, without restrictions." Page: https://theremin.music.uiowa.edu/MIS.html (wording verified 2026-12-07). This is a permission without restrictions; it covers redistribution inside derived works including commercial video.
- Download date: 2026-12-07
- Original format: AIFF, 16-bit PCM, 44.1 kHz, stereo (mixed to mono)
- Modifications: source start 0.342 s, length 3.5 s; DC removed; fade-in none (attack did not click); fade-out 500 ms raised cosine; mono; 22050 Hz; 16-bit; peak normalised to -1 dBFS; 77175 frames, 154394 bytes.
- Measured pitch: 262.1 Hz, C4 +3 cents (nominal base_note C4)
- Loop points: none
- Intended use: Soft natural attack and decay under a SID line, repitchable.

### sleigh_hit.wav

- Description: Sleigh bells, single hit with short ring.
- Source: https://freesound.org/people/Selector/sounds/369506/
- Author: Selector; title "Sleigh bells hit"
- Licence: CC0 1.0 Universal (public domain dedication), https://creativecommons.org/publicdomain/zero/1.0/ (confirmed on the Freesound sound page on 2026-12-07)
- Download date: 2026-12-07
- Original format: Only the Freesound HQ preview was obtained (original download needs a login): MP3, about 128 kbps (stream bit rate as listed by ffprobe), 48000 Hz, stereo. Treated as lossy source; at the target rate of {rate} Hz the codec band limit (about 16 kHz or higher) has no audible effect.
- Modifications: source start 0.003 s, length 0.879 s; DC removed; fade-in none (attack did not click); fade-out 100 ms raised cosine; mono; 32000 Hz; 8-bit; peak normalised to -1 dBFS; 28134 frames, 28178 bytes.
- Measured pitch: unpitched
- Loop points: none
- Intended use: Rhythmic sleigh accent.

### sleigh_shake1.wav

- Description: Sleigh bells, one short shake (first shake in the file, 0 to 1.1 s).
- Source: https://commons.wikimedia.org/wiki/File:Sleigh_bells.wav
- Author: The Midnite Wolf (own work)
- Licence: CC0 1.0 Universal, http://creativecommons.org/publicdomain/zero/1.0/deed.en (LicenseShortName CC0 in the Wikimedia Commons API metadata, checked 2026-12-07)
- Download date: 2026-12-07
- Original format: WAV, 24-bit PCM, 44.1 kHz, mono; 9.8 s with several shakes. Commons SHA-1: ad2fcd3a68f99c9f4cd571ee0d4a221cea2313ce. Description: sleigh bells recorded through an AKG C414 microphone.
- Modifications: source start 0.0 s, length 1.1 s; DC removed; fade-in none (attack did not click); fade-out 150 ms raised cosine; mono; 32000 Hz; 8-bit; peak normalised to -1 dBFS; 35200 frames, 35244 bytes.
- Measured pitch: unpitched
- Loop points: none
- Intended use: Sparse sleigh-bell accent.

### sleigh_shake2.wav

- Description: Sleigh bells, one longer shake (starts at 3.86 s in the source).
- Source: https://commons.wikimedia.org/wiki/File:Sleigh_bells.wav
- Author: The Midnite Wolf (own work)
- Licence: CC0 1.0 Universal, http://creativecommons.org/publicdomain/zero/1.0/deed.en (LicenseShortName CC0 in the Wikimedia Commons API metadata, checked 2026-12-07)
- Download date: 2026-12-07
- Original format: Same source file as sleigh_shake1.
- Modifications: source start 3.841 s, length 1.45 s; DC removed; fade-in none (attack did not click); fade-out 150 ms raised cosine; mono; 32000 Hz; 8-bit; peak normalised to -1 dBFS; 46400 frames, 46444 bytes.
- Measured pitch: unpitched
- Loop points: none
- Intended use: Sparse sleigh-bell accent, variation of the first.

### sleigh_tick.wav

- Description: Single short sleigh-bell jingle, 0.21 s, the entire preview.
- Source: https://freesound.org/people/JoshuaPomeroy/sounds/541360/
- Author: JoshuaPomeroy; title "Sleigh Bell Short 01.wav"
- Licence: CC0 1.0 Universal (public domain dedication), https://creativecommons.org/publicdomain/zero/1.0/ (confirmed on the Freesound sound page on 2026-12-07)
- Download date: 2026-12-07
- Original format: Only the Freesound HQ preview was obtained (original download needs a login): MP3, about 128 kbps (stream bit rate as listed by ffprobe), 44100 Hz, mono. Treated as lossy source; at the target rate of {rate} Hz the codec band limit (about 16 kHz or higher) has no audible effect.
- Modifications: source start 0.0 s, length 0.214 s; DC removed; fade-in none (attack did not click); fade-out 20 ms raised cosine; mono; 32000 Hz; 8-bit; peak normalised to -1 dBFS; 6848 frames, 6892 bytes.
- Measured pitch: unpitched
- Loop points: none
- Intended use: Very short tick for rhythmic placement.

### snare_brush.wav

- Description: Snare drum with brushes, single stroke, 0.475 s, entire preview.
- Source: https://freesound.org/people/jannevse/sounds/614387/
- Author: jannevse; title "SNARE_brushes1.wav"
- Licence: CC0 1.0 Universal (public domain dedication), https://creativecommons.org/publicdomain/zero/1.0/ (confirmed on the Freesound sound page on 2026-12-07)
- Download date: 2026-12-07
- Original format: Only the Freesound HQ preview was obtained (original download needs a login): MP3, about 128 kbps (stream bit rate as listed by ffprobe), 44100 Hz, stereo. Treated as lossy source; at the target rate of {rate} Hz the codec band limit (about 16 kHz or higher) has no audible effect.
- Modifications: source start 0.018 s, length 0.457 s; DC removed; fade-in none (attack did not click); fade-out 60 ms raised cosine; mono; 22050 Hz; 8-bit; peak normalised to -1 dBFS; 10068 frames, 10112 bytes.
- Measured pitch: unpitched
- Loop points: none
- Intended use: Brush texture on off-beats.

### tambourine.wav

- Description: Tambourine, normal hit, mf.
- Source: https://theremin.music.uiowa.edu/sound%20files/MIS/Percussion/tambourines/tambourine.mf.zip (member: tambourine1.normal.mf.aif); project page https://theremin.music.uiowa.edu/MISTambourines.html
- Author: Lawrence Fritts and University of Iowa Electronic Music Studios (recordist/editor staff listed on the MIS page)
- Licence: University of Iowa Electronic Music Studios Musical Instrument Samples (MIS). Licence: no formal licence text; the project page states: "Since 1997, these recordings have been freely available on this website and may be downloaded and used for any projects, without restrictions." Page: https://theremin.music.uiowa.edu/MIS.html (wording verified 2026-12-07). This is a permission without restrictions; it covers redistribution inside derived works including commercial video.
- Download date: 2026-12-07
- Original format: AIFF, 24-bit PCM, 44.1 kHz, stereo (two identical or near-identical channels, mixed to mono by ffmpeg -ac 1)
- Modifications: source start 0.052 s, length 1.3 s; DC removed; fade-in 1.5 ms linear; fade-out 200 ms raised cosine; mono; 32000 Hz; 8-bit; peak normalised to -1 dBFS; 41600 frames, 41644 bytes.
- Measured pitch: unpitched
- Loop points: none
- Intended use: Tambourine accent.

### triangle.wav

- Description: Triangle, mf, first strike, long ring.
- Source: https://theremin.music.uiowa.edu/sound%20files/MIS/Percussion/hand%20percussion/triangles/triangle.zip (member: 6triangle.mf.aif, first hit); project page https://theremin.music.uiowa.edu/MISHandPercussion.html
- Author: Lawrence Fritts and University of Iowa Electronic Music Studios (recordist/editor staff listed on the MIS page)
- Licence: University of Iowa Electronic Music Studios Musical Instrument Samples (MIS). Licence: no formal licence text; the project page states: "Since 1997, these recordings have been freely available on this website and may be downloaded and used for any projects, without restrictions." Page: https://theremin.music.uiowa.edu/MIS.html (wording verified 2026-12-07). This is a permission without restrictions; it covers redistribution inside derived works including commercial video.
- Download date: 2026-12-07
- Original format: AIFF, 24-bit PCM, 44.1 kHz, stereo (two identical or near-identical channels, mixed to mono by ffmpeg -ac 1)
- Modifications: source start 0.045 s, length 2.5 s; DC removed; fade-in 1.5 ms linear; fade-out 400 ms raised cosine; mono; 32000 Hz; 16-bit; peak normalised to -1 dBFS; 80000 frames, 160044 bytes.
- Measured pitch: 1927.0 Hz, B6 -43 cents (spectral peak, not a clear pitch, base_note null)
- Loop points: none
- Intended use: High shimmer accent, similar role to a finger cymbal.

### vibes_c5.wav

- Description: Vibraphone C5, mf, short sustain (motor off or slow).
- Source: https://theremin.music.uiowa.edu/sound%20files/MIS/Percussion/Vibraphone/Vibraphone.shortsustain.mf.zip (member: Vibraphone.shortsustain.mf.C5B5.aif, first note (C5)); project page https://theremin.music.uiowa.edu/MISVibraphone.html
- Author: Lawrence Fritts and University of Iowa Electronic Music Studios (recordist/editor staff listed on the MIS page)
- Licence: University of Iowa Electronic Music Studios Musical Instrument Samples (MIS). Licence: no formal licence text; the project page states: "Since 1997, these recordings have been freely available on this website and may be downloaded and used for any projects, without restrictions." Page: https://theremin.music.uiowa.edu/MIS.html (wording verified 2026-12-07). This is a permission without restrictions; it covers redistribution inside derived works including commercial video.
- Download date: 2026-12-07
- Original format: AIFF, 24-bit PCM, 44.1 kHz, stereo (two identical or near-identical channels, mixed to mono by ffmpeg -ac 1)
- Modifications: source start 0.0 s, length 3.2 s; DC removed; fade-in 1.5 ms linear; fade-out 400 ms raised cosine; mono; 22050 Hz; 16-bit; peak normalised to -1 dBFS; 70560 frames, 141164 bytes.
- Measured pitch: 526.4 Hz, C5 +10 cents (nominal base_note C5)
- Loop points: none
- Intended use: Warm mallet note with resonance, SID pad doubling.

### vibes_g4.wav

- Description: Vibraphone G4, mf, short sustain.
- Source: https://theremin.music.uiowa.edu/sound%20files/MIS/Percussion/Vibraphone/Vibraphone.shortsustain.mf.zip (member: Vibraphone.shortsustain.mf.C4B4.aif, G4 note at 26.25 s); project page https://theremin.music.uiowa.edu/MISVibraphone.html
- Author: Lawrence Fritts and University of Iowa Electronic Music Studios (recordist/editor staff listed on the MIS page)
- Licence: University of Iowa Electronic Music Studios Musical Instrument Samples (MIS). Licence: no formal licence text; the project page states: "Since 1997, these recordings have been freely available on this website and may be downloaded and used for any projects, without restrictions." Page: https://theremin.music.uiowa.edu/MIS.html (wording verified 2026-12-07). This is a permission without restrictions; it covers redistribution inside derived works including commercial video.
- Download date: 2026-12-07
- Original format: AIFF, 24-bit PCM, 44.1 kHz, stereo (two identical or near-identical channels, mixed to mono by ffmpeg -ac 1)
- Modifications: source start 26.224 s, length 3.2 s; DC removed; fade-in none (attack did not click); fade-out 400 ms raised cosine; mono; 22050 Hz; 16-bit; peak normalised to -1 dBFS; 70560 frames, 141164 bytes.
- Measured pitch: 394.2 Hz, G4 +10 cents (nominal base_note G4)
- Loop points: none
- Intended use: Lower vibraphone pitch.

### woodblock.wav

- Description: Wood block, mf, single hit. Measured spectral peak 778 Hz (about G5), indicative only.
- Source: https://theremin.music.uiowa.edu/sound%20files/MIS/Percussion/hand%20percussion/woodblocks/wb.zip (member: 10wb.mf.aif); project page https://theremin.music.uiowa.edu/MISHandPercussion.html
- Author: Lawrence Fritts and University of Iowa Electronic Music Studios (recordist/editor staff listed on the MIS page)
- Licence: University of Iowa Electronic Music Studios Musical Instrument Samples (MIS). Licence: no formal licence text; the project page states: "Since 1997, these recordings have been freely available on this website and may be downloaded and used for any projects, without restrictions." Page: https://theremin.music.uiowa.edu/MIS.html (wording verified 2026-12-07). This is a permission without restrictions; it covers redistribution inside derived works including commercial video.
- Download date: 2026-12-07
- Original format: AIFF, 24-bit PCM, 44.1 kHz, stereo (two identical or near-identical channels, mixed to mono by ffmpeg -ac 1)
- Modifications: source start 0.218 s, length 0.763 s; DC removed; fade-in none (attack did not click); fade-out 150 ms raised cosine; mono; 22050 Hz; 8-bit; peak normalised to -1 dBFS; 16833 frames, 16877 bytes.
- Measured pitch: 777.6 Hz, G5 -14 cents (spectral peak, not a clear pitch, base_note null)
- Loop points: none
- Intended use: Dry click, ticking clock or footsteps.
