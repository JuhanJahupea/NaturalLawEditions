# Plan: Turnbull, *The Principles of Moral and Christian Philosophy* (London 1740)

Rank 25 of `docs/NLEC_PLAN.md`, series no. 11. Liberty Fund prints: George Turnbull, *The Principles of Moral and Christian Philosophy*, ed. Alexander Broadie, 2 vols. (Indianapolis: Liberty Fund, 2005). Vol. 1, *The Principles of Moral Philosophy*; vol. 2, *Christian Philosophy*. One edition of the collection, `turnbull-principles-1740`, in two volumes:

| Siglum | Volume | Imprint | Copy for page links and QC |
|---|---|---|---|
| TUR40A | *The Principles of Moral Philosophy. An Enquiry into the Wise and Good Government of the Moral World* | London: printed for the Author, and sold by A. Millar, 1740 | ECCO film, archive.org `bim_eighteenth-century_the-principles-of-moral-_turnbull-george_1740_1`; second copy for the QC: Boston Public Library (John Adams's copy), `principlesofmora00turn`, 514 leaves |
| TUR40B | *The Principles of Moral and Christian Philosophy*, vol. II, *Christian Philosophy* | London: printed for the Author, and sold by J. Noon, 1740 | ECCO film, archive.org `bim_eighteenth-century_the-principles-of-moral-_turnbull-george_1740_2`, 536 leaves; second copy for the QC: ECCO film `bim_eighteenth-century_christian-philosophy-or_turnbull-george_1740` |

## Step 0: the base (2026-12-22)

Editions: London 1740, the only one in Turnbull's lifetime (he died in 1748). Vol. 1 was also issued alone as *The Principles of Moral Philosophy*. Reprints: Olms 1976 (facsimile); Liberty Fund 2005.

Options:

1. London 1740, transcribed from the scans. Not chosen. About 950 octavo pages; the copies on archive.org are one colour scan (vol. 1) and microfilms.
2. London 1740 in Broadie's text. Chosen. Liberty Fund prints it. Broadie's base is 1740. He corrects manifest misprints, takes in the errata silently and keeps the spelling. He moves some note calls, letters the notes a, b, … anew on each page of his edition, puts the contents (at the end of each volume in 1740) before the text with their 1740 page numbers, and marks the 1740 page breaks. His additions to Turnbull's notes stand in square brackets; his own notes have arabic numbers. This is the course taken for Hutcheson's *Inquiry* and *Essay* (ranks 18 and 19).

## Witnesses

- Base: Broadie's text in the Online Library of Liberty XML, titles 1342 (vol. 1, `Turnbull_0968-01.xml`) and 1822 (vol. 2, `Turnbull_0968-02.xml`), from `oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/`, saved in `work/turnbull/oll/` with the PDFs. The XML keeps the 1740 page breaks (`<pb ed="1740">`), Turnbull's notes (lettered), his marginal summaries (vol. 1) and Broadie's notes (numbered).
- Check copies: the four archive.org items above, their djvu OCR in `work/turnbull/ia/`. Page links go to the ECCO films. The Boston copy of vol. 1 has its contents bound out of order.
- Left out: Broadie's introduction, note on the text, acknowledgments, notes, bracketed additions, bibliography and index; Liberty Fund's frontispiece (a map of Aberdeen).

## Units

- Title pages (TitA; TitB and TitC for the two of vol. 2), the dedication to Stanhope (Ded), the epistle dedicatory (Ep.n), the prefaces (Pref.n, PrefC.n), the advertisement (Adv).
- Vol. 1: Part I (M1) and Part II (M2) by chapter and paragraph, chapter 0 their introductions (M1.3.2); the Conclusion (MC) with its twelve corolaries as chapters (MC.4.1). The table of phenomena in chapter VIII stays in its paragraphs.
- Vol. 2: the Introduction (C0.n) and Sections I–IV (C1–C4) by proposition, corolary and query, numbered in sequence as chapters, each by paragraph (C1.3.2); chapter 0 the text before the first proposition.
- The contents of each volume (CnA, CnB), by the parts and chapters they summarize.
- A paragraph under 300 characters joins the next.

## Step 1: extraction and QC (2026-12-22)

- `tools/transcription/tur_data.py` reads the two XML files: text, Turnbull's notes (lettered) and margins, the 1740 page breaks with their leaves in the ECCO films. Broadie's notes, his bracketed additions, introduction, bibliography and index are left out. A page with no leaf in the films takes its neighbour's (vol. 2 p. 252).
- `tools/transcription/tur_qc.py` aligns the words of each unit with the OCR of its leaves: 0.948 of the words match. It lists runs of four words or more found in no OCR (16).
- `tools/transcription/tur_vote.py` lists the places where the OCR of both copies of a volume agrees against Broadie's text, after setting aside spacing, margins read into the line, single-letter OCR confusions and readings that are no English word: 114 places. `tools/transcription/tur_sheet.py` cuts the line from both copies; all 114 were read on the images.
- Broadie takes in the errata of vol. 1 (the list on its last leaf): p. 18 man, p. 82 habits, p. 91 really coexistent, p. 131 bonum, p. 259 qualifications, p. 316 to attain to, p. 321 as it ought, p. 373 inconstant, p. 380 the, p. 413 perfect, and others. These stay. No errata leaf of vol. 2 was found in either film.
- He corrects manifest misprints: these stay ("cur" for "our", "it own", "there objection", "does it follows", "an infinity wise", "carry one", "intemperance and self-command", "ways" for "wages", "centripedal", "acurately", the section number VI printed twice in Part I chapter I, the missing "time" and "place").
- 37 places are slips of the XML: Broadie's text changes the wording or the spelling of 1740 with no erratum behind it. They are restored from the print (`FIX` in `tur_data.py`): interveening, "good end for it", "shew us some how", treatise, "powers and qualities", possess, "our union with", cannot, "the goods of any", politicks, "our best interest", "we live, move", indued, "even in the rational world", "whatsoever a man soweth", "respect to beings", "consequence" (repeated over a page break), "happy consequences", pursued, acquireable, oeconomy, "must be brought", "wiser nor better", "absurd question", substance, "wicked persons", expresly (twice), "the same to us", remembred, administred, thorough, sollicitations, compleat, inconveniencies, "reason of their constitution", "different views".
- Kept: the table of chapter VIII repeats its heads GOODS and EVILS in each section, as the print does. The contents headings read "Chapter" where 1740 prints "CHAP." (layout).

## Step 2: units and build (2026-12-22)

- `tools/transcription/tur_edition.py` writes `edition.json`: 18 divisions. Vol. 2's propositions, corolaries and queries are chapters numbered in sequence for the ids only (`chapterNumbers: false`, `docs/FORMAT.md`); their titles carry Turnbull's numbers.
- `tools/convert_turnbull.py` builds `text.json`: 1,045 units, 417 notes, 293 margins, 893 page breaks. The longest unit (C4.6.3) has 26,689 characters: a paragraph of the print.

## Steps 3–6 (2026-12-22)

- Sources: Turnbull's notes quote Cicero, Seneca, Horace, Juvenal, Quintilian, Plato, Shaftesbury, Hutcheson and others, mostly at length. The collection holds the Latin of Cicero and Seneca and Hutcheson's *Inquiry* and *Essay*.
- Reuse (`tools/transcription/tur_reuse.py`): content-word 5-grams against every edition of the collection, the Latin of Cicero and Seneca and Barbeyrac's French; runs of five words or more, grouped. 192 candidates read with both passages. Kept: Cicero 117, Seneca 10 (one letter of Cicero printed twice in his correspondence goes), Hutcheson's *Essay* 27 and *Inquiry* 5 (runs of eleven words or more; 17 quotations, where Turnbull names Hutcheson or opens quotation marks, and 15 borrowings). Dropped: quotations both texts take from a common source (Burlamaqui, Culverwell, Heineccius, Grotius, Vattel, Bayle, the *Institutio*; Cicero and Horace in the *Inquiry*).
- No divergences: no screen was run. Turnbull quotes Hutcheson with approval; a screen against him is left open (`docs/OPEN_PROBLEMS.md`). (Run in step 5b, 2026-12-31.)
- Glosses: 842 runs of Latin and Greek found by `tools/transcription/sys_gloss.py --ed turnbull-principles-1740`, translated by Claude Sonnet (`GLOSS_PROMPT_TUR.md`): 803 kept (786 Latin, 17 Greek).

## Step 4b: Turnbull's own earlier books (2026-12-30, version 1.1)

- TRIAGE J31 (item 12.9). The twelve rows that `tools/transcription/tel_reuse.py --suggest` found towards the *Philosophical Enquiry* (turnbull-miracles-1739) and the *Treatise on Ancient Painting* (turnbull-ancient-painting-1740), read by Claude Opus on 2026-12-22, are added as two passes: `passes/turnbull-miracles-1739.json` (8 rows) and `passes/turnbull-ancient-painting-1740.json` (4 rows).
- Build order: `python3 tools/transcription/tur_turnbull_rows.py` (places each passage in `text.json` and writes the passes), then `python3 tools/transcription/tur_edition.py work/turnbull/data.json` (version 1.1) and `python3 tools/convert_turnbull.py work/turnbull/data.json` (run from `tools/`). The converter's `TEXTS` names the two books and the family T (Turnbull).

## Step 5b: the heads of the contents; divergences from Hutcheson (2026-12-31, version 1.2)

- TRIAGE J33, item 21.4. `tools/transcription/tur_heads.py prep` finds the 21 heads of the contents in CnA and CnB and cuts each from its leaf of the films (the head and the line after it; two whole pages where the OCR does not find the line). Claude Sonnet read them (`HEADS_PROMPT_TUR.md`). `tur_heads.py recrop h10` cut a taller crop of the head of Part II, which the first reader saw only as "INTRODUCTION."; Claude Opus read "PART II. | INTRODUCTION.". `HEADS` in `tur_data.py` sets the 19 heads that differ: 13 "CHAP.", 4 "SECT.", 2 "PART I." and "PART II." over "INTRODUCTION.".
- TRIAGE J33, item 21.6. `tools/transcription/tur_div.py screen` builds candidates for 44 paragraphs (the reuse rows towards Hutcheson, the places where Turnbull names him, and the 30 paragraphs nearest the *Inquiry* or the *Essay* by tf-idf): 71 pairs in 6 batches for Claude Sonnet (`LEAN_DIV_SCREEN_PROMPT_TUR.md`). `tur_div.py verify 1.0 8 6000` sends the 32 pairs it found to treat the same question (26 follows, 6 partly) to Claude Opus (`LEAN_DIV_VERIFY_PROMPT_TUR.md`, 4 batches). `tur_div.py write 2026-12-31 0.4 --write` writes the 5 kept items to `passes/divergences-hutcheson-inquiry-1726.json` (2) and `passes/divergences-hutcheson-passions-1728.json` (3). `convert_turnbull.py` writes `layers/divergences.json` and its manifest entry (kind comments, family H). Hutcheson's *System* (1755) is left out: printed after Turnbull's death. The Hutcheson texts were read as they stood; they were not changed.
- Build order: `cp editions/turnbull-principles-1740/text.json <scratch>/tur_old.json`; `python3 tools/transcription/tur_data.py work/turnbull`; `python3 tools/transcription/tur_edition.py work/turnbull/data.json` (version 1.2); `python3 convert_turnbull.py ../work/turnbull/data.json` (run from `tools/`); `python3 tools/transcription/turnbull_migrate.py turnbull-principles-1740 <scratch>/tur_old.json --write` (nothing moves: no gloss or row stands after a changed head); the converter again.

## Checklist

- [x] 0. Witness: base print, scans, Liberty Fund's copy text
- [x] 1. Extraction from the XML; QC against the OCR
- [x] 2. Units, ids, title pages
- [x] 3. Sources
- [x] 4. Reuse passes; incoming links
- [x] 5. Divergences
- [x] 6. Glosses
- [x] 7. Changelog, catalogue, checks, PR
