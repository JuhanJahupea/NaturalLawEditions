# Plan: Fordyce, *The Elements of Moral Philosophy* (London 1754)

Rank 26 of `docs/NLEC_PLAN.md`, series no. 6. Liberty Fund prints: David Fordyce, *The Elements of Moral Philosophy, in Three Books, with A Brief Account of the Nature, Progress, and Origin of Philosophy*, ed. Thomas Kennedy (Indianapolis: Liberty Fund, 2003). One edition of the collection, `fordyce-elements-1754`:

| Siglum | Text | Witness | Copy for page links and QC |
|---|---|---|---|
| FOR54 | *The Elements of Moral Philosophy. In Three Books* | London: R. and J. Dodsley, 1754 | Google scan, archive.org `elementsmoralph00fordgoog`, 319 leaves; second copy for the QC: ECCO film `bim_eighteenth-century_the-elements-of-moral-ph_fordyce-david_1754`, 315 leaves |
| ACC | *A brief Account of the Nature, Progress, and Origin of Philosophy* (1743/4), with *A Few advices … Concerning Reading* | Aberdeen University Library, MS M 184, fol. 28 | none: Kennedy's transcription is the only witness to hand |

## Step 0: the base (2026-12-22)

Editions: *The Elements* first appeared in Robert Dodsley's *The Preceptor* (London 1748), unsigned. Fordyce died in 1751. The Dodsleys printed it alone, under his name, in 1754; archive.org also holds the editions of 1758 and 1769. The *Account* was first printed by Kennedy.

Options:

1. *The Preceptor* 1748. Not chosen. It is the first printing, but Liberty Fund prints 1754, the first printing as a book under Fordyce's name.
2. London 1754 in Kennedy's text. Chosen. Kennedy's base is 1754; he corrects printer's errors only and keeps the spelling and Fordyce's quotation marks for emphasis. His notes are numbered; his additions to Fordyce's notes stand in square brackets. The XML has no 1754 page breaks: they are placed by the OCR of the Google copy.
3. 1754 transcribed from the scans. Not chosen: Kennedy's text exists, and the scans check it.

The *Account* and the *Advices*: Kennedy's text, as the only witness. He removes commas and adds punctuation silently; his larger interventions stand in angle brackets 〈 〉. Kept: the two words he supplies for the sense (〈he refused〉, 〈ideas〉). Left out: his dates of the Olympiads, his glosses (〈shoot〉, 〈during the medieval period〉) and his translation of "Timeo hominem unius Libri".

## Witnesses

- Base: Kennedy's text in the Online Library of Liberty XML, title 886 (`Fordyce_0143.xml`), from `oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/886/`, saved in `work/fordyce/oll/` with the PDF. The XML keeps Fordyce's side-notes (267) and his notes (* and †).
- Check copies: the two archive.org copies above, their djvu OCR in `work/fordyce/ia/`.
- Left out: Kennedy's introduction, note on the texts, acknowledgments, notes and bracketed additions, the index; Liberty Fund's frontispiece (Marischal College).

## Units

- The title page (Tit).
- Books I–III (B1, B2, B3) by section and paragraph (B1.2.3: Book I, section ii, paragraph 3); chapter 0 Book I's Preliminaries. The seven chapters of Book II section iii run on in its paragraphs, their heads in the text.
- The Conclusion (Concl.0.n).
- The *Account* (Acc.0.n) and the *Advices* (Adv.0.n), by Fordyce's numbered paragraphs.
- A paragraph under 300 characters joins the next.

## Step 1: extraction and QC (2026-12-22)

- `tools/transcription/fd_data.py` reads the XML: Fordyce's notes (28; Kennedy's numbered notes and the note on the epigraph left out, and his additions in square brackets cut from Fordyce's notes), the side-notes (267), the paragraph numbers of the manuscript texts. Book II section iii's chapter heads (CHAP. I–VII) run on in the text.
- Page breaks: each leaf of the Google copy is aligned with the text (difflib on words, long s as f); the first word of the leaf marks the break. Leaves 226, 230, 249 and 251 are placed by the ECCO film (the Google OCR fails there). The title page is leaf 5.
- The epigraph of Book I is read from the Google copy, leaf 7 (zoomed). Kennedy's text is shorter and differs; his "[Μ]" is wrong for 1754, which prints the Μ.
- QC (`tur_qc.py`, `tur_vote.py`, `tur_sheet.py` with work/fordyce): 0.859 of the words match the OCR. Seven places where both copies agree against the text, and seven where one copy reads a word against it, were read on the images. Restored (FIX in `fd_data.py`): B1.4.3 "drawn" → "drawing"; B1.4.3 "repelled by such as are salutary" → "repel such are salutary" (Kennedy rewrites a defective phrase); B3.1.20 "practices" → "practises". Kept as the print has them: "man-nar" (B1.3.4), the garbled Greek of B1.4.8 ("Κ ιν νοημο κυνη").
- No errata leaf in either copy.

## Steps 3–5: sources, reuse, divergences (2026-12-22)

- `tools/transcription/fd_reuse.py`: the screen of `tur_reuse.py` made wider (4-grams, one shared 4-gram, runs of four words). 28 candidates, read by Claude Opus: all set phrases ("a future State of Rewards and Punishments", "Moral Sense of Right and Wrong") or Scripture both texts quote (Proverbs 3.17, Ecclesiasticus 42.24). None kept.
- The writers Fordyce's notes name (Butler's sermons and *Analogy*, Clarke, Wollaston, Bacon, Plato) are not in the collection. Hutcheson's *Inquiry*, *Essay* and *System* and Turnbull's *Principles* are, and share no wording with him beyond set phrases.
- No reuse table, so no divergence screen.

## Step 6: glosses (2026-12-22)

- `sys_gloss.py --ed fordyce-elements-1754`: 47 runs (31 Greek, 16 Latin), one batch read by a Claude Sonnet agent (`GLOSS_PROMPT_FOR.md`). 39 kept, 8 dropped as English or names.

## Checklist

- [x] 0. Witness: base print, scans, Liberty Fund's copy text
- [x] 1. Extraction from the XML; page breaks from the OCR; QC against the OCR of both copies
- [x] 2. Units, ids, title page
- [x] 3. Sources
- [x] 4. Reuse passes; incoming links
- [x] 5. Divergences
- [x] 6. Glosses
- [x] 7. Changelog, catalogue, checks, PR
