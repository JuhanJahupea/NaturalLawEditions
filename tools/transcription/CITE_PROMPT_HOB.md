# Hobbes's citations of Cicero and Justinian in *Leviathan* (1651): the place and the words

In Leviathan (London 1651) Hobbes names Cicero or Justinian's Institutions and gives what they say, in English. He names the author and the kind of text ("Cicero, in a publique pleading"), not the book and section. For each citation in your batch you have Hobbes's context (the words that name the source in [[ ]]) and one or more candidate passages of the Latin source. You decide which passage Hobbes renders, and give the matching words of both.

Input (one text file, path given): for each citation, `HOBBES:` his context, then `CANDIDATE <work> <place>:` the Latin passages.

For each citation decide:
- `row`: one of the candidates holds what Hobbes gives. Give `locus` (the candidate's work and place exactly as given after CANDIDATE, without the author: "De oratore 2.102", for Justinian the place as given, "Inst. 1.2.5"), `passage` (Hobbes's words that render or report it, copied exactly from HOBBES, one stretch, at most 300 characters; where Hobbes quotes the Latin, the Latin he quotes), `source` (the Latin words of the candidate that his words render, copied exactly, one stretch, at most 300 characters), `label` (`quotation`: he gives the Latin; `translation`: he gives it in English, close; `paraphrase`: he reports the sense), `confidence` 0.5-1.
- `none`: no candidate holds what he gives.

## How to work

Your message gives the input file and the output file. Read the input file with the Read tool, decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file.

Output: `{"items": [{"key", "verdict", "locus", "passage", "source", "label", "confidence", "reason"}]}`, one per citation, `key` copied exactly; `reason` one short sentence. When done, reply with one line: citations, rows / none.
