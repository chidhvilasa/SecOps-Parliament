# Security Model

## Threat Model

SecOps-Parliament runs locally. The primary threats are:

| Threat | Risk | Mitigation |
|--------|------|-----------|
| Secrets committed to git | Key exfiltration | `.gitignore` + `security_scan.py` pre-commit gate (no secrets exist by design — local Ollama needs none) |
| Agent executes shell commands | RCE from prompt injection | `allow_delegation=False`; no shell tools given to agents |
| Bill text contains prompt injection | Agent jailbreak | Text treated as data only; never formatted into Python code |
| Output files contain sensitive data | Data leak | Output gitignored; only stored locally |
| Any outbound network call | Data exfiltration | All LLM calls go to `localhost` (Ollama); scanner flags any non-local URL |
| Malicious bill JSON | Path traversal | Bill text passed as string, not as file path |

## Security Controls

### 1. No Secrets, By Design
- SecOps-Parliament runs entirely on a local Ollama server — there is no API
  key, account, or credential anywhere in the system
- `.env` (optional, for overriding local defaults like `OLLAMA_HOST`) is in
  `.gitignore` and must never be committed
- `security_scan.py` still pattern-matches for accidental hardcoded secrets
  (`api_key=`, `token=`, etc.) in case a future contribution adds a new provider

### 2. Agent Sandboxing
- All agents have `allow_delegation=False` — no agent-to-agent code execution
- No agent is given tool access to the filesystem, shell, or network beyond the LLM call
- Bill text is passed as part of the task `description` string, never `eval()`-ed
- `subprocess`, `os.system`, `eval`, `exec` are banned by the security scanner

### 3. Network Isolation
- The only outbound calls are to `OLLAMA_HOST` (default `http://localhost:11434`)
  — traffic never leaves the machine
- `security_scan.py` flags any `http(s)://` reference that isn't `localhost`,
  `127.0.0.1`, or GitHub/PyPI (used only in docs/deps, never at runtime)
- No webhook, callback URL, telemetry, or third-party API is configured

### 4. Pre-commit Gate
The `hooks/pre-commit` script runs:
1. `python tests/security_scan.py` — blocks on any security pattern match
2. `pytest tests/` — blocks on any test failure

Install with: `bash hooks/install-hooks.sh`

### 5. Output Safety
- Generated reports are gitignored (`examples/output/*.json`, `*.txt`)
- Reports contain only analysis of the bill, not user credentials or system info

## What the Security Scanner Checks

Defined in `tests/threat_db.yaml`:

| Category | Patterns | Severity |
|----------|----------|----------|
| `api_keys` | raw key/secret/token assignments | CRITICAL |
| `dangerous_commands` | `os.system`, `shell=True`, `eval`, `exec`, `pickle.loads` | HIGH |
| `external_urls` | HTTP(S) calls to non-local, non-GitHub/PyPI domains | MEDIUM |
| `path_traversal` | `../..` in `open()` calls | HIGH |
| `injection` | User input in format strings | HIGH |

## Responsible Use

This tool is designed for legitimate use cases:
- Academic research on legislative quality
- Parliamentary staff stress-testing draft bills
- Civic tech organizations improving legislation
- Security education and CTF-style policy exercises

It must not be used to:
- Generate content intended to help circumvent specific real laws
- Produce targeted advice for specific illegal schemes
- Attack real legislators or institutions

The agents are designed to identify structural weaknesses, not to provide
operational legal or criminal advice.
