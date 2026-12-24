# Plan: Suárez, *Opus de triplici virtute theologica, fide, spe et charitate* (1621), selections

Rank 14 of `docs/NLEC_PLAN.md`, series no. 38. Edition id `suarez-de-triplici-virtute-1621`, siglum TRV21. With `suarez-de-legibus-1612` (the full plan) and `suarez-defensio-fidei-1613`.

## Step 0: the base (2026-12-18)

The work appeared after Suárez's death, edited by Baltasar Álvarez. Carnegie translated the Coimbra print (Nicolau Carvalho, 1621) and calls it the first edition. Other prints: Lyon: Jacques Cardon and Pierre Cavellat, 1621; Aschaffenburg: Birckmann, 1622; the Opera omnia.

Choice: Lyon 1621. The one scan of the Coimbra print found is at the Universidad de Granada (DIGIBUG, [hdl 10481/106930](https://hdl.handle.net/10481/106930), a PDF of about 2 GB, CC BY-NC-ND). That site does not answer this session. The Lyon print is of the same year and has Álvarez's prefaces. If the user supplies the Granada PDF, the Coimbra pages replace the Lyon pages for the selections (41 leaves).

## Witnesses

- Base: Boston College copy, archive.org [rpfranciscisuare00suar_6](https://archive.org/details/rpfranciscisuare00suar_6): 554 images at 375 ppi (2943 × 4722 px), hOCR. Signatures ¶⁸ A–2V⁶ 2X⁸. Folio, two columns, about 64 lines a column, side notes on both margins. Printed page = leaf − 19.
- Check copy: Aschaffenburg 1622, archive.org [rpfranciscisuare00suar_3](https://archive.org/details/rpfranciscisuare00suar_3).
- English: Liberty Fund's *Selections from Three Works* (see the De legibus plan).

## The selections

| Part | Leaves |
|---|---|
| Title page (engraved; leaves 3 and 5 are blank) | 4 |
| Dedication "Illustrissimo domino D. Ioanni Emmanueli" | 6–7 |
| Álvarez to the readers, "E Collegio Conimbricensi" | 8–9 |
| *De fide*, disputation XVIII, *De mediis quibus uti licet ad convertendos vel coercendos infideles*, sections I–VI | 301–317 |
| "Benevolo lectori", Álvarez's note before *De spe* and *De charitate* (Carnegie: "On Charity: To the Gentle Reader") | 406 |
| *De charitate*, disputation XIII, *De bello*, sections I–VIII and "ultima" | 500–517 |

41 leaves. Left out: the approbations and licences (10–11), the indexes, the other disputations, the Liberty Fund editor's notes.

## English layer (step 2, 2026-12-23)

Method, source and rights as in the *De legibus* plan (English layer). The Latin is the Lyon print; Carnegie translated the Coimbra print of the same year.

- Units: the title page, the dedication (Ded.1), Álvarez to the readers (Lect.1–3), "Benevolo lectori" (BL.1) and the §§ of the sections pair one to one with the Latin units, with two exceptions:
  - The introduction of disputation XVIII has 4 English paragraphs for 1 Latin unit; it is aligned as one sequence.
  - Lect.2–3: the translation ends Álvarez's address with the Latin Lect.2 and leaves out Lect.3 (the paragraph on the four disputations added at the end of the speculative part of *De fide*). Carnegie prints the last sentence of Lect.2 as a paragraph of its own. Lect.3 has no English.
- Text before § 1: sections XIII.4 and XIII.6 open with a paragraph before § 1 ("Fuit error Gentilium", with the side note that cites Molina; "Distinguenda sunt tria genera personarum"), on scans 504 and 507. Until 2026-12-23 `tools/transcription/suarez_data.py` made no unit of text before the first § of a section, and the edition lacked both paragraphs. They are now the units XIII.4.0 and XIII.6.0 (unnumbered; the collection numbers such text 0), and the English paragraphs ("There was an old error current among the Gentiles", "Three kinds of persons must here be distinguished") go with them. No other kept chapter or section of the three editions has text before § 1. A list of every line the script leaves out (2026-12-23) holds, besides these two paragraphs, only the omitted chapters on shared pages, the headings, "FINIS LIBRI ..." and "LAVS DEO.".
- Left out: 123 notes of the translators and of Pink; the address that opens the dedication; 243 bracketed references and 13 gap marks; two brackets without their pair in the XML (XVIII.4.6, XIII.4.1); the trailer "praise be to god". Kept: 354 brackets of supplied words; 315 subheadings and Suárez's own 15 notes (marked "*"), as the units' notes.
- Result: 165 of 166 units with English. 995 Latin sentences, 1,506 English sentences, 907 groups (523 one to one), 330 notes.
- Translation flags (method in the *De legibus* plan): 46 in 39 of 165 units (mistranslation 30, shift 12, terminology 3, omission 1; severity 1: 15, 2: 29, 3: 2). XIII.4.0 and XIII.6.0 came after the batches: Claude Opus read them with the same prompt and found nothing to flag. Machine judgements, not checked by hand.

## Steps 3–7 (2026-12-18 to 2026-12-19)

- Sources and tools as for *De legibus* (see its plan), with *De legibus* 1612 and *Defensio fidei* 1613 as sources.
- Reuse: Aquinas 10 rows, *De legibus* 6, *Defensio fidei* 4, Cicero 1.
- Divergences: 157 units screened; 13 verified; 8 kept (2 diverges, 6 partly; all Aquinas). None against Suárez's earlier works.
- Incoming links: none. Grotius's chapters on war share only common quotations with these disputations.
- Glosses: two Greek words. Translation flags: see the English layer. Cost: see the *De legibus* plan.

## Checklist

- [x] 0. Witness
- [x] 1. Transcription and second reader
- [x] 2. Units; English layer (units and build 2026-12-18; English layer, XIII.4.0 and XIII.6.0 2026-12-23)
- [x] 3. Sources
- [x] 4. Reuse
- [x] 5. Divergences
- [x] 6. Incoming links (Grotius on war)
- [x] 7. Build; glosses; flags; checks; changelog (2026-12-19; translation flags 2026-12-23)
- [x] Cost

## Second reading of the translation flags (2026-12-24)

- The flags were read twice, first by Claude Sonnet, then by Claude Opus: 46 flags read, 38 kept, 6 revised, 2 dropped (`tools/transcription/flags_second.py`, `tools/transcription/FLAGS_SECOND_PROMPT.md`; every verdict in `work/flags2/suarez-de-triplici-virtute-1621/summary.json`, which git does not track).
- The second reading stands in `layers/english.json` only. `tools/suarez_convert.py`, which builds the edition with `tools/transcription/suarez_en_align.py`, rebuilds the layer and its description: it keeps the flags of a unit whose alignment does not change but writes its own description, without the sentence on the second reading. A rebuild would undo the second reading.
