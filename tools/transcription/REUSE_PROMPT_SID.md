# Shared wording: Sidney's *Discourses Concerning Government* (London 1698) and the texts of the collection

Sidney wrote the *Discourses* about 1681–1683 in answer to Sir Robert Filmer's *Patriarcha* (London 1680). He quotes Filmer often, usually in italics, with "says he" or "our Author". He also quotes Latin authors (Tacitus, Livy, Cicero, Seneca, the poets) and names Grotius, Hooker, Bracton and others. A script found passages where Sidney's text and a text of the collection share a run of four content words or more. You judge each candidate.

## The input

Your batch file lists candidates. For each: Sidney's unit (text or note) and the number of words shared; SIDNEY: his passage with the shared words in ⟦ ⟧ and the text around them; SOURCE: the text id, the place, and the source's passage with the shared words in ⟦ ⟧. The spelling is that of each print; long s is s.

The texts: `filmer-patriarcha-1680` is Filmer's *Patriarcha* (1680), the book Sidney answers. `tyrrell-patriarcha-1681` (James Tyrrell, *Patriarcha non Monarcha*, 1681) and `locke-two-treatises-1764` (Locke, *Two Treatises of Government*, 1690, in the edition of 1764) answer Filmer too and quote him: where Sidney and Tyrrell or Locke share Filmer's words, or a text all of them quote, the verdict is `shared`. Sidney wrote before Locke's book was printed (1690) and did not quote it; whether he used Tyrrell is open, so judge Tyrrell candidates on the evidence. `filmer-tracts-1679` is Filmer's other tracts in the collected volume of 1679 (the work and page are given; the source shows the page and the next page); Sidney quotes them too, chiefly the *Observations upon Aristotles Politiques* and the *Anarchy*. `hooker-laws-1888` is Hooker, *Laws of Ecclesiastical Polity*, the sections Locke quotes. `latin` is Cicero or Seneca (the work and place are given), `justinian` the Digest, Code or Institutes. The others are editions of the collection, most of them later than 1698 (Hutcheson, Kames, Millar, Vattel, De Lolme and others): such a text may quote Sidney, or quote the same third text.

## Verdicts

- `quotation`: Sidney quotes the source: he sets the words off (italics in the text are not shown, but "says he", "our Author", "he tells us", a name, a reference or a Latin quotation in an English text show it), or he answers the source's words as the source's. For Filmer, his paraphrase of a sentence of *Patriarcha* that keeps its words counts.
- `borrowing`: Sidney's words follow the source without any mark that he quotes.
- `shared`: both texts quote or use a third text (the Bible, a Latin author, a statute, a maxim); or the source is later than 1698 and quotes Sidney (then say so in `reason`: the row would belong to that edition).
- `phrase`: a set phrase or formula that many texts use ("the Laws of God and Nature", "the good of the People").
- `noise`: the shared words are chance.

For `quotation` and `borrowing`, check that the ⟦ ⟧ stretch is the quotation. If the quotation runs longer or shorter than the marked words, give its first and last words in Sidney's text in `sidneyFrom` and `sidneyTo` (each a few words that occur once in his passage as shown), and the same for the source in `sourceFrom` and `sourceTo`. Otherwise leave them out.

## Output

Write one JSON file with the Write tool, at the output path given:

```
{"items": [
 {"id": "R0001", "verdict": "quotation", "confidence": 0.95, "reason": "Sidney quotes Cicero, De officiis 2.28, and names him.", "locus": "De officiis 2.28"},
 {"id": "R0002", "verdict": "phrase", "confidence": 0.8, "reason": "'the Laws of God and Nature' is a set phrase."}
]}
```

- One entry for every candidate, in order. `confidence` from 0 to 1. `reason`: one or two short sentences, facts only.
- `locus`: for a quotation of Filmer, the place in *Patriarcha* if Sidney names it (chapter or section); for the Latin, the work and place as given in SOURCE. Otherwise leave it out.

Read the input file with the Read tool. Do not run scripts or shell commands and do not open other files. When done, reply with one line: the batch, the number of candidates, how many quotation or borrowing.
