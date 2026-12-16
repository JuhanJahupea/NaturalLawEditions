# Burlamaqui between Grotius, Pufendorf and Vattel

Vattel, *Le droit des gens* (1758; text of 1773), Book II, ch. 12, on treaties of alliance. Burlamaqui, *Principes du droit politique* (1751), Part IV, ch. 9, on public treaties, was printed seven years before. Burlamaqui copies or condenses Barbeyrac's French Grotius (*Droit de la guerre et de la paix*, 1724) and Pufendorf (*Droit de la nature et des gens*, 1734; *Devoirs de l'homme et du citoyen*), and Barbeyrac's notes. Vattel also read Grotius and Pufendorf himself, and he follows Wolff's *Jus gentium* closely in this chapter. The question: where Vattel's text shares something with Burlamaqui IV.9, did he take it from Burlamaqui, or from Grotius or Pufendorf directly?

Input (a text file, path given): the whole of Burlamaqui IV.9; the project's rows that tie Burlamaqui IV.9 to Grotius and Pufendorf; about eight sections of Vattel, each with the project's rows for it in every table (Wolff, Grotius, Pufendorf, Burlamaqui); the sections and notes of Grotius and Pufendorf that these rows name.

For each section of Vattel, find every passage that shares wording, a definition, a division, a list, an example, a rule or an order of points with a § of Burlamaqui IV.9. For each, write one find:
- `unit`: Vattel's section. `pdp`: Burlamaqui's § (P4.9.n).
- `vattel_passage`, `pdp_passage`: the shared passages, copied character for character from the input, 5 to 60 words each.
- `label`: verbatim, close paraphrase, loose paraphrase, shared argument, citation (Vattel names Pufendorf or Grotius for something Burlamaqui also gives) or open disagreement.
- `pdp_source`: the passage of Grotius or Pufendorf that Burlamaqui's passage takes, as `GRO24:<locus>` or `PUF34:<locus>` or `DEV56:<locus>` (add `|notes` for Barbeyrac's notes), or "own" if Burlamaqui's passage has no source among those given.
- `nearest`: whose wording, selection or order Vattel's passage is nearest:
  - "Burlamaqui": Vattel has something that Burlamaqui has and his source lacks: Burlamaqui's own words, his condensation, his order, his selection or merging of points from different places, his numbering, his example;
  - "source": Vattel has something of Grotius's or Pufendorf's text (or Barbeyrac's) that Burlamaqui left out or changed;
  - "both": Burlamaqui copies his source here so closely that Vattel could have either;
  - "Wolff": the shared point reaches Vattel through Wolff, whose rows give the same content, and nothing ties it to Burlamaqui.
- `evidence`: the words or features that decide `nearest`, in one sentence.
- `verdict`: "right" if Vattel's passage takes something specific from Burlamaqui's (when `nearest` is "Burlamaqui"), or shares it specifically (when "both" or "source"); "weak" if the link is only a doctrine every writer states.
- `row`: the id of Vattel's existing row in the Burlamaqui table (PDP51) that covers this find, if one is listed for the section; else "".

Do not write a find for a topic both treat without shared specifics. If a section of Vattel shares nothing specific with Burlamaqui IV.9, write no find for it.

## How to work
- Read the input file with the Read tool, in parts with offset and limit if it is long.
- Decide from the texts given. Do not open other files. Do not run scripts.
- Write the output once, with the Write tool, to the output path named in your task. Do not re-read it.
- Reply with one line: finds; nearest Burlamaqui / source / both / Wolff; right / weak.

Output: `{"finds": [{"unit", "pdp", "vattel_passage", "pdp_passage", "label", "pdp_source", "nearest", "evidence", "verdict", "row"}]}`.
