# Plan: Pufendorf, *De habitu religionis christianae ad vitam civilem* (Bremen 1687)

Rank 16 of `docs/NLEC_PLAN.md`, series no. 4. Edition id `pufendorf-de-habitu-1687`. Siglum of the transcription: HAB87.

## Step 0: the base (2026-12-19)

Choice: the first edition, Bremen 1687 (Anthonius Guntherus Schwerdfeger), 12mo, pp. [32] + 224, with the *Animadversiones* on Adriaan Houtuyn's *Politica contracta generalis* as an appendix (pp. 196–224).

Options:

1. Bremen 1687. The original, printed in Pufendorf's lifetime. A scan exists. It must be transcribed: about 238 pages.
2. A later Latin printing (Bremen 1701 and after). No sign that Pufendorf revised the text; he died in 1694. Not chosen.
3. Crull's English of 1698. Liberty Fund prints it (Zurbuchen 2002), "text unmodified apart from silent correction of printer's errors". It becomes the English layer, not the base.

## Witness

- Copy: Biblioteca Nazionale Centrale di Roma, Google scan, archive.org [bub_gb_K5UKOICcYckC](https://archive.org/details/bub_gb_K5UKOICcYckC), 254 PDF pages. Its OCR is poor (Google's ABBYY on a grey scan); it serves only the shingle check.
- Scans: 5 title; 7–20 dedication to Frederick William, Elector of Brandenburg (signed Stockholm, 1 September 1687); 21–24 *Epitome*, the list of the 54 §§ (pp. 1–4); 25–215 the text (pp. 5–195); 216–244 the appendix (pp. 196–224). Page = scan − 20 from 21 to 244. 1–4, 6 and 245: covers and blanks.
- Google shot the last sheet twice: scans 246–254 repeat pp. 216–224 (scans 236–244). They are not transcribed; they are the check copy for those pages.
- Side notes in the outer margin: the § summaries, as in the *Epitome*, and some references.

## English

- Liberty Fund 2002: *Of the Nature and Qualification of Religion in Reference to Civil Society*, tr. Jodocus Crull (London 1698), ed. Simone Zurbuchen. Zurbuchen's introduction and notes stay out.
- Text of the layer: the EEBO-TCP keyed text of Crull 1698, TCP A56257 (keyed 2010, CC0), `texts/pufendorf-de-habitu-1687/A56257.xml`, from github.com/textcreationpartnership/A56257. It has the dedication to Lord Craven (Crull's own), the contents, §§ 1–54 and the appendix. It marks 262 illegible spots and 9 foreign words. They are to be read from a scan of the 1698 print: archive.org [natureandqualif00crulgoog](https://archive.org/details/natureandqualif00crulgoog) (Google, 206 images) or [bim_early-english-books-1641-1700_of-the-nature-and-qualif_pufendorf-samuel_1698](https://archive.org/details/bim_early-english-books-1641-1700_of-the-nature-and-qualif_pufendorf-samuel_1698) (EEBO microfilm, 203 images).
- TCP has no § 36: the section headed 35 holds two §§ (15,610 characters). The 1687 print has no "§. 36." either: § 35 runs on to § 37, and only the Epitome and a side note on p. 112 mark § 36. Crull followed his copy. No unit 36.

## Scope

The treatise and the appendix: the 1687 print and Crull's 1698 English both have the appendix. Whether Liberty Fund prints it is not confirmed (OLL turns away automated requests).

## Units

- `Tit`, `Ded` (the dedication, one unit), `Epit`, `S.0` (the opening before § 1, unnumbered), `S.1` … `S.54` (no `S.36`), `App.0` … `App.9` (the appendix, by paragraph; `APP_CUTS` in `hab87_data.py`).

## Sources (step 3)

Pufendorf's own *De officio* (1673) and *De jure naturae et gentium* (through Barbeyrac's French, PUF34); Grotius, *De iure belli ac pacis* (1646) and *De imperio summarum potestatum circa sacra* (not in the collection); Hobbes; Houtuyn's *Politica contracta generalis* (1681; not in the collection); the Bible. Thomasius, *Institutiones* (1688), is later: a link the other way.

What the text names: the Bible on almost every page (side notes and text, Matthew 46 times); Houtuyn (App.0, and "Hutinus" in the appendix); Hobbes once (App.9, "primus commentus est Thomas Hobbes"); Tertullian once (S.31, "Tres faciunt Ecclesiam"); Tacitus once (S.35, a paraphrase of *Agricola* 2); Cicero, Plato, Aristotle and Zeno as names only (S.33, S.53, App.8). Pufendorf names neither Grotius nor his own earlier books. The collection holds none of the named texts except Cicero, whom he names but does not quote.

## Checklist

- [x] 0. Witness: base text, scans, English text, scope
- [x] 1. Transcription (Claude Sonnet, `lean-reader`, `TRANSCRIBE_PROMPT_HAB87.md`): 239 scans in a pilot and 12 batches. QC (`qc_hab87.py`, OCR shingles); second reading of every page (Claude Opus, `CHECK_PROMPT_HAB87.md`, 20 batches, 903 corrections). `texts/pufendorf-de-habitu-1687/` (README there).
- [x] 1b. The English gaps (262 illegible, 9 foreign) read from the 1698 scans (`habitu_gaps.py`; Claude Sonnet, 19 batches): 268 read, 61 of them not sure; 2 empty in the print; 1 unread (G73). `texts/pufendorf-de-habitu-1687/crull_gaps.json`.
- [x] 2. Units: `Tit`, `Ded`, `Epit`, `S.0` (the opening, unnumbered), `S.1` … `S.54` (no `S.36`), `App.0` … `App.9` (the appendix by paragraph, `hab87_data.py`). 67 units; edition 1.0. English layer (`en_align_habitu.py`): Crull's contents with the Epitome, his §§ with the §§, his 11 appendix paragraphs with the 10 units (his 7th holds App.5 and App.6); 65 units, 1,020 English sentences, 219 side notes.
- [x] 3. Sources: see "Sources" above. The text names the Bible, Houtuyn, Hobbes, Tertullian and Tacitus; no gold set of mentions of texts the collection holds (Cicero is named once, as a model of Latin, App.8).
- [x] 4. Reuse: against JBP46, ELE72, OFF73, Cicero, Seneca and THO88 (a later text) (`tools/transcription/hab_shared.py`). 17 runs of four words, all stock phrases ("à summo imperio civili", "magis obedire quam hominibus") or the dedication's formula; none kept, no pass files. Judged by hand.
- [x] 5. Divergences (`tools/transcription/hab_div.py`): 58 pairs on 37 units, chosen by vocabulary (at most 2 a unit, 3 a source section) and from Grotius II.20.44–51; Claude Sonnet flagged 2, Claude Opus kept 1 (S.49 × JBP II.20.50).
- [x] 6. Incoming links. None: no table of the collection has *De habitu* as its source; Thomasius 1688 shares no wording with it beyond stock phrases.
- [x] 7. Build 1.0; glosses (17, `jbp_gloss.py --ed pufendorf-de-habitu-1687`); translation flags (64, `en_flags.py`, `TRANSLATE_CHECK_PROMPT_HAB.md`); checks (`node tools/check_edition.js`, `node tools/check_links.js`); changelog.
- [x] Cost: agent calls and tokens per step (below). Spent $34.87.

## Costs

| Step | Agents | Model | Cost |
|---|---|---|---|
| 1. Transcription (pilot and 12 batches) | 13 | Sonnet | $7.28 |
| 1. Second reading (20 batches) | 20 | Opus | $19.98 |
| 1b. Crull gaps, first run (discarded: crops cut the side notes, readers guessed) | 10 | Sonnet | $1.67 |
| 1b. Crull gaps (19 batches) | 19 | Sonnet | $4.02 |
| 5. Divergence screen (5 batches) | 2 | Sonnet | $0.51 |
| 5. Divergence verify (1 batch) | 1 | Opus | $0.22 |
| 7. Glosses | 1 | Sonnet | $0.04 |
| 7. Translation flags (11 batches) | 4 | Sonnet | $1.15 |
| Total | 70 | | $34.87 |

## Second reading of the translation flags (2026-12-24)

- The flags were read twice, first by Claude Sonnet, then by Claude Opus: 64 flags read, 34 kept, 19 revised, 11 dropped (`tools/transcription/flags_second.py`, `tools/transcription/FLAGS_SECOND_PROMPT.md`; every verdict in `work/flags2/pufendorf-de-habitu-1687/summary.json`, which git does not track).
- The second reading stands in `layers/english.json` only. `tools/transcription/en_align_habitu.py` rebuilds the layer and its description: it keeps the flags of a unit whose alignment does not change but writes its own description, without the sentence on the second reading. A rebuild would undo the second reading.
