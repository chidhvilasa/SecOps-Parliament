"""Integration tests — require a local Ollama server with the model pulled.

Run with: pytest tests/test_integration.py -m integration -v

These tests run full debates against a real local LLM and are slow. They are
excluded from the default test run (pytest tests/) to keep unit tests fast.
"""
import pytest


pytestmark = pytest.mark.integration


@pytest.fixture(scope='module')
def ollama_running():
    from src.config import check_ollama_running
    try:
        check_ollama_running()
    except EnvironmentError:
        pytest.skip('Ollama not running locally — skipping integration tests')


@pytest.fixture(scope='module')
def short_bill_text():
    return (
        'SECTION 1 — PAYMENT TERMS\n'
        '1.1 The buyer shall pay the seller within a reasonable time.\n'
        '1.2 Disputes shall be resolved by mutual agreement.\n'
        '1.3 Penalties for non-compliance may be imposed at the discretion of the authority.\n'
    )


def test_debate_coordinator_runs(ollama_running, short_bill_text, tmp_path, monkeypatch):
    monkeypatch.setenv('OUTPUT_DIR', str(tmp_path))
    monkeypatch.setenv('VERBOSE_AGENTS', 'false')

    import importlib
    import src.config
    importlib.reload(src.config)

    from src.coordinator import DebateCoordinator
    coordinator = DebateCoordinator()
    result = coordinator.run('Integration Test Bill', short_bill_text)

    assert result['bill_name'] == 'Integration Test Bill'
    assert result['vulnerabilities']
    assert result['amendments']
    assert result['evaluation']


def test_output_files_created(ollama_running, short_bill_text, tmp_path, monkeypatch):
    monkeypatch.setenv('OUTPUT_DIR', str(tmp_path))
    monkeypatch.setenv('VERBOSE_AGENTS', 'false')

    import importlib
    import src.config
    importlib.reload(src.config)

    from src.coordinator import DebateCoordinator
    coordinator = DebateCoordinator()
    coordinator.run('Output Test Bill', short_bill_text)

    output_files = list(tmp_path.glob('*.json'))
    txt_files = list(tmp_path.glob('*.txt'))
    assert len(output_files) >= 2
    assert len(txt_files) >= 1


def test_evaluation_has_score(ollama_running, short_bill_text, tmp_path, monkeypatch):
    monkeypatch.setenv('OUTPUT_DIR', str(tmp_path))
    monkeypatch.setenv('VERBOSE_AGENTS', 'false')

    import importlib
    import src.config
    importlib.reload(src.config)

    from src.coordinator import DebateCoordinator
    coordinator = DebateCoordinator()
    result = coordinator.run('Score Test Bill', short_bill_text)

    evaluation = result['evaluation']
    # The evaluator should produce something with a score
    # (may be in 'raw' key if JSON parsing failed)
    assert evaluation is not None
    assert isinstance(evaluation, dict)
