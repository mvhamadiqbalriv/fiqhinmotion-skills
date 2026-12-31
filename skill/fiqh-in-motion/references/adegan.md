# Staging, camera, and mistakes that already happened

## Directions
- **+x is on the LEFT of the screen.** Characters look to +y, the camera stands at +y. Dika at `+X`, Rafi at `-X` (`X = 1.95`). Floor `z = 0`, height about 7.1.
- `yaw` turns the whole body: Dika faces Rafi with a positive yaw (22), Rafi faces Dika with a negative one (-22). `turn` is the head only.
- Arm pose = (upper arm, forearm, hand, palm direction), written for one side and mirrored. Ready poses in `ruang.P`:
  `rest open shrug chest dua face mulut hold back brace`, plus `dengar` in the example.
- `TR`: per body part a list of `(start, duration, value[, overshoot])`. Each key glides from wherever the value is. Keep the list sorted by start.
- `C`: camera per shot as start and end `(place, target, width, roll, fstop)`. Width is how much of the scene fits across: 5 = one person, 7-8 = two.

| Shot | place | target z | width |
|---|---|---|---|
| one person | (1.2, 18, 6.0) | 5.75-6.1 with a bubble, about 5.1 without | 5.0-5.5 |
| two people | (0.5, 22, 5.8) | 5.85 | 7.2-8.1 |
| with the hadith card | (0, 24, 7.4) | 6.7 | 7.7-8.1 |

A lower target puts the heads higher. Use that to fill the space when there is no bubble.

## What the example code expects
This is about `contoh-bersin`. Newer episodes use `GERAK` (values per shot, then changes inside the shot), explained at the top of their `adegan.py`.
Change these together, or `susun.py` and `adegan.py` stop with an error:
- Lines `n1` (book, number, "Rasulullah ... bersabda"), `n2` (the hadith) and `n3` (the conclusion), and shots named `buku nomor rasul hadis`.
- The phrases of `n2` between `|` are the entries of `hadis` in `episode.json`: same number, same order.
- `kata_pita`, `kata_no`, `kata_angka` and `kata` are word positions in `n1`, counted from 0. `mulai` of a bubble is `[line, word]`.
- The falling digits are placed for a four-digit number; for another length change the positions in `susun.py`.
- Sneeze parts (`haaa`, `boom1`, `boom2`, `napas`, `kejut`, `bersin()`, the flying kufi in `tubuh()`, camera shake in `kamera()`) belong to this story only.

## Text places (1080 x 1920)
Label y 122-172, small title y 226, hadith card y 326-742 (heads must stay below about 900), narrator subtitle y 1350-1500, watermark y 1822.
The Shorts buttons cover the right side and roughly the bottom fifth: keep words you need out of there. The watermark sits low by brand rule.

## Checklist for stills
- [ ] Bubble tail ends at the right head and covers no face, hands or hat
- [ ] Nobody cut off at the edge, no empty wall without a reason
- [ ] Hands: number and direction of fingers, no arm through the body
- [ ] Hat on the right head in every shot
- [ ] Arabic: joined letters, harakat, right to left, same as the source card
- [ ] Skin not yellow, clothes and background clearly apart
- [ ] The moment **during** every transition, not only before and after

## Mistakes that already happened
- The hadith card slid in behind the title and covered "Rasulullah" for 0.2 s. It now appears in place.
- Two title sizes faded at the same time and looked double; with a gap in between the title blinked. Use a very short overlap.
- A turning page without lines looked like an empty page.
- The top of Rafi's peci glowed when he bowed: rim light is weaker on velvet.
- Skin turned yellow because red was already full while green kept rising in the highlight.
- 12 compositing workers ran out of memory on 16 GB and the video was broken. Default is 5, each one writes its own part.
- 3 Blender processes fill a 4 GB graphics card. Default is 2. Full render there: about 17 minutes, video: about 3.5 minutes.
- Folded arms with the same mirrored pose on both sides pushed the two hands through each other and nobody could tell the gesture. Give each arm its own
  pose, one hand in front, the other closer to the body, and look at the hands close up (`sedekap_kanan`, `sedekap_kiri` in `episode/rukuk/adegan.py`).
- On Windows a path over 260 characters fails. Keep the project folder short.
- Transitions: direct crossfade of 0.42 s between places, 0.2 s inside a conversation. No wipes, no stuttering zoom.
