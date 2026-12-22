# Slips of the transcription: Marcus Aurelius, *The Meditations*, translated by Hutcheson and Moor (Glasgow 1742)

The batch file holds units of a modern transcription (Liberty Fund 2008, from its XML) of the 1742 edition. Each unit has an id and
its text. The translators' footnotes follow the text of their unit, each on a line of its own: `[n0 *] text of the note`, `[n1 †] …`.
The id is a book and article of the Meditations (IV.3), a paragraph of the introduction with the life of the emperor (Life.12), of
the Maxims of the Stoics (Max.1.2) or of Gataker's Apology (Apol.3), the errata (Err) or the printer's advertisement (Adv). The
transcription has slips made when it was keyed or converted. Find them.

Slips to report:
- A word split by a space: "in habitant" (inhabitant), "deserveen couragement" (deserve encouragement), "sub stance".
- Two words run together: "condemnthe", "eachspecies", "fainta", "’tisimpossible".
- A space in the wrong place: "the irafflictions" (their afflictions), "the selaws" (these laws), "inflicte dupon" (inflicted upon),
  "form an to grasp" (for man to grasp), "a gains teach other" (against each other).
- A letter dropped, doubled, added or wrong that leaves a non-word or plain nonsense: "them ostlively" (the most lively), "withsout"
  (without), "sailorsr the other" (sailors, or the other), "under[xnvalue" (undervalue).
- A stray character: "B.= I. 14", "&" for a comma.

Do not report:
- Eighteenth-century spelling and forms. The print uses them and they stay: tho’, ’tis, don’t, cou’d, shou’d, t’other, apply’d, shew,
  chuse, intire, intirely, stile, compleat, expence, freting, suffise, sacrifising, seperate, antient, eccho, immediatly, atchievments,
  ministring, miln (mill), forrest, denizon, croud, publick, inforce, surprize, sollicit, cloaths, smoak, glewed, pyrates, stupify,
  labour, hath, doth, -eth endings, thee and thou, "an hundred", and the old word divisions "any thing", "every thing", "some how",
  "no where", "to morrow", "mean-while", "head-ach", "arm-pits", "our selves".
- Style, grammar or punctuation that reads correctly as old English. Capitals for emphasis (GOD, HIM, LOVE) are the print's.
- Words in square brackets: the translators mark with them words they add to the Greek ("[in this universe.]"). Keep them.
- Latin and Greek quotations (Horace, Virgil, Persius, Lucan, Cicero; Φιλειν), unless a space or a run-on is plain.
- References to books and articles ("See IV. 1.", "B. XI. 1.", "Dissert: of Epictet. I. 12."): report only a stray character.

Write a JSON list to the output file. One object per slip:
{"unit": "<id>", "where": "t" or "n0", "n1" … (the note), "old": "<the exact characters in the text, with a few words around them so
that they occur once in the unit's text or note>", "new": "<the same with the slip corrected>", "kind": "split" | "joined" | "shifted"
| "letter", "sure": true | false}
"old" must be copied exactly, letter for letter, from the unit's text or note (without the "[n0 *] " that starts a note's line).
"sure" is false where the reading is doubtful (for example "a version" might be "aversion" or "a version"). Write [] if there is
nothing. Reply with one line: the number of slips.
