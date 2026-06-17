"""Security scanner for SecOps-Parliament project.

Scans source files for hardcoded secrets, dangerous commands, and
unauthorized external network calls. Must pass before any commit.
"""
import re
import os
import sys
from pathlib import Path

import yaml

SKIP_DIRS = {'.git', 'venv', '__pycache__', '.claude', 'node_modules', '.pytest_cache'}
SCAN_EXTENSIONS = {'.py', '.md', '.yaml', '.yml', '.json', '.sh', '.bash'}

# Files explicitly allowed to reference pattern examples (like this file)
ALLOWLIST_FILES = {
    'tests/security_scan.py',
    'tests/threat_db.yaml',
    'tests/test_agents.py',
    'docs/SECURITY.md',
    'docs/DEVELOPMENT.md',
    'skills/security-scan.md',
}


def load_threat_db(db_path: Path) -> dict:
    with open(db_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def normalize_path(filepath: str) -> str:
    return filepath.replace('\\', '/').lstrip('./')


def scan_file(filepath: Path, threat_db: dict, project_root: Path) -> list[dict]:
    rel_path = normalize_path(str(filepath.relative_to(project_root)))

    if rel_path in ALLOWLIST_FILES:
        return []

    issues = []
    try:
        content = filepath.read_text(encoding='utf-8', errors='ignore')
    except (OSError, PermissionError):
        return []

    for category, data in threat_db.items():
        for pattern in data.get('patterns', []):
            try:
                match = re.search(pattern, content, re.IGNORECASE | re.MULTILINE)
                if match:
                    # Find line number
                    line_num = content[:match.start()].count('\n') + 1
                    issues.append({
                        'file': rel_path,
                        'line': line_num,
                        'category': category,
                        'severity': data.get('severity', 'UNKNOWN'),
                        'description': data.get('description', ''),
                        'match': match.group(0)[:80],
                    })
                    break  # One issue per category per file
            except re.error:
                continue

    return issues


def scan_project(root: Path, threat_db: dict) -> list[dict]:
    all_issues = []

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]

        for filename in filenames:
            filepath = Path(dirpath) / filename
            if filepath.suffix.lower() in SCAN_EXTENSIONS:
                issues = scan_file(filepath, threat_db, root)
                all_issues.extend(issues)

    return all_issues


def main() -> int:
    project_root = Path(__file__).parent.parent
    threat_db_path = Path(__file__).parent / 'threat_db.yaml'

    if not threat_db_path.exists():
        print('ERROR: threat_db.yaml not found')
        return 1

    threat_db = load_threat_db(threat_db_path)
    issues = scan_project(project_root, threat_db)

    if issues:
        print('SECURITY ISSUES FOUND:')
        severity_order = {'CRITICAL': 0, 'HIGH': 1, 'MEDIUM': 2, 'LOW': 3, 'UNKNOWN': 4}
        issues.sort(key=lambda x: severity_order.get(x['severity'], 4))

        for issue in issues:
            print(f"  [{issue['severity']}] {issue['file']}:{issue['line']} — {issue['category']}")
            print(f"         {issue['description']}")
            print(f"         Match: {issue['match']!r}")
        print(f'\n{len(issues)} issue(s) found. Fix before committing.')
        return 1

    print('Security scan passed — no issues found.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
