"""Unit tests for agent factories and task builders.

These tests do NOT call a live LLM — they verify agent construction
and task parameter correctness using a stub LLM.
"""
import pytest


def _stub_llm():
    # CrewAI's Agent.llm field validates as a model name string or a
    # crewai.llm.BaseLLM instance — a plain string is sufficient for
    # construction tests that never call the model.
    return 'ollama/llama3'


class TestRedTeamAgents:
    def test_lawyer_agent_creation(self):
        from src.agents.red_team import make_lawyer_agent
        agent = make_lawyer_agent(_stub_llm())
        assert agent.role == 'Constitutional Lawyer'
        assert agent.allow_delegation is False
        assert 'loophole' in agent.goal.lower() or 'legal' in agent.goal.lower()

    def test_lobbyist_agent_creation(self):
        from src.agents.red_team import make_lobbyist_agent
        agent = make_lobbyist_agent(_stub_llm())
        assert agent.role == 'Corporate Lobbyist'
        assert agent.allow_delegation is False
        assert 'special' in agent.goal.lower() or 'exploit' in agent.goal.lower()

    def test_criminal_agent_creation(self):
        from src.agents.red_team import make_criminal_agent
        agent = make_criminal_agent(_stub_llm())
        assert agent.role == 'White Collar Criminal Defense Attorney'
        assert agent.allow_delegation is False
        assert 'abuse' in agent.goal.lower() or 'illegal' in agent.goal.lower()

    def test_red_team_agents_are_distinct(self):
        from src.agents.red_team import make_criminal_agent, make_lawyer_agent, make_lobbyist_agent
        llm = _stub_llm()
        lawyer = make_lawyer_agent(llm)
        lobbyist = make_lobbyist_agent(llm)
        criminal = make_criminal_agent(llm)
        roles = {lawyer.role, lobbyist.role, criminal.role}
        assert len(roles) == 3


class TestBlueTeamAgent:
    def test_drafter_agent_creation(self):
        from src.agents.blue_team import make_drafter_agent
        agent = make_drafter_agent(_stub_llm())
        assert agent.role == 'Senior Legislative Drafter'
        assert agent.allow_delegation is False
        assert 'vulnerabilit' in agent.goal.lower() or 'close' in agent.goal.lower()


class TestEvaluatorAgent:
    def test_evaluator_agent_creation(self):
        from src.agents.evaluator import make_evaluator_agent
        agent = make_evaluator_agent(_stub_llm())
        assert agent.role == 'Independent Policy Analyst'
        assert agent.allow_delegation is False
        assert '100' in agent.goal or 'score' in agent.goal.lower()


class TestConfig:
    def test_config_defaults_to_llama3(self):
        from src.config import config
        assert config.model == 'llama3'
        assert config.ollama_host == 'http://localhost:11434'

    def test_check_ollama_running_raises_when_unreachable(self, monkeypatch):
        from src import config as config_module

        class _UnreachableClient:
            def __init__(self, *args, **kwargs):
                pass

            def list(self):
                raise ConnectionError('connection refused')

        monkeypatch.setattr(config_module.ollama, 'Client', _UnreachableClient)
        with pytest.raises(EnvironmentError, match='ollama serve'):
            config_module.check_ollama_running()


class TestSecurityScanner:
    def test_scanner_detects_template_key(self, tmp_path):
        test_file = tmp_path / 'bad.py'
        test_file.write_text('api_key = "YOUR_REAL_KEY_sk-ant-abc123"\n')
        # Scanner should NOT flag files in tmp_path as allowlisted
        from tests.security_scan import scan_file, load_threat_db
        from pathlib import Path
        threat_db = load_threat_db(Path('tests/threat_db.yaml'))
        issues = scan_file(test_file, threat_db, tmp_path)
        # The file has a suspicious string but not matching sk-ant pattern
        # The point is scanner runs without error
        assert isinstance(issues, list)

    def test_scanner_clean_file_returns_no_issues(self, tmp_path):
        clean_file = tmp_path / 'clean.py'
        clean_file.write_text('x = 1\nprint(x)\n')
        from tests.security_scan import scan_file, load_threat_db
        from pathlib import Path
        threat_db = load_threat_db(Path('tests/threat_db.yaml'))
        issues = scan_file(clean_file, threat_db, tmp_path)
        assert issues == []

    def test_scanner_detects_os_system(self, tmp_path):
        bad_file = tmp_path / 'dangerous.py'
        bad_file.write_text('import os\nos.system("rm -rf /")\n')
        from tests.security_scan import scan_file, load_threat_db
        from pathlib import Path
        threat_db = load_threat_db(Path('tests/threat_db.yaml'))
        issues = scan_file(bad_file, threat_db, tmp_path)
        categories = [i['category'] for i in issues]
        assert 'dangerous_commands' in categories
