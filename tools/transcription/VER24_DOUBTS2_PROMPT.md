# Second look: doubtful readings in Grotius, *De veritate religionis christianae*, ed. Le Clerc (The Hague 1724; siglum VER24)

First read `tools/transcription/VER24_DOUBTS_PROMPT.md`. Its file conventions, statuses and output format hold here too. This is a second look at the places the first round did not settle.

Your batch file lists items. Each item gives:
- ITEM id, scan, page, where, kind;
- QUESTION: what is in doubt;
- ROUND 1: what the first reader answered (status, reading, note). It is a guide, not a fact: check it;
- IMAGES: several images. Read them with the Read tool:
  - for a place the first reader saw: the crop of round 1 (for orientation), then its left and right halves enlarged three times (the text 2.5 times). Find the place in the crop of round 1, then read it in the half that holds it;
  - for a place the first reader did not find: the page's whole notes (or whole text) at natural size, then the note columns (or the text) in parts, enlarged. Find the place in the whole region, then read it in the part that holds it;
- FILE TEXT: the transcription around the place, the place between ⟦ ⟧.

For each item:
1. Find the place by the FILE TEXT around it.
2. Read the letters between ⟦ ⟧ as printed. Compare the doubtful letter with the same letter elsewhere in the image. A misprint stays as printed.
3. Give the reading: the exact text that replaces the words between ⟦ ⟧, in the file's conventions, without <i> tags. Use "read" only if the print shows it. Where a blot or worn type hides a letter, keep [?] or write [word?] and use "unsure". Where a letter did not print at all, give the reading with [?] and status "unread", and say so in the note.
4. If you see another error of the file's text in the same lines, name it in the note, with the file's words and the print's words.

Write ONE file with the Write tool, at the path the task gives:
{"batch": "w01", "items": [{"id": "d001", "reading": "...", "status": "read", "note": "what the print shows, in one sentence"}]}
Every item of the batch gets an entry. Reply with ONE line: "w01: <n> items: read <n>, unsure <n>, unread <n>, not in crop <n>; changed <n>".
