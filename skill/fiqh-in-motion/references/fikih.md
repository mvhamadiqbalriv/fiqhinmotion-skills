# Sources and script

- Start from the Shafi'i school. Keep the evidence apart from the conclusion drawn from it. No "wajib" or "haram" without a reference that says so.
- Pick light topics that do not need a long discussion of differences between schools.
- Use an authentic hadith when a relevant one exists; do not force one in.
- Shape: situation, dialogue, narrator opens with the source, the quotation, meaning, conclusion, closing by voice only.
- "Wallahu a'lam bishawab" is spoken only: no text and no special frame.

## Source card: `kartu-sumber.md`
One row per claim: ID, the claim and its limits, Shafi'i reference (title, edition, chapter or page), evidence (original text, book, number, grading),
where it was checked, status. Leave the reviewer's decision empty; the review is optional and only the reviewer fills it in.
- "Checked" means you opened a source and compared the text letter by letter. Say which. A copy on a website is not the printed book.
- Anything from memory is **Belum dicek**. That also counts for the reason behind a joke: in the example, Rafi not answering Dika is itself a claim.

## Finding the page on shamela.ws
- Use the editions of the earlier episodes, so numbers stay the same across the series: Sahih al-Bukhari as-Sulthaniyah (`book/1681`), Fathul Bari (`book/1673`),
  Sahih Muslim, Muhammad Fuad Abdul Baqi (`book/1727`), Syarh Shahih Muslim an-Nawawi (`book/1711`). Another edition can give another number: the hadith about sandals is 5855 in Sulthaniyah and 5857 in at-Ta'shil.
- The search page gives no results to `curl`. Open `https://shamela.ws/book/1681` for the chapter list, go to the chapter, then read page by page: the last part of
  the address is the page. Remove harakat before searching in the text. Read politely, a few pages at a time.
- One page often holds several hadiths. Take the number that stands in front of the text you use, and link that page in the card.

## On screen
- Arabic as real text with harakat, copied from the checked source, never retyped from memory. In `episode.json` keep every character, also the
  quotation marks and dashes; only `<b>` may be added for colour.
- Split the hadith where the meaning allows it, in the script, before the yes. The words read and shown with a phrase must translate the Arabic of that phrase: "then eat it" may not appear while `وَلْيَأْكُلْهَا` comes one card later.
  If the Indonesian order differs, join the two phrases or change the translation. The machine only checks that the screen equals the approved table; whether the pairs fit is your work, and you say so when you show the script.
- Show the book and number. Mark `Penggalan hadis` when it is a part, and `terjemahan kerja` when it is your own translation.
- The generic book has lines, not letters. Never call it a manuscript.
- Nothing may cover "Allah", "Rasulullah" or the Arabic, not even for a moment during a transition.
