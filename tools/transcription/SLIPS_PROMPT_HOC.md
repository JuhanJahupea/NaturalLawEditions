# Slips of the transcription: four occasional writings of Francis Hutcheson (1725 to 1735)

The batch file holds units of a new transcription of four printed texts, made from page images of the prints (read by Claude Sonnet,
checked by Claude Opus). The id of a unit starts with the text it belongs to:
- `lau:` three letters on laughter (The Dublin Weekly Journal, Nos 10 to 12, June 1725), as reprinted in A Collection of Letters and
  Essays (Dublin 1729), vol. I. Units N.10 to N.12.
- `fab:` three letters on Mandeville's Fable of the Bees (the same journal, Nos 45 to 47, February 1726), from the same reprint. Units
  N.45 to N.47. Hutcheson's footnotes (`n0`, `n1` ...) cite the pages of the Fable.
- `bur:` Letters between the Late Mr. Gilbert Burnet, and Mr. Hutchinson (London 1735): Burnet's preface (Pref), eight letters (L.1 to
  L.8) and Burnet's postscript (PS).
- `pat:` Considerations on Patronages (London 1735). Units E.

Each unit has its text and, under `notes`, the footnotes. The transcription can hold slips made when the page images were read. Find them.

Slips to report:
- A word split by a space: "in habitant" (inhabitant), "sub stance".
- Two words run together: "condemnthe", "eachspecies", "fainta".
- A space in the wrong place: "the irafflictions" (their afflictions), "inflicte dupon" (inflicted upon).
- A letter misread that leaves a non-word or plain nonsense: long s read as f ("fuch", "himfelf"), "c" for "e", "rn" for "m",
  "li" for "h", a dropped or doubled letter ("Philosphy", "Virtuue").
- The rest of a word broken at a line end: a hyphen left inside a word ("con-sequence", "con- sequence") where the word is not a
  compound.

Do not report:
- The joins of lines and paragraphs. A unit can hold several paragraphs, a heading, a motto in verse and a signature; the text joins
  them with no space ("res.SIR,", "Christianity!I am, Sir,Your humble Servant,"). A capital letter right after a word or a stop with no
  space is such a join, not a slip.
- Eighteenth-century spelling and forms, which the print uses: publick, ecclesiastick, mechanick, musick and other -ick endings; shew,
  shews, chuse, chusing, antient, expence, thorow, Oeconomy, Grandure, Biass; tho, tho', thro', 'tis; 'd and ’d endings (observ'd,
  carry'd, apply’d); "it self", "any thing", "every one" and other old word divisions; capitals on nouns; both ' and ’ for the
  apostrophe. Keep them.
- The space before ; : ? and ! is removed throughout: a stop set close to the word is not a slip.
- Style, grammar or punctuation that reads correctly as old English.
- Misprints of the original print. The transcription keeps them, and you cannot tell them from slips without the page image: report
  one only where the word is plain nonsense, and mark it `"sure": false`.
- Latin and Greek quotations, unless a space or a run-on is plain.
- Quotation marks at the start of a line inside a quotation (the print repeats them) and the reference marks of footnotes (*, †, ‡, §,
  ||, ¶ and their doublings).

Write a JSON list to the output file. One object per slip:
{"unit": "<id>", "where": "t" or "n0", "n1" … (the note), "old": "<the exact characters in the text, with a few words around them so
that they occur once in that part of the unit>", "new": "<the same with the slip corrected>", "kind": "split" | "joined" | "shifted" |
"letter", "sure": true | false}
"old" must be copied exactly, letter for letter, from the unit's text. "sure" is false where the reading is doubtful (for example
"a version" might be "aversion" or "a version"). Write [] if there is nothing. Reply with one line: the number of slips.
