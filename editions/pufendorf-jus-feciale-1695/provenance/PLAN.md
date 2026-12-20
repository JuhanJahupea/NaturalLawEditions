# Plan: Pufendorf, *Jus feciale divinum* (Lübeck 1695)

Rank 17 of `docs/NLEC_PLAN.md`, series no. 5. Edition id `pufendorf-jus-feciale-1695`. Siglum of the transcription: JFD95.

## Step 0: the base (2026-12-19)

Choice: the first edition, Lübeck 1695, *Jus feciale divinum, sive de consensu et dissensu Protestantium exercitatio posthuma*, 12mo, pp. [8] + 388. Pufendorf died in 1694; his heirs had it printed, as the address "Lectori pio et candido" says.

Options:

1. Lübeck 1695. The first and only edition printed from Pufendorf's manuscript. A scan exists. About 392 pages to transcribe.
2. Lübeck 1716 (Johann Bernhard Hartung), "indice locupletiss. aucta": a reprint with an index. Nothing points to a revised text. Not chosen; a check copy for blotted places (archive.org bub_gb_oEjl94uGosgC, Naples copy, 418 images).
3. Dorrington's English (London 1703). Liberty Fund prints it (*The Divine Feudal Law*, ed. Simone Zurbuchen, 2002). It becomes the English layer, not the base.

## Witness

- Copy: Getty Research Institute, archive.org [samuelislibbarde00pufe](https://archive.org/details/samuelislibbarde00pufe), 396 PDF pages. Rendered by `tools/transcription/render2.py` to `work/scans/img/JFD95/`.
- Scans: 5 title; 6 the motto (Zach. VIII. 19, "Veritatem et pacem amate"); 7–8 "Lectori pio et candido salutem"; 9–13 the Epitome, the list of the 94 §§ (pp. 5–9); 13–392 the text (pp. 9–388). Page = scan − 4. 1–4 and 393–396: covers and blanks.
- Side notes in the outer margin: the § summaries, as in the Epitome.

## English

- Liberty Fund 2002: *The Divine Feudal Law: Or, Covenants with Mankind, Represented*, tr. Theophilus Dorrington (London 1703), ed. Simone Zurbuchen. Zurbuchen's introduction and notes stay out.
- Not in EEBO-TCP (1703 is after its range); no ECCO-TCP text found.
- The 1703 print: archive.org [bim_eighteenth-century_the-divine-feudal-law-o_pufendorf-samuel-freih_1703](https://archive.org/details/bim_eighteenth-century_the-divine-feudal-law-o_pufendorf-samuel-freih_1703) (ECCO microfilm, 389 images). Legible on the images; its OCR is useless.
- The Liberty Fund volume on archive.org (divinefeudallawo0000pufe) is a lending copy: not used.
- Text of the layer: the Online Library of Liberty PDF, if the user supplies it; otherwise a vision transcription of the 1703 film.

## Sources (step 3)

Pufendorf's own *De habitu religionis* (1687), *De officio* (1673), the *Elementorum* (1672); Grotius, *De iure belli ac pacis* (1646); the Lutheran and Reformed confessions and theologians (not in the collection); the Bible.

## Checklist

- [x] 0. Witness: base text, scans, English text
- [x] 1. Transcription (Claude Sonnet, `lean-reader`, `TRANSCRIBE_PROMPT_JFD95.md`); QC; second reading (Claude Opus)
- [x] 2. Units, ids (English layer pending)
- [x] 3. Sources
- [x] 4. Reuse passes
- [x] 5. Divergences
- [x] 6. Incoming links
- [x] 7. Build; glosses; checks; changelog
- [x] Cost

## Step 1: transcription (2026-12-20)

- 388 scans (5–392) by Claude Sonnet in a pilot and 19 batches; checks by `qc_jfd95.py` and `qc_shingle.py` (median 0.71); a second reading by Claude Opus in 20 batches, 1,844 corrections. Details in `texts/pufendorf-jus-feciale-1695/README.md`.
- § 13 quotes a union formula of 1683 in §§ I–XXIV, with Pufendorf's notes. Its §§ are units F.1–F.24 (division F), between S.13 and S.14. F.24 runs on to Pufendorf's comment on the whole formula and Hildebrand's opinion.

## Step 2: units (2026-12-20)

- `tools/transcription/jfd95_data.py` → `tools/convert_pufendorf_jus_feciale_1695.py`: 121 units: Tit (title and motto), Lect, Epit, S.1–S.94, F.1–F.24. Titles of the §§ from the Epitome; of the formula §§ their first words. §§ 14–94 follow the formula in the print, so they form a division of their own (S2); their ids stay S.14–S.94.
- English: not yet. The layer waits for the Online Library of Liberty PDF of *The Divine Feudal Law* (2002); the fallback is a transcription of the 1703 film.

## Steps 3–7 (2026-12-20)

- Sources: Pufendorf cites Grotius once (§ 37, DIBP III.9.10), his own *De habitu religionis* once (§ 5, its § 51), Cicero's *De oratore* once (§ 39); the rest are the Bible, the Lutheran and Reformed confessions, Jurieu, Calixtus and the theologians, none of them in the collection.
- Reuse (`jfd_shared.py` against *De habitu*, *De officio*, the *Elementorum*, Grotius, Thomasius's *Institutiones*, Cicero, Seneca; `jfd_merge.py`): 53 candidates, every one read by hand; 7 kept (*De habitu* 5, Grotius 1, Cicero 1).
- Divergences (`jfd_div.py`, Grotius and Thomasius): 58 pairs screened, 2 flagged, 1 kept (S.5 × DIBP II.20.44).
- Incoming links: none.
- Glosses: 69 Greek passages (`jbp_gloss.py --ed pufendorf-jus-feciale-1695`).
- English layer and translation flags: wait for the OLL text of *The Divine Feudal Law*.

## Cost

| Step | Agents | Model | Cost |
|---|---|---|---|
| Transcription (pilot and 19 batches) | 20 | Sonnet | $11.43 |
| Second reading | 20 | Opus | $38.63 |
| Divergence screen | 2 | Sonnet | $0.55 |
| Divergence verify | 1 | Opus | $0.23 |
| Glosses | 1 | Sonnet | $0.10 |
| Total | 44 | | $50.94 |

The second reading ran into the usage limit; the 19 batches it stopped were resumed, which read their context again.
