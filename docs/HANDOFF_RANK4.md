# Handoff: rank 4, Pufendorf, *De officio hominis et civis*

Written 2026-12-08, at the end of the session that made ranks 1–3. Rank 4 starts in a new session, so that the main loop starts small.

## Read first

- This file.
- `docs/NLEC_PLAN.md`: The treatment, Decisions, Costs (with the pilot of 2026-12-07), Per book.
- `tools/transcription/README.md`.
- Rank 2 is the nearest model: `editions/burlamaqui-droit-politique-1751/CHANGELOG.md` and the `pdp_*` scripts.

## Working rules

- Work on the branch the session names. Commit, push, open a PR and merge it into main with `gh api` REST: `POST repos/JuhanJahupea/NaturalLawEditions/pulls`, then `PUT .../pulls/<n>/merge`. `gh pr` and other porcelain fail: GraphQL is refused.
- Commit and PR attribution: the lines the session gives.
- A stop hook requires changes to be committed and pushed. `work/` is ignored by git.
- Make the choices yourself. Report only the unsure cases. Answers short, facts only.
- Decisions of 2026-12-02 (plan): the base is debated for each book; natural law first; academic and fair use; nothing already done is done again; no new printings where it can be avoided.
- Rank 5 waits for the user.

## The book

- Pufendorf, *De officio hominis et civis juxta legem naturalem*, Lund 1673. Series no. 8 in `docs/nlec-titles.json`.
- Liberty Fund: *The Whole Duty of Man, According to the Law of Nature*, ed. Ian Hunter and David Saunders (2003). Andrew Tooke's translation (1691) in its fifth edition, 1735. Adds Barbeyrac's two discourses and his commentary on Leibniz's *Jugement*, newly translated by Saunders.
- OLL: https://oll.libertyfund.org/titles/tooke-the-whole-duty-of-man-according-to-the-law-of-nature-1673-2003

## What the collection holds

- `texts/pufendorf-devoirs-barbeyrac-1756` (DEV56): Barbeyrac's French, *Les devoirs de l'homme et du citoyen*, Amsterdam and Leipzig 1756, 958 scans in 2 vols. It has Barbeyrac's notes, Leibniz's *Jugement* with Barbeyrac's *Réflexions*, and the two *Discours*. The *Devoirs* has 475 §§ in 36 chapters: Liv. I 248, Liv. II 227.
- Reuse tables that point to DEV56: `reuse/burlamaqui-1747__…`, `reuse/vattel-essai-1747__…`, `reuse/burlamaqui-droit-politique-1751__…`. Skeleton map: `skeleton/burlamaqui-1747__pufendorf-devoirs-barbeyrac-1756.json`.
- Main sources of *De officio*, in Barbeyrac's French: `texts/pufendorf-barbeyrac-1734` (PUF34, *Le droit de la nature et des gens*) and `texts/grotius-barbeyrac-1724` (GRO24). The Latin *De jure naturae et gentium* is not held. Hobbes's *De cive* is not held.

## Step 0: the base (open)

