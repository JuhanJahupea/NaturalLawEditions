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

## Units (to settle at step 2)

- `Tit`, `Ded.n`, `Epit`, `1` … `54` (the §§), `App.n` (the appendix, by paragraph, or by the § of Houtuyn it answers).

## Sources (step 3)

Pufendorf's own *De officio* (1673) and *De jure naturae et gentium* (through Barbeyrac's French, PUF34); Grotius, *De iure belli ac pacis* (1646) and *De imperio summarum potestatum circa sacra* (not in the collection); Hobbes; Houtuyn's *Politica contracta generalis* (1681; not in the collection); the Bible. Thomasius, *Institutiones* (1688), is later: a link the other way.

## Checklist

- [x] 0. Witness: base text, scans, English text, scope
- [x] 1. Transcription (Claude Sonnet, `lean-reader`, `TRANSCRIBE_PROMPT_HAB87.md`): 239 scans in a pilot and 12 batches. QC (`qc_hab87.py`, OCR shingles); second reading of every page (Claude Opus, `CHECK_PROMPT_HAB87.md`, 20 batches, 903 corrections). `texts/pufendorf-de-habitu-1687/` (README there).
- [x] 1b. The English gaps (262 illegible, 9 foreign) read from the 1698 scans (`habitu_gaps.py`; Claude Sonnet, 19 batches): 268 read, 61 of them not sure; 2 empty in the print; 1 unread (G73). `texts/pufendorf-de-habitu-1687/crull_gaps.json`.
- [x] 2. Units: `Tit`, `Ded`, `Epit`, `S.0` (the opening, unnumbered), `S.1` … `S.54` (no `S.36`), `App.0` … `App.9` (the appendix by paragraph, `hab87_data.py`). 67 units; edition 1.0. English layer (`en_align_habitu.py`): Crull's contents with the Epitome, his §§ with the §§, his 11 appendix paragraphs with the 10 units (his 7th holds App.5 and App.6); 65 units, 1,020 English sentences, 219 side notes.
- [ ] 3. Sources
- [ ] 4. Reuse passes
- [ ] 5. Divergences
- [ ] 6. Incoming links
- [ ] 7. Build; glosses; checks; changelog
- [ ] Cost
