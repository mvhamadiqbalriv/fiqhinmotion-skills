---
name: fiqh-in-motion
description: Make a 35-45 second vertical Shorts episode of Fikih Sehari-hari (brand FIQH IN MOTION) in Blender - faceless 3D chibi Dika and Rafi, warm textured room, hand-drawn comic bubbles, animated hadith card with real Arabic text, narrator, finished MP4 and SRT. Use when the user asks for a Fikih Sehari-hari or Fiqh in Motion video, "bikin episode baru" for this series, a hadith or adab short with Dika and Rafi, or changes to one of these videos.
---

# Fiqh in Motion

One episode answers one practical question about daily adab or fikih: a small funny situation, the source, what it means, a warm ending.
The look and the tools are in `template/`. The approved example is `template/contoh-bersin/` ("Kok nggak didoain?", 42 s).

Talk to the user in casual Indonesian. The brand owner's master document wins over everything here; ask for it if a rule is unclear.

## Check first, then execute
Make sure everything is right before recording or rendering. Two gates in `references/cek-sebelum-render.md`: **gate 1** before voices (sources, script, adab),
**gate 2** before the full render (voices, timing, text, stills). Show the user the result of each gate and wait for their yes.
`buat.py` guards this: it stops on content errors, and `render` and `video` refuse to run until both approvals are recorded in `persetujuan.json`.
After the person says yes, record it: `python buat.py <episode> setuju naskah "Name"` (gate 1), `setuju gambar` (gate 2), `setuju fikih` (optional, only when a reviewer looked).
**Never record an approval nobody gave, never edit `persetujuan.json` by hand.** Changed content needs a new yes. If `buat.py` stops you, fix the cause; do not go around it.

## Never
- Never record voices or start a full render while a gate has an open box the user has not accepted.
- Never draw the Prophet or his companions. During a source, Dika and Rafi act out the content instead.
- Never say the fikih was reviewed when it was not. The review by a qualified person is **optional** (owner, 30 Dec 2026): do not wait for it or let it hold rendering,
  scheduling or upload. The checks of the sources themselves stay required.
- Never write a hadith text, number, grading or ruling from memory. Check it, write down where, and mark what is unchecked (`references/fikih.md`).
- Never change a voice, add music, or add sound effects without the user's yes for that episode.
- Never ask for an API key in chat, and never commit keys, recordings or signed download links.

## Steps
0. **Check the shared content list** before proposing or starting a topic: read `KONTEN.md` in https://github.com/mvhamadiqbalriv/fiqhinmotion-skills
   (the newest version on `main`, not a local copy). Do not repeat a topic or hadith that is finished or in progress. Once the user picks a topic, add it to
   *Sedang dikerjakan* and push before writing the script; if you cannot push, ask the user to. Update the stage as you go and move the row when the video is done.
1. **Topic, setting, folder.** Offer a few ideas, then a few settings, and wait for the choice (`references/selera.md`). A source you have not opened yet is only a hint in this list:
   write the book and "Belum dicek", no number from memory. "Short" from the user means about 35 seconds. Then `python buat.py baru <episode>`.
   It puts the folder in `episode/`, starting from `dasar`: talking, listening, the hadith part, camera and text already work, and you only write what is special
   (`references/adegan.md`, "Episode dari dasar"). Places: living room, `baru <episode> dasar teras` (house terrace, evening), `baru <episode> dasar jalan`
   (residential street, morning), `baru <episode> dasar balkon` (balcony, afternoon, both **sitting**: eating, drinking, passing things). **Always start from `dasar`.** Only when the
   story needs something it cannot do, copy with `baru <episode> bau salin`. `cek` then stays blocked until its scene file, all of `GERAK` and the camera are rewritten:

   | Base | Good for | Scene file |
   |---|---|---|
   | `bau` | someone going into the house, brushing teeth | `teras.py`, house terrace |
   | `naruh` | walking there and back, picking up from the ground | `jalan.py`, residential street |
   | `satu` | sitting next to each other, eating, passing things | `balkon.py`, balcony |
   | `rukuk` | running, mosque, congregation | `serambi.py`, mosque terrace |
   | `contoh-bersin` | a sneeze or another shock, burst bubbles | the living room in `ruang.py` |

   Do not start from `tempat`: it has its own render code and does not work with `buat.py`.
