"""Build ablation bases and replicate checkouts.
python build.py <repo> <eval_root>
Each base is a standalone Git repo with one root commit: no history, no hooks, no remote.
Directory names are neutral; the condition map is written next to this script, never under eval_root."""
import io, json, os, random, shutil, subprocess, sys, tarfile
from pathlib import Path

REPO, E = Path(sys.argv[1]), Path(sys.argv[2])
HERE = Path(__file__).resolve().parent
SRC_SHA, PRUNED_SHA = '5f7ecfb1', 'bc1b1f55'
NOHOOK = HERE / 'nohooks'
NOHOOK.mkdir(exist_ok=True)


def git(*a, cwd=REPO, binary=False):
    r = subprocess.run(['git', *a], cwd=cwd, capture_output=True, check=True)
    return r.stdout if binary else r.stdout.decode('utf-8')


def blob(sha, path):
    return git('show', f'{sha}:{path}', binary=True)


def extract(dst):
    data = git('archive', '--format=tar', SRC_SHA, '--', '.', ':(exclude)dist', ':(exclude)build-inputs', binary=True)
    with tarfile.open(fileobj=io.BytesIO(data)) as t:
        t.extractall(dst, filter='data')


def put(root, path, data):
    p = root / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)


def bug_T1(root):
    assert not git('diff', '85b06e94', SRC_SHA, '--', 'savia/web/screens/sale.mjs', 'savia/web/screens/sale-logic.mjs')
    for f in ('savia/web/screens/sale.mjs', 'savia/web/screens/sale-logic.mjs'):
        put(root, f, blob('85b06e94^', f))
    (root / 'savia/web/tests/product-type-label.test.mjs').unlink()
    (root / 'docs/progress/20261201T031307860175Z-2eeb73b621.json').unlink()
    doc = root / 'docs/local-run-20261130/README.md'
    text = doc.read_text(encoding='utf-8')
    start, end = text.index('## Corrección incluida'), text.index('## Evidencia')
    text = text[:start] + text[end:]
    text = '\n'.join(l for l in text.split('\n') if 'product-type-label' not in l and 'ninguna con `null`' not in l)
    doc.write_text(text, encoding='utf-8')


def bug_T2(root):
    for f in ('savia/web/app.css', 'savia/web/tests/mobile-native.test.mjs', 'docs/mobile-native-20261201/README.md',
              'docs/mobile-native-20261201/after.json', 'docs/PROJECT-STATUS.md'):
        put(root, f, blob('b6375c54', f))
    (root / 'docs/progress/20261201T081605499432Z-0dc74f91b8.json').unlink()


def text_A(root):
    skills = REPO / '.claude/skills'
    shutil.copytree(skills, root / '.claude/skills')


def text_B(root):
    put(root, 'AGENTS.md', blob(PRUNED_SHA, 'AGENTS.md'))
    put(root, 'docs/AGENT-START.md', blob(PRUNED_SHA, 'docs/AGENT-START.md'))
    shutil.rmtree(root / '.agents/skills')


def text_C(root):
    lines = blob(PRUNED_SHA, 'AGENTS.md').decode('utf-8').split('\n')
    lines = [l for l in lines if not l.startswith(('Entrada:', 'Código:'))]
    put(root, 'AGENTS.md', '\n'.join(lines).encode('utf-8'))
    (root / 'docs/AGENT-START.md').unlink()
    shutil.rmtree(root / '.agents/skills')


def init(root):
    g = lambda *a: git('-c', f'core.hooksPath={NOHOOK}', *a, cwd=root)
    g('init', '-q', '-b', 'work')
    g('config', 'user.name', 'eval'); g('config', 'user.email', 'eval@invalid')
    g('config', 'core.hooksPath', str(NOHOOK)); g('config', 'core.autocrlf', 'false')
    g('add', '-A')
    g('commit', '-q', '-m', 'base')
    return g('rev-parse', 'HEAD').strip()


E.mkdir(parents=True, exist_ok=True)
rng = random.Random(20261204)
plan = {'src_sha': SRC_SHA, 'pruned_sha': PRUNED_SHA, 'bases': {}, 'runs': {}}
for task, bug in (('T1', bug_T1), ('T2', bug_T2)):
    for cond, text in (('A', text_A), ('B', text_B), ('C', text_C)):
        name = f'b{len(plan["bases"]) + 1}'
        root = E / name
        extract(root); bug(root); text(root)
        plan['bases'][name] = {'task': task, 'cond': cond, 'head': init(root)}
names = [f'w{i:02d}' for i in range(1, 19)]
rng.shuffle(names)
i = 0
for base, meta in plan['bases'].items():
    for rep in (1, 2, 3):
        w = names[i]; i += 1
        git('-c', f'core.hooksPath={NOHOOK}', 'clone', '-q', str(E / base), str(E / w), cwd=E)
        git('remote', 'remove', 'origin', cwd=E / w)
        git('config', 'core.hooksPath', str(NOHOOK), cwd=E / w)
        plan['runs'][w] = {**meta, 'base': base, 'rep': rep}
(HERE / 'plan.json').write_text(json.dumps(plan, indent=1), encoding='utf-8')
print(json.dumps({k: v for k, v in plan['bases'].items()}, indent=1))
