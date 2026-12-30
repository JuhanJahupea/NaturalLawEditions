# Titles and footnotes in Vattel's Essai, Paris 1863

Vattel's *Essai sur le fondement du droit naturel* and his *Dissertation* were first printed in 1747. Pradier-Fodéré reprinted them in 1863, at the head of Vattel's *Le droit des gens* (Paris: Guillaumin, t. I, pp. 1–46). You copy the titles and the footnotes of the 1863 pages. The book is in French, with some Latin.

## Input

A JSON file with `items`. Each item has `key`, `page` (the printed page), `what` and `images`:
- `what` "titles": one image, the titles at the head of a piece (or a half-title page).
- `what` "notes": two images: the whole page, and the foot of the page enlarged. If the page has no footnotes, the second image shows the last lines of the text.

## Task

Open every image with the Read tool.

For "titles": copy every line of the image, top to bottom, as printed, one line per entry. On the first page of a piece, stop after the first line of the text (the line that opens with "I.").

For "notes": copy each footnote at the foot of the page, in order.
- `mark`: the note's mark as printed ("1", "2", "*"). A note that continues from the page before has no mark: write "cont".
- `after`: the last 3 to 6 words of the main text before the note's call (the small raised mark), as printed. "" if you cannot find the call.
- `text`: the whole note as printed. A note that runs on to the next page: copy what is on this page.
- `editor`: true if the note is signed "P. P. F." (the editor of 1863), else false. For such a note, copy only its first 8 words and its last 8 words, with " … " between.

Rules for the copy: spelling, accents and capitals as printed; never correct a misprint; ligatures as plain letters ("oe" for œ); punctuation as printed; § as §; italics not marked; a word divided at a line end written whole, without the hyphen. If a word cannot be read, put [?] for each unreadable letter and say so in `note`.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"pages": [
 {"key": "p03", "lines": ["ESSAI", "SUR", "..."], "note": ""},
 {"key": "p08", "notes": [{"mark": "1", "after": "il est moralement nécessaire", "text": "Une chose est moralement nécessaire lorsqu'elle ...", "editor": false}], "note": ""}
]}

`note`: short, or "". Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> pages, <n> footnotes".
