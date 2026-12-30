# Check: Filmer's *Patriarcha*, the edition of 1685 against the text of 1680

The edition's text is the first edition of *Patriarcha* (London: Walter Davis, 1680). In 1685 Edmund Bohun published a second edition, "corrected according to the Original Manuscript". A first reader has read the 1685 pages against the 1680 text and listed the differences of substance. You check that list on the page images and complete it.

## Input (two files a batch, paths given)

- The batch file: the 1680 text of the units the batch covers, each unit marked [[id]] (" / " is a paragraph break), then LEAF lines with the paths of the 1685 page images.
- The first reading: JSON, `{"leaves": [{"leaf", "page1685", "changes": [...]}]}`; each change has `unit`, `type` (`changed`, `dropped`, `added`, `note added`), `passage_1680` or `before_1680`, `reading_1685`, `page1685`, `note`.

## What to do

Open each LEAF image with the Read tool and follow it in the 1680 text.
1. Each change of the first reading: keep it if the image shows it; correct it where the 1685 words, the type or the 1680 passage are wrong; drop it where it is not a difference of substance or the image does not show it.
2. Then list what the first reader missed on each page, by the same rules.

The rules, as for the first reading:
- List: words changed, dropped or added; names and numbers changed; notes or references in the 1685 margin that 1680 lacks (`note added`); passages added (transcribe them in full).
- Do not list: spelling (Iudge/Judge, -our/-or, doubled letters, u/v, i/j), capitals, italics, stops, hyphens, abbreviations (&/and, K./King only where it is the same word), numerals written in words or figures with the same number, line and page breaks, running heads, catchwords, page numbers, the paragraph numbers 1685 adds ("2.", "3."), chapter headings, the side titles given in the batch file (this edition takes them from the chapter lists; neither edition prints them beside the text), and plain misprints of 1685 ("we" for "were") unless they change the sense.
- Small print: read the numerals and the Greek of the margin notes letter by letter (Greek in Unicode with accents and breathings). Where you cannot read a stretch, say so in `note`.
- `passage_1680` (changed, dropped): the 1680 words, copied exactly from the batch file, at least four words, occurring once in the unit, never across a " / ". `before_1680` (added, note added): the 1680 words right before the place, copied exactly, at least six words, occurring once in the unit. `reading_1685`: the 1685 words as printed (long s as s); for `changed`, the 1685 words for the whole of `passage_1680`.

## How to work

Your message lists the batches: for each, the batch file, the first-reading file and the output file, sometimes with a point to look at closely. For each batch: read the batch file and the first reading with the Read tool, open each LEAF image, check, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every 1680 passage character for character from the batch file: the merge script rejects what it cannot find.

Output per batch: the whole corrected list, in the first reading's format: `{"leaves": [{"leaf", "page1685", "changes": [{"unit", "type", "passage_1680", "before_1680", "reading_1685", "page1685", "note", "check"}]}]}`, one entry per LEAF; `check`: `kept`, `corrected` or `added` for each change. When all batches are done, reply with one line per batch: changes kept / corrected / dropped / added.
