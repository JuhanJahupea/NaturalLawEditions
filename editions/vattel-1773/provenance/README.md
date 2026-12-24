# Provenance

Converted by `tools/convert_vattel_1773.py` from `vattel-reuse/edition_data/`:

| File | Bytes | SHA-256 |
|---|---|---|
| `data.json` | 7539241 | `3c569c8406f204041fdee537a30237b9600ea297b100b562435d2ff0a7e6875f` |
| `en_sections.json` | 3174217 | `9d04494f33d0201cdacb0be8f3ad1f975c858137386173ca69bb7d90a0e061b8` |
| `align.json` | 92540 | `9c2382bba93a7674dbde3760c72fb6ae648c8f40ece2a36a691949d9efad5ca8` |
| `flags.json` | 77090 | `751fcd38f41920016c40e9066759d8f78ffa34568ef89f004177aad99fcf7b2c` |
| `para_final.json` | 4790 | `df503ffb7a2e9ef83b0f5baed9ebff8a3e75f19d75283b34f43038e22e26580e` |

`para_final.json` lists the paragraph starts inside a § confirmed on the scans: 381 breaks on 290 pages, keyed by `<volume>:<scan>` with transcription line indices. `text.json` carries the breaks as `para` offsets.

## Second reading of the translation flags (2026-12-24)

- The flags were read twice, first by a machine reader the edition does not name, then by Claude Opus: 278 flags read, 124 kept, 36 revised, 118 dropped (`tools/transcription/flags_second.py`, `tools/transcription/FLAGS_SECOND_PROMPT.md`; every verdict in `work/flags2/vattel-1773/summary.json`, which git does not track).
- The second reading stands in `layers/english.json` only. `tools/convert_vattel_1773.py` rebuilds the layer and its description: it takes the flags again from `edition_data/flags.json` of the working edition, outside this repository, and writes its own description. A rebuild would undo the second reading.
