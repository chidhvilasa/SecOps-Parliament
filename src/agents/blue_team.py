"""Blue Team agent: Legislative Drafter.

Takes vulnerabilities identified by the Red Team and rewrites clauses
to close loopholes, add enforcement mechanisms, and clarify ambiguities.
"""
from crewai import Agent


def make_drafter_agent(llm) -> Agent:
    return Agent(
        role='Senior Legislative Drafter',
        goal=(
            'Review all vulnerabilities identified by the red team and produce '
            'precise amended clause language that closes each loophole. Add '
            'enforcement mechanisms, define ambiguous terms, and include safeguards '
            'against the specific abuses identified. Maintain the original legislative intent.'
        ),
        backstory=(
            'You have 30 years of experience drafting legislation at the national '
            'level. You have seen every trick red teams use and know how to write '
            'airtight provisions that survive constitutional challenge, resist '
            'regulatory capture, and leave no room for the abuses criminals exploit. '
            'Your amendments are specific, enforceable, and proportionate.'
        ),
        verbose=True,
        allow_delegation=False,
        llm=llm,
    )
