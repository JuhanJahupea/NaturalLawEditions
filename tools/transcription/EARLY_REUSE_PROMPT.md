# Reuse in Vattel's *Dissertation* (1747) and *Dialogue entre le Prince et son Confident* (1760)

Two early pieces by Emer de Vattel:
- the *Dissertation sur cette question: Si la loi naturelle peut porter la société à sa perfection, sans le secours des loix politiques* (an answer to the Academy of Dijon's question of 1742; printed in *Le loisir philosophique*, Dresde 1747; units Diss.n = § n). Natural law, its scope and its limits; why political laws are needed. He follows Wolff on natural law and perfection.
- the *Dialogue entre le Prince de ******* & son Confident, sur quelques parties essentielles de l'Administration publique* (*Mélanges*, Neuchâtel 1760; reissued as *Amusemens*, La Haye 1765; units Dial.n = printed page n, a sentence may run over two units). A count advises a prince on his coronation day: the end of government, religion and toleration, luxury and sumptuary laws, the army, education, the court.

You read a few units and find where Vattel reuses the sources below. Rows that tie the Dialogue to Vattel's own *Droit des gens* already exist: do not look for them.

## Input (JSON, path given)

`units`: units of the two pieces. Each has `unit` (Diss.13 = § 13 of the Dissertation; Dial.27 = p. 27 of the Dialogue), `text`, `notes` (Vattel's footnotes: numbered remarks and lettered references) and `candidates`: for each French source, the 8 pages nearest the section by shared vocabulary (a start, not a limit).

## Sources (read with python3; never load a whole file into your reply)

- `PPU1` (the Dissertation only): Wolff, *Philosophia practica universalis*, pars prior (1738), §§ 1–415 (Prolegomena; cap. I on human actions; cap. II on obligation and natural law, from § 115; cap. III on God as author of natural law, rewards and punishments, from § 271; cap. IV on virtue, vice and happiness). `<WORK>/srcp/PPU1.json`: `pages` [{`id` e.g. `PPU1.pdf142`, `page` (printed), `text`, `starts` [[offset, §]], `carried`, `margin`}]; `first_page_of` {"118": "PPU1.pdf..."}. An index of Wolff's marginal summaries, one per line (§, page id, printed page, summary): `<WORK>/srcp/PPU1_margins.tsv`. For the Dissertation, Wolff is a main source: expect definitions and arguments translated from the Latin.
- `DEV56`: Pufendorf, *Les devoirs de l'homme et du citoyen*, trad. Barbeyrac (1756 printing; Vattel used the 4th edition, Amsterdam 1718, pp. 441–476). Tome II holds Leibniz's *Jugement d'un anonyme* (loci "Jugement d'un anonyme § n") and Barbeyrac's *Réflexions du traducteur* (loci "Réflexions du traducteur § n"). In the Essai Vattel quotes both at length. `<WORK>/corpus/DEV56.json`.
- `PUF34`: Pufendorf, *Le droit de la nature et des gens*, trad. Barbeyrac (1734), with Barbeyrac's notes. Look especially for the state of nature, the need for civil government, sovereign duties, sumptuary laws, religion and the state. `<WORK>/corpus/PUF34.json`.
- `GRO24`: Grotius, *Le droit de la guerre et de la paix*, trad. Barbeyrac (1724), with Barbeyrac's notes. `<WORK>/corpus/GRO24.json`.
  - DEV56, PUF34, GRO24 pages: [{`id` e.g. `DEV56T2.p232`, `text`, `spans` [[start, end, locus]], `margin` [{text, locus}], `notes` [{mark, by, text, locus}]}]; `by` "author" marks the author's own notes, other notes are Barbeyrac's.
- `BUR47`: Burlamaqui, *Principes du droit naturel* (Genève 1747), printed the same year as the Dissertation; Vattel does not name it. Check whether the two share wording or a specific argument; either may follow the other or a common source. `/home/user/NaturalLawEditions/editions/burlamaqui-1747/text.json`: `units` [{`id` e.g. `P1.6.9`, `text`, `notes` [{mark, text}]}].

## What counts

Vattel takes wording, or a specific definition, argument, example or order of points, from the source passage; or quotes it; or cites it; or takes it up to reject it. A doctrine every writer states is not enough unless the wording is shared. For Wolff, Vattel's French often translates the Latin: say so.

## Each row

- `unit`; `passage`: Vattel's words, copied exactly from the section's `text` or one of its `notes` (copy, never retype: spacing and spelling as in the input). The reused stretch: a clause to a few sentences. A long quotation of Barbeyrac or Leibniz: one row per quoted block.
- `text`: `PPU1`, `DEV56`, `PUF34`, `GRO24` or `BUR47`; `page`: the page id (for BUR47 the unit id); `source_passage`: copied exactly from that page's `text`, one of its `notes` or `margin` entries (BUR47: the unit's `text` or a note).
- `french` (PPU1 only): a plain French rendering of `source_passage`.
- `label`: `quotation` (Vattel quotes the source, marked as a quotation), `translation` (Vattel translates the Latin closely), `verbatim`, `close paraphrase` (same structure, most content words), `loose paraphrase` (same content, other words and structure), `shared argument` (same reasoning, independently worded), `citation` (Vattel names or cites this passage), `open disagreement` (Vattel takes the passage up and rejects it).
- `confidence`: 0.3–1 (0.5 or more: a match you would defend).
- `named`: when Vattel names the source for this passage in the same sentence or its note: {"form": "quotation" or "reference", "cue": Vattel's words that name it, copied exactly, e.g. "dit M. Barbeyrac" or "Wolf. Phil. Pract. univ. p. 1. §. 118."}; otherwise omit.
- `reason`: one sentence.

## Output

Write with python3 a JSON file (path given): `{"rows": [...], "sections": [{"unit", "searched": "one line"}]}`. Check that every `passage` occurs in its section (text or a note) and every `source_passage` on its page, as exact substrings, before writing. Keep helper files in your scratch folder (given). Reply with one line per section: rows by source.
