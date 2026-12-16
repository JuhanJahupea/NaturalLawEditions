# Burlamaqui between Grotius, Pufendorf and Vattel

Vattel, *Le droit des gens* (1758; text of 1773). Burlamaqui, *Principes du droit politique* (1751), was printed seven years before and treats much of the same matter: the law of nations, sovereignty, war, neutrality, treaties, embassies. Each input gives the Burlamaqui units on the matter of its sections of Vattel. For Book II ch. 12–17 (treaties) these were Part IV ch. 9 (public treaties), ch. 12 and 13 (conventions of generals and of private persons in war), ch. 14 (conventions that end a war), ch. 2 §§ XXXVIII–XLVI (allies) and Part III ch. 4 § VII; elsewhere they are the units the project's rows tie to the sections, with the § before and after. Burlamaqui copies or condenses Barbeyrac's French Grotius (*Droit de la guerre et de la paix*, 1724) and Pufendorf (*Droit de la nature et des gens*, 1734; *Devoirs de l'homme et du citoyen*), and Barbeyrac's notes. Vattel also read Grotius and Pufendorf himself, and he follows Wolff's *Jus gentium* closely in these chapters. The question: where Vattel's text shares something with Burlamaqui, did he take it from Burlamaqui, or from Grotius or Pufendorf directly?

Input (a text file, path given): the Burlamaqui units named in its first header, whole; the project's rows that tie these units to Grotius and Pufendorf; up to twelve sections of Vattel, each with the project's rows for it in every table (Wolff, Grotius, Pufendorf, Burlamaqui); sections and notes of Grotius and Pufendorf that these rows name (some cut at a length).

For each section of Vattel, find every passage that shares wording, a definition, a division, a list, an example, a rule or an order of points with a § of the Burlamaqui units given. For each, write one find:
- `unit`: Vattel's section. `pdp`: Burlamaqui's § (its id as given, e.g. P4.9.16, P4.14.11).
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

Do not write a find for a topic both treat without shared specifics. If a section of Vattel shares nothing specific with the Burlamaqui units given, write no find for it. A batch may have no finds: then write `{"finds": []}`.

## How to work
- Read the input file with the Read tool, in parts with offset and limit if it is long.
- Decide from the texts given. Do not open other files. Do not run scripts.
- Write the output once, with the Write tool, to the output path named in your task. Do not re-read it.
- Reply with one line: finds; nearest Burlamaqui / source / both / Wolff; right / weak.

Output: `{"finds": [{"unit", "pdp", "vattel_passage", "pdp_passage", "label", "pdp_source", "nearest", "evidence", "verdict", "row"}]}`.
