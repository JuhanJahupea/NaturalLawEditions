# Translation check: Suárez, De legibus (Coimbra 1612), Defensio fidei (Coimbra 1613), De triplici virtute theologica (Lyon 1621) vs Selections from Three Works (Carnegie 1944)

Input JSON (one file per batch): a list of items, one per unit:
{"sid": "LEG:II.6.19", "pairs": [{"k": 0, "la": "...", "en": "..."}, ...]}
The sid names the work and the unit. LEG = De legibus ac Deo legislatore (Coimbra 1612): II.6.19 = Book II, chapter 6, § 19; I.0.1 = the introduction of Book I; Pro.3 = paragraph 3 of the preface; Ded.1 = the dedication; Tit = the title page. DFI = Defensio fidei catholicae (Coimbra 1613): III.23.4 = Book III, chapter 23, § 4. TRV = De triplici virtute theologica (Lyon 1621): XVIII.3.2 = De fide, Disputation XVIII, section 3, § 2; XIII.7.4 = De charitate, Disputation XIII (De bello), section 7, § 4; Lect.n = Baltasar Álvarez's address to the readers; BL.1 = the note to the reader before De spe and De charitate. In each pair, "la" holds one or more Latin sentences and "en" the English sentence(s) aligned to them by machine. The alignment was made by sentence length and can be off by one sentence: read the neighbouring pairs before you call anything an omission or an addition.

The Latin (the first editions of De legibus and Defensio fidei, the Lyon print of De triplici virtute) is transcribed as printed: tildes for m and n ("cõmunis", "legẽ"), "q;" and "q́" for -que, "ę" for ae, "ꝑ" for per, "&" for et, u and v as printed ("vt", "seruare"), and the print's abbreviations of references ("D. Thomas 1.2.q.90.ar.2.", "l. 1. ff. de Iust.", "cap. Cum", "Panorm."). None of this is a problem. For De triplici virtute the translators used the Coimbra print of 1621, which can differ by a word. Where the English seems to follow another reading, flag only a clear change of sense and say so in the note.

The English is the translation of Gwladys L. Williams, Ammi Brown and John Waldron, revised by Henry Davis, S.J. (Carnegie Endowment, 1944), as Liberty Fund prints it (ed. Thomas Pink, 2015). John Waldron translated De legibus Book VII; the rest is Williams's. It is a careful, literal-minded modern translation. Its habits, none of which is a problem:
- Words in square brackets are words the translators supply for the sense ("so, too, does [the power of] every legislator"). They mark them as their own. A bracket is never an addition. Flag a bracket only if what it supplies is wrong (it reads the Latin in a sense it cannot have).
- References in parentheses are Suárez's references, set out in modern form, often completed or corrected by the translators ("(I.–II, qu. 90, art. 2)" for "1.2.q.90.ar.2."; a law of the Digest by its number). The translators' own additions to references have been taken out. Do not compare references: a different chapter number, a reference filled out, moved, or dropped is not a flag.
- Latin terms kept in Latin in the English ("ius", "lex", "ius gentium", "epieikeia", "a fortiori", "per se") are not problems.
- Long Latin periods are cut into several English sentences; "&" chains become lists; "ergo" becomes "therefore" or "hence"; the first person plural becomes "we" or "I". Doublets, inversions, and the turning of a passive into an active are free rendering.
- The italic subheadings (the translators' renderings of Suárez's side notes) are not in the pairs.
- Where the Latin as printed has an evident misprint and the English follows the obvious sense (the translators listed many errata), do not flag.

Task: flag only real divergences of sense: places where a reader who has only the English would come away with a claim, an argument, a distinction, a condition, or a fact that is not Suárez's. Ask of each candidate: does the English say something the Latin does not say, or fail to say something the Latin says, in a way that matters to the argument? If not, do not flag it.

Flag:
- mistranslation: the English says something the Latin does not (a negation lost or added, subject and object exchanged, a word read in the wrong sense, a quoted opinion given as Suárez's own or the reverse).
- shift: the English changes the force of a claim in a way that matters: "debet" (must) as "may", "probabilius" (more probable) as "certain", "semper" or "nunquam" dropped, "fere" or "per se" lost where the argument turns on it, a condition ("si", "nisi", "dummodo") lost or made absolute.
- omission: a clause or sentence with content of its own is missing in the English (not a repeated reference, an "&c.", a connective, or a word the English renders by its structure). Check the pairs before and after first.
- addition: the English adds a claim, an argument or an example that the Latin does not have, outside square brackets.
- terminology: a key term is rendered by a word that changes the concept in this passage, not merely by a different equivalent. Watch: lex and ius (ius as a right, "facultas moralis", rendered "law", or ius as law rendered "right"), ius naturale, ius gentium (law of nations as between peoples or as the law common to peoples), lex aeterna, lex positiva, praeceptum and consilium, obligatio, potestas (legislativa, iurisdictionis, directiva, coactiva, indirecta), iurisdictio, dominium, princeps, respublica, communitas perfecta, populus, consensus, voluntas and intellectus, ratio, honestum, bonum commune, consuetudo (de facto, de iure), mos, usus, praescriptio, epieikeia, dispensatio, interpretatio, abrogatio, derogatio, promulgatio, acceptatio, culpa and poena, in conscientia, infideles, haeretici, apostatae, bellum iustum, causa iusta, auctoritas.
- false friend: an English word whose modern sense misleads the reader here ("civil" for civilis, "nations" for gentes, "state", "commonwealth", "society", "custom", "prescription", "conscience", "faith", "penal", "people").

Do not flag: style, word order, punctuation, the choice between two good equivalents, a nuance that does not change what is claimed, square brackets, references, the print's spellings and abbreviations, a sentence cut differently, or what the alignment has put in the next pair.

Expect most units to have no flag at all. Across a batch, flags should come to well under one per unit, about one unit in three or fewer. Give at most two flags in a unit; if you find more, keep the two that change the sense most. A flag of severity 1 still needs a concrete change of sense, not a matter of taste. Do not invent problems, and do not flag a passage because it is hard.

For every flag give:
- sid, k (pair number)
- la: the exact Latin words concerned, copied from "la" (short, the problem phrase only)
- en: the exact English words concerned, copied from "en" ("" for an omission)
- type: one of mistranslation, shift, omission, addition, terminology, false friend
- severity: 1 (worth knowing, the sentence still says much the same), 2 (changes the sense of the sentence), 3 (changes the doctrine or an argument)
- note: one sentence in plain English giving a literal rendering of the Latin and saying what the English changes.

## How to work

Your message lists the batches: for each, an input file `work/suarez_en/flags/batch_NN.json` and an output file `work/suarez_en/flags/out/batch_NN.json` (paths from the repository root; `work/suarez_en/flags/manifest.json` lists them all). For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy phrases exactly: the merge tool (`tools/transcription/suarez_en_flags.py merge`) keeps only flags whose Latin stands in their pair and whose English stands in the pair or the pair before or after it.

Output per batch: `{"flags": [...], "checked": ["sid", ...]}`. Work through every item. When all batches are done, reply with one line per batch: items, flags by type.
