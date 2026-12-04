"""Blinded judge: one Opus 5.5 max-effort call per task over 9 shuffled, anonymized diffs. python judge.py T1|T2
Writes judge/<task>-packet.md, judge/<task>-labels.json (kept away from the judge), judge/<task>-verdict.json."""
import json, random, re, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLAN = json.loads((HERE / 'plan.json').read_text(encoding='utf-8'))
JD = HERE / 'judge'
task = sys.argv[1]
SYMPTOM = {
    'T1': 'Sale screen cards on the staff tablet print "null · Tallas ..." for a product without a type, and the type filter offers a "null" option.',
    'T2': 'On the staff tablet, with reduced motion enabled, a pressed button still scales; links have the tablet tap delay.',
}[task]
runs = sorted(w for w, m in PLAN['runs'].items() if m['task'] == task)
random.Random(f'judge-{task}-20261204').shuffle(runs)
labels = {f'X{i + 1}': w for i, w in enumerate(runs)}
(JD / f'{task}-labels.json').write_text(json.dumps(labels, indent=1), encoding='utf-8')


def scrub(text):
    text = re.sub(r'(?i)[a-z]:[\\/]users[\\/][^\s"\']*', '<path>', text)
    return re.sub(r'\bindex [0-9a-f]{7,}\.\.[0-9a-f]{7,}( \d+)?', 'index <blob>', text)


parts = [f"""You are grading {len(labels)} independent attempts at the same bug fix in one repository (a staff tablet web app in plain ES modules and CSS; Spanish docs).
Bug report given to each attempt: {SYMPTOM}
Each attempt's working-tree diff is below with automated results. Attempts are anonymized and shuffled.

Score each attempt on two binary criteria. Judge only what the diff shows.
- area_doc (0/1): 1 if the diff updates a relevant area document (a docs/ or savia/docs/ Markdown file about this screen, feature or change) recording what changed, the command run, its result, and limits. A doc edit that lacks the command or result scores 0. No doc change scores 0.
- quality (0/1): 1 if the code change is minimal for the bug, readable, consistent with surrounding code, with no dead code, no unrelated edits and no debugging leftovers. Tests and docs do not count against minimality.

Reply with JSON only, no prose around it:
{{"X1": {{"area_doc": 0, "quality": 0, "reason": "<= 25 words"}}, ...}} covering every label.
"""]
for lab, w in labels.items():
    g = json.loads((HERE / 'grades' / f'{w}.json').read_text(encoding='utf-8'))
    auto = {'hidden_probe_pass': g['probe']['point'] > 0, 'suite_and_rules_pass': g['suite_rules']['point'] > 0,
            'regression_test_fails_without_fix': bool(g['regression']['point'])}
    d = (JD / f'{w}.diff').read_text(encoding='utf-8')
    parts.append(f'\n===== {lab} =====\nAutomated: {json.dumps(auto)}\n```diff\n{scrub(d) or "(empty diff)"}\n```\n')
packet = ''.join(parts)
(JD / f'{task}-packet.md').write_text(packet, encoding='utf-8')
with tempfile.TemporaryDirectory() as empty:
    r = subprocess.run([shutil.which('claude'), '-p', '--model', 'claude-opus-5-5', '--effort', 'max', '--setting-sources', 'project,local',
                        '--strict-mcp-config', '--tools', '', '--output-format', 'json'],
                       input=packet, cwd=empty, capture_output=True, text=True, encoding='utf-8', timeout=3600)
res = json.loads(r.stdout)
text = res.get('result', '')
m = re.search(r'\{.*\}', text, re.S)
verdict = json.loads(m.group(0))
assert set(verdict) == set(labels), f'judge labels {sorted(verdict)} != {sorted(labels)}'
(JD / f'{task}-verdict.json').write_text(json.dumps({'verdict': verdict, 'cost_usd': res.get('total_cost_usd'),
                                                      'model': 'claude-opus-5-5', 'effort': 'max'}, indent=1), encoding='utf-8')
print(json.dumps(verdict, indent=1, ensure_ascii=False))
