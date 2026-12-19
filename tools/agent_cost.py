# agent_cost.py [regex] [--since YYYY-MM-DD]: cost of this project's subagents, from the Claude Code transcripts
# (~/.claude/projects/<project>/<session>/subagents/agent-*.jsonl and .meta.json). One line per agent whose description matches
# the regex: model, turns, tokens (input, cache write, cache read, output) and the API-equivalent price in USD.
# The "subagent_tokens" of a task notification undercounts: the cost is the sum over turns, cache reads included.
# Prices per million tokens (input, cache write, cache read, output), as of 2026-12: Opus 4/5/0.2/20, Sonnet 2/2.5/0.1/10,
# Haiku 0.1/0.125/0.01/0.5. The Batch API halves them.
import sys, os, re, json, glob
P = {'opus': (4, 5, 0.2, 20), 'sonnet': (2, 2.5, 0.1, 10), 'haiku': (0.1, 0.125, 0.01, 0.5)}
args = [a for a in sys.argv[1:] if not a.startswith('--')]
pat = re.compile(args[0] if args else '.')
since = sys.argv[sys.argv.index('--since') + 1] if '--since' in sys.argv else ''
proj = os.path.join(os.path.expanduser('~'), '.claude', 'projects', re.sub(r'[^A-Za-z0-9]', '-', os.getcwd()))
rows = []
# agents of a workflow run sit one level down: subagents/workflows/<run id>/
for meta in glob.glob(os.path.join(proj, '*', 'subagents', '*.meta.json')) + glob.glob(os.path.join(proj, '*', 'subagents', 'workflows', '*', '*.meta.json')):
    desc = json.load(open(meta)).get('description', '')
    if not pat.search(desc): continue
    seen, first = {}, ''
    try:
        for line in open(meta[:-len('.meta.json')] + '.jsonl'):
            d = json.loads(line); m = d.get('message') or {}
            if isinstance(m, dict) and m.get('usage'):
                seen[m.get('id')] = (m.get('model', ''), m['usage']); first = first or d.get('timestamp', '')
    except FileNotFoundError: continue
    if not seen or first[:10] < since: continue
    model = next(iter(seen.values()))[0]
    fam = next((f for f in P if f in model), 'opus')
    t = [sum(u.get(k, 0) for _, u in seen.values()) for k in ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens', 'output_tokens')]
    rows.append((first[:16], desc, fam, len(seen), *t, sum(a * b for a, b in zip(t, P[fam])) / 1e6))
for r in sorted(rows): print('%s %-44.44s %-6s turns %3d  in %6d  cw %8d  cr %9d  out %7d  $%.3f' % r)
print('%d agents, $%.2f' % (len(rows), sum(r[-1] for r in rows)))
