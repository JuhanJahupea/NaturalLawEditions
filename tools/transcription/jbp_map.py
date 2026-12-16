# jbp_map.py: the loci of Barbeyrac's French (GRO24, Le droit de la guerre et de la paix, Amsterdam 1724) that translate a unit of
# Grotius, De iure belli ac pacis (Amsterdam 1646; edition grotius-de-jure-belli-1646).
#  - Books I-III: GRO24 numbers the §§ as the Latin chapter summaries, except I.2, where its §§ 9-10 are Latin § IX (as the English of
#    1738), and II.15, where its § 18 is the last sentence of Latin § XVII.
#  - Discours préliminaire §§ 1-63 against the 62 §§ of the Latin units (the division of the English of 1738): §§ 1-54 the same;
#    § 55 ("Je défére beaucoup aux décisions des prémiers") is the second half of Prol.54; §§ 56-63 are Prol.55-62. Read from the
#    openings of the French and English §§ (2026-12-08).
#  - Grotius's dedication to Louis XIII is not in GRO24 (its Épître is Barbeyrac's own).
import re
def _rom(n):
    out = ''
    for v, s in ((100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
        while n >= v: out += s; n -= v
    return out
JOIN = {('I', 2, 9): [9, 10], ('II', 15, 17): [17, 18]}
def gro24(uid):
    m = re.fullmatch(r'Prol\.(\d+)', uid)
    if m:
        n = int(m.group(1))
        fr = [n] if n < 54 else [54, 55] if n == 54 else [n + 1]
        return ['Discours préliminaire § %d' % x for x in fr]
    m = re.fullmatch(r'(I|II|III)\.(\d+)\.(\d+)', uid)
    if not m or m.group(3) == '0': return []
    b, c, n = m.group(1), int(m.group(2)), int(m.group(3))
    return ['Liv. %s ch. %s § %d' % (b, _rom(c), x) for x in JOIN.get((b, c, n), [n])]
