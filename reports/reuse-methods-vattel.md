# Six instruments for text reuse: Vattel, *Droit des gens* II.12–17

*Experiment report, 2026-12-16, on edition vattel-1773 1.19. Points 2, 3, 4, 7 and 8 and changes 1–5 updated after four follow-up readings (editions 1.21–1.24). Code in `tools/reuse_methods/`. Run data in `work/rm/` and `work/rm2/`, not in the repository.*

**Test bed.** 171 §§ of Vattel (1773 text, Book II, ch. 12–17, 223,000 characters) against five sources in full: Barbeyrac's Pufendorf (1734) and Grotius (1724) with notes, Burlamaqui's *Principes du droit politique* (1751) and *du droit naturel* (1747), Wolff's *Jus gentium* (1749, Latin). 13,584 source segments. The reference (R) is the project's 1,292 accepted reuse rows for these §§, read by LLM readers: 744 pairs of Vattel § and source locus.

**Test.** Hasok Chang's test for an instrument with no standard above it: measure with instruments built on different principles and see where they agree. Where they disagree, a blind reader decided. The reader was a Sonnet agent that did not know which instrument found a pair, or whether R had it.

| Instrument | Principle | Pairs | In R | R found, French / Latin | Time |
|---|---|---|---|---|---|
| S, project step S | rare shared 5-word runs, aligned | 66 | 41 | 8.5% / 0% | 10 s |
| T, TF-IDF | weighted shared vocabulary | 270 | 100 | 20.6% / 0% | 6 s |
| B, BLAST, ungapped | letters coded as protein, local alignment | 68 | 31 | 6.4% / 0% | 14 s |
| P, passim, default | 25-character seeds, alignment | 28 | 25 | 5.2% / 0% | 33 s |
| Ps, passim, sensitive | the same, looser | 173 | 61 | 12.6% / 0% | 42 s |
| E, LaBSE, cosine ≥ 0.75 | multilingual sentence meaning | 96 | 40 | 8.0% / 0.4% | 38 min |

All six together find 138 of R's 744 pairs (18.5%).

## Results

1. **The instruments agree only on verbatim reuse.** Of R's 26 verbatim pairs, each string instrument finds 13 to 17. The 6 that none finds at R's locus are four Latin quotations and a Digest reference in Barbeyrac's notes to Grotius, and a chapter title. Of R's 272 loose paraphrases, S, B and P find 0 or 1 and T finds 29. Of R's 26 translations, none finds any.

2. **The more instruments find a pair, the likelier R has it.** R has 18% of the pairs found by one instrument (79 of 436), 64% of those found by two (23 of 36), 79% by three, 83% by four and all 15 found by five. Of the two pairs found by four instruments and absent from R, one ties II.193 to Burlamaqui, whose text there shares a source with Vattel (point 4). The other is a quotation that runs into the next § of Grotius. Over the whole book the tables hold 61% of the pairs found by two detectors, 72% by three and 94% by four or more.

3. **One instrument alone is noise.** The blind reader judged 115 pairs found by one instrument and absent from R. 2 were reuse and 5 possible. The rest are stock phrases ("toutes choses d'ailleurs égales") and chance alignments. Of 23 pairs found by two or more instruments and absent from R, 6 were reuse and 4 possible. Four of the 6 later proved to be a shared source (point 4). Here LaBSE counts from cosine 0.7.

4. **The new finds seemed to point to Burlamaqui. In II.12–17 they do not.** The blind reader confirmed eight pairs absent from R. Four tie Vattel to Burlamaqui's *Principes du droit politique* (1751) IV.9: II.154, II.172, II.175, II.193. A reading of II.12 with Burlamaqui, Barbeyrac's Grotius and Pufendorf, and Wolff side by side reversed them. Where Burlamaqui changes his source, Vattel keeps the source. II.169 has Grotius's "déjà tenu par le droit naturel"; Burlamaqui has "déja obligé". II.193 names Pufendorf and keeps his reason, "qui a payé ce qu'il ne devoit pas"; Burlamaqui drops it. II.154 follows Wolff. Of 72 passages Vattel shares with Burlamaqui IV.9, his wording is nearest Burlamaqui's in 5, only 2 of them specific: the chapter's opening and "à perpétuité, pour un certain nombre d'années" (II.190). It is nearest Grotius's or Pufendorf's in 25. In 15 it could come from either, and 27 come through Wolff. The same reading of II.13–17 found 82 shared passages: 1 nearest Burlamaqui (II.222, "l'ennemi du genre-humain"), 20 nearest Grotius or Pufendorf, 10 either, 51 through Wolff. Outside II.12–17 the picture changes. The same reading of the 279 other sections with Burlamaqui rows found 534 shared passages: 88 nearest Burlamaqui, 43 of them specific, 107 nearest Grotius or Pufendorf, 117 either, 222 through Wolff. The specific ones cluster where Burlamaqui writes his own text: sovereignty, citizens and religion in Book I (19), peace treaties and ambassadors in Book IV (14). I.54 has Burlamaqui's "opposer la force à la violence"; Grotius and Pufendorf have "la force à la force". The other four confirmed pairs are Grotius chapter summaries (II.169, II.172, II.234) and a second Pufendorf § (II.287).

