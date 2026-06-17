# Agent Roles Reference

SecOps-Parliament runs a five-agent adversarial debate over a piece of legislation.

| # | Agent | Team | File | Job |
|---|-------|------|------|-----|
| 1 | Constitutional Lawyer | Red | `src/agents/red_team.py` | Find legal loopholes, ambiguous language, conflicts with existing law, unenforceable clauses |
| 2 | Corporate Lobbyist | Red | `src/agents/red_team.py` | Find special-interest exploits, regulatory capture, provisions favoring large entities |
| 3 | White Collar Criminal Defense Attorney | Red | `src/agents/red_team.py` | Find abuse vectors, enforcement gaps, fraud/money-laundering opportunities |
| 4 | Senior Legislative Drafter | Blue | `src/agents/blue_team.py` | Rewrite flagged clauses, reference vulnerability IDs, add enforcement + safeguards |
| 5 | Independent Policy Analyst | Evaluator | `src/agents/evaluator.py` | Score fixes 0-100 (severity 40 / completeness 30 / feasibility 20 / consequences 10) |

## Debate Flow (`src/coordinator.py`)

1. **Round 1 — Attack**: Lawyer, Lobbyist, and Criminal each independently analyze
   the bill text and produce a list of vulnerabilities with clause references and
   severity ratings (critical/high/medium/low).
2. **Round 2 — Defend**: The Drafter receives all Round 1 findings and rewrites the
   affected clauses, referencing each vulnerability by ID.
3. **Round 3 — Evaluate**: The Policy Analyst scores the Drafter's fixes against the
   original vulnerabilities and lists anything still unresolved.

Each round's raw output is saved as a timestamped JSON file under `examples/output/`.

## Conventions When Editing Agents

- Every agent: `verbose=True`, `allow_delegation=False`.
- Output must reference specific clause IDs — don't let an agent give vague feedback.
- Keep prompts (goal/backstory) in version control; never load them from a URL.
