# SecOps-Parliament

**Adversarial multi-agent legislation testing system.**

Three AI attacker agents (constitutional lawyer, corporate lobbyist, criminal defense attorney) hunt for loopholes in draft legislation. A drafter agent fixes them. An evaluator scores the result 0-100. Everything runs locally on [Ollama](https://ollama.com) — zero API cost, zero accounts, zero external calls.

---

## How It Works

```
Bill JSON
    │
    ▼
Round 1 — Red Team Attack (3 agents in parallel)
    ├── Constitutional Lawyer   → legal loopholes, constitutional conflicts
    ├── Corporate Lobbyist      → regulatory capture, special-interest exploits
    └── Criminal Defense Atty  → enforcement gaps, fraud/abuse vectors
    │
    ▼
Round 2 — Blue Team Defense
    └── Legislative Drafter    → rewrites each flagged clause with enforcement mechanisms
    │
    ▼
Round 3 — Evaluation
    └── Policy Analyst         → scores amendments 0-100 across 4 dimensions
    │
    ▼
Output files in examples/output/
    ├── *-vulnerability_report.json
    ├── *-fixed_bill.txt
    └── *-evaluation.json
```

---

## Quickstart

### 1. Prerequisites

- Python 3.10+
- [Ollama](https://ollama.com) installed locally

### 2. Install

```bash
git clone https://github.com/chidhvilasa/SecOps-Parliament.git
cd SecOps-Parliament
pip install -r requirements.txt
```

### 3. Pull the model and start Ollama

```bash
ollama pull llama3
ollama serve
```

> If Ollama is already running as a background service (common on Windows/Mac after install), skip `ollama serve`.

### 4. Run a debate

```bash
python src/main.py examples/farm-laws-2020.json
```

Sample output:

```
======================================================================
  DEBATE COMPLETE: Farm Laws 2020
======================================================================

  TOTAL SCORE: 85/100
  Severity addressed : 35 / 40
  Fix completeness   : 25 / 30
  Feasibility        : 18 / 20
  Consequences       :  7 / 10

  REMAINING VULNERABILITIES (2):
  1. Clause 2 MSP ambiguity still allows sub-MSP private transactions
  2. Clause 3 penalty system may create unintended consequences

  Output files saved to examples/output/
======================================================================
```

---

## Example Bills Included

| File | Description |
|------|-------------|
| `examples/farm-laws-2020.json` | India's 2020 farm legislation (APMC bypass, MSP, contract farming, dispute resolution) |
| `examples/digital-india-bill.json` | Digital India framework provisions |

### Add Your Own Bill

Create a JSON file in `examples/`:

```json
{
  "name": "Your Bill Name",
  "text": "SECTION 1 — ...\n\nSECTION 2 — ..."
}
```

Then run:

```bash
python src/main.py examples/your-bill.json
```

---

## Agents

| Agent | Team | Role |
|-------|------|------|
| Constitutional Lawyer | Red | Legal loopholes, ambiguous language, constitutional conflicts |
| Corporate Lobbyist | Red | Regulatory capture, special-interest provisions, implementation gaps |
| Criminal Defense Attorney | Red | Enforcement gaps, fraud vectors, abuse opportunities |
| Legislative Drafter | Blue | Rewrites flagged clauses with specific penalties and timelines |
| Policy Analyst | Evaluator | Scores amendments on 4 dimensions (severity / completeness / feasibility / consequences) |

---

## Scoring Rubric

| Dimension | Max | What it measures |
|-----------|-----|-----------------|
| Vulnerability Severity Addressed | 40 | Did critical issues get fixed? |
| Fix Completeness | 30 | Does every vulnerability have an amendment? |
| Implementation Feasibility | 20 | Are amendments practically enforceable? |
| Unintended Consequences | 10 | Did fixes introduce new problems? |

---

## Configuration

No configuration required. To override defaults, copy `.env.template` to `.env`:

```bash
cp .env.template .env
```

Key options:

| Variable | Default | Description |
|----------|---------|-------------|
| `OLLAMA_HOST` | `http://localhost:11434` | Ollama server address |
| `OLLAMA_MODEL` | `llama3` | Model to use (must be pulled first) |
| `MAX_OUTPUT_TOKENS` | `2048` | Per-response token cap |
| `VERBOSE_AGENTS` | `true` | Show agent reasoning in terminal |

---

## Project Structure

```
src/
  agents/
    red_team.py      # Lawyer, Lobbyist, Criminal agent factories
    blue_team.py     # Drafter agent factory
    evaluator.py     # Evaluator agent + scoring rubric
  config.py          # Ollama health check, typed config
  coordinator.py     # 3-round debate orchestration (CrewAI)
  main.py            # CLI entry point
tests/
  security_scan.py   # Security scanner (CI gate)
  threat_db.yaml     # CVE / anti-pattern database
  test_agents.py     # Unit tests (11 tests, no LLM required)
  test_integration.py # End-to-end tests (require Ollama)
examples/
  farm-laws-2020.json
  digital-india-bill.json
  output/            # Generated reports (gitignored)
docs/
  ARCHITECTURE.md
  USAGE.md
  SECURITY.md
  DEVELOPMENT.md
skills/              # Claude Code slash-command definitions
hooks/               # Git pre-commit + post-pull hooks
```

---

## Testing

```bash
# Unit tests (no Ollama needed)
python -m pytest tests/ -m "not integration" -v

# Security scan
python tests/security_scan.py

# Integration tests (requires Ollama running)
python -m pytest tests/test_integration.py -m integration -v
```

---

## Security

SecOps-Parliament runs **entirely on your machine**:

- No API keys or accounts required
- No external network calls (all LLM traffic goes to `localhost:11434`)
- No agent-to-agent code execution (`allow_delegation=False`)
- No shell access from agents (`eval`, `exec`, `os.system` banned by scanner)
- Pre-commit hook runs the security scanner on every commit

See [docs/SECURITY.md](docs/SECURITY.md) for the full threat model.

---

## Documentation

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — system design, data flow, CrewAI integration
- [docs/USAGE.md](docs/USAGE.md) — detailed usage, adding bills, reading output
- [docs/SECURITY.md](docs/SECURITY.md) — threat model, security controls, scanner details
- [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) — contributing, adding agents, testing guide

---

## License

MIT
