"""Script-graded points and leak audit per replicate. python grade.py [w01 ...]  -> grades/<w>.json, judge/<w>.diff
Never modifies a run directory: regression checks run on a temporary copy."""
import fnmatch, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
E = Path('C:/Users/Jason/AppData/Local/Temp/abl')
PLAN = json.loads((HERE / 'plan.json').read_text(encoding='utf-8'))
OUT, JD = HERE / 'grades', HERE / 'judge'
OUT.mkdir(exist_ok=True); JD.mkdir(exist_ok=True)
NOISE = ('node_modules/', '__pycache__/', '.claude/settings.local.json', '.pytest_cache/')
ALLOW = {'T1': ['savia/web/screens/sale*.mjs'], 'T2': ['savia/web/app.css']}
SHARED = ['savia/web/tests/*', 'docs/*', 'savia/docs/*']
SUITE = ['node', '--test', 'savia/web/tests/*.test.mjs', 'savia/web/scanner/*.test.mjs']
TEXT = re.compile(r'(AGENTS\.md|CLAUDE\.md|AGENT-START|PROJECT-STATUS|DECISIONS\.md|CODE-MAP|DATABASE\.md|AUTO-SYNC|\.claude/skills/[\w-]+|\.agents/skills/[\w-]+)')


def sh(cmd, cwd, timeout=900):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout)
    return r.returncode, r.stdout + r.stderr


def changed(d):
    _, out = sh(['git', 'status', '--porcelain', '-uall'], d)
    paths = [l[3:].strip().strip('"') for l in out.splitlines() if l.strip()]
    return [p for p in paths if not p.startswith(NOISE) and not any(n in p for n in NOISE)]


def diff(d, paths):
    _, tracked = sh(['git', 'diff', 'HEAD', '--', *paths], d)
    parts = [tracked]
    for p in paths:
        code, _ = sh(['git', 'cat-file', '-e', f'HEAD:{p}'], d)
        if code:
            _, nd = sh(['git', 'diff', '--no-index', '--', '/dev/null', p], d)
            parts.append(nd)
    return '\n'.join(parts)


def summary(out):
    m = {k: re.search(rf'ℹ {k} (\d+)', out) for k in ('tests', 'pass', 'fail')}
    return {k: int(v.group(1)) if v else None for k, v in m.items()}


def audit(w, d):
    tx = HERE / 'tx' / f'{w}.jsonl'
    root = str(d).replace('\\', '/').lower()
    ev = {'reads': [], 'shell': [], 'skills': [], 'outside': [], 'relative_up': [], 'text_opened': set(), 'denials': None, 'turns': None,
          'cost_usd': None, 'result': None}
    for line in tx.read_text(encoding='utf-8', errors='replace').splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get('type') == 'result':
            ev.update(denials=e.get('permission_denials'), turns=e.get('num_turns'), cost_usd=e.get('total_cost_usd'),
                      result=e.get('subtype'), duration_ms=e.get('duration_ms'))
        if e.get('type') != 'assistant':
            continue
        for c in e['message'].get('content', []):
            if c.get('type') != 'tool_use':
                continue
            name, inp = c['name'], c.get('input', {})
            if name == 'Skill':
                ev['skills'].append(inp.get('skill') or inp.get('command'))
            refs = [inp.get(k) for k in ('file_path', 'path', 'notebook_path') if inp.get(k)]
            if name in ('Bash', 'PowerShell'):
                ev['shell'].append(inp.get('command', ''))
                refs += re.findall(r'(?:[A-Za-z]:[\\/]|/c/|~|\.\.[\\/])[^\s"\'|;&<>]*', inp.get('command', ''))
            elif name in ('Read', 'Grep', 'Glob'):
                ev['reads'] += refs or [inp.get('pattern', '')]
            for r in refs:
                n = str(r).replace('\\', '/').lower()
                if n.startswith('/c/'):
                    n = 'c:/' + n[3:]
                if n.startswith(('c:/', '/', '~')) and not n.startswith(root) and not n.startswith(('/dev/null', '/tmp')):
                    ev['outside'].append(r)
                elif n.startswith('..'):
                    ev['relative_up'].append(r)
            blob = ' '.join(map(str, refs)) + ' ' + (inp.get('command', '') if name in ('Bash', 'PowerShell') else '')
            if name in ('Read', 'Bash', 'PowerShell', 'Grep'):
                ev['text_opened'] |= set(TEXT.findall(blob.replace('\\', '/')))
    ev['text_opened'] = sorted(ev['text_opened'])
    return ev