2. **Source card and script.** Fill `kartu-sumber.md` from opened sources, then `naskah.md` (one row per shot, with the movement in *Gambar* and the counted things in *Benda*) and `lines.json`. `references/fikih.md`.
   Fill the *Kartu hadis* table too: each row is one phrase on screen, Arabic with its own meaning. `episode.json` must have the same rows. Ask only for movements the characters can do: no single fingers, no faces.
   Then `taksir` (estimated word times, no recording needed), `waktu.py` (shots), `episode.json` (all text on screen), and `periksa` until it says `[OK]`.
   Show the script with the result of **gate 1** and stop. After the yes: `setuju naskah`. If a spoken word changes later, run `taksir` again and ask for a new yes.
3. **Storyboard.** Run `cek semua` first: a `dasar` episode already gives a full sheet. Then write the movement this story needs in `adegan.py` and check those
   seconds, for example `cek 0.7,12.5`. An episode copied from another one needs its scene file, `adegan.py` and `susun.py` rewritten before `cek` works. `cek semua` again, read the sheet with the checklist in
   `references/adegan.md`. It ends with `HARUS DIBERESKAN`, one numbered list: `gerak` notes from running the whole movement (a hand that never reaches the thing, things that jump or vanish, both boys standing still) and `naskah` notes, where the picture does not show what the script asks. Work through all of them, not only the first kind.
   Fix them (`awas` repeats only that, in seconds), and tell the user about every note you leave and why.
   **Then compare script and picture, line by line.** `cek semua` writes `hasil/cek/cocok.md` with the time, the stills, what the script asks and the things it counted. Open the stills of each line and
   fill the last column: `ya, ...` or `tidak, ...`, and who does what. Lines marked **BEDA** are where the machine missed something the script asks (Rafi should eat, only Dika does): look again, answer `tidak, ...` or `ya, karena ...`. The points under *Catatan adegan* are asked there too. Every `tidak` is fixed, or brought to the user as a script change. `setuju gambar` refuses empty, copied or careless answers. Never edit the approved script to match the picture: `cek semua` lists what changed since the yes, and that needs a new yes. Show the sheet and wait for a yes.
4. **Voices.** Say the credit estimate first and wait. Two takes per line, the user chooses, then `pasang`. `references/suara.md`.
5. **Real timing.** Read `python buat.py <episode> waktu` again. `gerak` shows the movement between the stills: look for jumps and for hands or heads that touch.
   Then `cek semua` once more: every shot, every bubble and the middle of every transition. For one spot: `cek 0.7,1.5`. Show the stills with the result
   of **gate 2** and stop. After the yes: `setuju gambar`.
6. **Render and video**, only after the yes at gate 2. `python buat.py <episode> render` in the background, then `video`. After a fix: `cek` again, a new yes, then render only that part: `render 16.1-26.3`.
7. **Check.** Full decode, length, contact sheet of one picture per second, a close look at every transition with the hadith card.
8. **Hand over.** Links to the MP4 and SRT, what changed, what is unchecked. You cannot hear: say so and ask the user to listen.

Afterwards add every new lesson to the right file in `references/`, and push the episode folder: a lesson or a source card that stays on one computer is lost for the team.

## Files in `template/`
| File | What it is |
|---|---|
| `buat.py` | the one command, run it without arguments for the list |
| `mesin/periksa.py` | compares script, voices, screen text and source card; keeps the approvals |
| `mesin/karakter.py` | Dika and Rafi, materials, outlines |
| `mesin/pemeran.py` | friends, elders, sellers, cat, food carts: `references/karakter.md` |
| `mesin/acuan.py` | reference pictures of every character |
| `mesin/ruang.py` | room, table, book with turning pages, arm poses `P`, `track`, `ease` |
| `mesin/gaya.py` | textures, window light, rim light, blurred background, `cam()` |
| `mesin/teks.py` | title, bubbles, burst, shock lines, hadith card |
| `dasar/` | the starting episode copied by `baru`; engine: `mesin/alur.py` (time), `mesin/panggung.py` (movement), `mesin/susunan.py` (text) |
| `mesin/suara.py`, `mesin/gerak.py` | estimated times, recording and takes; rough movement preview |
| `mesin/cocok.py`, `mesin/uji_alat.py` | script against picture, line by line; tells a broken Blender from a broken scene |
| `mesin/awas.py` | movement watcher: jumps, empty hands at the mouth, standing still |
| `kosong/` | empty source card and script, copied by `baru` |
| `mesin/layar.py` | text motion, narrator subtitle, colour, sound mix, SRT, video |
| `contoh-bersin/` | the example episode; voice recordings are not included, so it plays silent |

More: `references/selera.md` (what the owner likes), `references/karakter.md` (every character, with reference pictures), `references/gaya-visual.md` (look and brand), `references/adegan.md` (staging, camera, mistakes that already happened).
