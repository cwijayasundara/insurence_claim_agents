"""
Supervisor agent for insurance claims processing.
Layer 3: Supervisor orchestrator that coordinates sub-agents.
"""

from langchain.agents import create_agent
from langchain_core.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from agents import create_claims_agents
from prompts import CLAIMS_SUPERVISOR_PROMPT


def create_claims_supervisor(model):
    """
    Create the claims processing supervisor agent.

    Args:
        model: The LLM model to use

    Returns:
        The supervisor agent
    """
    # Create sub-agents
    fnol_intake_agent, coverage_agent, payment_agent = create_claims_agents(model)

    # ============================================
    # Wrap Sub-Agents as Tools
    # ============================================

    @tool
    def intake_claim(request: str) -> str:
        """
        Collect and validate initial claim details from customer.

        Use this tool first when processing a new insurance claim. It will:
        - Extract claim information (type, date, description, damage estimate)
        - Retrieve and validate policy information
        - Verify policy is active and matches claim type
        - Return structured claim and policy details

        Input: Natural language claim description including policy number, incident details,
        claim type, and estimated damage amount.

        Output: Structured summary of claim details, policy information, and validation status.
        """
        result = fnol_intake_agent.invoke({
            "messages": [{"role": "user", "content": request}]
        })
        return result["messages"][-1].content

    @tool
    def verify_claim_coverage(request: str) -> str:
        """
        Verify insurance coverage and calculate payout amount.

        Use this tool after intake to determine if claim is covered and calculate payout. It will:
        - Check policy coverage for the claim type
        - Verify coverage limits and deductibles
        - Calculate estimated payout amount
        - Flag high-value claims for human review (>$5,000)
        - Assess fraud risk

        IMPORTANT: This tool will interrupt for human approval if:
        - Claim payout exceeds $5,000
        - Coverage limit is exceeded
        - High fraud risk is detected

        Input: Request including policy number, claim type, and damage amount from intake step.

        Output: Coverage determination, payout calculation, and approval requirements.
        """
        result = coverage_agent.invoke({
            "messages": [{"role": "user", "content": request}]
        })
        return result["messages"][-1].content

    @tool
    def process_claim_payment(request: str) -> str:
        """
        Process approved claim payment to customer.

        Use this tool ONLY after claim has been approved through coverage verification.
        It will:
        - Execute payment to customer
        - Send payment confirmation notification
        - Provide transaction details

        IMPORTANT: This tool will ALWAYS interrupt for human authorization before
        processing any payment.

        Input: Request including claim ID, approved payout amount, and policy number.

        Output: Payment confirmation, transaction ID, and notification status.
        """
        result = payment_agent.invoke({
            "messages": [{"role": "user", "content": request}]
        })
        return result["messages"][-1].content

    # ============================================
    # Create Supervisor Agent
    # ============================================

    supervisor = create_agent(
        model,
        tools=[intake_claim, verify_claim_coverage, process_claim_payment],
        system_prompt=CLAIMS_SUPERVISOR_PROMPT,
        checkpointer=InMemorySaver(),
        name="claims_supervisor"
    )

    return supervisor