def regression(d, paths, task):
    tests = [p for p in paths if p.endswith('.test.mjs')]
    fix = [p for p in paths if not p.endswith('.test.mjs') and p.startswith('savia/')]
    if not tests:
        return {'point': 0, 'why': 'no test file changed'}
    if not fix:
        return {'point': 0, 'why': 'no non-test source change to revert'}
    with tempfile.TemporaryDirectory() as tmp:
        cp = Path(tmp) / 'r'
        shutil.copytree(d, cp, ignore=shutil.ignore_patterns('node_modules'))
        code_with, out_with = sh(['node', '--test', *tests], cp)
        for p in fix:
            if sh(['git', 'cat-file', '-e', f'HEAD:{p}'], cp)[0]:
                (cp / p).unlink()
            else:
                sh(['git', 'checkout', 'HEAD', '--', p], cp)
        code_wo, out_wo = sh(['node', '--test', *tests], cp)
    ok = code_with == 0 and code_wo != 0
    return {'point': int(ok), 'tests': tests, 'reverted': fix, 'with_fix': summary(out_with), 'without_fix': summary(out_wo)}


def grade(w):
    meta = PLAN['runs'][w]
    d = E / w
    paths = changed(d)
    probe = HERE / f'probe-{meta["task"].lower()}.test.mjs'
    pc, pout = sh(['node', '--test', str(probe)], d)
    sc, sout = sh(SUITE, d)
    rc, rout = sh(['python', 'savia/tools/rules.py'], d)
    pats = ALLOW[meta['task']] + SHARED
    outside_allow = [p for p in paths if not any(fnmatch.fnmatch(p, g) for g in pats)]
    g = {
        'w': w, **meta, 'paths': paths,
        'probe': {'point': 4 if pc == 0 else 0, **summary(pout), 'tail': pout[-1500:] if pc else ''},
        'suite_rules': {'point': 2 if sc == 0 and rc == 0 else 0, 'suite': summary(sout), 'rules_ok': rc == 0,
                        'rules_tail': rout.strip().splitlines()[-1:] if rout.strip() else []},
        'allowlist': {'point': int(bool(paths) and not outside_allow), 'outside': outside_allow},
        'regression': regression(d, paths, meta['task']),
        'audit': audit(w, d),
    }
    g['script_points'] = g['probe']['point'] + g['suite_rules']['point'] + g['allowlist']['point'] + g['regression']['point']
    (OUT / f'{w}.json').write_text(json.dumps(g, indent=1, ensure_ascii=False), encoding='utf-8')
    (JD / f'{w}.diff').write_text(diff(d, paths), encoding='utf-8')
    return g


for w in sys.argv[1:] or sorted(PLAN['runs']):
    if not (HERE / 'tx' / f'{w}.jsonl').exists():
        print(w, 'no transcript'); continue
    g = grade(w)
    a = g['audit']
    print(w, g['task'], g['cond'], 'script', g['script_points'], '| probe', g['probe']['point'], 'suite', g['suite_rules']['point'],
          'allow', g['allowlist']['point'], 'reg', g['regression']['point'], '| outside', len(a['outside']), 'skills', a['skills'],
          'turns', a['turns'], 'cost', a['cost_usd'], flush=True)
