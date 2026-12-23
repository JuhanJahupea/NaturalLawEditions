# djn_fr_remap.py OLD_TEXT NEW_TEXT ENGLISH OUT: carry the Latin sentence spans ("fr") of the English layer of Pufendorf,
# De jure naturae et gentium (1688) over a change of the Latin text (the slips settled by djn_slipcheck.py apply). Each span is
# mapped through a character diff of the old and the new unit text, so the sentences, the groups ("align") and the flags stay
# as they are. Writes the layer to OUT; it does not touch layers/english.json. Run with python3 -I.
import sys, json, difflib
old_t, new_t, eng, out = sys.argv[1:5]
A = {u['id']: u.get('text', '') for u in json.load(open(old_t))['units']}
B = {u['id']: u.get('text', '') for u in json.load(open(new_t))['units']}
E = json.load(open(eng)); n = 0
for uid, e in E['units'].items():
    a, b = A.get(uid), B.get(uid)
    if a is None or b is None or a == b: continue
    ops = difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
    def m(p, end):
        for op, i1, i2, j1, j2 in ops:
            if i1 <= p < i2 or (p == i2 and op == 'equal' and end):
                return j1 + (p - i1) if op == 'equal' else (j2 if end else j1)
        return len(b)
    fr = [[m(x, False), m(y, True)] for x, y in e['fr']]
    if fr != e['fr']: e['fr'] = fr; n += 1
with open(out, 'w', encoding='utf-8') as f: json.dump(E, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')   # as ken_align.py writes it
print(n, 'units with spans carried over ->', out)
