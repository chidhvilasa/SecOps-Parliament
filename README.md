# SecOps-Parliament

SecOps-Parliament is an adversarial multi-agent system that red-teams legislation before it's enacted — three attacker agents (a constitutional lawyer, a corporate lobbyist, and a criminal defense attorney) hunt for loopholes, and a drafter agent fixes them while an evaluator scores the result. Everything runs locally on [Ollama](https://ollama.com) with zero API costs and no accounts.

## Installation

```bash
pip install -r requirements.txt
ollama pull llama3
ollama serve
```

## Run a Debate

```bash
python src/main.py examples/farm-laws-2020.json
```

Or, from Claude Code:

```
/run-debate farm-laws-2020
```

Results (vulnerability report, fixed bill, evaluation score) are written to `examples/output/`.

## Documentation

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — agent roles, debate flow, output structure
- [docs/USAGE.md](docs/USAGE.md) — installation, running debates, adding bills, reading reports
- [docs/SECURITY.md](docs/SECURITY.md) — threat model and security controls
- [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) — contributing guide

## Security

SecOps-Parliament runs **entirely on your machine** via a **local Ollama
server** — no API keys, no telemetry, no marketplace, no remote skill
loading, and no external network calls of any kind. Run
`python tests/security_scan.py` before every commit (this is enforced by
`hooks/pre-commit` and CI). See [docs/SECURITY.md](docs/SECURITY.md) for the
full threat model.
