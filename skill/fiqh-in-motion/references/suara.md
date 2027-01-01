# Voices and timing

| Role | ElevenLabs voice | Voice ID | Direction |
|---|---|---|---|
| Dika | Alqis | `XotCjwyXKZut9iYp5lQ8` | young, spontaneous, like talking to a friend |
| Rafi | ChrizBe | `xw9TKt9F8gTH9KkstbE9` | firm but friendly, clear, Indonesian accent |
| Narrator | Baron | `gQQvBatMocMgEreeSqHb` | round, clear, wise, with energy to the end |
| Nayla | not chosen | - | audition and ask first |

The master document still lists Kallabadi for Rafi. The user replaced it with ChrizBe because Kallabadi sounded muffled.

## Recording
Two ways, same result: `suara/take/<line>_<a, b>.mp3` plus a `.json` with the word times, then `python buat.py <episode> pasang d1=a r1=b ...`.
- **Any agent, with an API key:** `python buat.py <episode> rekam 2` prints the estimate; add `ya` after the user accepts it. The key is read from `ELEVENLABS_API_KEY`.
  The account must have the voices of the table above. One line again: `rekam 2 r1 ya`.
- **ElevenLabs connector (Claude):** record there, save the files in `suara/take/` in the same form.
- Text for the voice that differs from the subtitle goes in `"ucapan"` in `lines.json`: notes in square brackets, other spelling as `{subtitle|spoken}`, for example
  `"n1": "[warmly] Dalam Sahih al-Bukhari ... Rasulullah {shallallahu 'alaihi wasallam|صلى الله عليه وسلم} bersabda:"`. Word times are matched to the subtitle by itself.
- `rekam` and `pasang` print `PERIKSA` when a take has sound outside the words: a word said twice, a laugh, a sigh. Notes such as `[realizing]` made the voice say "Oh" twice; listen, change the note, record that line again.
  It hears that there is sound, not what is said, so the owner still listens to every take.
- With the ElevenLabs connector no key is needed: model `eleven_v4`, `language_code` `id`, delivery notes in brackets such as `[warmly]`, `[Indonesian accent]`.
- Two takes per line. The whole example cost about 630 credits; give an estimate before recording and re-record single lines only.
- Write Arabic phrases in Arabic script in the text for the voice. The subtitle keeps the Latin spelling from `lines.json`.
- A sneeze, cough or gasp as spoken text sounds like a word. Generate it as a sound effect, or ask for a real sneeze in the note, and let the user pick.
- Compare takes at 5-10 kHz: a voice about 6 dB or more below the others there sounds muffled.
- Keep the delivery note short: it is billed like spoken text. `eleven_v4` cost half a credit per character per take in December 2026 (rukuk: 604 credits for 20 takes).
- Word times: `creative_get_flow_run_status` already has them, under `media[].words` of every finished take; no transcription is needed. They are the words
  of **your own prompt**, not what was really said, so they prove nothing about wrong or missing words. Drop the words of the delivery note. The word starts were right; do not move
  them to the first sound after a pause, because that is often a breath up to 0.3 s before the word.
- You cannot hear. Give the user a page or a list of files to choose from, and never call a take "good" from numbers alone.

## Files
- `lines.json`: first letter of the line name is the speaker (`d`, `r`, `n`). `|` splits phrases.
- `suara/<line>.wav`, and `suara/waktu.json` with start and end of every word in seconds in that file. The words must be the same as in `lines.json`.
- Level every line to about -17 dB RMS before use; the final mix goes to about -16 LUFS.
- A missing recording is silent, so pictures can be checked first. `buat.py ... video` prints which ones are missing.

## Timing: `waktu.py`
All pauses are here. Pictures, bubbles and subtitles follow the words, so a new recording moves everything along.
- The first strong moment within about 1.2 s. The example starts inside its first recording (`A1 = -1.5`), at a spot measured as silent.
- After a joke leave about 0.5-1 s for the reaction.
- Run `python buat.py <episode> waktu` after every change and read the list.
