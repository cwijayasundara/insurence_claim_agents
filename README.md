# Insurance Claims Processing System
## LangChain 1.0.x Supervisor Pattern Implementation

This project demonstrates a multi-agentic insurance claims processing system using LangChain's supervisor pattern with Human-in-the-Loop (HITL) approval workflows.

## Architecture

The system follows a **three-layer architecture**:

### Layer 1: Mock External APIs (`tools.py`)
Low-level tools that simulate external system integrations:
- `retrieve_policy_data` - Policy database lookup
- `verify_coverage` - Coverage verification
- `calculate_payout` - Payout calculation
- `process_payment` - Payment processing
- `assess_fraud_risk` - Fraud risk assessment
- `send_notification` - Customer notifications

### Layer 2: Domain-Specific Sub-Agents (`agents.py`)
Specialized agents that accept natural language and translate to API calls:
- **FNOL Intake Agent** - Collects and validates claim details
- **Coverage Agent** - Verifies coverage and calculates payouts (with HITL)
- **Payment Agent** - Processes payments (with HITL)

### Layer 3: Supervisor Agent (`supervisor.py`)
Central orchestrator that coordinates the workflow:
- Routes requests to appropriate sub-agents
- Manages the end-to-end claims process
- Synthesizes results from multiple agents

## Key Features

- **Supervisor Pattern**: Central coordinator delegates to specialized agents
- **Tool-Wrapped Agents**: Sub-agents exposed as tools to the supervisor
- **Human-in-the-Loop**: Automatic interrupts for high-value claims and payments
- **Checkpointing**: State persistence using InMemorySaver
- **Mock External Systems**: Simulated APIs for development

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure environment variables in `.env`:
```
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4
OPENAI_TEMPERATURE=0.1
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_key
```

## Usage

### Run the Demo

```bash
python main.py
```

This runs two scenarios:
1. **Low-Value Claim** ($3,000) - Processes automatically
2. **High-Value Claim** ($15,000) - Triggers HITL approval

### Process a Custom Claim

```python
from main import process_claim, resume_claim_processing

# Process a claim
result = process_claim(
    claim_description="""
    I need to file an auto claim for policy POL-001.
    Accident on Main Street yesterday.
    Estimated damage: $8,000.
    """,
    claim_id="CLAIM-2025-003"
)

# If interrupted for approval
if result["status"] == "pending_approval":
    # Approve and continue
    resume_claim_processing("CLAIM-2025-003", approved=True)
```

## Workflow

Standard claims processing flow:

1. **Intake** - `intake_claim` tool collects and validates details
2. **Coverage Verification** - `verify_claim_coverage` checks coverage
   - Triggers HITL if payout calculation occurs
3. **Payment** - `process_claim_payment` executes payment
   - Always triggers HITL for authorization

## Human-in-the-Loop (Optional)

HITL is currently **disabled** in this demo for simplicity. To enable:

1. Uncomment the `HumanInTheLoopMiddleware` sections in `agents.py`
2. Implement proper interrupt response handling
3. Configure interrupt conditions based on your requirements

Example HITL configuration (commented out in agents.py):
```python
middleware=[
    HumanInTheLoopMiddleware(
        interrupt_on={"process_payment": True},
        description_prefix="Payment authorization required"
    )
]
```

## Project Structure

```
├── main.py           # Entry point and execution logic
├── supervisor.py     # Supervisor agent and tool wrappers
├── agents.py         # Domain-specific sub-agents
├── tools.py          # Mock external API tools
├── prompts.py        # System prompts for agents
├── requirements.txt  # Dependencies
└── README.md         # This file
```

## LangChain 1.0.x Pattern

This implementation follows the official LangChain supervisor pattern:

1. **Create Specialized Agents** with focused tools and prompts
2. **Wrap Agents as Tools** using `@tool` decorator
3. **Create Supervisor** that uses wrapped agents as high-level capabilities
4. **Add Checkpointing** only at supervisor level
5. **Implement HITL** via middleware at sub-agent level

## Extending the System

### Add a New Agent

1. Create agent in `agents.py`:
```python
def create_claims_agents(model):
    # ... existing agents ...

    fraud_agent = create_agent(
        model,
        tools=[assess_fraud_risk, investigate_claim],
        system_prompt=FRAUD_AGENT_PROMPT,
        name="fraud_agent"
    )

    return fnol_agent, coverage_agent, payment_agent, fraud_agent
```

2. Wrap as tool in `supervisor.py`:
```python
@tool
def investigate_fraud(request: str) -> str:
    """Investigate potential fraud..."""
    result = fraud_agent.invoke(...)
    return result["messages"][-1].content
```

3. Add to supervisor tools list

### Add a New External API

1. Define tool in `tools.py`:
```python
@tool
def new_api_call(param: str) -> dict:
    """Call external API..."""
    # Mock implementation
    return {"result": "..."}
```

2. Add to relevant agent's tools list in `agents.py`

## References

- [LangChain Supervisor Documentation](https://docs.langchain.com/oss/python/langchain/supervisor)
- [LangGraph Human-in-the-Loop](https://langchain-ai.github.io/langgraph/how-tos/human_in_the_loop/)
- [LangChain Agents](https://python.langchain.com/docs/modules/agents/)

## License

MIT
