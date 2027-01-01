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

## Episode dari dasar
Everything not written in the episode uses the built-in movement: the speaker opens a hand, the listener turns and nods, during the hadith they take turns opening a hand and nodding, one turn per phrase.

**`waktu.py`**: `ALUR` is the list of shots with their lines. The name starts with who is seen: `dua`, `dika` or `rafi`. `("sumber", ["n1", "n2"])` becomes the four
shots `buku nomor rasul hadis`. The first and last shot show the big title, so make them `dua`. The other narrator lines get a subtitle, except "Wallahu a'lam". Its lines are broken and evened out automatically; never leave one word alone between two `|` in `lines.json`.

**`episode.json`**: any number of phrases, one to five digits, `kata_*` = word positions in `n1` from 0. Bubble places that fit the built-in cameras
(`ujung` = tip of the tail, just above the head):

| Shot | `pusat` | `ujung` | `ukuran` |
|---|---|---|---|
| `dika…` or `rafi…`, one line | [540, 510] | [540, 700] | 92 |
| `dika…` or `rafi…`, two lines | [540, 470] | [540, 700] | 78-84 |
| `dua…`, Dika speaks | [390, 620] | [290, 770] | 72 |
| `dua…`, Rafi speaks | [690, 620] | [800, 790] | 72 |

`mulai` is `[line, word]`; `selesai` is a shot name exactly as in `waktu.py`, usually the next shot (before the source that is `buku`), or `[line, word]`.
A bubble that is too wide stops `lapisan`: smaller `ukuran`, or split the line over two bubbles that start at different words.

**`adegan.py`**: write only what is different. This example lets Dika walk in, step into a sandal and take a glass:
```python
GERAK = {
 "dua1": {"dika": (dict(x=3.2, yaw=40), langkah(.1, 3.2, 1.95, 2) + ubah(1.4, .4, R="open", nod=10))},   # start values, then changes: start, duration, new values
 "dua2": {"dika": (dict(yaw=24), ubah(kata("n3", 1), .5, L=RUANG((.1, 1.1, 2.0)), lean=16) + ubah(kata("n3", 3), .5, L=BADAN((.1, 1.3, 3.6), (-.8, .3, .2), (0, -.2, 1)), lean=0))},
}
def benda():
    S.telanjang_kaki("dika"); S.sandal("sandalR"); S.sandal("sandalL"); S.gelas("gelas"); S.kotak("bangku", (1.2, .9, 1.7), "#B98357")
LETAK = {
 "sandalR": [("dua1", 0, (-.3, 1.6, .49, 20)), ("dika1", 0, ("dika", "kakiR"))],        # on the floor (z .49), later on his foot
 "sandalL": [("dua1", 0, ("dika", "kakiL"))],
 "bangku": [("dua2", 0, (0, .9, 0)), ("dika1", 0, None)],                               # None = not visible
 "gelas": [("dua2", 0, (.1, .9, 1.7)), ("dua2", .85, ("dika", "L")), ("dika1", 0, None)],
}
```
- Values: `x y z` place, `yaw` body, `turn` head, `nod` (+ down), `tilt`, `lean` (+ forward), `R L` arms, `ayun` walking swing, `kR kL` leg forward in degrees.
  A character you write for a shot loses the built-in changes in that shot, so write nods too. `kata("d1", 2)` = the moment word 2 is spoken, `frasa(1)` = hadith phrase 1.
- Extra arm poses: `simak_kanan simak_kiri stop ajak kaget tunjuk_bawah`. A hand that must touch something: `RUANG((x, y, z))`; near the body: `BADAN(...)`.
  The arm is short: at rest it reaches about 1.3 from the shoulder, so let him lean or put the thing closer.
- The close shots `dika…` and `rafi…` end at the thighs. Anything with feet, the floor or a table belongs in a `dua…` shot, or needs its own `KAMERA`.
- Standing places: they cannot bend their knees, sit or lie down. For sitting use `dasar balkon` (below). Show "putting on a sandal" with a lifted leg (`kR=30`) and the sandal changing from floor to foot.
- During `hadis` let them act out the phrases: standing still for the whole source is what the user dislikes most.
- Other characters: `import pemeran as C`, then `C.hadir("kucing", x=3, y=1.5, sikap="duduk")` inside `benda()`; see `karakter.md`.

