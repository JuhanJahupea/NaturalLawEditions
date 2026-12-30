# Provenance

Converted by `tools/convert_vattel_essai_1747.py` from `texts/vattel-loisir-1747/LOI47.json and texts/vattel-amusemens-1765/AMU65.json via tools/transcription/essai_data.py`:

| File | Bytes | SHA-256 |
|---|---|---|
| `data.json` | 171416 | `3b6756a122357b0c5220b8d36a205f75571c527c0709a3c882c2b6c32830eba4` |

## Second reading of the translation flags (2026-12-24)

- A second Claude Opus reader read each flag again: 326 flags read, 271 kept, 33 revised, 22 dropped (`tools/transcription/flags_second.py`, `tools/transcription/FLAGS_SECOND_PROMPT.md`; every verdict in `work/flags2/vattel-essai-1747/summary.json`, which git does not track).
- The second reading stands in `layers/english.json` only. `tools/transcription/en_align_essai.py` rebuilds the layer and its description: it writes the layer with no flags and no description. A rebuild would undo the second reading.

## The 1863 reprint (2026-12-30)

- `layers/changes-1863.json`: the differences of Pradier-Fodéré's reprint (Paris: Guillaumin, 1863, t. I, pp. 1–46) from the 1747 text. Liberty Fund's English translates the 1863 text.
- Built by `tools/transcription/essai_1863.py` (streams, collate, judge, batches, write) from the djvu OCR of three archive.org scans (ledroitdesgenso01fodgoog, bub_gb_hz4YI9IV6_QC, bub_gb_2iie98wAuX0C). The places the OCRs leave in doubt were read on crops by Claude Sonnet and a sample by Claude Opus (prompts `tools/transcription/READ_PROMPT_E63.md`, `tools/transcription/PAGES_PROMPT_E63.md`). The downloads, crops and readings are in `work/essai1863/`, which git does not track.
- `tools/transcription/essai_data.py` writes the marks of the layer into data.json (`essai_1863.mark`); this converter reads them back and checks them against the layer. See `PLAN.md`.
