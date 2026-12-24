# Provenance

Converted by `tools/convert_wolff_jus_gentium_1749.py` from `texts/wolff-jus-gentium-1749/JG.json and WJG_praef_prol.json via tools/transcription/jg_data.py`:

| File | Bytes | SHA-256 |
|---|---|---|
| `data.json` | 1969475 | `b57bc312e9b3edb4e2df62e450ede820c28a31a3eed9cf022513ddf22878dec7` |

## Second reading of the translation flags (2026-12-24)

- The flags were read twice, first by Claude Sonnet, then by Claude Opus: 461 flags read, 303 kept, 89 revised, 69 dropped (`tools/transcription/flags_second.py`, `tools/transcription/FLAGS_SECOND_PROMPT.md`; every verdict in `work/flags2/wolff-jus-gentium-1749/summary.json`, which git does not track).
- The second reading stands in `layers/english.json` only. `tools/transcription/en_align_jg.py` rebuilds the layer and its description: it writes the layer with no flags and no description. A rebuild would undo the second reading.
