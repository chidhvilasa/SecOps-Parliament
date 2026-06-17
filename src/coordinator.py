"""Debate coordinator.

Orchestrates one full adversarial debate cycle:
  Round 1 — Red team attacks (Lawyer, Lobbyist, Criminal in parallel)
  Round 2 — Blue team defends (Drafter rewrites flagged clauses)
  Round 3 — Evaluator scores amendments and identifies remaining gaps

Outputs structured JSON results to examples/output/.
"""
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any

from crewai import LLM, Crew, Process, Task

from src.agents.blue_team import make_drafter_agent
from src.agents.evaluator import make_evaluator_agent
from src.agents.red_team import make_criminal_agent, make_lawyer_agent, make_lobbyist_agent
from src.config import config

log = logging.getLogger(__name__)


def _make_llm() -> LLM:
    return LLM(
        model=f'ollama/{config.model}',
        base_url=config.ollama_host,
        temperature=0.3,
        max_tokens=config.max_output_tokens,
    )


def _build_attack_tasks(bill_text: str, bill_name: str, lawyer, lobbyist, criminal) -> list[Task]:
    context = f'BILL: {bill_name}\n\n{bill_text}'

    lawyer_task = Task(
        description=(
            f'Analyze the following legislation as a constitutional lawyer.\n\n{context}\n\n'
            'Identify:\n'
            '1. Legal loopholes and ambiguous language\n'
            '2. Constitutional conflicts or vulnerabilities\n'
            '3. Provisions that conflict with existing legislation\n'
            '4. Clauses that would be practically unenforceable\n'
            '5. Edge cases that the drafters did not anticipate\n\n'
            'For each issue: cite the specific clause, explain the vulnerability, '
            'and describe how it could be exploited. Be specific and cite clause numbers.'
        ),
        expected_output=(
            'A numbered list of legal vulnerabilities. Each entry: '
            'Clause reference | Vulnerability type | Explanation | Exploitation scenario'
        ),
        agent=lawyer,
    )

    lobbyist_task = Task(
        description=(
            f'Analyze the following legislation as a corporate lobbyist.\n\n{context}\n\n'
            'Identify:\n'
            '1. Provisions that benefit specific industries or corporations\n'
            '2. Regulatory capture opportunities (revolving door, agency discretion)\n'
            '3. Vague standards that regulators could interpret favorably under pressure\n'
            '4. Loopholes for campaign finance or political influence\n'
            '5. Implementation gaps that allow non-compliance without penalty\n\n'
            'For each issue: cite the specific clause, explain the opportunity, '
            'and describe which interests benefit. Be specific and cite clause numbers.'
        ),
        expected_output=(
            'A numbered list of special-interest exploitation opportunities. Each entry: '
            'Clause reference | Interest type | How to exploit | Beneficiary'
        ),
        agent=lobbyist,
    )

    criminal_task = Task(
        description=(
            f'Analyze the following legislation as a white collar criminal defense attorney.\n\n{context}\n\n'
            'Identify:\n'
            '1. Enforcement gaps that effectively decriminalize violations\n'
            '2. Provisions enabling fraud, money laundering, or tax evasion\n'
            '3. Record-keeping or disclosure requirements that are easy to circumvent\n'
            '4. Penalty structures so weak they are cheaper to pay than comply\n'
            '5. Definitions that allow harmful activity to be re-labeled as legal\n\n'
            'For each issue: cite the specific clause, explain the abuse vector, '
            'and describe the practical harm. Be specific and cite clause numbers.'
        ),
        expected_output=(
            'A numbered list of criminal exploitation vectors. Each entry: '
            'Clause reference | Abuse type | Method | Harm'
        ),
        agent=criminal,
    )

    return [lawyer_task, lobbyist_task, criminal_task]


def _build_defense_task(bill_text: str, vulnerabilities: str, drafter) -> Task:
    return Task(
        description=(
            'The red team has identified the following vulnerabilities in the legislation:\n\n'
            f'{vulnerabilities}\n\n'
            'Original bill text:\n\n'
            f'{bill_text}\n\n'
            'For EACH vulnerability identified:\n'
            '1. Quote the original clause\n'
            '2. Explain what makes it vulnerable\n'
            '3. Write the amended clause text that closes the vulnerability\n'
            '4. Explain how the amendment addresses the specific attack vector\n\n'
            'Maintain the original legislative intent. Use precise, unambiguous language. '
            'Add enforcement mechanisms with specific penalties and timelines.'
        ),
        expected_output=(
            'A structured set of amendments. For each vulnerability: '
            'ORIGINAL CLAUSE | VULNERABILITY | AMENDED CLAUSE | HOW IT FIXES THE ISSUE'
        ),
        agent=drafter,
    )


