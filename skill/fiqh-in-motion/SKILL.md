---
name: fiqh-in-motion
description: Make a 35-45 second vertical Shorts episode of Fikih Sehari-hari (brand FIQH IN MOTION) in Blender - faceless 3D chibi Dika and Rafi, warm textured room, hand-drawn comic bubbles, animated hadith card with real Arabic text, narrator, finished MP4 and SRT. Use when the user asks for a Fikih Sehari-hari or Fiqh in Motion video, "bikin episode baru" for this series, a hadith or adab short with Dika and Rafi, or changes to one of these videos.
---

# Fiqh in Motion

One episode answers one practical question about daily adab or fikih: a small funny situation, the source, what it means, a warm ending.
The look and the tools are in `template/`. The approved example is `template/contoh-bersin/` ("Kok nggak didoain?", 42 s).

Talk to the user in casual Indonesian. The brand owner's master document wins over everything here; ask for it if a rule is unclear.

## Never
- Never draw the Prophet or his companions. During a source, Dika and Rafi act out the content instead.
- Never publish, or call an episode ready to publish, before a qualified reviewer has checked the fikih. Creative approval is not fikih approval.
- Never write a hadith text, number, grading or ruling from memory. Check it, write down where, and mark what is unchecked (`references/fikih.md`).
- Never change a voice, add music, or add sound effects without the user's yes for that episode.
- Never ask for an API key in chat, and never commit keys, recordings or signed download links.

## Steps
1. **Topic and source card.** Fill `kartu-sumber.md`. `references/fikih.md`.
2. **Script.** Dialogue, narrator lines, one line per shot, 35-45 s. Show it and stop: no voices and no render before the user's yes.
3. **Voices.** Two takes per line, let the user choose. Say the credit estimate first. `references/suara.md`. Then write `suara/waktu.json`.
4. **New episode folder.** Copy `template/` into the project once. For each episode copy `contoh-bersin/` to a new name next to it and change, in this order:
   `lines.json`, `suara/`, `waktu.py` (pauses and shots), `episode.json` (all text on screen), `adegan.py` (movement and camera), `susun.py` (only the effects).
5. **Stills.** `python buat.py <episode> cek 0.7,1.5,...`: at least one time in every shot and every bubble. Open `hasil/cek/lembar.png`, go through the
   checklist in `references/adegan.md`, show the user a few stills when the look is new.
6. **Render and video.** `python buat.py <episode> render` in the background, then `video`. After a fix, render only that part: `render 16.1-26.3`.
7. **Check.** Full decode, length, contact sheet of one picture per second, a close look at every transition with the hadith card.
8. **Hand over.** Links to the MP4 and SRT, what changed, what is unchecked. You cannot hear: say so and ask the user to listen.

Afterwards add every new lesson to the right file in `references/`.

## Files in `template/`
| File | What it is |
|---|---|
| `buat.py` | the one command: `waktu`, `lapisan`, `cek`, `render`, `video` |
| `mesin/karakter.py` | Dika and Rafi, materials, outlines |
| `mesin/ruang.py` | room, table, book with turning pages, arm poses `P`, `track`, `ease` |
| `mesin/gaya.py` | textures, window light, rim light, blurred background, `cam()` |
| `mesin/teks.py` | title, bubbles, burst, shock lines, hadith card |
| `mesin/layar.py` | text motion, narrator subtitle, colour, sound mix, SRT, video |
| `contoh-bersin/` | the example episode; voice recordings are not included, so it plays silent |

More: `references/gaya-visual.md` (look and brand), `references/adegan.md` (staging, camera, mistakes that already happened).
