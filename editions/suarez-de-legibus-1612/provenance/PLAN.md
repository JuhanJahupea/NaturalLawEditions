# Plan: Suárez, *Tractatus de legibus ac Deo legislatore* (Coimbra 1612), selections

Rank 14 of `docs/NLEC_PLAN.md`, series no. 38. Edition id `suarez-de-legibus-1612`, siglum LEG12. Two companion editions hold the other two works of the volume: `suarez-defensio-fidei-1613` (DFI13) and `suarez-de-triplici-virtute-1621` (TRV21).

## Step 0: the base (2026-12-18)

Choice: the first edition, Coimbra: Diego Gomez de Loureyro, 1612 (colophon 1611). Folio, two columns, printed side notes.

- Liberty Fund prints the Carnegie translation (1944). Its note on the translation: "made from the following editions: *De legibus ac Deo legislatore*, first edition, Coimbra, 1612; *Defensio fidei* ..., first edition, Coimbra, 1613; *De triplici virtute theologica* ..., first edition, Coimbra, 1621." Carnegie's vol. I is a photographic reproduction of the selections from these prints, with a list of errata.
- Other editions: Lyon: Horace Cardon, 1613 (archive.org [tractatusdelegib00suar_1](https://archive.org/details/tractatusdelegib00suar_1), 784 images) and 1619 ([bub_gb_JADLDb1rjwsC](https://archive.org/details/bub_gb_JADLDb1rjwsC)); the Opera omnia (Venice 1740–51; Paris: Vivès 1856–61); the Corpus Hispanorum de Pace edition of parts. Pink checked the translation against the CHP text. It is in copyright.
- Scope: what Liberty Fund prints, no more (the open proposal of `docs/NLEC_PLAN.md`, Decisions).

## Witnesses

- Base: Boston College, Burns Library copy, archive.org [tractatusdelegib00suar](https://archive.org/details/tractatusdelegib00suar): 1,314 images at 375 ppi (2636 × 3928 px), hOCR. Signatures ¶⁴ A–5Q⁶. Running heads: "Lib. I. De natura legis in communi." on even pages, the chapter title on odd pages. Column letters A–D in the gutter. Side notes on the outer margin: the paragraph number, a summary, the authorities cited.
- Leaf = archive.org image number (n0 = the first). Printed page = leaf − 13 from Book I to Book VII.
- Check copy: Lyon 1613, for pages the base scan leaves in doubt.
- English: *Selections from Three Works*, ed. Thomas Pink (Liberty Fund, 2015), the translation of Gwladys L. Williams, Ammi Brown and John Waldron, revised by Henry Davis (Carnegie, 1944). OLL [selections-from-three-works](https://oll.libertyfund.org/titles/selections-from-three-works). OLL answers 403 to this session; the user supplies the PDF.

## The selections (from the Carnegie contents)

| Part | Chapters | Leaves |
|---|---|---|
| Title page | | 6 |
| Dedication to Afonso Furtado de Mendoça, bishop of Egitania | | 10–12 |
| Prooemium | | 14–18 |
| Book I, *De lege in communi* | 1–7, 9, 12, 18 (8, 10–11, 13–17, 19–20 omitted) | 20–56, 59–68, 73–78, 91–98 |
| Book II, *De lege aeterna, naturali, ac iure gentium* | all, 1–20 | 112–207 |
| Book III, *De lege positiva humana* | 1–4, 32–33 | 209–226, 345–358 |
| Book VI, *De interpretatione, cessatione et mutatione legis humanae* | 9 | 677–686 |
| Book VII, *De lege non scripta, quae consuetudo appellatur* | all, 1–20 | 783–878 |

304 leaves. The ranges take in the pages where an omitted chapter ends or begins; the units drop the omitted text. Chapter starts found by the running heads of the hOCR (`work/suarez/leg12.*`).

## Left out

- The licences and censurae (leaves 8–9), the index of books (13), the chapter indexes before each book, the omitted chapters, Books IV, V, VIII–X.
- Pink's introduction and notes; the Carnegie translators' notes in square brackets.

## Units (settled at step 2, 2026-12-18)

- `I.2.7` = Book I, chapter 2, § 7; `II.0.n` = the paragraphs of a book's introduction (the viewer calls chapter 0 "intr."); `Tit`, `Ded.n`, `Pro.n`. TRV21: `XVIII.1.3` = De fide, disp. XVIII, sect. 1, § 3. The §§ are numbered in order, as Carnegie numbers them: the translators note each misprinted number ("The Latin text incorrectly has '34'"). The printed number, where it differs, opens the unit's margin. Unnumbered paragraphs where the print skips a number get it (LEG12 II.5.6, VII.3.4, VII.8.2–3; DFI13 III.5.13). Checked against the § numbers of the Carnegie translation in the OCR of an archive.org copy of the Liberty Fund book (used for the numbering only).

## Sources (planned at step 0)

- Cited on almost every page: Aquinas, *Summa theologiae* I–II qq. 90–97; Aristotle; Augustine; Isidore; Cicero; the Digest, Codex and Institutes; the Decretum and Decretals; Vitoria, Soto, Covarruvias, Vázquez, Molina, Bellarmine.
- In the collection: Cicero and Seneca (`cicero-latin`, `seneca-latin`); Justinian (`digest-latin`, `institutes-latin`, `codex-latin`).
- Incoming links: Grotius, Cumberland and Culverwell (rank 15) cite *De legibus*.

## Steps 3–7 (2026-12-18 to 2026-12-19)

- Sources (`tools/transcription/suarez_segments.py`): Cicero, Seneca, the Digest, Codex and Institutes (as for Grotius); Aquinas, *Summa theologiae* I-II qq. 90–97 and II-II qq. 1–16, 34–43, 57–60, Leonine text from the Corpus Thomisticum (`tools/transcription/aquinas_sources.py`), 1,575 segments.
- Reuse (`suarez_shared.py`, `suarez_merge.py`): shared word runs; every candidate read by Claude Sonnet. Aquinas 75 rows, Digest 34, Cicero 13, Codex 9, Institutes 2 (133).
- Divergences (`suarez_div.py`): Claude Sonnet screened 243 units against the articles of the *Summa* they cite or share wording with; Claude Opus verified 41; 24 kept (7 diverges, 17 partly).
- Incoming links: shared wording with Grotius 1646, Cumberland 1672 and Carmichael 1724 (bases jbp, cum, car) gave 16 candidates, all common quotations (Augustine, Cicero, the Digest, the Institutes, the Bible) or set phrases. Grotius cites III.10 and III.18, outside the selections. Carmichael's two citations (II.15, II.16) are written as rows of his edition (`tools/transcription/suarez_incoming.py`).
- Glosses: one Greek word (`suarez_glosses.py`).
- Translation flags wait for the English layer.
- Cost (the three editions, steps 0–7; `tools/agent_cost.py`): 81.9M agent tokens with cache reads, $100.34. Transcription 65.7M ($61.68), second reading 13.2M ($29.48), reuse check 0.75M ($1.15), divergences 2.2M ($8.01; screen $3.95, verify $4.06). Glosses and the two incoming citations: no agents.

## Checklist

- [x] 0. Witness: base print, scans, check copy, Liberty Fund's copy text
- [x] 1. Transcription and second reader; QC report
- [~] 2. Units, ids, title pages; English layer (units and build done 2026-12-18; English waits for the OLL PDF)
- [x] 3. Sources
- [x] 4. Reuse passes
- [x] 5. Divergences
- [x] 6. Incoming links
- [~] 7. Build; glosses; translation flags; catalogue; checks; changelog (2026-12-19; translation flags wait for the English layer)
- [x] Cost: agent calls and tokens per step
