# Collating the third edition (1800) of Mackintosh's *Discourse* with the second (1799), page by page

The input file gives, for each PAGE of the third edition (London 1800), the text of the second edition (1799) that stands on it, and two IMAGES of the printed page (the top half and the foot; they overlap by a line or two). Some pages also give WINCH items: a note or passage that 1800 adds, as Donald Winch quotes it in a modern edition.

In the 1799 text, ¶ marks the end of a line of verse or a paragraph. The 1799 text given runs a little before and after the page: compare only what is printed on the page. Notes are given apart from the text (1799 NOTE); in 1800 they stand at the foot of the page, and may run over from the page before or onto the next.

## What to report

For each page, read the whole printed page and compare it with the 1799 text, word by word. Report every difference of wording:

- a word or words changed, added, left out or moved;
- a changed number in a reference (book, chapter, page, volume, year);
- a note or passage that 1800 adds, or that 1800 leaves out.

Do not report: punctuation, capitals, italics, small capitals, long s (write s), the quotation marks the print repeats at the start of each line, the hyphen of a word divided at a line end, the page number, the running head, the catchword at the foot, note marks (*, †) by themselves, "&" for "and", and a different spelling of the same word (connexion and connection, shew and show, compleat and complete).

The marks [[...]] in the 1799 text show where a machine comparison of two OCRs of the page found trouble. Look at each one closely. Most are only OCR failures: then the print reads as 1799 and there is nothing to report. Read the rest of the page too: changes also stand outside the marks.

## How to give it

- `changes`: one entry for each difference, the smallest stretch of whole words that differs. `before`: three to six words of 1799 just before the stretch, copied from the input, so that it can be found. `y1799`: the 1799 words of the stretch, copied exactly from the input (without the [[ ]] marks); empty if 1800 adds words there. `y1800`: the words of 1800 as printed (long s as s, line-end hyphens joined); empty if 1800 leaves the words out. `sure`: false if you could not read it well.
- `additions`: each note or passage of more than a few words that 1800 adds. `after`: the 1799 words it follows (or the note it belongs to). `kind`: "note", "passage" or "sentences". `winch`: Winch's number if a WINCH item gives it, else "". `text`: the whole addition as printed, every word, with its own references, even where a WINCH item gives Winch's wording (Winch leaves Mackintosh's references out and modernizes); write long s as s, keep the print's spelling and accents, join line-end hyphens. Greek: letter by letter with its accents and breathings as printed. If an addition runs onto the next page, give it whole on the page where it starts; if it starts or ends on a page that is not in your batch, give what your pages hold and say so in `note`.
- A WINCH item that you cannot find on the page or the next: say so in `note`.

## How to work

Read the input file with the Read tool, then the images with the Read tool, page by page. Do not run scripts or shell commands and do not open other files. Write the output file once with the Write tool, as JSON:

`{"pages": [{"page": 6, "changes": [{"before": "", "y1799": "", "y1800": "", "sure": true}], "additions": [{"after": "", "kind": "note", "winch": "", "text": ""}], "note": ""}]}`

one entry for each page of the batch, in order, with empty lists where there is nothing. Reply with one line: pages, changes, additions.
