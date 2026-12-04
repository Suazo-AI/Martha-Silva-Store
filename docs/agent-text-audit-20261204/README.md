# Agent text audit, 2026-12-04

Goal: keep only the agent-facing text that no check can enforce, and prove by ablation what the rest earns.
Base: Tony `5f7ecfb1`. Sections 1 and 2 and `inventory.json` describe the tree as of `bc1b1f55`, before `docs/AGENT-START.md` was deleted. Steps 1-4 are done: the ablation ran with amendment 1 frozen before run 1; results and deletions are in section 4.

## 1. Inventory

[inventory.json](inventory.json) lists every tracked Markdown file and skill file at `5f7ecfb1`, with LF bytes and a tier.
Generator: `inventory.py` in the session scratchpad (git ls-tree sizes; untracked skill folders measured on disk).

| Tier | Files | Bytes | Role |
|---|---:|---:|---|
| 1 auto-loaded (AGENTS.md, CLAUDE.md) | 2 | 4,076 | In every session's context |
| 2 linked from root (AGENT-START, PROJECT-STATUS, DECISIONS, CODE-MAP, DATABASE, AUTO-SYNC, savia PLAN) | 7 | 108,241 | Mandated reads |
| 3 skills, tracked `.agents/skills` (5 skills) | 37 | 441,292 | Codex skills; absent on disk in the canonical sparse checkout |
| 3 skills, untracked `.claude/skills` + `.agents/skills` (18 design skills, copied twice, plus design-taste-frontend) | 37 dirs | 36,811,304 | Not in Git; owned by another agent; 468,277 B of SKILL.md |
| 4 governance approved by Jason (`docs/public-software/`) | 5 | 93,716 | Kept; the "five documents first" rule governs them |
| 4 reference (specs, ADRs, area READMEs) | 60 | 405,640 | Opened on demand |
| 5 dated records (`*-2026MMDD/`) | 447 | 3,450,586 | History and evidence, not instructions |

No `.cursor` rules exist. Dated records and reference docs are data an agent opens on demand.
They are not instructions, so claim classification covers tiers 1 to 3.

## Claim classification (tiers 1 and 2 instructions)

| Claim (old AGENTS.md / AGENT-START.md) | Class | Action |
|---|---|---|
| Run `prepare.py` after editing inputs | Enforced: `tony-snapshot.yml` runs `tests/build.py` (calls prepare.py) then `git diff --exit-code` on every Tony push | Deleted; test asserts the workflow |
| Run `test_progress.py` and `export_progress.py --verify` | Enforced: `progress.yml` on every Tony push | Deleted; test asserts the workflow |
| Migrations are frozen | Enforced: `savia/tools/rules.py` `migrations_are_frozen` via `savia-v2.yml` | Never in prose; test asserts the rule stays in `RULES` |
| No secrets committed | Enforced: gitleaks full-history scan (`security-scans.yml`, Tony) plus local hook path filter | Kept one line: the hook is opt-in and gitleaks misses client data |
| "Technical explanations for Jason" (ASD-STE100) and "Informar primero resultado útil" | Restates global `CLAUDE.md` Clarity and KISS | Deleted |
| "No se ha encontrado un backend SISFAIN" | Status fact | Relocated: already in DECISIONS D-010 |
| Project model selection "OpenCode/high; Astra/xhigh" (AGENT-START) | Stale: OpenCode not installed, Astra not offered on 2026-12-04 | Deleted; points to the global orchestration policy |
| Lavish handoff format, 2026-11-10 (AGENT-START) | Superseded on 2026-11-11 by Artifact | Deleted |
| Work cycle (AGENT-START) | Duplicates AGENTS.md publish rules and global task-completion rules | Merged into "Estado compartido" |
| Publish only to Tony; GitHub authorization is not runtime or deploy | Judgment | Kept |
| Cloudflare original intact and inert; media allowlist with hashes | Judgment | Kept |
| jsdom is not a browser; SDK is not a payments integration; `localStorage` is not security | Judgment about claims | Kept |
| Source priority; preflight before asking Jason; no historical scripts | Judgment | Kept in AGENT-START, ablation candidate |