5. **The instruments see whole chains. R records one link.** Burlamaqui copies Grotius. Barbeyrac's notes quote the text. A string instrument hits every link. Of 112 sensitive-passim pairs absent from R, 103 fall on a stretch of Vattel that R ties to another locus or another work.

6. **LaBSE reads French paraphrase and little Latin.** At 0.75 it finds 25 of R's 264 close paraphrases and no loose ones. At 0.65 it finds 29% of R's French pairs, but only 8% of its hits are in R. On Wolff it is weak. At 0.7 it finds 5 of R's 259 Latin pairs. Of 11 Latin hits absent from R, none was reuse and 2 were possible. Of 5 Latin hits in R, the reader confirmed 3, and 1 more as possible.

7. **Unsupported rows are not markedly worse.** 606 of R's 744 pairs have no instrument support. The blind reader judged 30 of them: 6 reuse, 15 possible, 9 not reuse. R's "possible" rows failed 7 times in 14. Claude Opus then read all 287 "possible" rows of the unsupported pairs under the project's audit rules: 83 right, 188 weak, 16 wrong. It rated 6 of the Sonnet reader's 7 failures weak, not wrong. Earlier audits of possible rows drawn at random found 33–41% right and 3–5% wrong.

8. **Cost.** The string instruments take seconds for the whole slice and use no LLM. LaBSE takes 38 minutes on CPU, once. R's reading costs about 9,000 LLM tokens per § and source. The blind reading of 173 pairs cost $1.19. The Opus re-read of 287 rows cost $10.65. The Opus reading of II.12 against Burlamaqui cost $12.12, of II.13–17 $12.86. The screen of the whole book took 5 minutes; reading its 87 pairs cost $6.32. The Opus reading of the rest of the book against Burlamaqui (279 sections, 30 batches) cost $57.79.

9. **Tools.** Stock BLAST+ refuses the gap costs of the Turku text-reuse patch, whose host is down. Gapped BLAST then runs past the copied text, so ungapped BLAST was used. Passim's defaults are strict: 28 pairs, 25 of them in R.

## Changes proposed to the method

1. Run S, ungapped BLAST, passim and LaBSE before the LLM reading, as a screen. They take minutes.
2. Send pairs found by two or more instruments and absent from R to a reader. Drop pairs found by one instrument.
3. Where the instruments hit several links of a chain, let the reader pick the closest wording and record the other links as the chain.

Changes 1–3 done for the whole book (edition 1.23). 284 pairs were found by two or more detectors; 191 were in R. Opus read 87 others with every link in view: 21 right, 34 weak, 32 wrong. In 11 of the 21 another link is nearer. 10 rows were added: 7 Grotius, 1 Pufendorf, 2 Burlamaqui. Three are chapter titles or summaries of Grotius.
4. Done for this slice (edition 1.21): the 287 unsupported possible rows were read again. 83 became match, 16 were rejected. The shares are close to those of possible rows in general, so missing instrument support does not single out bad rows.
5. Done (editions 1.22–1.24): Burlamaqui read against the whole book as an intermediary. In II.12–17 Burlamaqui is a parallel, not Vattel's channel to Grotius and Pufendorf: of 154 shared passages, 6 are nearest Burlamaqui, 3 of them specific. Two rows added; 46 Burlamaqui rows marked weak, one confirmed. Elsewhere 43 of 534 shared passages are nearest Burlamaqui and specific, mostly in Books I and IV. 14 rows added; 292 rows marked weak, 28 confirmed. A blind reader who sees only Vattel and one source mistakes a shared source for reuse. Give the reader every link of the chain.
6. Keep the LLM reading for paraphrase, translation and short quotations. 606 of R's 744 pairs are beyond every instrument.

By Chang's test R is a measurement for verbatim reuse, where instruments on other principles agree with it. For paraphrase and translation no second instrument agrees with it. There R rests on one kind of reader.
