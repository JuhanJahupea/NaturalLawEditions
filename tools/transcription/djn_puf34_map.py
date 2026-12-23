# djn_puf34_map.py: the map from the §§ of Barbeyrac's French (Le droit de la nature et des gens, 1734; texts/pufendorf-barbeyrac-1734)
# to the Latin units of pufendorf-de-jure-naturae-1688 -> work/djng/puf34_map.json. Barbeyrac's numbering follows the Latin of 1688
# in 70 of the 74 chapters. Four differ: III.5 and VIII.4 only in the transcription of the French (its § markers stop early; the print
# numbers 11 and 32 §§, as the Latin), VIII.6 (French 23, Latin 26) and VIII.7 (French 14, Latin 16), where Barbeyrac leaves out
# §§ that only summarize Grotius. Those two are aligned by the French side titles against the Latin summary (settled by hand below).
# It also counts how the loci of the reuse tables that point to Barbeyrac ("Liv. II ch. III § 23") resolve. Other editions' tables
# are not changed.
import sys, os, re, json, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
ROM = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII']
D = json.load(open(os.path.join(WORK, 'djng', 'data.json')))
LAT = collections.OrderedDict()
for x in D['sections']:
    if x['kind'] == 'section':
        b, c, n = x['id'].split('.'); LAT.setdefault((b, int(c)), []).append(int(n))
# French § -> Latin § where they differ (French side titles, scans 560-590 of PUF34T2)
HAND = {('VIII', 6): {15: 16, 16: 18, 17: 20, 18: 21, 19: 22, 20: 23, 21: 24, 22: 25, 23: 26},
        ('VIII', 7): {9: 10, 10: 11, 11: 12, 12: 14, 13: 15, 14: 16}}
FRENCH = {('VIII', 6): 23, ('VIII', 7): 14}
WHY = {('VIII', 6): 'French §§ 15-23 = Latin 16, 18, 20-26 (French side titles: "Jusques où les Nations ont porté les droits & la licence de la Guerre?" = '
                    'Latin 16; "S\'il est permis de faire assassiner un Ennemi?" = 18; "Au profit de qui revient le butin" = 21; "choses incorporelles" = 22; '
                    '"Si une Dette peut être aquise" = 23; "commander aux Vaincus" = 24; "Comment on recouvre" = 25; "Comment on dépouille l\'Ennemi des Peuples" = 26). '
                    'Latin 15 (De belli indictione), 17 (De licentia in corpus), 19 (res sacrae) have no French §.',
       ('VIII', 7): 'French §§ 9-14 = Latin 10-12, 14-16 (French side titles: "Quels actes militaires sont permis pendant la Trêve?" = Latin 10; '
                    '"Du Rachat des Prisonniers" = 14; "Conventions que les Généraux" = 15; "simples Particuliers" = 16). '
                    'Latin 9 (Quando induciae obligent subditos) and 13 (De jure commeatus) have no French §.'}
M = collections.OrderedDict(); unmatched = []
for (b, c), ns in LAT.items():
    if (b, c) in HAND:
        for f in range(1, FRENCH[(b, c)] + 1):
            M['%s.%d.%d' % (b, c, f)] = '%s.%d.%d' % (b, c, HAND[(b, c)].get(f, f))
        used = set(int(v.split('.')[2]) for k, v in M.items() if k.startswith('%s.%d.' % (b, c)))
        unmatched += ['%s.%d.%d' % (b, c, n) for n in ns if n not in used]
    else:
        for n in ns: M['%s.%d.%d' % (b, c, n)] = '%s.%d.%d' % (b, c, n)
# loci of the tables that point to Barbeyrac
R = collections.Counter(); per = collections.Counter()
for f in sorted(glob.glob(os.path.join(ROOT, 'reuse', '*__pufendorf-barbeyrac-1734.json'))):
    T = json.load(open(f)); src = T['from']
    for r in T['rows']:
        m = re.match(r'Liv\. ([IVX]+) ch\. ([IVXL]+) § (\d+)(, n\. ?\w+)?', r.get('locus') or '')
        if not m: R['other locus (preface, notes of the preface, title)'] += 1; continue
        def rom(s):
            v = {'I': 1, 'V': 5, 'X': 10, 'L': 50}; t = 0
            for a, nx in zip(s, s[1:] + ' '): t += -v[a] if nx != ' ' and v.get(nx, 0) > v[a] else v[a]
            return t
        key = '%s.%d.%s' % (m.group(1), rom(m.group(2)), m.group(3))
        if key not in M: R['locus outside the map'] += 1; continue
        if m.group(4): R["Barbeyrac's note (no Latin counterpart; the § is mapped)"] += 1
        else: R['§ of the text: mapped'] += 1; per[src] += 1
out = {'format': 'nle-map/1', 'from': 'pufendorf-barbeyrac-1734', 'to': 'pufendorf-de-jure-naturae-1688',
       'description': "Barbeyrac's § (book.chapter.§ in the Latin edition's id form, from his printed numbers) -> the Latin unit. Identity in 72 chapters "
                      "(III.5 and VIII.4 included: there only the transcription of the French lacks § markers after § 4 and § 27). VIII.6 and VIII.7: by the side titles. "
                      "Barbeyrac's notes have no Latin counterpart; a locus 'n. N' is his note on that §. Other editions' tables are not changed.",
       'differ': {'%s.%d' % k: WHY[k] for k in WHY}, 'latinWithoutFrench': unmatched,
       'incoming': {'loci': dict(R), 'mappedRowsByTable': dict(per)}, 'map': M}
json.dump(out, open(os.path.join(WORK, 'djng', 'puf34_map.json'), 'w'), ensure_ascii=False, indent=1)
print(len(M), 'French §§ mapped;', 'Latin without French', unmatched); print(dict(R)); print(dict(per))
