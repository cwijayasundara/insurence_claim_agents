"""
Mock external API tools for insurance claims processing.
Layer 1: Low-level API tools requiring exact formats.
"""

from langchain_core.tools import tool
from typing import Dict, Any
import random


@tool
def retrieve_policy_data(policy_number: str) -> Dict[str, Any]:
    """
    Retrieve insurance policy details from policy administration database.

    Args:
        policy_number: The policy number to lookup

    Returns:
        Dictionary containing policy details
    """
    # Mock policy database lookup
    mock_policies = {
        "POL-001": {
            "policy_number": "POL-001",
            "customer_name": "John Doe",
            "customer_email": "john.doe@example.com",
            "policy_type": "auto",
            "coverage_limit": 50000,
            "deductible": 1000,
            "status": "active",
            "effective_date": "2024-01-01",
            "expiry_date": "2025-01-01"
        },
        "POL-002": {
            "policy_number": "POL-002",
            "customer_name": "Jane Smith",
            "customer_email": "jane.smith@example.com",
            "policy_type": "property",
            "coverage_limit": 100000,
            "deductible": 2500,
            "status": "active",
            "effective_date": "2024-03-15",
            "expiry_date": "2025-03-15"
        }
    }

    policy = mock_policies.get(policy_number)
    if not policy:
        return {
            "success": False,
            "error": f"Policy {policy_number} not found",
            "policy_number": policy_number
        }

    return {
        "success": True,
        **policy
    }


@tool
def verify_coverage(policy_number: str, claim_type: str, claim_amount: float) -> Dict[str, Any]:
    """
    Verify if a claim is covered under the policy.

    Args:
        policy_number: The policy number to check
        claim_type: Type of claim (auto, property, etc.)
        claim_amount: Estimated claim amount

    Returns:
        Dictionary with coverage verification results
    """
    # Get policy data first
    policy = retrieve_policy_data.invoke({"policy_number": policy_number})

    if not policy.get("success"):
        return {
            "covered": False,
            "reason": "Policy not found or inactive"
        }

    # Check if claim type matches policy type
    if policy["policy_type"] != claim_type:
        return {
            "covered": False,
            "reason": f"Claim type {claim_type} not covered under {policy['policy_type']} policy"
        }

    # Check if claim amount exceeds coverage limit
    if claim_amount > policy["coverage_limit"]:
        return {
            "covered": True,
            "coverage_limit_exceeded": True,
            "coverage_limit": policy["coverage_limit"],
            "deductible": policy["deductible"],
            "max_payout": policy["coverage_limit"] - policy["deductible"],
            "requested_amount": claim_amount
        }

    return {
        "covered": True,
        "coverage_limit_exceeded": False,
        "coverage_limit": policy["coverage_limit"],
        "deductible": policy["deductible"],
        "estimated_payout": claim_amount - policy["deductible"] if claim_amount > policy["deductible"] else 0,
        "requested_amount": claim_amount
    }


@tool
def calculate_payout(coverage_details: Dict[str, Any], damage_amount: float) -> float:
    """
    Calculate the final payout amount based on coverage and damage.

    Args:
        coverage_details: Coverage verification results
        damage_amount: Assessed damage amount

    Returns:
        Final payout amount after deductible
    """
    if not coverage_details.get("covered"):
        return 0.0

    deductible = coverage_details.get("deductible", 0)
    coverage_limit = coverage_details.get("coverage_limit", 0)

    # Calculate payout: damage - deductible, capped at coverage limit
    payout = max(0, damage_amount - deductible)
    payout = min(payout, coverage_limit - deductible)

    return round(payout, 2)


@tool
def assess_fraud_risk(claim_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Assess fraud risk for a claim using analytics service.

    Args:
        claim_data: Complete claim information

    Returns:
        Fraud risk assessment results
    """
    # Mock fraud detection - randomly assign risk scores for demo
    fraud_score = random.uniform(0.1, 0.9)

    risk_factors = []
    if claim_data.get("claim_amount", 0) > 20000:
        risk_factors.append("High claim amount")

    if fraud_score > 0.7:
        risk_factors.append("Pattern match with known fraud cases")
    elif fraud_score > 0.5:
        risk_factors.append("Incomplete documentation")

    risk_level = "high" if fraud_score > 0.7 else "medium" if fraud_score > 0.4 else "low"

    return {
        "fraud_score": round(fraud_score, 2),
        "risk_level": risk_level,
        "risk_factors": risk_factors,
        "requires_investigation": fraud_score > 0.7,
        "recommendation": "Manual review required" if fraud_score > 0.7 else "Proceed with standard processing"
    }


@tool
def process_payment(claim_id: str, amount: float, policy_number: str) -> Dict[str, Any]:
    """
    Process payment to customer through payment platform.

    Args:
        claim_id: Unique claim identifier
        amount: Payment amount
        policy_number: Associated policy number

    Returns:
        Payment processing results
    """
    # Mock payment processing
    transaction_id = f"TXN-{random.randint(10000, 99999)}"

    return {
        "success": True,
        "transaction_id": transaction_id,
        "claim_id": claim_id,
        "amount": amount,
        "policy_number": policy_number,
        "status": "completed",
        "message": f"Payment of ${amount} processed successfully"
    }


@tool
def send_notification(customer_email: str, subject: str, message: str) -> Dict[str, Any]:
    """
    Send email notification to customer.

    Args:
        customer_email: Customer's email address
        subject: Email subject
        message: Email body

    Returns:
        Notification status
    """
    # Mock email service
    return {
        "success": True,
        "recipient": customer_email,
        "subject": subject,
        "message": f"Email sent to {customer_email}"
    }


@tool
def get_available_time_slots(date: str) -> Dict[str, Any]:
    """
    Get available time slots for inspection or adjuster visit.

    Args:
        date: Date to check availability (YYYY-MM-DD)

    Returns:
        Available time slots
    """
    # Mock scheduling system
    return {
        "date": date,
        "available_slots": [
            "09:00-10:00",
            "10:00-11:00",
            "14:00-15:00",
            "15:00-16:00"
        ]
    }


@tool
def create_calendar_event(
    date: str,
    time_slot: str,
    event_type: str,
    claim_id: str
) -> Dict[str, Any]:
    """
    Create calendar event for inspection or adjuster visit.

    Args:
        date: Event date (YYYY-MM-DD)
        time_slot: Time slot (e.g., "09:00-10:00")
        event_type: Type of event (inspection, adjuster_visit, etc.)
        claim_id: Associated claim ID

    Returns:
        Event creation status
    """
    event_id = f"EVT-{random.randint(10000, 99999)}"

    return {
        "success": True,
        "event_id": event_id,
        "date": date,
        "time_slot": time_slot,
        "event_type": event_type,
        "claim_id": claim_id,
        "message": f"Event scheduled for {date} at {time_slot}"
    }


@tool
def send_email(recipient: str, subject: str, body: str) -> Dict[str, Any]:
    """
    Send email through email service.

    Args:
        recipient: Email recipient
        subject: Email subject
        body: Email body content

    Returns:
        Email sending status
    """
    # Mock email service
    email_id = f"EMAIL-{random.randint(10000, 99999)}"

    return {
        "success": True,
        "email_id": email_id,
        "recipient": recipient,
        "subject": subject,
        "status": "sent",
        "message": f"Email sent to {recipient}"
    }
