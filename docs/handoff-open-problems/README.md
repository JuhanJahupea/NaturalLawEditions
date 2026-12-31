# Open problems: state on 2026-12-24

The work on `docs/OPEN_PROBLEMS.md` stopped here at the user's request. This folder keeps what the next session needs. The working files of the jobs were in `work/`, which git ignores. A new container does not have them. Each resume note gives the commands that rebuild them from the tools and from archive.org.

- `TRIAGE.md`: the 274 items of OPEN_PROBLEMS (2026-12-23) in classes A–E, and the 35 jobs (J01–J35) with their plans and estimated costs. Item numbers are section.item in the order of the file of 2026-12-23.
- `DECISIONS.md`: the decisions on the class C items, by the user's standing rules.
- `briefs/`: the briefs the builder agents were given. `BRIEF_TEMPLATE.md` has the common part, and `{JOBS}` stands for the job list.
- `RESUME_*.md`: each stopped job's own note, with what is done, what is next, the commands and the reader jobs.
- `CHANGES_LAYERS.md`: the editions that lack a changes layer for their other important editions (decision 7 of `docs/NLEC_PLAN.md`, 2026-12-28), with scans, methods and costs.

## Done and merged

| Job | Edition | Version | PR |
|---|---|---|---|
| Flags | Second reading of single-reading translation flags, 23 editions | various | #108 |
| Links | Barbeyrac-French tables linked to the Latin DJNG | various | #107 |
| Viewer | Heading units shown | — | #106 |
| J06 | Hutcheson, Fable and Burnet letters | 1.1 | #107 |
| 10.4 | Pufendorf, De statu: the 1706 editio posthuma as a layer, Seidler's English | 1.2 | #109 |
| J11 | Kames, Principles of Equity: 480 places and 423 stops read on the films | 1.1 | this PR |
| J03, J10, J29 (scripts) | Kames, Criticism, Law-Tracts, Essays, Sketches: collations of the first editions | 1.1 | this PR |
| J17 (scripts) | Cumberland 1.3, Burlamaqui 1747 1.18 | 1.3, 1.18 | this PR |
| J17 | Cumberland: marks of doubt, Maxwell, flags, citations, divergences (2026-12-28) | 1.4 | #112 |
| J19 | Grotius, De veritate: the marks of doubt read on the lossless images, two rounds (2026-12-28) | 1.1 | #113 |
| J07, J22 | Millar: changes layers of 1779 (Ranks, 179 places) and of 1787/1790 (Historical View, 279 items); all 235 note marks read; Book II opening paragraph made unit II.0.1 (2026-12-28) | 1.1, 1.1 | #113 |
| J05 | Pufendorf DJNG: the 1684 changes layer against Lund 1672 (1,561 items, the 1672 wording at 68 places), the doubts, Kennett's notes, VI.2; *De officio*: each PUF34 row names its earliest witness (2026-12-28) | DJNG 1.3, De officio 1.5 | #114 |
| J16 (scripts) | Heineccius: cross-references linked | 1.3 | this PR |
| J09 | Mackintosh: Vindiciae, Letter, Discourse (the 1800 layer), State of France | 1.1, 1.1, 1.1, 1.0 | #111 |
| 27.1 (step 1) | Hutcheson, System: the 1755 print transcribed and checked (`texts/hutcheson-system-1755/`) | edition unchanged | this PR |
| J13, J33 | Turnbull: the *Observations*' quotation marks read on the film (63 of Moore's left out); the *Principles*' contents heads as 1740 prints them and 5 divergences from Hutcheson (2026-12-31) | 1.1, 1.2 | this PR |
| J28, J36 | Pufendorf, Einleitung: the 1683 and 1684 changes layer (204 items), the Errata of 1682 as a corrections layer (69 items), 20 corrections, 1,242 translation flags (2026-12-30) | 1.1 | #134 |
| J15, changes | Grotius, De iure belli ac pacis: the Greek and the marks of doubt read again (103 left), the 1738 English at Prol.42 and II.20.20, 39 citation rows; the 1631 and 1632 changes layer (1,894 items, 304 in the text) (2026-12-30) | 1.5 | #138 |
| J34 | Pufendorf, Elementorum: the preface read for paragraphs (one paragraph; units kept), every unit screened for divergences from Grotius (34 items) (2026-12-31) | 1.4 | #138 |
| Changes 16 | Millar, Ranks: the readings of 1771 and 1773 joined with those of 1779 in one layer, `changes-1771-1779` (1,798 items) (2026-12-31) | 1.2 | #139 |
| J25, changes 18, 23 | Bellarmine: the doubts supplied from Venice 1599, four misalignments set by hand, two Suárez rows set to possible; changes layers against 1588 (67 items) and Vivès (86 and 142) (2026-12-31) | 1.2, 1.1; Suárez 1.5 | #140 |
| J27 | Thomasius, six essays: 11 words in "I" read as the Fraktur "J"; the *De crimine magiae* Summaria aligned with the English side notes; incoming links screened, 1 row (2026-12-31) | 1.1, 1.1, 1.1, 1.2 | this PR |

