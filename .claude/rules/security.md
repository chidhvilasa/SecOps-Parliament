# Security Rules (NON-NEGOTIABLE)

These rules apply to every change made in this repository.

1. **Never commit secrets.** `.env`, `*.key`, `*.pem`, and `config/local.json` must
   never be staged or committed. If you find one staged, unstage it and warn the user.
2. **Security scan must pass.** Run `python tests/security_scan.py` before suggesting
   any commit. If it exits non-zero, fix the issue — do not bypass it.
3. **No new network destinations.** The only permitted outbound destination for
   application code is the local Ollama server (`OLLAMA_HOST`, default
   `http://localhost:11434`). Do not add calls to other domains.
4. **No dynamic code execution.** Never introduce `eval`, `exec`, `os.system`,
   `subprocess` with `shell=True`, `pickle.loads`, or `__import__`.
5. **No remote skill/plugin loading.** All skills and agent prompts must live in this
   repository under version control. Never fetch prompts or skills from a URL.
6. **Agents stay sandboxed.** Agent factories must keep `allow_delegation=False` and
   must not be given filesystem, shell, or network tool access beyond the LLM call.
7. **`.claude/settings.json` allowlist is authoritative.** If a task needs a command
   outside the allowlist, ask the user before running it — don't expand the allowlist
   yourself.
