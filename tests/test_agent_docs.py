"""Checks on the text agents load: python tests/test_agent_docs.py

The root instructions hold only what no check can catch. These tests keep it that way:
links resolve, the root stays under its byte budget, Claude and Codex read the same root,
each rule removed from prose is still enforced on Tony, and the prose does not come back.
Audit and evidence: docs/agent-text-audit-20261204/README.md.
"""
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Files an agent is told to load or follow. Records (status, decisions, specs) are data, not instructions.
AGENT_DOCS = ['AGENTS.md', 'CLAUDE.md', 'docs/CODE-MAP.md', 'docs/DATABASE.md', 'docs/AUTO-SYNC.md']

# Byte budgets in LF bytes, so a CRLF checkout measures the same as CI.
# Raise one only with a recorded ablation result that shows the extra text helps.
BUDGET = {'AGENTS.md': 1800, 'CLAUDE.md': 300}

# Text deleted by the pre-registered ablation (median 17 = 17 = 17); it returns only with a new ablation that beats it.
PRUNED = ['docs/AGENT-START.md']

# Phrase that root prose must not repeat -> (workflow that runs on push to Tony, command it must contain).
# The test asserts the enforcement exists; if a workflow drops the command, the prose must come back.
ENFORCED = {
    'test_progress.py': ('progress.yml', 'python tests/test_progress.py'),
    'export_progress.py': ('progress.yml', 'python tools/export_progress.py --verify'),
    'prepare.py': ('tony-snapshot.yml', 'python tests/build.py'),
    '--accept-migrations': ('savia-v2.yml', 'savia/tools/rules.py'),
}
CRLF, LF = b'\r\n', b'\n'


def lf_size(name):
    return len((ROOT / name).read_bytes().replace(CRLF, LF))


def read(name):
    return (ROOT / name).read_text(encoding='utf-8')


def tracked():
    out = subprocess.run(['git', 'ls-files'], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    files = {line for line in out.splitlines() if line}
    dirs = set()
    for f in files:
        parent = Path(f).parent
        while str(parent) != '.':
            dirs.add(parent.as_posix())
            parent = parent.parent
    return files, dirs


def resolve(doc, link):
    parts = []
    for part in (Path(doc).parent / link).as_posix().split('/'):
        if part == '..':
            parts.pop()
        elif part not in ('', '.'):
            parts.append(part)
    return '/'.join(parts)


def pushes_to_tony(workflow_text):
    on = workflow_text.split('jobs:', 1)[0]
    push = on.split('push:', 1)[1] if 'push:' in on else ''
    push = re.split(r'\n  \w', push, maxsplit=1)[0]
    return 'Tony' in push


class AgentDocs(unittest.TestCase):
    def test_relative_links_resolve_to_tracked_paths(self):
        files, dirs = tracked()
        dead = []
        for doc in AGENT_DOCS:
            for link in re.findall(r'\]\(([^)#\s]+)', read(doc)):
                if re.match(r'[a-z]+:', link):
                    continue
                path = resolve(doc, link)
                if path not in files and path not in dirs:
                    dead.append(f'{doc}: {link}')
        self.assertEqual([], dead)

    def test_root_instructions_stay_within_budget(self):
        over = {name: lf_size(name) for name, limit in BUDGET.items() if lf_size(name) > limit}
        self.assertEqual({}, over, f'budget {BUDGET}')

    def test_pruned_text_stays_out(self):
        files, _ = tracked()
        self.assertEqual([], [p for p in PRUNED if p in files or p in read('AGENTS.md')])

    def test_claude_and_codex_read_the_same_root(self):
        self.assertIn('@AGENTS.md', read('CLAUDE.md'))

    def test_enforcement_runs_on_tony(self):
        missing = []
        for phrase, (workflow, command) in ENFORCED.items():
            text = read(f'.github/workflows/{workflow}')
            if not pushes_to_tony(text) or command not in text:
                missing.append(f'{phrase}: {workflow} must run "{command}" on push to Tony')
        if not re.search(r'^RULES = \[[^\]]*migrations_are_frozen', read('savia/tools/rules.py'), re.M):
            missing.append('migrations_are_frozen is not in savia/tools/rules.py RULES')
        if 'prepare.py' not in read('tests/build.py') or 'git diff --exit-code' not in read('.github/workflows/tony-snapshot.yml'):
            missing.append('tests/build.py must run prepare.py and tony-snapshot.yml must fail on a diff')
        self.assertEqual([], missing)

    def test_root_does_not_restate_enforced_checks(self):
        text = read('AGENTS.md').lower()
        self.assertEqual([], [phrase for phrase in ENFORCED if phrase.lower() in text])


if __name__ == '__main__':
    unittest.main(verbosity=2)