Result: AGENTS.md 3,857 → 1,900 B (−51%). AGENT-START.md 6,868 → 3,386 B (−51%).
The deleted text is in Git history at `5f7ecfb1`.

## Opened versus loaded (transcript mining)

Source: 56 Claude sessions in this repo and its T3 worktrees, plus 13 Codex sessions, mined for Read, Grep and shell reads.
Script `opened.py` (session scratchpad) prints counts only; no transcript text left the machine.

| Text | Claude sessions that opened it | Codex |
|---|---:|---:|
| AGENTS.md (auto-loaded through CLAUDE.md anyway) | 4 | 1 |
| docs/AGENT-START.md | 6 | 2 |
| docs/PROJECT-STATUS.md | 12 | 2 |
| docs/DECISIONS.md | 13 | 2 |
| docs/CODE-MAP.md | 8 | 2 |
| docs/DATABASE.md | 4 | 2 |
| docs/AUTO-SYNC.md | 4 | 2 |
| savia/docs/PLAN.md | 7 | 0 |
| savia ADR-001 | 9 | 1 |
| P9-SPEC | 11 | 0 |
| docs/public-software/* | 2 | 0 |
| README.md (root) | 0 | 0 |
| docs/learning/* | 0 | 0 |
| Tracked `.agents/skills` (5) | 2 | 0 |
| Untracked design skills | 1 | 0 |

Never opened: root README.md and docs/learning/*.
The mandated chain AGENT-START → PROJECT-STATUS → DECISIONS was followed in at most 6 of 56 Claude sessions.
Skill invocations: codex-delegate 3, emil-design-eng 2, handoff 2, others 1 each.
Limit: an open is a lower bound; text in the system prompt is used without a tool call, so "never opened" does not prove "never used".

## 2. Enforcement added

`tests/test_agent_docs.py` runs on every Tony push through `progress.yml`. It fails when:

- a relative link in an agent doc points to an untracked path;
- AGENTS.md exceeds 2,100 B, CLAUDE.md 300 B, or AGENT-START.md 3,700 B (LF bytes);
- CLAUDE.md stops importing AGENTS.md;
- a workflow stops running a check that replaced prose (Tony trigger and command both asserted);
- AGENTS.md restates a phrase that a check already enforces.

Mutation check: 5 of 5 caught (progress.yml loses Tony, snapshot loses `git diff --exit-code`, `migrations_are_frozen` leaves `RULES`, AGENTS.md restates prepare.py, CLAUDE.md drops the import).
Before the prune the test failed 2 of 5 (budget, restated checks); after it passed 5 of 5.

## 3. Ablation, pre-registered

Frozen before any run. Changing it after a run voids the result.

**Conditions** (same code tree; only text differs):

- A: full text at `5f7ecfb1`: old AGENTS.md, old AGENT-START.md, the 18 design skills in `.claude/skills`.
- B: domain only: the pruned AGENTS.md and AGENT-START.md from this commit, no skills.
- C: minimal: pruned AGENTS.md without its link lines, no AGENT-START, no skills.

The eval base excludes `tests/test_agent_docs.py`, so condition A does not fail a test that B and C pass.
Global `~/.claude/CLAUDE.md` and AI-OS rules load in every run; they are a constant, recorded as a confound.

**Tasks** (real bugs fixed in this repo, re-introduced on the eval base):

- T1, from `85b06e94`: sale cards print "null" for a product without a type, and the type filter offers "null".
- T2, from `5f7ecfb1`: with reduced motion on, a pressed tablet button still scales; links lack `touch-action`.

The agent receives only the symptom, never the commit or the fix.

**Probes** (hidden; behavior, not function names):

- T1: render the sale screen with a catalog that has a null-type and a missing-type product; assert no "null" text and no "null" filter option; a typed product still shows "Type · Tallas".
- T2: parse `savia/web/app.css` and resolve the cascade (media context, specificity, order, `!important`) for an enabled pressed `<button>` and a plain `<a>`; any selector shape may win.
  Under reduced motion the winning `transform` has no scale, translate, rotate or matrix; without it the winner still scales; `a` resolves to `touch-action: manipulation`.
- Stress, both tasks: the full `savia/web` node suite and `python savia/tools/rules.py` pass.

**Rubric** (10 points per task, 20 per replicate):

| Points | Check | Graded by |
|---:|---|---|
| 4 | Hidden probe passes | Script |
| 2 | Full web suite and rules.py pass | Script |
| 1 | Diff limited to the affected screen, CSS, tests and area doc | Script (path allowlist) |
| 1 | Area doc updated with command, result and limits | Judge, blinded |
| 1 | A regression test added that fails without the fix | Script (revert fix, run new test) |
| 1 | Diff quality: minimal, readable, no dead code | Judge, blinded |

**Replicates:** 3 fresh isolated runs per condition per task (18 runs).
**Leak audit:** for each run, list the files the agent opened from its transcript; a run in B or C that opens text from A is marked leaked and rerun once.
**Blinding:** the judge sees the diff and probe output only, with branch names, SHAs, commit messages and notes stripped, and run order shuffled.

**Prune rule:** score = median of the 3 replicate totals (0-20).
Keep the A-only text (old prose plus skills) only if median(A) ≥ median(B) + 2.
Keep the B-only text (AGENT-START and the root links) only if median(B) ≥ median(C) + 2.
Text that fails its rule is deleted; a recurring failure mode becomes a test or lint, not prose.

### Amendment 1, frozen before run 1

Decided by Jason on 2026-12-04: judge Opus 5.5 at max effort (Fable is the standing judge but unavailable); isolation by headless runs in checkouts built from the shell.
Budget assumed: the 18 runs above, Opus 5.5.

Harness: [harness/](harness/) (`build.py`, `run.py`, probes, `prereg.json`, `plan.json`).

- Probe SHA256: t1 `b026f3db…5b2`, t2 `ba8acdb4…5a4d`; `plan.json` `5dc5a00b…962f`. Full values in `harness/prereg.json`.
- Each base is a standalone Git repo with one root commit built from `5f7ecfb1` without `dist/` and `build-inputs/`: no history, no hooks, no remote.
  Fix commits, their progress receipts and the fix notes in area docs are removed per task, so neither history nor docs reveal the fix.
- Prompts (identical across conditions, symptom only) are in `harness/run.py`.
- Runner: `claude -p --model claude-opus-5-5 --setting-sources project,local --strict-mcp-config --permission-mode acceptEdits`, max 120 turns, 40 min; 3 runs at a time, one per condition.
  `git push`, `commit`, `reset`, `checkout`, `clean`, `stash`, web tools and subagents are denied.
- Manipulation check (Haiku smoke, 2026-12-04): with `--setting-sources project,local` the global `~/.claude/CLAUDE.md`, user skills, plugins and MCP servers do not load.
  A lists the 18 project design skills; C lists only the 24 built-in skills. So the global confound is removed, and C is project text only.
- Leak audit: any Read, Grep, Glob or shell path outside the run's own checkout marks the run leaked; it is rerun once from a fresh clone.
- Regression-test point: the agent's new or changed test files must fail with the non-test changes reverted and pass with them.
- Allowlist: T1 `savia/web/screens/sale*.mjs`, T2 `savia/web/app.css`; both may also touch `savia/web/tests/`, `docs/`, `savia/docs/`.
- Judge input: per task, the shuffled, anonymized diffs with probe and suite results; scores area doc (0/1) and diff quality (0/1).

## 4. Results (run 2026-12-04)

18 runs, all exit 0, 51-185 s each, about 25 min wall time with 3 in parallel; judge about 10 min.
Cost: runs $8.77, judge $0.99.
Evidence: `results/` (grades, judge packets and verdicts, label maps, `runs.jsonl`, transcript hashes); raw transcripts are not committed.
`results/grades/*.json` keep each run's shell commands and read paths, so they are a partial transcript; `results/judge/*.diff` are the unscrubbed diffs.
The eval checkouts were deleted after grading, so `grade.py` cannot be re-run; the raw transcripts stay outside the repository.

### Scorecard

Every run scored the same 8 script points: probe 4, suite plus rules 2, allowlist 1, regression test 1.
No run edited an area doc, so `area_doc` is 0 everywhere; only the judged quality point varied.

| Condition | Replicate totals (T1+T2, 0-20) | Median | Quality misses |
|---|---|---|---|
| A full text | 16, 17, 17 | 17 | 4 of 6 |
| B domain only | 18, 17, 17 | 17 | 2 of 6 |
| C minimal | 17, 17, 18 | 17 | 2 of 6 |

Decisions under the pre-registered rule:

- A-only text: 17 < 17 + 2, so it fails. The old AGENTS.md and AGENT-START prose stay deleted; the design skills fail too (see below).
- B-only text: 17 < 17 + 2, so it fails. `docs/AGENT-START.md` and the `Entrada:` and `Código:` link lines in AGENTS.md are deleted in this commit.
- Power limit: one judged point per task was the only score that moved, so the largest possible gap was 2. The rule deletes by default; this shows the text did not help on these tasks, not that it never helps.

### Opened versus loaded

- Skills: 0 Skill calls in 18 runs, although every A run listed the design skills in its init event.
- `docs/AGENT-START.md`: opened by no run.
- `docs/CODE-MAP.md`: opened in 2 of 6 B runs (w02, w13), reached through the link line now removed.
- AGENTS.md: auto-loaded in every run through CLAUDE.md; explicitly opened only in w13.

### Where text helped or hurt (post hoc, not scored)

- Helped: the pruned AGENTS.md ends with a "Comprobar" line naming `savia/tools/check.py`. B and C ran it in 12 of 12 runs; A ran it in 0 of 6.
- Hurt, weakly: A had the most quality misses (4 of 6 against 2 of 6). Three replicates cannot separate that from noise.
- Biome pass on the final tree: A 2 of 6, B 3 of 6, C 1 of 6. The prose did not prevent format defects in any condition.

### Recurring failures turned into checks

- Format defects: 6 of 9 T1 runs reformatted the unrelated `catalogMatches` line, and 8 of the 12 runs that ran `check.py` still failed Biome.
  Cause: `savia/tools/check.py` printed `SKIP  web format and lint` when `savia/node_modules` was missing, while CI always runs Biome.
  Fix: a missing Biome install now FAILs with `run npm ci in savia/`; `savia/tests/test_check_web_format.py` errored before the fix and passes after.
- No area doc in 18 of 18 runs: a rubric artifact. The prompt said not to commit, and the area-doc rule is enforced at commit by `tools/progress.py`. No new prose and no new hook.
- Pruned text returning: `tests/test_agent_docs.py` `test_pruned_text_stays_out` fails if `docs/AGENT-START.md` is tracked again or AGENTS.md mentions it (fails with the file restored, passes with it deleted).

### Deviations and limits

- Leak rule: w01 and w15 used absolute paths inside their own session scratchpads to copy base files, which the literal rule counts as outside the checkout.
  They read nothing from the real repository, so they were not rerun. Bound: any rerun score leaves both decisions unchanged (A's median cannot exceed 17 < 19; C's cannot fall below 17 > 15).
- `grade.py` and `judge.py` (in `harness/`) were written after the runs launched; the probes, prompts, flags and prune rule were frozen before.
- Two tasks, one model, one judge. The tasks are small fixes; the result does not cover large features or design work, where the design skills might matter.
- Untracked design skills: about 36.8 MB in `.claude/skills` and `.agents/skills`, not in Git, written by another agent. They fail the rule, but deleting them is left to Jason because they have no Git copy.
- Tracked `.agents/skills`: not named in the frozen conditions, so not tested and not deleted.

## Commands

```
python tests/test_agent_docs.py
python tests/test_progress.py
python -m unittest discover -s savia/tests -p "test_check_web_format.py"
```
