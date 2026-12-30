# Plan: turnbull-miracles-1739

This edition is one of eight made from Liberty Fund's *Education for Life* (George Turnbull, ed. M. A. Stewart and Paul Wood, 2014; Online Library of Liberty title 2830). The plan for all eight, with the choice of the shape, the base, the witnesses, the QC, the reuse verdict, the batches for the readers, the slips of the XML and the glosses, is `editions/turnbull-correspondence-1718/provenance/PLAN.md`.

Scripts: `tools/transcription/tel_common.py`, `tel_data.py`, `tel_qc.py`, `tel_edition.py`, `tel_reuse.py`, `tel_slips.py`, `tel_gloss.py` and `tools/convert_turnbull_life.py`.

## The changes layer (1.1)

`changes-1731-1732`: the readings of London 1731 and London 1732 (TRIAGE J31; `docs/handoff-open-problems/CHANGES_LAYERS.md`, job 6). The method, the readers and the counts are in `CHANGELOG.md` (1.1) and in the head of `tools/transcription/mir_changes.py`. The script is the source of truth.

Build order: `tel_data.py` → `tel_qc.py`, `tel_slips.py` (they read data.json without the marks) → `mir_changes.py tess`, `sheets`, `cands`, `batch` → the readers' jobs files (`work/open_problems/readers/mir_round1.json`, `mir_opus1.json`) → `mir_changes.py round2` (the check batch, read in the building session) → `mir_changes.py write` → `tel_edition.py turnbull-miracles-1739` → `tools/convert_turnbull_life.py turnbull-miracles-1739`.

`write` reads the readings in `work/turnbull_life/changes/readers/out/` and writes the layer and its marks in `work/turnbull_life/mir/data.json`. Run it again after every `tel_data.py`: the converter stops if the marks are missing. Do not rerun `cands` or `batch` lightly: the classes of a few groups depend on the collection's vocabulary (`mil_collate.vocabulary`), and the batches are keyed to the groups.
