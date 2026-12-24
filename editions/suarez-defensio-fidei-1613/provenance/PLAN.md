# Plan: Suárez, *Defensio fidei catholicae et apostolicae* (Coimbra 1613), selections

Rank 14 of `docs/NLEC_PLAN.md`, series no. 38. Edition id `suarez-defensio-fidei-1613`, siglum DFI13. With `suarez-de-legibus-1612` (the full plan) and `suarez-de-triplici-virtute-1621`.

## Step 0: the base (2026-12-18)

Choice: the first edition, Coimbra: Diego Gomez de Loureyro, 1613, the text the Carnegie translation follows. Later prints: Mainz: Birckmann, 1619 (archive.org [rpfranciscisuare00suar_4](https://archive.org/details/rpfranciscisuare00suar_4)); Birckmann, 1655 ([bub_gb_5mpEvkQxrr4C](https://archive.org/details/bub_gb_5mpEvkQxrr4C)); the Opera omnia. Parts are in the Corpus Hispanorum de Pace.

## Witnesses

- Base: Boston College copy, archive.org [defensiofideicat00suar](https://archive.org/details/defensiofideicat00suar): 832 images at 375 ppi (2328 × 3552 px), hOCR. Signatures [par.]⁸ A–Z⁶ Aa–Zz⁶ Aaa–Xxx⁶ Yyy². Folio, two columns, side notes.
- English: Liberty Fund's *Selections from Three Works* (see the De legibus plan).

## The selections

| Part | Leaves |
|---|---|
| Title page | 4 |
| Dedication "Serenissimis regibus, ac ..." | 6–7 |
| Book III, *De primatu Summi Pontificis*, chapter 5, *De suprema potestate regum in temporalibus* | 254–266 |
| Book III, chapter 23, *De potestate coerciva Pontificis in reges* | 351–360 |
| Book VI, *De forma iuramenti fidelitatis*, chapter 4 | 733–746 |

40 leaves. Left out: the censurae, licences and privilege (8–13), the indexes, the other chapters, the Liberty Fund editor's notes.

## English layer (step 2, 2026-12-23)

Method, source and rights as in the *De legibus* plan (English layer).

- Units: the title page, the dedication (Ded.1–2, two paragraphs in both texts) and the §§ of the three chapters pair one to one with the Latin units.
- Left out: 80 notes of the translators and of Pink; the address that opens the dedication; 91 bracketed references and 43 gap marks. Kept: 157 brackets of supplied words; 60 subheadings (the translators' renderings of Suárez's side notes) and Suárez's own 3 notes (VI.4.15, VI.4.17 twice), as the units' notes, the notes marked "*".
- Result: 70 units, all with English. 469 Latin sentences, 587 English sentences, 400 groups (248 one to one), 63 notes.
- The dateline of the dedication: the Latin (Ded.2) reads "decimo tertio die Iunij Anni 1612", the English "In the year 1613". The English stands as Liberty Fund prints it; the translation check flags it (Ded.2, severity 2).
- Translation flags (method in the *De legibus* plan): 21 in 18 of 70 units (mistranslation 16, shift 2, terminology 1, addition 1, false friend 1; severity 1: 5, 2: 12, 3: 4). Machine judgements, not checked by hand.

## Steps 3–7 (2026-12-18 to 2026-12-19)

- Sources and tools as for *De legibus* (see its plan), with *De legibus* 1612 as a source.
- Reuse: Aquinas 6 rows, *De legibus* 2, Cicero 1.
- Divergences: 67 units screened; 4 verified; 1 kept (partly, Aquinas). None against *De legibus*.
- Glosses: no Greek. Translation flags: see the English layer. Cost: see the *De legibus* plan.

## Checklist

- [x] 0. Witness
- [x] 1. Transcription and second reader
- [x] 2. Units; English layer (units and build 2026-12-18; English layer 2026-12-23)
- [x] 3. Sources
- [x] 4. Reuse (*De legibus* III.1–4 on the origin of civil power)
- [x] 5. Divergences from *De legibus*
- [x] 6. Incoming links
- [x] 7. Build; glosses; flags; checks; changelog (2026-12-19; translation flags 2026-12-23)
- [x] Cost

## Second reading of the translation flags (2026-12-24)

- The flags were read twice, first by Claude Sonnet, then by Claude Opus: 21 flags read, 14 kept, 5 revised, 2 dropped (`tools/transcription/flags_second.py`, `tools/transcription/FLAGS_SECOND_PROMPT.md`; every verdict in `work/flags2/suarez-defensio-fidei-1613/summary.json`, which git does not track).
- The second reading stands in `layers/english.json` only. `tools/suarez_convert.py`, which builds the edition with `tools/transcription/suarez_en_align.py`, rebuilds the layer and its description: it keeps the flags of a unit whose alignment does not change but writes its own description, without the sentence on the second reading. A rebuild would undo the second reading.
