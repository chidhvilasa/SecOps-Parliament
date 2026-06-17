"""Evaluator agent: Independent Policy Analyst.

Scores the blue team's amendments on four dimensions:
- Vulnerability severity addressed (0-40)
- Fix completeness (0-30)
- Implementation feasibility (0-20)
- Unintended consequences (0-10)
Total: 0-100
"""
from crewai import Agent

SCORING_RUBRIC = """
Score the amendments on these four dimensions and produce a total out of 100:

1. VULNERABILITY SEVERITY ADDRESSED (0-40 points)
   40 = All critical/high vulnerabilities fully closed
   30 = Most critical vulnerabilities closed, minor gaps remain
   20 = Critical vulnerabilities partially addressed
   10 = Only minor vulnerabilities addressed
   0  = No meaningful improvement

2. FIX COMPLETENESS (0-30 points)
   30 = Every identified vulnerability has a specific, targeted amendment
   20 = Most vulnerabilities addressed with clear language
   10 = Some vulnerabilities addressed but amendments are vague
   0  = Amendments do not correspond to identified vulnerabilities

3. IMPLEMENTATION FEASIBILITY (0-20 points)
   20 = Amendments are practically enforceable with existing institutions
   15 = Amendments are enforceable with modest new capacity
   10 = Amendments require significant institutional changes
   0  = Amendments are aspirational but not enforceable

4. UNINTENDED CONSEQUENCES (0-10 points)
   10 = No new vulnerabilities introduced; no harmful side effects
   5  = Minor new issues that can be addressed in follow-up
   0  = Amendments introduce significant new problems
"""


def make_evaluator_agent(llm) -> Agent:
    return Agent(
        role='Independent Policy Analyst',
        goal=(
            'Objectively evaluate the legislative drafter\'s amendments against '
            'the vulnerabilities found by the red team. Score each dimension of '
            'the scoring rubric, provide specific justification, and identify '
            'any remaining vulnerabilities that were not addressed.\n\n'
            + SCORING_RUBRIC
        ),
        backstory=(
            'You are a non-partisan think tank researcher with a PhD in public '
            'policy and 20 years of experience evaluating legislation. You have '
            'no allegiance to either the red team or blue team — only to producing '
            'an accurate, evidence-based assessment. You are known for identifying '
            'what was missed and for calling out both overclaims and underclaims.'
        ),
        verbose=True,
        allow_delegation=False,
        llm=llm,
    )
