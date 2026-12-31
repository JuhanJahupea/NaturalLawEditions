# Plan: Hutcheson, *An Inquiry into the Original of our Ideas of Beauty and Virtue* (London 1726)

Rank 18 of `docs/NLEC_PLAN.md`, series no. 9. Edition id `hutcheson-inquiry-1726`. The id is the one the collection already gave the archive.org text of 1726 that the *System* and Burlamaqui 1747 cite; the edition takes its place.

## Step 0: the base (2026-12-20)

Editions in Hutcheson's lifetime (Leidhold's sigla): A London 1725 (versions A1–A3); the *Alterations and Additions, Made in the Second Edition* (1726); B London 1726, "the second edition, corrected and enlarg'd"; C London 1729, "corrected"; D London 1738 (versions D1–D4; D2 and D3 with a "Corrigenda" appendix). London 1753 is posthumous and follows D3.

Options:

1. London 1738 (D), the last text Hutcheson revised. Not chosen. Its four versions differ among themselves; the cancels of D2 and D3 are not in all copies.
2. London 1726 (B), transcribed from a scan. Not chosen. About 330 octavo pages; Leidhold has already collated B with A, C, D and the *Alterations*.
3. London 1726 in Leidhold's text. Chosen. Liberty Fund prints it: Francis Hutcheson, *An Inquiry into the Original of Our Ideas of Beauty and Virtue*, revised edition, ed. Wolfgang Leidhold (Indianapolis: Liberty Fund, 2008). B is his base "for its philosophical relevance"; his textual notes give the readings of A, C, D and the *Alterations*. He keeps B's spelling and punctuation, corrects obvious misprints silently, and marks B's page breaks.

## Witnesses