def _build_eval_task(vulnerabilities: str, amendments: str, evaluator) -> Task:
    return Task(
        description=(
            'Evaluate the legislative drafter\'s amendments against the vulnerabilities '
            'identified by the red team.\n\n'
            f'RED TEAM FINDINGS:\n{vulnerabilities}\n\n'
            f'BLUE TEAM AMENDMENTS:\n{amendments}\n\n'
            'Score each of the four dimensions (see your scoring rubric). '
            'For each dimension, justify the score with specific references. '
            'Identify any vulnerabilities the drafter missed or inadequately addressed. '
            'Provide concrete recommendations for improvement.'
        ),
        expected_output=(
            'JSON object with: total_score (int 0-100), '
            'dimension_scores (object with severity, completeness, feasibility, consequences), '
            'justifications (object with one string per dimension), '
            'remaining_vulnerabilities (list of strings), '
            'recommendations (list of strings)'
        ),
        agent=evaluator,
    )


class DebateCoordinator:
    def __init__(self):
        llm = _make_llm()
        self.lawyer = make_lawyer_agent(llm)
        self.lobbyist = make_lobbyist_agent(llm)
        self.criminal = make_criminal_agent(llm)
        self.drafter = make_drafter_agent(llm)
        self.evaluator = make_evaluator_agent(llm)

    def run(self, bill_name: str, bill_text: str) -> dict[str, Any]:
        log.info('Starting debate: %s', bill_name)
        config.output_dir.mkdir(parents=True, exist_ok=True)

        # Round 1: Red team attack
        log.info('Round 1: Red team attacking...')
        attack_tasks = _build_attack_tasks(
            bill_text, bill_name,
            self.lawyer, self.lobbyist, self.criminal
        )
        red_crew = Crew(
            agents=[self.lawyer, self.lobbyist, self.criminal],
            tasks=attack_tasks,
            process=Process.sequential,
            verbose=config.verbose_agents,
        )
        red_result = red_crew.kickoff()
        vulnerabilities = str(red_result)

        # Round 2: Blue team defense
        log.info('Round 2: Blue team defending...')
        defense_task = _build_defense_task(bill_text, vulnerabilities, self.drafter)
        blue_crew = Crew(
            agents=[self.drafter],
            tasks=[defense_task],
            process=Process.sequential,
            verbose=config.verbose_agents,
        )
        blue_result = blue_crew.kickoff()
        amendments = str(blue_result)

        # Round 3: Evaluation
        log.info('Round 3: Evaluating...')
        eval_task = _build_eval_task(vulnerabilities, amendments, self.evaluator)
        eval_crew = Crew(
            agents=[self.evaluator],
            tasks=[eval_task],
            process=Process.sequential,
            verbose=config.verbose_agents,
        )
        eval_result = eval_crew.kickoff()
        evaluation_raw = str(eval_result)

        # Try to parse the evaluator's JSON output
        evaluation = _parse_evaluation(evaluation_raw)

        # Assemble full result
        timestamp = datetime.utcnow().isoformat()
        result = {
            'bill_name': bill_name,
            'timestamp': timestamp,
            'model': config.model,
            'vulnerabilities': vulnerabilities,
            'amendments': amendments,
            'evaluation': evaluation,
            'evaluation_raw': evaluation_raw,
        }

        # Persist outputs
        self._save_outputs(bill_name, result, amendments)
        return result

    def _save_outputs(self, bill_name: str, result: dict, amendments: str) -> None:
        slug = bill_name.lower().replace(' ', '-').replace('/', '-')[:40]
        ts = datetime.utcnow().strftime('%Y%m%d-%H%M%S')
        prefix = config.output_dir / f'{slug}-{ts}'

        vuln_path = Path(str(prefix) + '-vulnerability_report.json')
        vuln_path.write_text(
            json.dumps({
                'bill_name': result['bill_name'],
                'timestamp': result['timestamp'],
                'model': result['model'],
                'vulnerabilities': result['vulnerabilities'],
            }, indent=2),
            encoding='utf-8',
        )

        fixed_path = Path(str(prefix) + '-fixed_bill.txt')
        fixed_path.write_text(amendments, encoding='utf-8')

        eval_path = Path(str(prefix) + '-evaluation.json')
        eval_path.write_text(
            json.dumps({
                'bill_name': result['bill_name'],
                'timestamp': result['timestamp'],
                'evaluation': result['evaluation'],
                'evaluation_raw': result['evaluation_raw'],
            }, indent=2),
            encoding='utf-8',
        )

        log.info('Outputs saved to %s', config.output_dir)


def _parse_evaluation(raw: str) -> dict:
    """Attempt to extract JSON from the evaluator's free-text response."""
    import re
    # Look for a JSON block
    match = re.search(r'\{[\s\S]+\}', raw)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass
    # Fallback: return minimal structure with raw text
    return {'raw': raw, 'total_score': None}