## Stopped, with reader rounds prepared

The reader jobs below were written to files in `work/`. In a new container, rebuild them with the commands in the resume note.

| Job | Resume note | Next round |
|---|---|---|
| J03, J10, J29 Kames | `RESUME_kames.md` | 23 agents (19 Opus, 4 Sonnet): third readings, samples, Harris items, long s, copies, misc. The code that applies them is not written. |
| J16 Heineccius | `RESUME_J16.md` | 14 agents (2 Opus, 12 Sonnet), then Opus divergence verifiers. |
| J20 Thomasius | `RESUME_J19J20.md` | 28.2 done (2026-12-28: the 1702 readings noted, marks kept). 28.6: about 4 Opus (crops not made). 28.7 not started. Do not rebuild the English with `en_align_tho.py`. |
| 27.1 System re-base | `texts/hutcheson-system-1755/README.md`, section "Re-base from the 1755 print" | 43 pages lost their outer margin in the first crop: 5 batches (109 pieces) to read again, then the Greek on 8 pages and about 50 suspects. Then the data step reads `texts/`. Hold J14 and J21 until the re-base is done. |
| J09 Mackintosh | `RESUME_J09.md` | Optional: 1 Opus on the foot of p. 37 of the 1800 film (the punctuation of Winch's note 13), with note 19 and the Greek of note 23. |

## Not started

J01, J02, J04, J08, J12, J14, J18, J21, J23, J24, J26, J30–J32, J35 (see `TRIAGE.md`, "Jobs"). J12 was held until the De statu 1706 work was done; it is done now. J14 and J21 wait for the System re-base. J01, J02, J08 and J35 touch many editions and should run alone. The errata of J26 and J28 become corrections layers (`DECISIONS.md`). J18 takes the 1708 translator's notes (22.8).

## Things to know

- **Note lines in archive.org's djvu OCR** are `<LINE x-struct="caption">`. A regex on `<LINE>` drops every footnote line. Fixed in `kames_collate.py`, `mil_collate.py`, `mhv_slipcheck.py`, `mvg_align.py`, `mvg_fr_crops.py` and `mvg_collate.py`. Not fixed in `tob_data.py`, which uses the OCR only to place page breaks, and `mvg_reuse.py`, whose OCR has no caption lines.
- **`catalogue.json`** is written by the converters (`nle.update_catalogue`). Run a converter again before committing when a job renames a reuse table.
- **`tools/link_editions.py`**: run it only with `--to <text>`. On the whole collection it rewrites tables that are not the job's.
- **`tools/check_edition.js`** does not know a variants layer added after the edition's `data.json` was built. For De statu, `work/pufendorf_statu/psi06/check_edition_without_1706.js` takes the layer's marks out first.
- **`work/viewer_headings/test_headings.js`** removes the `h1.ctitle` id from the new page only. Six editions therefore report "page differs" although their pages are identical.
- Agents: `lean-reader` with Claude Sonnet for first readings and Claude Opus for checks.
