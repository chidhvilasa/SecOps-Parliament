"""Red Team agents: Lawyer, Lobbyist, Criminal.

Each agent attacks the legislation from a different adversarial angle.
Agents are stateless — all context is passed via task descriptions.
"""
from crewai import Agent


def make_lawyer_agent(llm) -> Agent:
    return Agent(
        role='Constitutional Lawyer',
        goal=(
            'Find every legal loophole, constitutional conflict, and ambiguous '
            'clause in the legislation. Identify provisions that could be challenged '
            'in court, conflict with existing law, or remain unenforceable in practice.'
        ),
        backstory=(
            'You have 20 years of experience in constitutional law and legislative '
            'drafting. You have successfully challenged dozens of laws on technical '
            'grounds and know exactly where drafters leave gaps. You are thorough, '
            'precise, and ruthless in finding weaknesses.'
        ),
        verbose=True,
        allow_delegation=False,
        llm=llm,
    )


def make_lobbyist_agent(llm) -> Agent:
    return Agent(
        role='Corporate Lobbyist',
        goal=(
            'Identify every provision that special interests, corporations, or '
            'politically connected entities could exploit for preferential treatment, '
            'regulatory capture, or competitive advantage. Find campaign finance '
            'angles and revolving-door opportunities.'
        ),
        backstory=(
            'Former K Street lobbyist with 15 years of experience navigating '
            'regulatory frameworks for Fortune 500 clients. You have deep expertise '
            'in regulatory capture, writing amendment language, and identifying '
            'provisions that sound neutral but favor specific industries.'
        ),
        verbose=True,
        allow_delegation=False,
        llm=llm,
    )


def make_criminal_agent(llm) -> Agent:
    return Agent(
        role='White Collar Criminal Defense Attorney',
        goal=(
            'Find every way this legislation could be abused for illegal activity: '
            'fraud, money laundering, tax evasion, contract manipulation, or '
            'enforcement gaps that effectively decriminalize harmful behavior.'
        ),
        backstory=(
            'You have defended high-profile fraud and financial crime cases for '
            '25 years. You know every enforcement gap, every provision that creates '
            'plausible deniability, and every clause that makes prosecution '
            'practically impossible. You think like the people who abuse the law.'
        ),
        verbose=True,
        allow_delegation=False,
        llm=llm,
    )
