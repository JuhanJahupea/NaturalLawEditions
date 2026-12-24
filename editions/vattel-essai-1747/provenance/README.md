# Provenance

Converted by `tools/convert_vattel_essai_1747.py` from `texts/vattel-loisir-1747/LOI47.json and texts/vattel-amusemens-1765/AMU65.json via tools/transcription/essai_data.py`:

| File | Bytes | SHA-256 |
|---|---|---|
| `data.json` | 160898 | `9e79e05b6e32af929f83235518da424dd20166729eb9a02edbba3c70a846132b` |

## Second reading of the translation flags (2026-12-24)

- A second Claude Opus reader read each flag again: 326 flags read, 271 kept, 33 revised, 22 dropped (`tools/transcription/flags_second.py`, `tools/transcription/FLAGS_SECOND_PROMPT.md`; every verdict in `work/flags2/vattel-essai-1747/summary.json`, which git does not track).
- The second reading stands in `layers/english.json` only. `tools/transcription/en_align_essai.py` rebuilds the layer and its description: it writes the layer with no flags and no description. A rebuild would undo the second reading.
