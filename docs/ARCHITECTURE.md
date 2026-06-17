# Architecture

## System Overview

SecOps-Parliament is a multi-agent adversarial system that stress-tests legislation
by running a structured red-team/blue-team debate cycle.

```
┌─────────────────────────────────────────────────────────────┐
│                     User (CLI / Claude Code)                │
└───────────────────────────┬─────────────────────────────────┘
                            │  bill JSON
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    DebateCoordinator                        │
│                    (src/coordinator.py)                     │
│       LLM calls → local Ollama server (OLLAMA_HOST)         │
│                                                             │
│  Round 1 ─ Red Team (CrewAI sequential crew)               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Lawyer      →  legal loopholes                      │  │
│  │  Lobbyist    →  special-interest exploits            │  │
│  │  Criminal    →  enforcement gaps + abuse vectors     │  │
│  └──────────────────────────────────────────────────────┘  │
│                            │                                │
│  Round 2 ─ Blue Team       │ (vulnerabilities passed as    │
│  ┌─────────────────┐       │  task context)                │
│  │  Drafter        │◄──────┘                               │
│  │  (amendments)   │                                       │
│  └─────────────────┘                                       │
│                            │                                │
│  Round 3 ─ Evaluator       │ (amendments passed as context)│
│  ┌─────────────────┐       │                               │
│  │  Policy Analyst │◄──────┘                               │
│  │  (score 0-100)  │                                       │
│  └─────────────────┘                                       │
│                            │                                │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                     examples/output/                        │
│   *-vulnerability_report.json                               │
│   *-fixed_bill.txt                                          │
│   *-evaluation.json                                         │
└─────────────────────────────────────────────────────────────┘
```

## Agent Roles

| Agent | Team | Role | Attack Vector |
|-------|------|------|---------------|
| Constitutional Lawyer | Red | Finds legal loopholes, constitutional conflicts | Legal ambiguity |
| Corporate Lobbyist | Red | Finds special-interest exploits, regulatory capture | Political economy |
| White Collar Criminal | Red | Finds enforcement gaps, fraud/laundering routes | Criminal abuse |
| Legislative Drafter | Blue | Rewrites clauses to close all identified loopholes | N/A (defense) |
| Policy Analyst | Evaluator | Scores amendments on 4 dimensions (0-100 total) | N/A (neutral) |

## Scoring Dimensions

| Dimension | Max Points | What it measures |
|-----------|-----------|-----------------|
| Vulnerability Severity Addressed | 40 | Did critical issues get fixed? |
| Fix Completeness | 30 | Does every vulnerability have an amendment? |
| Implementation Feasibility | 20 | Are amendments actually enforceable? |
| Unintended Consequences | 10 | Did fixes introduce new problems? |

## Data Flow

1. `main.py` checks that Ollama is reachable (`check_ollama_running()`), then
   reads bill JSON → passes `(bill_name, bill_text)` to `DebateCoordinator`
2. `DebateCoordinator` creates 5 agents sharing one `crewai.LLM` pointed at
   `ollama/<OLLAMA_MODEL>` via `OLLAMA_HOST`
3. Round 1: Red team tasks built with bill text embedded → CrewAI sequential execution
4. Round 2: Drafter task built with vulnerabilities embedded → single-agent crew
5. Round 3: Evaluator task built with both → single-agent crew
6. Results serialized to JSON → written to `examples/output/`

## Configuration

All configuration is optional and read from `.env` if present, otherwise
defaults apply (no `.env` file is required to run the project):

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OLLAMA_HOST` | No | `http://localhost:11434` | Local Ollama server address |
| `OLLAMA_MODEL` | No | `llama3` | Local model used by all agents |
| `MAX_DEBATE_ROUNDS` | No | `3` | Debate iterations |
| `MAX_OUTPUT_TOKENS` | No | `2048` | Per-response token cap |
| `VERBOSE_AGENTS` | No | `true` | Show agent reasoning |
| `OUTPUT_DIR` | No | `examples/output` | Where to write results |

## CrewAI Integration

Agents are created as `crewai.Agent` objects with:
- `llm`: a shared `crewai.LLM` instance configured as `ollama/<model>` against `OLLAMA_HOST`
- `allow_delegation=False`: agents cannot hand off tasks (prevents runaway loops)
- `verbose=True`: full reasoning visible in terminal

Tasks use `expected_output` strings to guide the LLM's response format.
The evaluator's expected output is JSON so `coordinator.py` can parse scores.

## File Layout

```
SecOps-Parliament/
├── .env.template          # Optional overrides (no secrets required)
├── .gitignore             # Excludes .env, output files, venv
├── requirements.txt
├── LICENSE
├── src/
│   ├── __init__.py
│   ├── config.py          # Loads .env (optional), Ollama health check
│   ├── coordinator.py     # Debate orchestration
│   ├── main.py            # CLI entry point
│   └── agents/
│       ├── __init__.py
│       ├── red_team.py    # Lawyer, Lobbyist, Criminal factories
│       ├── blue_team.py   # Drafter factory
│       └── evaluator.py   # Evaluator factory + scoring rubric
├── tests/
│   ├── security_scan.py   # Security scanner (CI gate)
│   ├── threat_db.yaml     # CVE / anti-pattern database
│   ├── test_agents.py     # Unit tests
│   └── test_integration.py
├── skills/                # Claude Code skills
├── examples/              # Example bill JSONs
│   └── output/            # Generated reports (gitignored)
├── hooks/                 # Git hooks
├── .claude/               # Claude Code project config
└── docs/
```
