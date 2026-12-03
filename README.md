# AgentFlow

Keep a software or research task in a small, dependency-aware JSON plan with an explicit approval gate and evidence-required completion. AgentFlow is a workflow ledger for an AI coding session; it is not a multi-agent runtime.

## Why it exists

Large agent workflows can become hard to resume and easy to overstep. This CLI makes dependencies, blocked work, approvals, and completion evidence visible without running shell commands or publishing anything.

## Install and use

```bash
npx skills add ahmedalihussein23/agentflow-skill
python3 scripts/agentflow.py validate examples/feature.json
python3 scripts/agentflow.py next examples/feature.json
```

Python 3.10+; standard library only. To complete a task, use `complete <plan.json> <task-id> --evidence "..."`; gated tasks also require `--approved`, which must reflect actual user approval.

## Examples

- `feature.json`: inspect → implement → verify → approval-gated release.
- `research.json`: research question → public sources → evidence synthesis.
- `release.json`: tests and security can proceed independently; tagging waits for both and an approval.

## Compatibility

| Target | Status |
|---|---|
| Agent Skills format | Metadata validated locally |
| skills CLI | Public Skills CLI install tested for Codex file placement; runtime behavior inside a live agent was not tested. |
| Codex / Claude Code / Cursor / Copilot / Gemini CLI | Portable skill instructions; runtime behavior not individually tested |
| Python CLI | Unit tested; reads/writes only the specified plan file |

## Competitive position

Superpowers offers a broad development methodology with testing, planning, review, and workflow skills. Gstack offers an extensive engineer/reviewer/QA/release skill suite and browser tooling. AgentFlow is narrower: it stores deterministic task dependencies and refuses completion without evidence or a gate flag. It does not implement their broader methodology, run agents, or claim an outcome-quality improvement. No comparative task benchmark has been run.

## Tests and limits

```bash
python3 -m unittest discover -s tests -v
```

Tests cover topological ordering, cycle rejection, evidence, dependency gating, approval refusal, and example plans. The tool cannot verify that supplied completion evidence is truthful or that a user's approval was actually given; the calling agent must enforce that boundary.

MIT licensed; no external dependencies or copied competitor code.
