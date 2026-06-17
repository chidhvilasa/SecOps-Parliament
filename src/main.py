"""CLI entry point for SecOps-Parliament.

Usage:
    python src/main.py examples/farm-laws-2020.json
    python src/main.py examples/farm-laws-2020.json --rounds 3
    python src/main.py --bill-text "Clause 1: ..." --bill-name "Custom Bill"
"""
import argparse
import json
import logging
import sys
from pathlib import Path

# Allow running as `python src/main.py` by ensuring the project root (parent
# of this file's directory) is on sys.path for the `src.*` imports below.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def setup_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format='%(asctime)s  %(levelname)-8s  %(name)s  %(message)s',
        datefmt='%H:%M:%S',
    )


def load_bill(path: Path) -> tuple[str, str]:
    """Return (bill_name, bill_text) from a JSON example file.

    Supports two formats:
    - Structured: {"title": ..., "summary": ..., "clauses": [{"id", "title", "text"}, ...]}
    - Flat: {"name": ..., "text": ...}
    """
    data = json.loads(path.read_text(encoding='utf-8'))
    name = data.get('title') or data.get('name') or data.get('bill_name') or path.stem

    clauses = data.get('clauses')
    if clauses:
        parts = []
        summary = data.get('summary')
        if summary:
            parts.append(f'SUMMARY: {summary}')
        for clause in clauses:
            clause_id = clause.get('id', '?')
            clause_title = clause.get('title', '')
            clause_text = clause.get('text', '')
            parts.append(f'CLAUSE {clause_id} — {clause_title}\n{clause_text}')
        return name, '\n\n'.join(parts)

    text = data.get('text') or data.get('bill_text') or data.get('content')
    if not text:
        raise ValueError(f'Bill JSON must contain a "clauses" array or a "text" field: {path}')
    return name, text


def print_summary(result: dict) -> None:
    print('\n' + '=' * 70)
    print(f'  DEBATE COMPLETE: {result["bill_name"]}')
    print('=' * 70)

    evaluation = result.get('evaluation', {})
    score = evaluation.get('total_score')
    if score is not None:
        print(f'\n  TOTAL SCORE: {score}/100')
        dim = evaluation.get('dimension_scores', {})
        if dim:
            print(f'  Severity addressed : {dim.get("vulnerability_severity_addressed", "?")} / 40')
            print(f'  Fix completeness   : {dim.get("fix_completeness", "?")} / 30')
            print(f'  Feasibility        : {dim.get("implementation_feasibility", "?")} / 20')
            print(f'  Consequences       : {dim.get("unintended_consequences", "?")} / 10')

    remaining = evaluation.get('remaining_vulnerabilities', [])
    if remaining:
        print(f'\n  REMAINING VULNERABILITIES ({len(remaining)}):')
        for i, v in enumerate(remaining[:5], 1):
            print(f'  {i}. {v}')
        if len(remaining) > 5:
            print(f'  ... and {len(remaining) - 5} more (see evaluation.json)')

    recs = evaluation.get('recommendations', [])
    if recs:
        print(f'\n  RECOMMENDATIONS:')
        for r in recs[:3]:
            print(f'  - {r}')

    print('\n  Output files saved to examples/output/')
    print('=' * 70 + '\n')


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description='SecOps-Parliament: Adversarial bill testing system',
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        'bill_file',
        nargs='?',
        type=Path,
        help='Path to a bill JSON file (e.g. examples/farm-laws-2020.json)',
    )
    parser.add_argument(
        '--bill-name',
        help='Bill name (used when --bill-text is provided)',
    )
    parser.add_argument(
        '--bill-text',
        help='Raw bill text (alternative to bill_file)',
    )
    parser.add_argument(
        '--log-level',
        default='INFO',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
    )

    args = parser.parse_args(argv)

    # Import here so config errors surface after arg parsing
    from src.config import config  # noqa: PLC0415
    setup_logging(args.log_level or config.log_level)

    if args.bill_text:
        bill_name = args.bill_name or 'Unnamed Bill'
        bill_text = args.bill_text
    elif args.bill_file:
        try:
            bill_name, bill_text = load_bill(args.bill_file)
        except (FileNotFoundError, ValueError, json.JSONDecodeError) as e:
            print(f'ERROR loading bill: {e}', file=sys.stderr)
            return 1
    else:
        parser.print_help()
        return 1

    from src.config import check_ollama_running  # noqa: PLC0415
    try:
        check_ollama_running()
    except EnvironmentError as e:
        print(f'OLLAMA NOT AVAILABLE: {e}', file=sys.stderr)
        return 1

    print(f'\nStarting adversarial debate on: {bill_name}')
    print('This will run 3 rounds of red-team attack, defense, and evaluation.\n')

    from src.coordinator import DebateCoordinator  # noqa: PLC0415
    coordinator = DebateCoordinator()

    try:
        result = coordinator.run(bill_name, bill_text)
    except EnvironmentError as e:
        print(f'CONFIGURATION ERROR: {e}', file=sys.stderr)
        return 1
    except Exception as e:
        logging.getLogger(__name__).exception('Debate failed: %s', e)
        return 1

    print_summary(result)
    return 0


if __name__ == '__main__':
    sys.exit(main())
