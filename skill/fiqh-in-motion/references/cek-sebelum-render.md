# Checks before recording and before rendering

The user's rule (25 December 2026): be careful, make sure everything is right first, and only then execute or render.
In the first episode the sources were checked after the video was finished. Nothing in the dialogue had to change, but the source card had a wrong page
number, and the open question about the sneeze would have cost nothing before the render. Do it in this order from now on.

At each gate show the user a short list in Indonesian: what is right, what is still open, what you recommend. Go on after their yes.
A box you could not check stays open and is named. Never tick a box from memory or from a search summary.

`python buat.py <episode> periksa` checks what a script can check: Arabic letter by letter against the card, hadith number, phrases, translation, bubbles, word times,
voice IDs. It needs `taksir`, `waktu.py` and `episode.json` first, so do those before gate 1. It cannot tell whether the card itself is right, or whether a gesture fits. A claim row that still says `Belum dicek` blocks `setuju naskah` and
`setuju fikih` unless the person accepts that ID by name: `setuju naskah "Name" K6`.

## Gate 1: before recording voices
- [ ] Every claim has a row in `kartu-sumber.md`, also the reason behind a joke
- [ ] Every source was opened: book, edition, volume, page and hadith number stand on the page you read
- [ ] The Arabic was compared word by word with that page
- [ ] The Shafi'i reference really says what the claim says, including its conditions
- [ ] What the characters **do** is checked too, not only what they say (example: an-Nawawi mentions covering the mouth when sneezing)
- [ ] The translation leaves nothing out that changes the meaning, and is marked `terjemahan kerja`
- [ ] Open fikih questions are written on the card and shown to the user. A review by a fikih expert is optional and holds nothing
- [ ] The user approved the final script and the credit estimate; recorded with `setuju naskah`

## Gate 2: before the full render
- [ ] The user approved every voice; words in `suara/waktu.json` match `lines.json`
- [ ] `python buat.py <episode> waktu` was read: length, pauses, order of the shots
- [ ] Text on screen matches the script and the source card: names, number, Arabic, translation
- [ ] Stills of every shot, every bubble and the middle of every transition were looked at, with the checklist in `adegan.md`
- [ ] Gestures fit the words and the adab from gate 1
- [ ] The user saw the stills and said yes; recorded with `setuju gambar`

If something changes after a gate, check that part again before rendering it.

## Checking a source
- Shamela pages whose book card says `ترقيم الكتاب موافق للمطبوع` follow the printed page numbers. Write the edition next to the page number.
- A page number from a search result or another website may belong to another edition: the card first said al-Adhkar p. 231, the opened book said p. 271.
- sunnah.com and dorar.net refused automated reading. Do not work around that; use another copy.
- A digital copy is not the printed book. Say so on the card and to the reviewer.
