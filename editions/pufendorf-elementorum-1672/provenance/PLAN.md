# Plan: Pufendorf, *Elementorum jurisprudentiae universalis libri II* (Cambridge 1672)

Rank 10 of `docs/NLEC_PLAN.md`, series no. 31. Edition id `pufendorf-elementorum-1672`. Text id and siglum of the transcription: `pufendorf-elementorum-1672`, ELE72.

## Step 0: the base

Choice: Cambridge 1672 ("Unà cum appendice De sphaera morali, & indicibus. Editio novissima & emendatissima"; Cantabrigiae, ex officina Joann. Hayes, Celeberrimae Academiae Typographi, impensis Joann. Creed, Bibliopolae Cantab.), octavo.

Seven Latin editions appeared in Pufendorf's lifetime: The Hague 1660, Jena 1660, Zwickau 1668, Jena 1669, Cambridge 1672, Frankfurt and Jena 1680, Frankfurt 1694 (Liberty Fund's description of Behme's edition).

Options:

1. The Hague 1660 (Adriaan Vlacq), the first edition. Not chosen. It lacks the appendix on the moral sphere and the indexes. Scan: MDZ `bsb10565726` (BSB J.rom.c. 237#Beibd.1, 396 images). Kept as the copy for a later collation.
2. Jena 1669, "denuo ad exemplar Hagae-Comitense impressi, appendice De sphaera morali aucti, indicibusque locupletati". Not chosen: Cambridge 1672 reprints it with the same additions, and the Getty copy (archive.org `samuelispufendor00pufe_0`, 586 images) has tight margins.
3. Cambridge 1672. Chosen. The text with the appendix and the indexes. The Carnegie *Classics of International Law* (1931) reproduced it in facsimile with Wehberg's introduction, and Oldfather's English translates it. Liberty Fund's edition (Behme, 2009) prints Oldfather's English. It is the text modern scholarship cites.

Who wrote the appendix on the moral sphere is not settled here. The preface names Erhard Weigel, professor of mathematics at Jena, as Pufendorf's friend.

## Witness

- Copy: University of California, Berkeley (Robbins Collection), archive.org [samuelispufendor00pufe](https://archive.org/details/samuelispufendor00pufe), 402 PDF pages, colour, clear type. The archive.org OCR (410 images) includes two duplicate leaves the PDF leaves out; scan numbers here are PDF pages.
- Scans: 5 title; 7–10 dedication to Karl Ludwig, Elector Palatine; 11–16 preface "Praefatio"; 17–20 "Index definitionum, axiomatum et observationum"; 21 Liber I (p. 1) to 262 (p. 242); 263 Liber II (p. 243) to 370 (p. 350); 371–396 "Index rerum".
- Book I: Definitions I–XXI, each with a two-column summary of its §§. Definition XVIII (pp. 210–226) holds the moral sphere, with a woodcut on p. 212 (scan 232). The "Appendix ad Def. XVIII. in qua explicatur Sphaera moralis" follows it (pp. 226–229, scans 246–249), without §§.
- Book II: Axioms I–II and Observations I–V, each with a summary and §§.
- Left out: the "Index rerum" (scans 371–396), blank leaves and endpapers.
- Check copy: the British Library copy of Cambridge 1672 on microfilm (Early English Books), archive.org [bim_early-english-books-1641-1700_elementorum-jurisprudent_pufendorf-samuel_1672](https://archive.org/details/bim_early-english-books-1641-1700_elementorum-jurisprudent_pufendorf-samuel_1672), 395 images, siglum ELE72E. Used for its OCR in the QC.

## English

- Liberty Fund 2009: *Two Books of the Elements of Universal Jurisprudence*, Oldfather's English (1931), edited by Thomas Behme. It translates the 1672 text. The OLL text is to be supplied; OLL refuses automated requests (HTTP 403).
- The editor's introduction and notes stay out of the layers.

## Sources the collection holds

- Grotius, *De jure belli ac pacis* 1646 (JBP46) and Barbeyrac's French (GRO24). Pufendorf names Grotius in the preface and often in the text.
- Cicero, Seneca, the Digest (the Latin Library texts).
- Later works by Pufendorf: *De officio* 1673 (OFF73) and *De jure naturae et gentium* in Barbeyrac's French (PUF34). Both are later than the *Elementorum*: a table against them shows where Pufendorf reuses the *Elementorum*, not a source of it.
- Not in the collection: Hobbes, *De cive* and *Leviathan*; Weigel; Aristotle.

## Checklist

- [x] 0. Witness: Cambridge 1672, Berkeley copy; check copy the EEBO microfilm of Cambridge 1672.
- [x] 1. Transcription (Claude Sonnet, `lean-reader`): ELE72 scans 5, 7–370. QC against the OCR of both copies; second reading (Claude Opus) of every page. `texts/pufendorf-elementorum-1672/` (README there).
- [x] 2. Units: dedication, preface by page (the readers marked no paragraphs), Definitions I–XXI by §, the appendix, Axioms I–II and Observations I–V by §; the index of definitions left out (it repeats the statements). Edition 1.0, 353 units.
- [ ] 3. Sources: from Pufendorf's citations (Grotius, Hobbes, Roman law, classical authors).
- [ ] 4. Reuse: against JBP46, Cicero, Seneca, the Digest; OFF73 as a later text.
- [ ] 5. Divergences: Grotius.
- [ ] 6. Incoming links.
- [ ] 7. Build; English layer and flags; glosses; catalogue; checks; changelog.
- [ ] Cost: agent calls and tokens per step. Budget about $50.

## Step 1: the transcription

- 365 pages, about 105,000 words. A Sonnet pilot (scans 21–32) and 30 batches of about 12 scans.
- The first readers' slips: the catchword copied into the body (255 pages), a space before a comma (363), modern spelling, round s for long s, stray markers. `tools/transcription/fix_ele72.py` deletes the first two; the second reading caught the rest.
- Second reading of every page by Claude Opus (`CHECK_PROMPT_ELE72.md`): 575 corrections. The OCR check alone was not enough: the OCR of both copies is poor (3.7% of words in neither), so it could not single out the worst pages.
- 13 marks of doubt, all type that did not ink: supplied from the sense in braces, read on the image; the British Library copy has the same gaps.
- Two misprinted § numbers in Observation IV (§ 14 as "4", § 35 as "39"); the markers follow the sequence.

## Costs

| Step | Agents | Model | Cost |
|---|---|---|---|
| 1. Transcription (pilot and 30 batches) | 31 | Sonnet | $11.09 |
| 1. Second reading (pilot and 30 batches) | 31 | Opus | $28.52 |
| Total so far | 62 | | $39.61 |

