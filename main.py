"""
Insurance Claims Processing System - Main Execution
Demonstrates LangChain 1.0.x supervisor pattern with HITL for high-value claims.
"""

from dotenv import load_dotenv
import os
from langchain_openai import ChatOpenAI
from supervisor import create_claims_supervisor
from langgraph.types import Command

# Load environment variables first
load_dotenv()

# Set up LangSmith tracing
LANGSMITH_API_KEY = os.getenv("LANGSMITH_API_KEY")
os.environ["LANGSMITH_TRACING"] = "true"
os.environ["LANGSMITH_API_KEY"] = LANGSMITH_API_KEY

# Initialize model
model = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL", "gpt-5-mini"),
    temperature=float(os.getenv("OPENAI_TEMPERATURE", 0.1))
)

# Create supervisor
claims_supervisor = create_claims_supervisor(model)


def print_separator():
    """Print a visual separator"""
    print("\n" + "=" * 80 + "\n")


def process_claim(claim_description: str, claim_id: str):
    """
    Process an insurance claim through the supervisor workflow.

    Args:
        claim_description: Natural language description of the claim
        claim_id: Unique identifier for this claim (used as thread_id)
    """
    print_separator()
    print(f"PROCESSING CLAIM: {claim_id}")
    print_separator()

    # Configuration with unique thread_id for this claim
    config = {"configurable": {"thread_id": claim_id}}

    # Stream the supervisor's processing
    print("Starting claims processing workflow...\n")

    for step in claims_supervisor.stream(
        {"messages": [{"role": "user", "content": claim_description}]},
        config,
    ):
        for update in step.values():
            # Handle message updates
            if isinstance(update, dict):
                for message in update.get("messages", []):
                    print(f"\n[{message.type.upper()}]")
                    if hasattr(message, 'content'):
                        print(message.content)
                    else:
                        message.pretty_print()

    print_separator()
    print("✅ CLAIM PROCESSING COMPLETED")
    print_separator()

    return {
        "status": "completed",
        "claim_id": claim_id
    }


if __name__ == "__main__":
    # Sample insurance claim scenarios

    # Scenario 1: Low-value auto claim
    print("\n" + "🔷" * 40)
    print("SCENARIO 1: Low-Value Auto Claim ($3,000)")
    print("🔷" * 40)

    low_value_claim = """
    I need to file an auto insurance claim for my policy POL-001.
    I was in a minor accident yesterday on Main Street.
    My car's front bumper and headlight are damaged.
    I estimate the damage at around $3,000.
    """

    result1 = process_claim(low_value_claim, claim_id="CLAIM-2025-001")

    # Scenario 2: High-value property claim
    print("\n" + "🔶" * 40)
    print("SCENARIO 2: High-Value Property Claim ($15,000)")
    print("🔶" * 40)

    high_value_claim = """
    I need to file a property insurance claim for my policy POL-002.
    There was a fire in my kitchen last week that caused significant damage.
    The kitchen cabinets, appliances, and part of the ceiling are damaged.
    The contractor estimated repairs at $15,000.
    """

    result2 = process_claim(high_value_claim, claim_id="CLAIM-2025-002")

    print("\n" + "=" * 80)
    print("DEMO COMPLETE")
    print("=" * 80)
    print("\nNOTE: Human-in-the-Loop interrupts are disabled in this demo for simplicity.")
    print("To enable HITL, uncomment the middleware in agents.py and implement proper")
    print("interrupt handling with the HumanInTheLoopMiddleware pattern.")
    print("=" * 80)
