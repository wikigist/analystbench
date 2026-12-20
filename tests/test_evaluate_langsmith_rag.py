from evaluate_langsmith_rag import semantic_claim_coverage
from unittest.mock import patch


def test_semantic_claim_coverage_empty_claims():
    result = semantic_claim_coverage(
        {"answer": "I don't know."},
        {"expected_claims": []}
    )

    assert result["key"]  == "semantic_claim_coverage"
    assert result["score"]is None


def test_semantic_claim_coverage_partial_match():
    with patch(
        "rag.llm_judge.evaluate_semantic_claim",
        side_effect=[1, 0]
    ):
        result = semantic_claim_coverage(
            {"answer": "Customers have thirty days to request a refund."},
            {
                "expected_claims": [
                    "Refunds within 30 days.",
                    "A valid receipt is required."
                ]
            }
        )

    assert result["key"] == "semantic_claim_coverage"
    assert result["score"] == 0.5


def test_semantic_claim_coverage_no_match():
    with patch(
        "rag.llm_judge.evaluate_semantic_claim",
        side_effect=[0, 0]
    ):
        result = semantic_claim_coverage(
            {"answer": "International delivery takes five days."},
            {
                "expected_claims": [
                    "Refunds within 30 days.",
                    "A valid receipt is required."
                ]
            }
        )

    assert result["key"] == "semantic_claim_coverage"
    assert result["score"] == 0.0


def test_semantic_claim_coverage_full_match():
    with patch(
        "rag.llm_judge.evaluate_semantic_claim",
        side_effect=[1, 1]
    ):
        result = semantic_claim_coverage(
            {"answer": "Customers have thirty days to request a refund and must provide a valid receipt."},
            {
                "expected_claims": [
                    "Refunds within 30 days.",
                    "A valid receipt is required."
                ]
            }
        )

    assert result["key"] == "semantic_claim_coverage"
    assert result["score"] == 1.0