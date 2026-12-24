# Changelog: hutcheson-burnet-letters-1735

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.1 (2026-12-24)

Built by the same scripts, with `tools/transcription/hoc_srcpages.py` and the rerun of `hoc_reuse.py`. The text and the layers are unchanged.

- Reuse against Hutcheson's *Inquiry* (`hutcheson-inquiry-1726`): the 19 rows link to the second edition (1726), but the letters of 1725 quote the first edition (London 1725). Each row now carries the words of the first edition as its earliest witness (`earliest`), with its page and a link to that page of the ECCO film of 1725 (archive.org bim_eighteenth-century_an-inquiry-into-the-orig_hutcheson-francis_1725). The row card shows them under "Earliest witness". The heritage graph has a lane "Hutcheson, Inquiry" in 1725.
- The 1725 lines of the 19 places were found in archive.org's OCR of the film. Claude Sonnet transcribed them from 19 images (8 whole pages, 11 bands of lines), and Claude Opus read them again (9 changes, 7 of them page numbers and side notes cut off by the first images). A script set the 1725 words against the 1726 source and the letter's words.
- Six rows quote words that 1726 revised:
  - Pref.6 "which may shew" (1726 "which shew").
  - Pref.7 "So much is it changed" (1726 "it is").
  - II.2.2 "call virtuous, do spring from" (1726 "call virtuous, spring from").
  - II.2.3 "and" (1726 "added to"). The sentence 1726 adds, "Since then, no Love to rational Agents can proceed from Self-Interest, every Action must be disinterested, as far as it flows from Love to rational Agents", is not in 1725.
  - II.2.11 "Tyranny, and Faction" (1726 "Tyranny, Faction").
  - II.1.8 "when they shall occur" (1726 "when they occur") and "antecedently" (1726 "antecedent").
- At each of these places the letter has the 1725 words, except "shall" in II.1.8: Burnet's letter 5 reads "when they occur", as 1726 does.
- Spelling differences: one row differs only in spelling (II.2.1 "supposed", 1726 "suppos'd"). Two of the six rows above also have one each: II.2.2 "pursu'd" (1726 "pursued") and II.2.11 "humane" (1726 "human").
- Twelve rows have the same words in 1725 and 1726.
- Every word difference agrees with Leidhold's textual notes (the Inquiry edition's layer "Other editions"). The reading found no other word difference in these passages.

## 1.0 (2026-12-23)

First version. Built by `tools/transcription/hoc_data.py`, `hoc_edition.py` and `tools/convert_hutcheson_occasional.py`. The plan for this edition and three others made from Liberty Fund's *Correspondence and Occasional Writings* (rank 41) is `editions/hutcheson-laughter-1729/provenance/PLAN.md`.

- Base: *Letters between the Late Mr. Gilbert Burnet, and Mr. Hutchinson, concerning the True Foundation of Virtue or Moral Goodness* (London 1735): the whole print, with Burnet's preface and postscript. The letters were first printed in the *London Journal*, 1725.
- Transcription: from the page images of the ECCO film on archive.org (London 1735), read by Claude Sonnet and read again by Claude Opus (300 changes from the second reading). Spelling, capitals, italics and punctuation as printed; long s as s; the space the print sets before ; : ? ! removed. QC: `hoc_qc.py` (markers, catchwords, page numbers) and a word collation with archive.org's OCR of other copies and of the later prints (`hoc_collate.py`). The LETTER numbering of the transcription was checked against the signatures of the letters: letter 1 is signed PHILOPATRIS, Burnet signs letters 2, 4, 5, 7 and 8 PHILARETUS, Hutcheson signs letters 3 and 6 PHILANTHROPUS. The guesses the readers marked in the gutter of four pages agree with the Glasgow print of 1772 and are kept. The printer's first name on the title page is lost in the film and marked [...].
- Units: Burnet's preface, the eight letters and Burnet's postscript, by paragraph; a paragraph under 300 characters joins the next. The title of each letter names its writer and pen name. 136 units (title page 1, preface 11, letters 98, postscript 26); 1 note; 80 page breaks, linked to the film.
- Reuse (`tools/transcription/hoc_reuse.py`): 44 rows. Cicero, *De finibus* 5.38, the motto of the title page: 2. Hutcheson's *Inquiry* (`hutcheson-inquiry-1726`), quoted by Philopatris and Burnet and restated by Hutcheson: 19. The letters among themselves, each row in the later letter: 23; the family names the writer of the earlier letter (H Hutcheson, G Burnet, P Philopatris). Incoming: 12 rows of `hutcheson-passions-1728` (1.1), where the Illustrations on the Moral Sense rework letter 6.
- Slips: Two readings of the four texts for slips (Claude Sonnet, then Claude Opus) proposed 19 changes; each was checked on the page image. One is applied in another form: the print's "other-/hand" (postscript ¶ 23), which the join of line-end hyphens had made "otherhand", keeps its hyphen. The others are readings of the print and stay: "were to to be" (preface ¶ 8), "impelling the the same" and "desire, of or delight in" (letter 1 ¶ 2), "Preception" (letter 2 ¶ 5), "Pleasure. and" (letter 2 ¶ 6), "it would it be" (letter 3 ¶ 6), "cal-" with the rest of the word lost at the line end (letter 4 ¶ 3), "unrea-/able" (letter 7 ¶ 15).
- Glosses: an English translation of the Cicero motto of the title page (Claude Sonnet).
