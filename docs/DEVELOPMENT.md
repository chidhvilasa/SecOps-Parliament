# Development Guide

## Getting Started

```bash
git clone <repo-url>
cd SecOps-Parliament
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
ollama pull llama3
ollama serve
bash hooks/install-hooks.sh
```

## Project Structure

```
src/agents/     Agent factory functions — one file per team
src/config.py   Typed config loaded from .env
src/coordinator.py  Debate orchestration (CrewAI crews)
src/main.py     CLI entry point (argparse)
tests/          Security scanner + unit/integration tests
skills/         Claude Code .md skill definitions
examples/       Sample bills; output/ holds generated reports
hooks/          Git hooks (pre-commit, post-pull)
.claude/        Claude Code project config + agents
docs/           This and other documentation
```

## Adding a New Red Team Agent

1. Add a factory function in `src/agents/red_team.py`:
   ```python
   def make_regulator_agent(llm) -> Agent:
       return Agent(
           role='...',
           goal='...',
           backstory='...',
           verbose=True,
           allow_delegation=False,
           llm=llm,
       )
   ```

2. Import and instantiate in `src/coordinator.py`:
   ```python
   from src.agents.red_team import make_regulator_agent
   self.regulator = make_regulator_agent(llm)
   ```

3. Build a task in `_build_attack_tasks()` and add it to the red crew.

4. Create a matching skill in `skills/red-team-regulator.md`.

5. Add unit tests in `tests/test_agents.py`.

## Security Checklist Before Every PR

- [ ] `python tests/security_scan.py` exits 0
- [ ] `pytest tests/` passes
- [ ] No `.env` file staged
- [ ] No API keys in any staged file
- [ ] No `shell=True`, `eval()`, or `exec()` added

## Code Style

- Python 3.10+ type hints on all public functions
- No comments unless WHY is non-obvious
- Keep agent factory functions pure (no side effects)
- All config via `config.py`, never `os.environ` direct in agent code

## Testing

### Unit Tests (`tests/test_agents.py`)
Test agent creation and task building without calling the API.
Mock the LLM with a stub that returns deterministic text.

### Integration Tests (`tests/test_integration.py`)
Full debate run against a local Ollama server. Mark with `@pytest.mark.integration`.
Run with: `pytest tests/test_integration.py -m integration -v`
Requires `ollama serve` running locally with the configured model pulled.

### Security Scanner (`tests/security_scan.py`)
Scans all `.py`, `.md`, `.yaml`, `.json` files.
Files in `ALLOWLIST_FILES` are skipped (docs and test files that intentionally
reference security patterns for documentation/testing purposes).

## Adding Threat Patterns

Edit `tests/threat_db.yaml`:
```yaml
new_category:
  description: What this detects
  severity: HIGH
  patterns:
    - 'regex_pattern_here'
```

Test your pattern manually:
```python
import re
re.search(r'your_pattern', 'test string')
```

## Releasing

1. Run full test suite including integration tests
2. Run security scan
3. Update `CHANGELOG.md` (if maintained)
4. Tag the release: `git tag v1.x.y`
