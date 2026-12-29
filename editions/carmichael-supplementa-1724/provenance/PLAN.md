# Plan: Carmichael, *Supplementa et observationes* on Pufendorf's *De officio* (Edinburgh 1724)

Rank 8 of `docs/NLEC_PLAN.md`, series no. 3. Edition id `carmichael-supplementa-1724`. Text id and siglum of the transcription: `carmichael-supplementa-1724`, CAR24.

## Step 0: the base

Choice: the second edition, Edinburgh 1724 ("Editio Secunda priore Auctior & Emendatior"; Typis Joannis Mosman & Sociorum, Impensis Joannis Paton), octavo. Carmichael's preface is dated Glasgow, 27 December 1723.

Options:

1. Glasgow 1718 (Donald Govan), the first edition. Not chosen: Carmichael revised and enlarged it in 1724. No scan found.
2. Edinburgh 1724, the second edition. Chosen. The last edition in Carmichael's lifetime (he died in 1729). Liberty Fund's translation (Silverthorne, 2002) follows it.
3. Basel 1739 (Johann Brandmüller), "Juxta Exemplar Edinburgense". Not chosen: a posthumous foreign reprint, reset (503 pages against 536). Used as the check copy.

## Witness

- Copy: British Museum, from the Eighteenth Century Collections microfilm, archive.org [bim_eighteenth-century_s-puffendorfii-de-offic_pufendorf-samuel-freih_1724](https://archive.org/details/bim_eighteenth-century_s-puffendorfii-de-offic_pufendorf-samuel-freih_1724), 591 images, black and white. Its OCR is poor. Rendered with `tools/transcription/render_mf.py` (finds the page inside the black film frame).
- Scans: 1 title; 3 dedication to James, Earl of Hyndford, and his son John; 5–22 Carmichael's preface "Lectori benevolo" (pp. v–xxii); 23–24 "Elenchus capitum"; 25–42 Pufendorf's preface "Auctoris praefatio", with Carmichael's observations; 43–53 Supplementum I (pp. i–xi); 55 Liber I, Caput I (p. 1) to 564 (p. 510, the end of Liber II); 565–574 Appendix, ethical theses (pp. 511–520); 575–590 "Index rerum" (pp. 521–536) and errata.
- Layout: Pufendorf's text in large type; Carmichael's observations in small type below it, numbered (1), (2) … per §, and keyed to marks in the text. Supplements II, III and IV stand after Book I chapters II, V and XV.
- Left out: the index (scans 575–589), blanks, show-through pages. The errata (scan 590) are transcribed.
- Check copy: Basel 1739, the Universidad Francisco Marroquín copy (Guatemala), archive.org [deofficiohominis00carguat](https://archive.org/details/deofficiohominis00carguat), 552 images in colour at 500 ppi, siglum CAR39. Its title page is lost; archive.org lists it as Glasgow 1724. It is the Basel reprint: its pages match the Naples copy of Basel 1739 (archive.org [bub_gb_kyqnsBM6QWcC](https://archive.org/details/bub_gb_kyqnsBM6QWcC)) line for line, and it ends at p. 503.

## English

- Liberty Fund 2002: *Natural Rights on the Threshold of the Scottish Enlightenment: The Writings of Gershom Carmichael*, ed. James Moore and Michael Silverthorne, Silverthorne's English of the 1724 text. OLL refused the request on 2026-12-13 (HTTP 403). The user supplied the text of the OLL PDF (title 1707) on 2026-12-15: version 1.3 has it as the English of Carmichael's text and of 200 observations.
- No eighteenth-century English of Carmichael exists. Pufendorf's text has the English of 1716 (*The Whole Duty of Man*), from the layer of *De officio* 1673.

## Sources the collection holds

- Pufendorf, *De officio* 1673 (OFF73): the text Carmichael prints. He says he followed the first edition and not Weber's.
- Pufendorf, *De jure naturae et gentium*: the Latin of Amsterdam 1688 (DJN88, edition `pufendorf-de-jure-naturae-1688`), compared since version 1.6; Barbeyrac's French of it (PUF34) and Barbeyrac's *Devoirs* with his notes (DEV56), not compared (French). Carmichael cites the Latin work often ("J. N. & G.") and Barbeyrac's notes now and then. DEV56 also holds Leibniz's letter on Pufendorf (1706) in Barbeyrac's French, the *Jugement d'un anonyme*, with Barbeyrac's *Réflexions*; Carmichael answers the letter in Supplements I and II.
- Grotius, *De jure belli ac pacis* 1646 (JBP46) and Barbeyrac's French (GRO24); Cumberland 1672 (CUM72); Locke in Coste's French; Le Clerc's *Pneumatologia*; Cicero and Seneca.
- Not in the collection: Titius's *Observationes* on Pufendorf; Leibniz's letter in Latin; Huber, *De jure civitatis*; Weber's edition of *De officio*.

## Checklist

- [x] 0. Witness: Edinburgh 1724, British Museum copy (microfilm); check copy Basel 1739.
- [x] 1. Transcription (Claude Sonnet, `lean-reader`): CAR24 scans 1–574 and 590. QC against the OCR and the Basel reprint; second reading (Claude Opus) of the worst pages. Done 2026-12-13: `texts/carmichael-supplementa-1724/`, 572 scans; 161 pages read twice, 425 corrections; supply pass from the Basel pages, 49 pages, 385 corrections.
- [x] 2. Units: dedication, preface, Supplementa I–IV by article, observations by Pufendorf's §, appendix by thesis. Done 2026-12-13: 603 units, 514 observations (517 in version 1.1) (`tools/transcription/car24_data.py`). The gold set of citations: step 3.
- [x] 3. Sources: from Carmichael's citations. Done 2026-12-13: the mentions of Grotius (120), Pufendorf (30), Cicero (8) and Cumberland (1) in his own text and observations (`tools/transcription/car_shared.py`, gold set). Most of his references to Pufendorf name "Auctor" and are not counted.
- [x] 4. Reuse: Pufendorf's text against OFF73; observations against PUF34, DEV56, JBP46, CUM72. Done 2026-12-13: Carmichael's own text and observations against OFF73, JBP46, CUM72, Cicero and Seneca, Latin against Latin (52 rows); Pufendorf's text collated against OFF73 (`tools/transcription/car_collate.py`, 97.5% of words the same). PUF34 and DEV56 are French: not compared. No table on PUF34 was made. The Latin of *De jure naturae* came with the edition `pufendorf-de-jure-naturae-1688`: step 9.
- [x] 5. Divergences: Pufendorf (OFF73) and Barbeyrac's notes. Done 2026-12-13: each observation against the section of Pufendorf it comments on (`tools/transcription/car_div.py`): Claude Sonnet screened 515, Claude Opus read the 72 flagged at confidence 0.6 or more and kept 69. Barbeyrac's notes are French: not compared.
- [x] 6. Incoming links. None: no table of the collection has Carmichael as its source. Vattel's table against Barbeyrac's Grotius names Carmichael's view as Barbeyrac reports it, with no passage of this text.
- [x] 7. Build; glosses; catalogue; checks; changelog. Done 2026-12-13: version 1.1; glosses of 22 Greek passages.
- [x] 8. English layer. Done 2026-12-15: version 1.3 (`tools/transcription/en_extract_car.py`, `tools/transcription/en_align_car.py`); 42 translation flags on Silverthorne's text (Claude Sonnet, 4 agents, $0.53).
- [x] 9. Reuse against *De jure naturae et gentium* 1688 (DJN88, version 1.3 of its text), Latin against Latin. Done 2026-12-29, version 1.6: Carmichael's own text and observations, step S (`tools/transcription/car_shared.py --src DJN`; 98 candidates, 11 book citations dropped by script); every row read by Claude Sonnet, the 66 rows of fewer than eight matched words read again, apart, by Claude Opus, whose verdict decides (`car_merge.py --src DJN`, `car_djn_rows.py`, `LEAN_CHECK_PROMPT_CAR_DJN.md`): 56 rows kept. Step C: his 42 citations of a place in the work read against the place by Claude Sonnet (`car_cite.py`, `LEAN_CITE_PROMPT_CAR.md`): 30 rows. 86 rows in all (`passes/pufendorf-de-jure-naturae-1688.json`). The text of *De officio* that Carmichael prints is not searched: its table against OFF73 stands.
- [x] Cost: agent calls and tokens per step (below).

## Costs (measured)

`python3 tools/agent_cost.py 'CAR24' --since 2026-12-13`, API-equivalent prices; step 9: `python3 tools/agent_cost.py 'CAR-DJN' --since 2026-12-29`. Tokens include cache reads.

| Step | Agents | Tokens | Cost |
|---|---|---|---|
| 1. Transcription pilot (Claude Sonnet) | 1 | 0.09M | $0.21 |
| 1. First transcription from badly cropped images, discarded (Claude Sonnet) | 8 | 2.73M | $4.55 |
| 1. Transcription, 572 scans (Claude Sonnet, `lean-reader`) | 36 | 10.33M | $20.96 |
| 1. Second reading, 161 pages (Claude Opus, `lean-reader`) | 20 | 15.51M | $23.44 |
| 1. Supply pass from the Basel pages, 49 pages (Claude Opus, `lean-reader`) | 6 | 6.23M | $9.73 |
| 4. Reuse check (Claude Sonnet) | 2 | 0.51M | $0.60 |
| 5. Divergence screen (Claude Sonnet) | 4 | 1.03M | $1.63 |
| 5. Divergence verify (Claude Opus) | 4 | 0.52M | $3.42 |
| 7. Glosses (Claude Sonnet) | 1 | 0.04M | $0.05 |
| 9. Reuse check against *De jure naturae* (Claude Sonnet) | 3 | 0.34M | $0.55 |
| 9. Second reading of the short rows (Claude Opus) | 2 | 0.26M | $1.07 |
| 9. Citations of *De jure naturae* (Claude Sonnet) | 2 | 0.36M | $0.70 |
| 1–7, 9. Fixes, units, reuse by script, collation, build | main loop | — | — |
| Total | 89 | 37.95M | $66.92 |

## Second reading of the translation flags (2026-12-24)

- The flags were read twice, first by Claude Sonnet, then by Claude Opus: 169 flags read, 97 kept, 30 revised, 42 dropped (`tools/transcription/flags_second.py`, `tools/transcription/FLAGS_SECOND_PROMPT.md`; every verdict in `work/flags2/carmichael-supplementa-1724/summary.json`, which git does not track).
- The second reading stands in `layers/english.json` only. `tools/transcription/en_align_car.py` rebuilds the layer and its description: it keeps the flags of a unit whose alignment does not change but writes its own description, without the sentence on the second reading; the flags of Pufendorf's text it takes again from the layer of pufendorf-de-officio-1673. A rebuild would undo the second reading.
