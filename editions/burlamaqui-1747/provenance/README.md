# Provenance

Converted by `tools/convert_burlamaqui_1747.py` from `burlamaqui-reuse/`:

| File | Bytes | SHA-256 |
|---|---|---|
| `edition/data.json` | 2213975 | `2a98bbe75f5b1c2e435324e0fca82dc8de51186d774b5af34dffb13f6a0a907e` |
| `step10_elemens1783/matches_step10.json` | 263979 | `440fa605b4c587ca700f006696f8ccde9bba39cd7788343887e6eb6dcbfded6b` |

## Second reading of the translation flags (2026-12-24)

- The flags were read twice, first by Claude Sonnet, then by Claude Opus: 133 flags read, 81 kept, 17 revised, 35 dropped (`tools/transcription/flags_second.py`, `tools/transcription/FLAGS_SECOND_PROMPT.md`; every verdict in `work/flags2/burlamaqui-1747/summary.json`, which git does not track).
- The second reading stands in `layers/english.json` only. `tools/transcription/en_align.py` rebuilds the layer and its description: it writes the layer with no flags and no description. A rebuild would undo the second reading.
