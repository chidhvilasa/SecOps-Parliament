---
name: run-debate
description: Run a full adversarial bill testing debate on legislation
---

Run an adversarial debate on legislation: $ARGUMENTS

## Steps

1. **Load the bill** — check if a matching file exists in `examples/`:
   - Try `examples/$ARGUMENTS.json` (with spaces replaced by hyphens, lowercased)
   - If not found, ask the user to provide the bill text directly

2. **Verify environment** — check that Ollama is running and the model is available:
   ```
   python -c "from src.config import check_ollama_running; check_ollama_running(); print('Ollama OK')"
   ```
   If this fails, prompt the user to run `ollama serve` (and `ollama pull llama3`
   if the model isn't pulled yet).

3. **Run the debate**:
   ```
   python src/main.py examples/<bill-file>.json
   ```

4. **Summarize results** — after the run completes:
   - Display the total score (0-100)
   - List the top 5 vulnerabilities found
   - List the key amendments made
   - Show remaining vulnerabilities (if any)
   - Show the path to output files in `examples/output/`

5. **Output files** generated in `examples/output/`:
   - `*-vulnerability_report.json` — all red team findings
   - `*-fixed_bill.txt` — drafter's amended clauses
   - `*-evaluation.json` — evaluator's scores and recommendations

## Examples

```
/run-debate farm-laws-2020
/run-debate digital-india-bill
/run-debate "Data Protection Bill 2023"
```

## Troubleshooting

- **EnvironmentError**: Run `ollama serve` in a terminal, then `ollama pull llama3`
- **ModuleNotFoundError**: Run `pip install -r requirements.txt`
- **No output files**: Check `examples/output/` directory permissions
