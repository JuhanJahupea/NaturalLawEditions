# Changelog: wolff-jus-gentium-1749

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-02)

First version. The transcription of the 1749 print (`texts/wolff-jus-gentium-1749/`) becomes an edition. Built by `tools/transcription/jg_data.py` and `tools/convert_wolff_jus_gentium_1749.py`.

- Units: the Praefatio (Praef.1, from the MDZ copy), Prolegomena §§ 1–26 (Prol.1–26) and capita I–IX, §§ 27–1068 (JG.27–1068). The print has § 392 twice and no § 393: the second § 392 is JG.392bis. 1,069 units.
- Wolff's marginal summaries are the units' summaries (1,067 units).
- Wolff's references to this work, "(§. 905.)", are links: 2,277. References that name another work keep their numbers as text.
- The printed heading "§. n." is dropped; the viewer shows the number.
- Each page carries its scan in the MDZ copy (bsb10008059); the page links open it there.
- English: Drake's translation (1934) as revised by Ahnert (Liberty Fund, 2017), aligned by sentence within each unit (7,718 groups; 7,494 one to one). The English follows the edition of 1764; its § 393 is JG.392bis. The editors' notes and the marginal references are left out.
- Vattel's *Droit des gens*: the 3,153 rows of `reuse/vattel-1773__wolff-jus-gentium-1749.json` now point to the units, and each § lists the Vattel sections that reuse it.
- The edition of 1764 is not collated (`docs/NLEC_PLAN.md`, decisions of 2026-12-02).
