# Culverwell, *An Elegant and Learned Discourse of the Light of Nature* (London 1652)

The base text of the edition `culverwell-light-of-nature-1652`, and what this collection added to it.

| File | What it is |
|---|---|
| `A35416.xml` | The EEBO-TCP keyed text of the 1652 volume (TCP A35416, Phase I, double-keyed; CC0), from github.com/textcreationpartnership/A35416. Keyed from the Huntington Library copy (Wing C7569; EEBO image set 50910). |
| `gaps.json` | The readings of the text's gaps, by gap number (G1 … G651, in the order of the `<gap>` elements of the XML up to the start of *The Schism*). |
| `errata.json` | The errata of the 1652 print, placed in the keyed text (28 entries). |

## The gaps

The TCP keyers left out every word in a non-Latin alphabet (`<gap reason="foreign">`) and marked the letters they could not read (`<gap reason="illegible">`). In the part of the volume the edition prints (TCP pages 0–233: the front matter and the Discourse) there are 651: 586 Greek, Hebrew or Arabic passages and 65 illegible spots, on 161 pages.

- Scans: archive.org `bim_early-english-books-1641-1700_an-elegant-and-learned-d_culverwell-nathaniel_1652`, the EEBO microfilm images, one page each, 1-bit. Image n = TCP page − 1 for the whole Discourse (`tools/transcription/culverwell_map.py`, by shared words between the keyed text and the scans' hOCR).
- First reading (`tools/transcription/culverwell_gaps.py prep`, `TRANSCRIBE_PROMPT_CULVERWELL_GAPS.md`): each page with a gap cut into three bands 1,500 px wide; Claude Sonnet read every gap with the keyed page beside it, in 12 batches.
- Second reading (`tools/transcription/culverwell_zoom.py`, `TRANSCRIBE_PROMPT_CULVERWELL_ZOOM.md`): the gaps the first reader was not sure of, and the Greek or Hebrew of more than three words, on crops at full resolution from the word before the gap to the word after (found in the hOCR; 77 not found, the whole page instead). Claude Opus read 353 gaps again and changed 166.
- By hand: G22 (a blot; the errata name the word "that") and G554 (left out by the first reader).
- Not read: G211 and G310, where the scan shows a blot and no letters. Nothing is inserted there.
- Result: 529 Greek, 56 Hebrew, 1 Arabic in Hebrew letters (G66), 65 illegible spots. 170 readings stay marked not sure (150 Greek, mostly accents and ligatures; 15 Hebrew; 5 letters).
- Fields: `page` (TCP page), `tcp` (foreign or illegible), `reading`, `word` (for an illegible spot: the whole word), `lang`, `sure`, `note`, `second` (read again on a crop), `first` (the first reading, where the second changed it).
- Greek is written in polytonic Unicode with ligatures and abbreviations expanded; Hebrew in reading order, with points only where printed. Misprints are kept.

## The errata

The print's list, "The most material escapes of the Impression" (TCP page 12), has two paragraphs. The first corrects the Discourse (28 entries); the second corrects the other treatises of the volume and is not used. Claude Sonnet placed each entry in the keyed text from the page and line it gives, with the scan's hOCR lines as a guide (`TRANSCRIBE_PROMPT_CULVERWELL_ERRATA.md`). All 28 are applied. Notes:

- p. 6, l. 16: "for there that read their"; the keyed text has "there" and an illegible word (G22).
- p. 62, l. 3: "nor an intellectus agens dele" falls in the title of chapter VIII, which then reads "How the Law of Nature is discovered? not by Tradition."
- p. 157, l. 21: "read them as Gods", with no "for": placed by sense ("would have worshipt them as gods").
- p. 16[?], l. 20: "read judice", the last figure of the page illegible: placed at p. 162 ("de judice ac norma fidei", Davenant).
- p. 194, l. 34: "be read not be": placed at "wouldst thou not be glad of him", on the second page of the scan image.
- p. 210, l. 22: the list prints "manu-ten-ncy"; read "manu-tenency".
- p. 145, l. 16: the Greek "ποκοὶ r. ἀσκοί" (read from the scan, gap G3; not sure). Line 16 holds the Greek of G512, whose last word the second reader saw as ποκοὶ. Applied there by hand (Timon's ἀσκοί, "wineskins"; Culverwell's English: "swelling bladders, empty bottles").

## The reading text

Built by `tools/transcription/culverwell_data.py`: long s as s; line-end hyphens joined; `<hi>` as italics; spelling and punctuation as keyed. The TCP marks 34 punctuation marks it could not name (`char:punc`); they stand as a full stop before a capital, else a comma, and as a space where two words run together. Not checked against the scans.
