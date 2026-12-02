# Vattel, *Amusemens de littérature, de morale et de politique* (La Haye 1765)

Page transcription of the *Dialogue entre le Prince de \*\*\*\*\*\*\* & son Confident, sur quelques parties essentielles de l'Administration publique*, the second piece of the collection.

| File | Scans | Copy | Contents |
|---|---|---|---|
| `AMU65.json` | 29 pages (PDF pp. 30–58) | BCU Lausanne copy, Google Books PDF, 126 pages (the editor's copy) | Dialogue, printed pp. 20–48 |

The *Amusemens* reissue the *Mélanges de littérature, de morale et de politique* (Neuchâtel 1760). Kapossy and Whatmore call it "an identical copy … republished under the title, Amusemens" (*History of European Ideas* 34, 2008, 77–103). The first text page (p. 1) still has the caption title "MELANGES DE MORALE ET DE POLITIQUE". Liberty Fund's translation (*The Law of Nations*, 2008, pp. 783–796) cites this printing, pp. 21–48.

## Method

- One Claude Sonnet reader, prompt `tools/transcription/TRANSCRIBE_PROMPT_AMU65.md` (derived from the *Loisir* prompt). Diplomatic: spelling, accents, capitals and punctuation as printed; long s as `ſ`; line breaks and line-end hyphens kept; italics as `<i>…</i>`; small capitals as capitals; the asterisks that stand for names kept in their number.
- No numbered paragraphs. The opening narration is italic; each speech opens with its speaker, LE PRINCE. or LE COMTE. (64 speeches).
- Page format: as `texts/vattel-loisir-1747/LOI47.json` (`scan`, `kind`, `page`, `head`, `body`, `notes`, `catch`, `catch_notes`, `sig`, `notes_scan`).

## Checks

- `tools/transcription/qc_pages.py AMU65`: printed page = scan − 10 on every page; every catchword leads into the next page; agreement with the Google OCR layer of the PDF (words of six letters or more, folded) median 1.00, lowest 0.94.
- Second reading by Claude Opus against the same images (`tools/transcription/CHECK_PROMPT_PAGES.md`), all 29 pages, 5,162 words: 18 changes. One word misread ("paroiture" for "paroitre"); eight accents (the print's "intèrêt", "règner", "vüe"); three punctuation; three italic boundaries; two long s; one catchword written as the last body line.
