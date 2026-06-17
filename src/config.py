"""Configuration loader.

SecOps-Parliament runs entirely on a local Ollama server — there are no API
keys to manage. Settings are optionally read from .env (copied from
.env.template) and fall back to sensible local defaults.
"""
import os
from pathlib import Path

import ollama
from dotenv import load_dotenv

# Load .env from project root, if present (no secrets required)
_project_root = Path(__file__).parent.parent
_env_path = _project_root / '.env'
load_dotenv(dotenv_path=_env_path)


def _optional(key: str, default: str) -> str:
    return os.environ.get(key, default).strip() or default


class Config:
    ollama_host: str = _optional('OLLAMA_HOST', 'http://localhost:11434')
    model: str = _optional('OLLAMA_MODEL', 'llama3')
    max_debate_rounds: int = int(_optional('MAX_DEBATE_ROUNDS', '3'))
    max_output_tokens: int = int(_optional('MAX_OUTPUT_TOKENS', '2048'))
    verbose_agents: bool = _optional('VERBOSE_AGENTS', 'true').lower() == 'true'
    output_dir: Path = _project_root / _optional('OUTPUT_DIR', 'examples/output')
    log_level: str = _optional('LOG_LEVEL', 'INFO')


config = Config()


def check_ollama_running() -> None:
    """Verify the local Ollama server is reachable.

    Raises EnvironmentError with setup instructions if it is not.
    """
    try:
        ollama.Client(host=config.ollama_host).list()
    except Exception as e:
        raise EnvironmentError(
            f'Could not reach Ollama at {config.ollama_host}.\n\n'
            f'To fix this:\n'
            f'  1. Install Ollama from https://ollama.com (if not already installed)\n'
            f'  2. Run "ollama serve" in a terminal and leave it running\n'
            f'  3. In another terminal, run "ollama pull {config.model}"\n'
            f'  4. Try this command again\n\n'
            f'Details: {e}'
        ) from e
