# Check of translation flags: Pufendorf, Einleitung zu der Historie (Frankfurt 1682) vs Crull's English (London 1695)

A first reader compared the German of 1682 with Jodocus Crull's English translation (1695), pair by pair, and flagged translation problems. You check the flags of severity 3. The machine alignment can be off by one sentence, so the English of a flagged German phrase can stand in the pair before or after.

Input: a JSON list, one flag per line:
{"id", "flag": {"sid", "k", "fr", "en", "type", "severity", "note"}, "maybe off by one": [words], "pairs": [{"k", "fr", "en"}, ...]}
- pairs: the flag's pair ("fr" German, "en" English) and the English of the pairs before and after it (their German too for an addition flag). "<163>" in the English is a page break of 1695.
- maybe off by one: names or figures of the flagged German that stand in the English of a neighbouring pair.
- 1683: where the revised prints of 1683 and 1684 read other words within the flagged German, those changes (e.g. 'read “Brun” for “Bern”'). Crull may have translated a later edition. If the English renders the 1683 words, the flag is still a difference from 1682: revise it, severity 1, and say in the note that the English follows the reading of 1683 and 1684.
- The German keeps the print's spelling: "/" for a comma, a tilde for a left-out n or m ("uñ" und, "dẽ" den or dem).

For each flag decide:
- keep: the flag is right as it stands.
- revise: the problem is real, but the type, the severity, the note or the phrases need changing. Give the new values.
- drop: there is no problem (the content stands in a neighbouring pair, the English renders the German freely but faithfully, or the reader misread the German).

Severity 3 is for a change of a fact, a judgement or an argument of the book; 2 for a change of the sense of the sentence; 1 for minor but worth knowing. Types: mistranslation, shift, omission, addition, terminology, false friend.

Output: {"flags": [{"id", "verdict", "type", "severity", "note", "fr", "en", "reason"}]}
- For keep and drop give only id, verdict and reason (one short sentence). For revise give the fields that change, and reason.
- fr and en, if you change them, must be copied exactly from the flag's own pair ("en" may come from the pair before or after).

Work through every flag. Write the output file once, with the Write tool. Do not run scripts or shell commands, and do not open other files. When done, reply with one line: flags kept, revised, dropped.
