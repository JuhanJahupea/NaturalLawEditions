# Slips of the transcription: George Turnbull, Education for Life (ed. M. A. Stewart and Paul Wood, Liberty Fund 2014)

The batch file holds units of a modern transcription (Liberty Fund 2014, from its XML) of eight texts by George Turnbull. The id of a
unit starts with the text it belongs to:
- `cor:` the correspondence, 1718 to 1741, and `rs:` the essay "The Religion of the State" (c. 1723). Both are transcribed from
  manuscripts. The spelling is the writer's own and is irregular.
- `mir:` A Philosophical Enquiry concerning the Connexion betwixt the Doctrines and Miracles of Jesus Christ (3rd ed., London 1739);
  `chr:` Christianity neither False nor Useless (London 1732); `imp:` An Impartial Enquiry into the Moral Character of Jesus Christ
  (London 1740); `td:` the dedication and preface of Three Dissertations (London 1740); `jus:` the prefatory discourse of the Justin
  (London 1746); `pai:` the dedication, epistle, preface and chapter VII of A Treatise on Ancient Painting (London 1740). These are
  transcribed from the printed books, with their spelling.

Each unit has its text and, under `notes`, Turnbull's footnotes (`n0`, `n1` …) and, in the Treatise on Ancient Painting, the side-notes
of its paragraphs (`m`, joined by " · "). The transcription has slips made when it was keyed or converted. Find them.

Slips to report:
- A word split by a space: "in habitant" (inhabitant), "deserveen couragement" (deserve encouragement), "sub stance".
- Two words run together: "condemnthe", "eachspecies", "fainta".
- A space in the wrong place: "the irafflictions" (their afflictions), "the selaws" (these laws), "inflicte dupon" (inflicted upon).
- A letter dropped, doubled or wrong that leaves a non-word or plain nonsense in a printed text: "them ostlively" (the most lively).

Do not report:
- The joins of lines and paragraphs. A unit can hold several paragraphs, and verse is set line by line; the text joins them with no
  space ("any other.Having therefore", "quod scire laboro:De Jove", "praeponere curesHunc cuiquam", "sanctosque recessusMentis"). A capital letter
  right after a word or a stop with no space is such a join, not a slip.
- Eighteenth-century spelling and forms: tho’, thro’, shew, chuse, compleat, publick, -ick endings (scientifick, classick), 'd and ’d
  endings (form’d, wou’d, shou’d), betwixt, connexion, intire, expresly, "every one", "any thing", "it self",
  "our selves" and other old word divisions that the print itself uses. Keep them.
- The spelling of the letters and the manuscript essay (`cor:`, `rs:`): shal, realy, physicaly, yeild, freind, beleive, perswade,
  wiew, oblidged, weel, mecanical and the like are the writer's. In these units report only a plain split or run-on of words.
- The editors print æ and œ as ae and oe (Maecenas, phaenomena). Keep them.
- Letters or words between angle brackets, "bitte<r>ness", "demonstra<ble>", "connected with <it>?": the editors' supply of a letter
  or word lost or omitted in the manuscript. They are not slips.
- Style, grammar or punctuation that reads correctly as old English.
- Misprints of the original print that the text keeps as printed.
- Latin, French or Greek quotations, unless a space or a run-on is plain.

Write a JSON list to the output file. One object per slip:
{"unit": "<id>", "where": "t" or "n0", "n1" … (the note) or "m" (the side-notes), "old": "<the exact characters in the text, with a
few words around them so that they occur once in that part of the unit>", "new": "<the same with the slip corrected>", "kind":
"split" | "joined" | "shifted" | "letter", "sure": true | false}
"old" must be copied exactly, letter for letter, from the unit's text. "sure" is false where the reading is doubtful (for example
"a version" might be "aversion" or "a version"). Write [] if there is nothing. Reply with one line: the number of slips.
