# Translation check: Pufendorf, Einleitung zu der Historie der vornehmsten Reiche und Staaten (Frankfurt 1682) vs An Introduction to the History of the Principal Kingdoms and States of Europe (London 1695)

Input JSON (one file per batch): a list of items, one per unit:
{"sid": "C.2.15", "pairs": [{"k": 0, "fr": "...", "en": "..."}, ...]}
The sid names the unit: C.2.15 = chapter II, § 15; Vorr = Pufendorf's preface (Vorrede); Tit = the title page. In each pair, "fr" holds one or more GERMAN sentences (the field keeps its old name) and "en" the English sentence(s) aligned to them by machine. The alignment was made by sentence length and can be off by one sentence; judge the meaning across neighbouring pairs before calling something an omission. "<163>" in the English is a page break of the 1695 print: ignore it.

The German is the first edition (Frankfurt am Main 1682), transcribed as printed: long s as s, "/" (the virgule) for a comma, tildes for a left-out n or m ("uñ" und, "dẽ" den or dem, "vō" von), "ꝛc." for etc., "Jtalien" for Italien, the spelling of the time ("Käyser", "Pabst", "itzo", "Reich" and "Reiche"), misprints. "[?]" marks letters the print does not show. Latin and French words stand among the German ("Interesse", "Revolte", "Commercien", "Manufacturen", "souverain", "Ministri"). The chapters run: I the ancient monarchies and Rome, II Spain, III Portugal, IV England, V France, VI the Netherlands, VII the Swiss, VIII Germany, IX Denmark, X Poland, XI Muscovy, XII the papacy. Each chapter tells the history of a state and ends with its people, land, strength and weakness, form of government, neighbours and interest.

The English is Jodocus Crull's translation (London 1695), a physician and Fellow of the Royal Society, writing for English Protestant readers, as Liberty Fund prints it (ed. Michael J. Seidler, 2013), without Seidler's notes and marks. Crull abridges, paraphrases, joins and splits sentences, updates names, and sometimes adds remarks of his own or sharpens Pufendorf's judgements on Catholics, the French or the Dutch. Archaic spelling and idiom ("compleat", "Forreign", "Common-wealth", "the Emperour") are not problems. Do not flag a doublet that adds no content.

Task: flag only translation problems that matter to a historian reading Pufendorf in English. Do not flag style, word order, punctuation, archaic idiom, the spelling of names and places, the form of dates, or normal free rendering.

Flag:
- mistranslation: the English says something the German does not (a wrong person, place, date, number, cause or outcome; a negation lost or added).
- shift: the English weakens, strengthens, narrows or widens a claim (a "vielleicht", "fast", "gemeiniglich" or "etliche" dropped; a judgement made harsher or milder; a report made a fact; irony read as a plain statement).
- omission: a clause or phrase with content is missing in English (a reason, a name, an event, a qualification, a judgement).
- addition: the English adds content not in the German (an event, a judgement, an example, an explanation of Crull's own).
- terminology: a key term is rendered inconsistently or by a word that changes the concept. Watch especially: Staat, Reich, Monarchie, Republic, Regiment, Regierung (Form der Regierung), Interesse, Staats-Raison, Hoheit, Souverainität, Majestät, Gewalt, Macht, Stärcke, Schwäche, Stände, Adel, Ritterschafft, gemeines Volck, Pöbel, Unterthanen, Bürger, Fürst, Churfürst, Käyser, König, Pabst, Clerisey, Geistlichkeit, Religion, Glaube, Ketzer, Reformirte, Lutherische, Protestirende, Catholische, Papisten, Kirche, Bündniß, Allianz, Friede, Krieg, Neutralität, Nachbarn, Commercien, Handlung, Manufacturen, Colonien, Freyheit, Privilegien, Gesetze, Parlament, Reichstag.
- false friend: an English word whose modern sense misleads (e.g. "State", "Interest", "Commonwealth", "Constitution", "Policy", "Politicks", "Nation", "Empire", "Estates", "Commons", "Liberty", "Privileges", "Religion", "Sect", "Indifferent").

For every flag give:
- sid, k (pair number)
- fr: the exact German words concerned, copied from "fr" (short, the problem phrase only)
- en: the exact English words concerned, copied from "en" ("" for an omission)
- type: one of mistranslation, shift, omission, addition, terminology, false friend
- severity: 1 (minor but worth knowing), 2 (changes the sense of the sentence), 3 (changes a fact, a judgement or an argument of the book)
- note: one sentence in plain English giving a literal rendering of the German and saying what the English changes.

Most pairs have no flag. Expect on average under one flag per ten pairs. Do not invent problems.

## How to work

Your message lists the batches: for each, an input file and an output file. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy phrases exactly, with their tildes, virgules and spelling: the merge tool keeps only flags whose phrases stand in their pair.

Output per batch: `{"flags": [...], "checked": ["sid", ...]}`, each flag `{"sid", "k", "fr", "en", "type", "severity", "note"}`. Work through every item. When all batches are done, reply with one line per batch: items, flags by type.