- The plan proposes Lund 1673. The collection holds no Latin text of *De officio*.
- Decision 1 asks for the most authoritative and complete text. Decision 5 says no new printing where it can be avoided.
- With a Latin base, Barbeyrac's *Devoirs* is a full French translation, § by §. It can serve as the working French the plan asks for Latin titles. It also bridges to PUF34 and GRO24: Barbeyrac's French on both sides, where shared wording works (rank 2 found 1,330 rows that way).
- With the 1756 French as base, nothing is transcribed. The text is then Barbeyrac's translation, not Pufendorf's.
- Write the debate in `editions/<id>/provenance/PLAN.md` (the checklist in the plan's "Per book"). Choose. Report the choice in one line.

## `work/` is not in git

A new container has no `work/` (1.2 GB in this one). Rebuild only what rank 4 needs:
- Source corpora: `python3 tools/transcription/import_tr.py pufendorf-devoirs-barbeyrac-1756 DEV56T1 DEV56T2` writes the page files to `work/tr`; then `python3 tools/transcription/corpus.py DEV56` → `work/corpus/DEV56.json`. The same for PUF34 (`pufendorf-barbeyrac-1734`) and GRO24 (`grotius-barbeyrac-1724`). Tested on DEV56 2026-12-08: the rebuilt corpus is identical to this container's.
- Scans: an archive.org PDF through `render2.py`; MDZ through `mdz_img.py <bsb id> <first> <last> <out dir>`.
- English: Liberty Fund's PDF of the volume. OLL turns away automated requests. The PDFs on `https://oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/<title id>/<file>.pdf` worked (rank 2: `titles/1717/1347_LFeBk.pdf`). The title id is on the OLL page.
- Python packages: PyMuPDF, NLTK.

## Cost rules

From the pilot of 2026-12-07 (`docs/NLEC_PLAN.md`) and a measurement of 2026-12-08.

- Agent type `lean-reader` (`.claude/agents/lean-reader.md`): Read and Write only, Haiku by default; pass `model` sonnet or opus. Its fixed prompt is 3,853 tokens. The general-purpose agent's is 69,000. The same Haiku screen batch cost $0.016 with it and $0.028 without.
- `lean-reader` has no Bash. Transcription crops (`mdz_crop.py`, `crop2.py`) need the general-purpose agent, or a second agent file with Bash. Agent files load at session start.
- Input: one plain-text file per batch (`tools/transcription/lean_render.py` is the rank 2 version; it reads `work/pdp_reuse/segments.json`). Output: one Write. Three or four batches per agent. Prompts: `LEAN_*_PROMPT.md`, with Burlamaqui's names replaced.
- Models: Sonnet for transcription, judges, divergence screen, translation flags and the reuse check (22 of 25 verdicts as Opus, at less than a third of the cost). Opus for the divergence verify and a second reading of sampled pages. Not Haiku for judges or screens (pilot: 7 of 19 kept rows, 4 of 9 kept divergences).
- Send a wave's agents in one message, foreground: the main loop wakes once. General-purpose agents started together each write the 69,000 tokens; start one first and the rest read it from the cache.
- Keep the main loop small: read agent outputs through scripts, not whole files.
- Measure each step: `python3 tools/agent_cost.py '<regex on agent descriptions>' --since <date>`. Record the steps in the plan's Costs section.
- Estimate before the pilot: about 10M agent tokens. With these rules: about $30–40 in API prices.

## Rank 2 scripts as templates

| Step | Rank 2 | Rank 4 |
|---|---|---|
| 1. Transcription | `TRANSCRIBE_PROMPT_PDP51.md`, `TRANSCRIBE_PROMPT_DEVOIRS.md`; `qc_pdp.py --export` | A Latin prompt; QC against archive.org's OCR (`qc_shingle.py`) where an item has one |
| 2. Units, gold set | `pdp_data.py`; Korkman's notes as gold (`en_extract_pdp.py` keeps the editor's notes apart) | Units by Liv., ch., § as DEV56's loci; Hunter and Saunders's notes as gold |
| 4. Reuse | `pdp_shared.py` (step S), `pdp_cand.py`, judges, `pdp_merge.py check` and `write` | Shared wording through DEV56 against PUF34 and GRO24; lean judges and a Sonnet check |
| 5. Divergences | `pdp_div.py screen` and `verify` | Lean screen (Sonnet), verify (Opus) |
| 6. Incoming links | `link_editions.py` | The three tables that point to DEV56 |
| 7. Build | `convert_burlamaqui_droit_politique_1751.py`; `en_extract_pdp.py`, `en_align_pdp.py`, `en_flags.py`, `pdp_english_layer.py`; `catalogue.json`; `tools/check_all.sh`; CHANGELOG; README rows | The same. The generic builder of plan item "Before the first book" 1 is still to write |
