"""
Domain-specific sub-agents for insurance claims processing.
Layer 2: Sub-agents that accept natural language and translate to structured API calls.
"""

from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from tools import (
    retrieve_policy_data,
    verify_coverage,
    calculate_payout,
    process_payment,
    send_notification,
    assess_fraud_risk
)
from prompts import (
    FNOL_INTAKE_AGENT_PROMPT,
    COVERAGE_AGENT_PROMPT,
    PAYMENT_AGENT_PROMPT
)


def create_claims_agents(model):
    """
    Create all domain-specific sub-agents for claims processing.

    Args:
        model: The LLM model to use for all agents

    Returns:
        Tuple of (fnol_intake_agent, coverage_agent, payment_agent)
    """

    # FNOL Intake Agent
    # Collects and validates initial claim details
    fnol_intake_agent = create_agent(
        model,
        tools=[retrieve_policy_data],
        system_prompt=FNOL_INTAKE_AGENT_PROMPT,
        name="fnol_intake_agent"
    )

    # Coverage Verification Agent
    # Checks policy coverage and calculates payout amounts
    # NOTE: HITL middleware removed for demo simplicity
    # In production, add HumanInTheLoopMiddleware for high-value claims
    coverage_agent = create_agent(
        model,
        tools=[verify_coverage, calculate_payout, assess_fraud_risk],
        system_prompt=COVERAGE_AGENT_PROMPT,
        name="coverage_agent"
    )

    # Payment Processing Agent
    # Executes approved payments and sends notifications
    # NOTE: HITL middleware removed for demo simplicity
    # In production, add HumanInTheLoopMiddleware for payment authorization
    payment_agent = create_agent(
        model,
        tools=[process_payment, send_notification],
        system_prompt=PAYMENT_AGENT_PROMPT,
        name="payment_agent"
    )

    return fnol_intake_agent, coverage_agent, payment_agent
