# Which French and English § translates each Latin § of Pufendorf's *De officio* (1673)?

Barbeyrac's French (*Les devoirs de l'homme et du citoyen*) and the English of 1716 follow a later text of *De officio*: some chapters add §§, move a § to another place, split one Latin § in two or join two. The input file lists, chapter by chapter, the opening words of every Latin § (L1, L2, ...), every French § (F1, ...) and every English § (E1, ...). Some French chapters lack the marks of some §§: then one French § holds several Latin ones.

For every chapter, compare the openings by sense and give, for every Latin §, the French §§ and the English §§ that translate it. A French or English § that translates no Latin § (an addition) goes under "added".

Read the input file with the Read tool (in parts with offset and limit if it is long). Then write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file.

Output: `{"chapters": {"I.12": {"map": {"1": {"fr": [1], "en": [1]}, "2": {"fr": [2], "en": [2]}, ...}, "added": {"fr": [], "en": []}, "note": "one sentence, only where the order differs"}, ...}}`, every chapter and every Latin §. Reply with one line: the chapters whose order differs from the Latin.
