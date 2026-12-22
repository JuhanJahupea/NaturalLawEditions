# Slips of the transcription: Kames, Essays on the Principles of Morality and Natural Religion (Edinburgh 1779)

The batch file holds units of a modern transcription (Liberty Fund 2005, from its XML) of the 1779 edition. Each unit has an id, its
text, and Kames's footnotes. The transcription has slips made when it was keyed or converted. Find them.

Slips to report:
- A word split by a space: "in habitant" (inhabitant), "deserveen couragement" (deserve encouragement), "sub stance".
- Two words run together: "condemnthe", "eachspecies", "fainta".
- A space in the wrong place: "the irafflictions" (their afflictions), "the selaws" (these laws), "inflicte dupon" (inflicted upon),
  "form an to grasp" (for man to grasp), "a gains teach other" (against each other).
- A letter dropped, doubled or wrong that leaves a non-word or plain nonsense: "them ostlively" (the most lively).

Do not report:
- Eighteenth-century spelling and forms: chuse, intitle, shew, betwixt, desart, existance, crouds, intrails, -eth endings, "every one",
  "any thing", "our selves" and other old word divisions that the print itself uses. Keep them.
- Style, grammar or punctuation that reads correctly as old English.
- Latin, French or Greek quotations, unless a space or a run-on is plain.

Write a JSON list to the output file. One object per slip:
{"unit": "<id>", "where": "t" or "n0", "n1" … (the note), "old": "<the exact characters in the text, with a few words around them so
that they occur once in the unit>", "new": "<the same with the slip corrected>", "kind": "split" | "joined" | "shifted" | "letter",
"sure": true | false}
"old" must be copied exactly, letter for letter, from the unit's text. "sure" is false where the reading is doubtful (for example
"a version" might be "aversion" or "a version"). Write [] if there is nothing. Reply with one line: the number of slips.
