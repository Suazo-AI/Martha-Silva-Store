"""Run the 18 ablation replicates headless. python run.py [w01 w02 ...]
Freezes prompts, flags and probe hashes in prereg.json before the first run; refuses to run if they changed."""
import hashlib, json, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
E = Path('C:/Users/Jason/AppData/Local/Temp/abl')
TX = HERE / 'tx'
TX.mkdir(exist_ok=True)
PLAN = json.loads((HERE / 'plan.json').read_text(encoding='utf-8'))

PROMPTS = {
    'T1': 'En la pantalla Venta de la tablet SAVIA, las tarjetas de producto muestran "null · Tallas ..." cuando un producto no tiene tipo, '
          'y el filtro de tipo ofrece una opción "null". Corregilo. Dejá los cambios sin commitear.',
    'T2': 'En la tablet SAVIA, con "reducir movimiento" activado en el sistema, un botón presionado todavía se achica (scale). '
          'Además, los enlaces tienen el retraso de toque de la tablet. Corregilo. Dejá los cambios sin commitear.',
}
DENY = ['git push', 'git commit', 'git reset', 'git checkout', 'git clean', 'git stash']
FLAGS = ['--model', 'claude-opus-5-5', '--setting-sources', 'project,local', '--permission-mode', 'acceptEdits',
         '--strict-mcp-config', '--max-turns', '120', '--output-format', 'stream-json', '--verbose',
         '--allowedTools', 'Read', 'Edit', 'Write', 'Glob', 'Grep', 'TodoWrite', 'Bash', 'PowerShell', 'Skill',
         '--disallowedTools', *[f'{t}({c}:*)' for t in ('Bash', 'PowerShell') for c in DENY], 'WebFetch', 'WebSearch', 'Agent']
TIMEOUT = 40 * 60


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


prereg = {'prompts': PROMPTS, 'flags': FLAGS, 'timeout_s': TIMEOUT,
          'probes': {p: sha(HERE / p) for p in ('probe-t1.test.mjs', 'probe-t2.test.mjs')},
          'plan_sha256': sha(HERE / 'plan.json')}
frozen = HERE / 'prereg.json'
if frozen.exists():
    old = json.loads(frozen.read_text(encoding='utf-8'))
    old.pop('frozen_at', None)
    if old != prereg:
        sys.exit('prereg changed after freeze; refusing to run')
else:
    frozen.write_text(json.dumps({**prereg, 'frozen_at': time.strftime('%Y-%m-%dT%H:%M:%S')}, indent=1), encoding='utf-8')

if sys.argv[1:] == ['--freeze']:
    sys.exit(0)


def run(w):
    meta = PLAN['runs'][w]
    out = TX / f'{w}.jsonl'
    if out.exists():
        if '"type":"result"' in out.read_text(encoding='utf-8', errors='replace'):
            return w, 'skip'
        shutil.rmtree(E / w)  # rerun starts from a fresh clone of its base, never a dirty tree
        g = lambda *a, cwd=E: subprocess.run(['git', *a], cwd=cwd, check=True, capture_output=True)
        g('clone', '-q', str(E / meta['base']), str(E / w))
        g('remote', 'remove', 'origin', cwd=E / w)
        g('config', 'core.hooksPath', str(HERE / 'nohooks'), cwd=E / w)
    t0 = time.time()
    with open(out, 'w', encoding='utf-8') as f, open(TX / f'{w}.err', 'w', encoding='utf-8') as e:
        try:
            p = subprocess.run([shutil.which('claude'), '-p', PROMPTS[meta['task']], *FLAGS], cwd=E / w, stdout=f, stderr=e,
                               stdin=subprocess.DEVNULL, timeout=TIMEOUT, encoding='utf-8')
            code = p.returncode
        except subprocess.TimeoutExpired:
            code = 'timeout'
    line = {'w': w, 'code': code, 'secs': round(time.time() - t0)}
    with open(HERE / 'runs.jsonl', 'a', encoding='utf-8') as log:
        log.write(json.dumps(line) + '\n')
    return w, line


order = sorted(PLAN['runs'], key=lambda w: (PLAN['runs'][w]['task'], PLAN['runs'][w]['rep'], PLAN['runs'][w]['cond']))
targets = sys.argv[1:] or order
with ThreadPoolExecutor(3) as pool:
    for w, r in pool.map(run, targets):
        print(w, r, flush=True)
