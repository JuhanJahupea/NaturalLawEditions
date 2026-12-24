# Provenance

Converted by `tools/convert_burlamaqui_droit_politique_1751.py` from `texts/burlamaqui-droit-politique-1751/PDP51T1.json and PDP51T2.json via tools/transcription/pdp_data.py`:

| File | Bytes | SHA-256 |
|---|---|---|
| `data.json` | 867555 | `95d2ce3fcb80c6de58e4d617476a4050d8371ef45d271f74d4f45883f1ed552b` |

## Second reading of the translation flags (2026-12-24)

- The flags were read twice, first by Claude Sonnet, then by Claude Opus: 243 flags read, 143 kept, 39 revised, 61 dropped (`tools/transcription/flags_second.py`, `tools/transcription/FLAGS_SECOND_PROMPT.md`; every verdict in `work/flags2/burlamaqui-droit-politique-1751/summary.json`, which git does not track).
- The second reading stands in `layers/english.json` only. `tools/transcription/en_align_pdp.py` with `tools/transcription/pdp_english_layer.py` rebuilds the layer and its description: it keeps the flags of a unit whose alignment does not change but writes its own description, without the sentence on the second reading. A rebuild would undo the second reading.
