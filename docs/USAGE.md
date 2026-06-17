# Usage Guide

## Prerequisites

- Python 3.10 or higher
- [Ollama](https://ollama.com) installed locally — no API key, no account
- ~5-15 minutes per debate run (depends on bill complexity and hardware)

## Setup (One Time)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Pull the local model and start the Ollama server
ollama pull llama3
ollama serve

# 3. (Optional) Override defaults — the project works without a .env file
cp .env.template .env

# 4. Install git hooks (optional but recommended)
bash hooks/install-hooks.sh
```

Leave `ollama serve` running in its own terminal while you run debates. If
it's not running, `src/main.py` will print instructions to start it.

## Running a Debate

### Using a built-in example

```bash
python src/main.py examples/farm-laws-2020.json
python src/main.py examples/digital-india-bill.json
```

### Using raw bill text

```bash
python src/main.py \
  --bill-name "My Draft Bill" \
  --bill-text "Section 1: All contracts shall be registered..."
```

### Using Claude Code skills

```
/run-debate farm-laws-2020
/run-debate digital-india-bill
```

## Output Files

After a run completes, three files appear in `examples/output/`:

| File | Contents |
|------|----------|
| `*-vulnerability_report.json` | All red team findings (lawyer, lobbyist, criminal) |
| `*-fixed_bill.txt` | Drafter's amended clauses |
| `*-evaluation.json` | Evaluator's score (0-100) and recommendations |

## Example Output Summary

```
======================================================================
  DEBATE COMPLETE: Farm Laws 2020 — Minimum Support Price Amendment
======================================================================

  TOTAL SCORE: 78/100
  Severity addressed : 32 / 40
  Fix completeness   : 24 / 30
  Feasibility        : 16 / 20
  Consequences       :  6 / 10

  REMAINING VULNERABILITIES (3):
  1. Section 5.3: Threshold for record-keeping not defined
  2. Section 8.1: Fine amount unspecified
  3. Section 3.2: "Reasonable time" still ambiguous

  RECOMMENDATIONS:
  - Define "reasonable time" as ≤7 days with 2% daily penalty
  - Set specific fine ranges tied to contract value
  - Require beneficial ownership disclosure for Sponsors

  Output files saved to examples/output/
======================================================================
```

## Adding Your Own Bills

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

## Configuration Options

Edit `.env` to change behavior:

```bash
OLLAMA_HOST=http://localhost:11434  # Ollama server address
OLLAMA_MODEL=llama3                  # Local model (must be pulled first)
MAX_DEBATE_ROUNDS=3                  # How many attack/defend cycles
VERBOSE_AGENTS=true                  # Show agent reasoning (false = quiet)
OUTPUT_DIR=examples/output           # Where to write results
LOG_LEVEL=INFO                       # DEBUG for more detail
```

## Running Individual Agents

Use Claude Code skills for targeted analysis:

```
# Just the lawyer
/red-team-lawyer "Section 3.2: payment within reasonable time..."

# Just the lobbyist
/red-team-lobbyist "Section 5.1: contracts awarded competitively..."

# Just the drafter (after you have vulnerabilities)
/blue-team-drafter "VULNERABILITY: Payment delay loophole..."

# Evaluate specific amendments
/evaluator "RED TEAM: ... AMENDMENTS: ..."
```

## Running Tests

```bash
# All tests
pytest tests/

# Security scan only
python tests/security_scan.py

# Unit tests only
pytest tests/test_agents.py -v

# Integration test (requires Ollama running locally)
pytest tests/test_integration.py -v
```