- Base: Leidhold's text in the Online Library of Liberty XML, title 2462 (`Hutcheson_1458.xml`, from `oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/2462/`), saved in `work/inquiry/oll/` with the PDF (`Hutcheson_1458_EBk_v7.0.pdf`). The XML keeps the 1726 page breaks (`<pb ed="1726">`), Hutcheson's notes, his marginal titles, Leidhold's explanatory notes (roman numerals) and his textual notes (1,216, arabic numerals, with `∥` bars and superscript letters in the text).
- Check copy and page links: London 1726, Boston Public Library (John Adams's copy), archive.org `inquiryintoorigi1726hutc`, 342 leaves; djvu OCR in `work/inquiry/ia/`. Leaf (0-based) = p. + 33 in the text; the front pages are mapped by hand (`tools/transcription/inq_front_leaves.json`).
- Other copies of 1726 on archive.org: `bim_eighteenth-century_an-inquiry-into-the-orig_hutcheson-francis_1726` (ECCO film). Of 1725, 1729 and 1738: `bim_eighteenth-century_…_1725`, `…_1729`, `…_1738`, `aninquiryintothe00hutcuoft` (1738). Collated with Leidhold's notes at step 8.
- Left out: Leidhold's introduction, note on the text, acknowledgments, explanatory notes and index.

## Step 1: the extraction (2026-12-20)

`tools/transcription/inq_data.py` reads the XML and writes `work/inquiry/data.json` and `report.json`.

- Leidhold's explanatory notes are dropped with their calls. Hutcheson's notes (63 with *, 10 with †) stay as notes of their unit. His marginal titles become the units' marginal summaries.
- The textual notes become the variants layer. `∥n … ∥` marks the 1726 words a note speaks of. A number without bars marks a place where another edition adds words: the word before takes the note. Superscript letters pair the bars of variants inside variants (`∥3a … ∥4b shall b∥ … a∥`); one letter group can close two variants at one bar (`ab∥`). Where variants nest, a character belongs to the innermost; the outer variant keeps the words around it. A variant that covers only a note call covers the whole note.
- Where the marks do not pair: the opening bar before "Simily" (margin, p. 42, n. 237) and the closing bar after "becomes positive" (p. 185, n. 789) are missing; n. 1192 opens without a letter and closes with "b"; n. 631 and n. 1177 carry a letter that pairs nothing. Each is handled in the script and listed in `report.json`.
- Two notes on the same words (n. 203 and 204, n. 1106 and 1107) share the span. Four notes whose bars run on into the next unit (n. 36, 574, 1095) have a second item there. Six notes stand on a marginal title or a heading and are not placed.
- Seven fractions are images in the XML (`lf1458_figure_eq001–007.jpg`). They are read from the Boston copy (pp. 183–188, 290) and written in one line: M/A, (M − I)/A, (M + I)/A, (M ± I)/A, μ/A, (μ ± I)/A, (μ − I)/A (`tools/transcription/inq_formulas.json`).
- QC (`tools/transcription/inq_qc.py`): each unit's words aligned with the OCR of its pages, long s and f as one letter. 91.5% of the words match; the rest is OCR noise and the fractions. No run of three words or more of the text is missing from the print. One slip of the XML is corrected from the scan: p. 184 "M −= I" for "M—I".
- Leidhold leaves out the italics and small capitals of the print, except in titles, headings and some words. The text follows him.

## Step 2: units (2026-12-20)

- `Tit` (title page with the motto from Cicero), `Ded` (dedication to Lord Carteret), `Pref.1`–`Pref.14` (the preface by paragraph; a paragraph under 200 characters joins the one before), `Cont` (contents).
- Treatise I and Treatise II by section and article: `I.2.3` = Treatise I, section II, article III. The text before article I of a section is `.0` and unnumbered (`I.1.0`; `II.2.0`). Treatise II's introduction is section 0 (`II.0.0`–`II.0.2`). The half-titles of the treatises go to their first unit; Treatise II's motto from Horace stands in `II.0.0`.
- 183 units: Tit 1, Ded 1, Pref 14, Cont 1, Treatise I 91, Treatise II 75. The longest is II.7.10 (about 10,000 characters).
- `tools/convert_hutcheson_inquiry_1726.py` writes `text.json`, `layers/editions.json` (1,220 items: 1,216 notes and 4 continuations) and the catalogue entry. `node tools/check_edition.js hutcheson-inquiry-1726 work/inquiry/data.json`: OK.

## Layers and sources (as planned at step 0)

- No translation: the text is English. Glosses: the Latin of the two mottoes and of the other quotations.
- Sources in the collection: Cicero (the motto of the title page, *De officiis* I.14). Hutcheson names Pufendorf four times and Cumberland three times; those places are read against *De officio* and *De legibus naturae* for divergences. Shaftesbury, Mandeville, Locke and Horace are not in the collection.
- Incoming: the *System* (16 rows) and Burlamaqui 1747 (4 rows) cite the 1726 text by archive.org leaf. Their rows can now link to the edition's units.

## Steps 3–7 (2026-12-20)

- Sources: Hutcheson quotes one text of the collection, Cicero's *De officiis* I.14–15 in the motto of the title page. `tools/transcription/inq_sources.py` writes the pass (2 rows) against the Perseus text. He names Pufendorf four times and Cumberland three times without quoting them.
- Incoming links: `tools/transcription/inq_incoming.py` maps the *System*'s 16 rows on the 1726 text from archive.org leaves to units of this edition: each row's OCR source is aligned with the units of its leaf. 15 align fully; one at 0.88. Burlamaqui 1747's 4 rows are not relinked: the input of its converter is not in the repository.
- Divergences: `tools/transcription/inq_div.py` against *De officio* (OFF73) and Cumberland (CUM72). Candidates: the sections where Hutcheson names them (I.3.5, II.1.4, II.7.1, II.7.12), with the doctrine he names them for, and the 60 sections nearest either source in vocabulary. 62 sections, 244 pairs, screened by Claude Sonnet (LEAN_DIV_SCREEN_PROMPT_INQ.md): 14 follows, 4 partly, 15 diverges, 211 other questions. Claude Opus verified the 18 pairs flagged at confidence 0.4 or more (LEAN_DIV_VERIFY_PROMPT_INQ.md) and kept 13: 9 diverges, 4 partly. II.7.12 was screened and flagged nothing.
- Glosses: `tools/transcription/sys_gloss.py --ed hutcheson-inquiry-1726` finds 29 runs and cuts the quotations; `tools/transcription/inq_gloss.py` lists 21 whole passages by hand. Claude Sonnet translated them (GLOSS_PROMPT_INQ.md). Sources set by hand: 15, of which 6 Hutcheson names.
- Checks: `node tools/check_edition.js hutcheson-inquiry-1726 work/inquiry/data.json` OK; viewer smoke test without errors; `node tools/check_links.js` OK.

## Step 8: the variants checked against the prints (2026-12-30)

Changes job 19: Leidhold's readings checked and completed, as the Passions layer was (version 1.2). Script: `tools/transcription/inq_changes.py`. It imports `mil_collate` and `pas_1742` as they are.

- Copies (archive.org, downloaded to `work/inquiry/films/` and `work/inquiry/changes_img/`): 1725 ECCO film (A); 1729 ECCO film (C) and the Michigan copy (Cm, `aninquiryintoor00hutcgoog`); 1738 ECCO film (D: D3, but D1 on pp. 29–38), the Toronto copy (Dt, D3, `aninquiryintothe00hutcuoft`, with the appendix on leaves 338–344, pp. 305–311) and the Boston copy (Db, D1, `inquiryintoorigi00hutc`); the *Alterations and Additions* (ECCO film); the errata of 1726 (p. xxvi) in the Boston copy of 1726. No copy of D2, A2 or A3.
- `parse`: Leidhold's notes into 1,640 claims (`work/inquiry/changes/claims.json`), one for each print or version a note names: read, omit, insert, footnote, paragraphing, numbers, the lists (Alt, Be, Dc).
- `round1` (after `tess`, `lists`, `streams`, `margins`): the djvu OCR of each copy aligned with the 1726 text as Leidhold gives it for that copy. 1,382 claims confirmed by script (`settled.json`). The places left (545) went to Claude Sonnet on crops and pages, 80 to Claude Opus (samples and double readings) (`places.json`, `READ_PROMPT_INQ.md`). `qc1` scores them.
- `round2`: Claude Opus read the places round 1 left unread, a third of the readings that differ from Leidhold or from 1726 (the cap of $1.5), the margins on whole pages and the appendix of 1738 (108 places, `round2.json`).
- `pages`: the page table (`page_table.json`): each unit's words looked up in each copy's OCR stream, every 25th word, in windows of 20. It corrects the pages of 1729, Treatise II, Sect. 2–3, where 1729 recasts the openings (II.2.3 leaves 158–160; II.2.11 186–187; II.3.10 206–208, pp. 183–185; II.3.11 208–213, pp. 185–190). Round 2 had shown six paragraphs of 1729 off their pages there.
- `round3` was not run: the 64 margins whose paragraph runs on, with both pages, came to $2.01, over the cap of $1.5. They are not compared.
- `verdicts` lists the final verdict of each place; `write` puts the readings of all rounds together (Claude Opus over Claude Sonnet), applies the hand tables (`HAND1`, `HAND2`, `HANDL`, `NEW2`) and writes the layer into `data.json` (`varsEd`) with its marks (`mil_collate.mark_data`). `rows` counts the rows of the *System* and the Burnet letters on changed words.
- Build order: `python3 -I tools/transcription/inq_data.py work/inquiry/oll/Hutcheson_1458.xml work/inquiry`, then `python3 -I tools/transcription/inq_changes.py write`, then `python3 tools/convert_hutcheson_inquiry_1726.py ../work/inquiry/data.json` from `tools/`. The converter reads the marks back and asserts that they are those of the layer's items.
- Results: 1,220 of Leidhold's items: 1,197 as he gives them, 5 corrected, 5 unconfirmed, 7 in part, 6 not compared; 17 new items (CHANGELOG 1.1).
- Readers: round 1, 28 × Claude Sonnet and 5 × Claude Opus; round 2, 8 × Claude Opus. About $5.3 at the rates of `docs/handoff-open-problems/CHANGES_LAYERS.md`.

## Cost

5 agents, $2.96: divergence screen 3 × Claude Sonnet ($1.13), verification 1 × Claude Opus ($1.77), glosses 1 × Claude Sonnet ($0.06). No transcription: the text is Leidhold's.

## Checklist

- [x] 0. Witness: base text, check copy, scope
- [x] 1. Extraction, variants, fractions, QC
- [x] 2. Units, ids, variants layer
- [x] 3. Sources
- [x] 4. Reuse passes; incoming links
- [x] 5. Divergences
- [x] 6. Glosses
- [x] 7. Changelog, catalogue, checks, PR
- [x] 8. Variants checked against the prints (version 1.1)
