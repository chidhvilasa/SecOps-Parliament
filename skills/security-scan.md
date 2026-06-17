---
name: security-scan
description: Run the security scanner to check for hardcoded keys and dangerous commands
---

Run the security scanner on the project: $ARGUMENTS

## What it checks

1. **Hardcoded secrets** — raw key/token/password assignments
2. **Dangerous commands** — `os.system()`, `eval()`, `exec()`, `shell=True`
3. **Unauthorized network calls** — requests to non-local, non-GitHub/PyPI URLs
4. **Path traversal** — `../..` patterns in file operations
5. **Injection vectors** — user input passed directly to format strings

## Steps

1. Run the scanner:
   ```
   python tests/security_scan.py
   ```

2. If issues are found, fix each one before committing.

3. For false positives (e.g., pattern examples in documentation), add the file path
   to the `ALLOWLIST_FILES` set in `tests/security_scan.py`.

## Exit codes

- `0` — no issues found, safe to commit
- `1` — issues found, DO NOT commit

## Usage

```
/security-scan
/security-scan --verbose
```
