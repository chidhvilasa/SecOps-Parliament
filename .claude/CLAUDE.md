# SecOps-Parliament Project Configuration

## Project Type
Adversarial multi-agent system for red-teaming legislation. Runs entirely on
a local Ollama server — no API keys, no accounts, no API costs.

## Tech Stack
- Python 3.10+
- CrewAI for multi-agent orchestration
- Ollama (local LLM server, default model `llama3`) for LLM
- pytest for testing
- python-dotenv for environment management

## Security Rules (NON-NEGOTIABLE)
1. NEVER commit `.env` or any file containing real secrets
2. ALWAYS run `tests/security_scan.py` before creating a PR
3. NO external network calls except to `OLLAMA_HOST` (default `http://localhost:11434`)
4. ALL agent prompts must live in version control (not loaded from external sources)
5. NO auto-execution of shell commands from within agents
6. `subprocess`, `os.system`, `eval`, `exec` are FORBIDDEN in agent code

## Workflow
1. User installs Ollama, runs `ollama pull llama3`, then `ollama serve`
2. User runs: `python src/main.py examples/<bill>.json`
3. Red team attacks for up to `MAX_DEBATE_ROUNDS` iterations
4. Blue team defends each round
5. Evaluator scores and outputs to `examples/output/`

## Available Skills (Claude Code)
- `/run-debate <bill>` — Run full adversarial test on a bill
- `/red-team-lawyer <text>` — Lawyer agent standalone attack
- `/red-team-lobbyist <text>` — Lobbyist agent standalone attack
- `/red-team-criminal <text>` — Criminal agent standalone attack
- `/blue-team-drafter <vulnerabilities>` — Drafter standalone fix
- `/evaluator <findings+amendments>` — Evaluator standalone score
- `/security-scan` — Check for security vulnerabilities in code

## Project Structure
```
src/
  agents/          # Red team (red_team.py), Blue team (blue_team.py), Evaluator
  config.py        # Loads .env (optional); checks Ollama is reachable
  coordinator.py   # Orchestrates debate rounds via CrewAI
  main.py          # CLI entry point
tests/
  security_scan.py # Scans for hardcoded keys, dangerous commands
  threat_db.yaml   # Known CVE patterns
  test_agents.py   # Unit tests
  test_integration.py # End-to-end tests
skills/            # Claude Code skill definitions
examples/          # Sample bills (JSON) and output/
docs/              # Architecture, security, usage, development guides
```

## When Python Files Change
Run in this order:
1. `python tests/security_scan.py` — must exit 0
2. `pytest tests/ -x` — must pass

Do NOT suggest committing if either check fails.

## Adding a New Example Bill
1. Create `examples/<bill-name>.json` with fields: `name`, `text`
2. Run `/run-debate <bill-name>` to verify it works
3. Commit the JSON file (never commit output files)