### Moving and eating things
The viewer must see **who moves a thing**. Three steps, always in the same shot: the hand goes to the thing, the thing changes to the hand (within 0.7), the hand comes back.
Never let it jump from the floor or a plate into a hand, and never clean up or finish food between two shots. This example is tested, on `dasar balkon`:
```python
GERAK = {
 "dua1": {"dika": (dict(yaw=38), ubah(.2, .5, R=RUANG((.5, .6, 2.55), (-.5, .3, -.8)), lean=17) + ubah(.8, .5, R=PEGANG, lean=0))},     # reach, then hold it in front of the chest
 "dua2": {"dika": (dict(R=PEGANG, yaw=14), suap(.8))},                                                                               # to the mouth at .8, down again
}
def benda():
    S.kotak("alas", (1.6, 1, .74), "#C8896F"); S.piring("piring"); S.kurma("kurma")
LETAK = {
 "alas": [("dua1", 0, (0, .5, 1.5))], "piring": [("dua1", 0, (0, .55, 2.24))],                       # the bench is 1.5 high; higher things are easier to reach and to see
 "kurma": [("dua1", 0, (.45, .6, 2.38)), ("dua1", .75, ("dika", "R")), ("dua2", 1.55, None)],         # in the hand until it is at the mouth (start + .75), then gone
}
```
- Food falls, is picked up, wiped and eaten. Tested on the balcony, in a shot of at least 6.5 seconds:
```python
"dika": (dict(yaw=14, R=PEGANG), ubah(.6, .3, nod=20) + pungut(1.6, (1.0, 2.0, .25), lean=78, yaw=25) + bersihkan(3.0) + suap(5.2)),
"pisang0": [("dua1", 0, ("dika", "R")), ("dua1", .5, (1.0, 2.0, 0)), ("dua1", 2.2, ("dika", "R")), ("dua1", 5.95, None)],     # in LETAK: hand, floor, hand again at pungut + .6, eaten at suap + .75
```
  A thing whose new place is below the old one falls by itself. `pungut(mulai, titik)` without `lean` and `yaw` bends, turns and (standing) squats just enough to reach, from the floor or from a plate.
  The arm is short: put the thing within about 1.5 of the boy, never behind him. The floor is outside a close `dika…`/`rafi…` shot: pick up in a `dua…` shot, or lower and widen the camera of that shot,
  for example `KAMERA = {"dika1": (((1.5, 22, 5.8), (1.95, 0, 4.4), 7.2, 0, .4), ((1.5, 22, 5.8), (1.95, 0, 4.4), 7.0, 0, .4))}`, then move the bubble of that shot to the lower head.
- Holding a toy, box or other solid thing: hold it by its side in front of the belly, the grip the owner approved. In `benda()`: `S.kotak("kado", (.8, .5, .6), "#6F9F8F"); S.sisi("kado", (.4, 0, .3))` (half its width, forward, height of the palm).
  Take it with `ambil_samping(.2, (1.3, 1.6, 2.6), (.4, 0, .3))` and give it to the hand in `LETAK` at .8; in the next shots write `R=SAMPING`. Left hand: add `"L"`, and `L=SAMPING`. `R=TELAPAK` lets it stand on an open palm. `PEGANG` is for small things on the fingers. Too high? Lower the thing, never raise the elbow.
- "tangannya belum sampai" from `awas` names the nearest distance. Moving the time does not help then: change the reach or the place of the thing.
- After a bite the food gets smaller: `("dika1", 4.7, ("dika", "R", .6))` at `suap + .75`, next bite `.3`, then `None`. What is eaten up (`None` at the mouth) stays gone: for a last bite together at the end, leave a part in the hand until then, or make another piece.
- Ready food: `S.kurma`, `S.pisang_goreng`, and `S.pisang` (yellow peel; lies on a plate, stands in the hand); three of them are `pisang0 pisang1 pisang2`. Peeled or bitten bananas are separate things that take over at the same second:
  `S.pisang("pisang0_kupas", kupas=True)`, `S.pisang("pisang0_gigit", kupas=True, sisa=.62)`, with `"pisang0": [..., ("dika1", 3.72, None)], "pisang0_kupas": [("dika1", 3.72, ("dika", "R"))]`. Swap while the other hand covers it.
- Things that must be counted lie side by side. Two behind each other look like one stack from the front.
- A camera that turns or moves sideways can see past the edge of the scenery. Keep it near the front, or look at the edges of the still.
- **Falling by accident.** Dropping from a hand that goes down to rest looks deliberate. Show why it slips and that he did not want it: the eyes are elsewhere, the hands are busy with the thing, `LETAK` lets go in the middle of that movement,
  both hands grab after it .1 s later (`RUANG` points under the fall, `lean=24, nod=22`), he misses, then `R="kaget", L="kaget"`. Speak only after it lies still. A thing that falls turns and bounces once by itself. Write the accident in the Gambar column too ("tergelincir saat ..."), not "menjatuhkan".
- `dasar balkon`: both sit on a bench, bare feet. `R="rest"` means a hand on the lap. `ayun`, `kR`, `kL` and `langkah()` do not work there, nor does walking in.
- `python buat.py <episode> awas` reports jumps, a hand that never reaches the thing, a pick-up outside the picture, eaten food that comes back, a hand inside the shirt, two things of the same kind that cover each other, a picture with no scenery at its edge, a raised hand cut off by the frame, a held thing that hides the hand (it looks like it floats: some fingers must show in front or below), heads that touch or cover each other, a wrist bent so sharply that the hand looks detached from the sleeve (`RUANG` and `BADAN` turn the palm by themselves to prevent this, the thing stays upright), an elbow as high as the shoulder while holding something, things that vanish, a hand at the mouth without a thing, and three seconds of standing still. A hand that covers a yawn or a sneeze
  is reported too: that note may stay, but say so. No notes does not mean it looks good: still look at the pictures.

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
- [ ] The thing the line talks about is really in the picture: the sandal, the hand, the door
- [ ] Bubble tail ends at the right head and covers no face, hands or hat
- [ ] Who eats or drinks really holds something, and nothing moves by itself between two pictures
- [ ] `cocok.md` is filled for every line, from the pictures and not from the code: who does what, one by one. "Both eat" is wrong when one of them only sits there
- [ ] Nobody cut off at the edge, no empty wall without a reason
- [ ] Hands: number and direction of fingers, no arm through the body
- [ ] Hat on the right head in every shot
- [ ] Arabic: joined letters, harakat, right to left, same as the source card
- [ ] Skin not yellow, clothes and background clearly apart
- [ ] The moment **during** every transition, not only before and after. Two pictures half through each other is normal there; look for text or bubbles that collide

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
