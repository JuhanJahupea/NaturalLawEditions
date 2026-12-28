# J05 resume note (2026-12-28, finished)

J05: DJNG (pufendorf-de-jure-naturae-1688). Items 1.1, 1.3, 1.4, 1.5, 1.6, 1.10, 35.2, and the two English-layer items (VI.2 order; Barbeyrac's other reorderings). The first stop (2026-12-24) was committed in 5d5f062 (tools only).

J05 is finished. Nothing waits for a reader. The job's report lists the replacement lines for docs/OPEN_PROBLEMS.md and docs/NLEC_PLAN.md.

## Versions

- pufendorf-de-jure-naturae-1688 1.3: the 1684 changes layer (`layers/additions-1684.json`, 1,561 items), the DOUBTS readings, the English layer (VI.2 re-pair, note calls, the remap of I.3.11, IV.8.11, V.4.7). CHANGELOG and provenance/PLAN.md ("Version 1.3").
- pufendorf-de-officio-1673 1.5: `earliest` on the PUF34 rows (Pufendorf 1672 684, not found 2, none 78, no Latin § 11). CHANGELOG and provenance/PLAN.md.

## Rebuild order (DJNG)

1. `python3 -I tools/transcription/djn_data.py work/djng/data.json` (writes data.json without the layer marks)
2. `python3 -I tools/transcription/djn_1672.py relayer --write` (the layer, and its marks in data.json)
3. `python3 -I tools/transcription/djn_edition.py`
4. `python3 tools/convert_pufendorf_de_jure_naturae_1688.py work/djng/data.json` (checks the marks against the layer)
5. If the text changed: `djn_remap.py` (pass rows), `djn_gloss.py merge work/djng/gloss 2026-12-23`, `djn_fr_remap.py` (English spans).

De officio: `python3 -I tools/transcription/off_earliest.py`, the converter, then `tools/link_editions.py --to pufendorf-barbeyrac-1734` and `--to grotius-barbeyrac-1724`. The second linker run also touches three other editions' tables (Bayle, Hutcheson, Vattel); they were put back as they were.

## Checks (2026-12-28, own server on port 8731)

- `check_links.js`: OK, 220 tables, 20,107 rows, 8,613 link targets.
- `check_edition.js pufendorf-de-jure-naturae-1688 work/djng/data.json`: OK, 1,091 units.
- `check_edition.js pufendorf-de-officio-1673 work/off73_data.json`: OK, 479 units.

## Left open

- 15 marks of doubt in DJNG: the 1688 print does not show the figure (readings of 1672 and 1706 in PLAN.md).
- The 1684 layer: untuned error 12%. Not compared: single-word rewordings, 768 places with Greek, 115 at chapter headings, the 1672 summaries. V0023-V0027 (II.4.3, II.4.16) not seen.
- 72 De officio rows could not be placed in their Latin §; they have no `earliest`.
- `tools/source_dating.py` (shared) still says the De officio rows do not tell the 1684 additions apart (replacement text in the report).
- Frankfurt 1694 (1.2): no scan reachable.
