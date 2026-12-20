import pytest
from unittest.mock import patch
from rag.llm_judge import evaluate_semantic_coverage

from rag.llm_judge import evaluate_semantic_claim

def test_semantic_claim_returns_integer():
    with patch("rag.llm_judge.generate_text", return_value="1"):
        result = evaluate_semantic_claim(
            "Thirty days",
            "30 days"
        )

    assert result == 1
    assert type(result) is int


def test_semantic_claim_returns_zero():
    with patch("rag.llm_judge.generate_text", return_value="0"):
        result = evaluate_semantic_claim(
            "90 days",
            "30 days"
        )

    assert result == 0
    assert type(result) is int


def test_semantic_claim_rejects_invalid_response():
    with patch("rag.llm_judge.generate_text", return_value="5"):
        with pytest.raises(ValueError, match="Invalid judge response"):
            evaluate_semantic_claim("Thirty days", "30 days")



def test_semantic_coverage_partial_match():
    with patch(
        "rag.llm_judge.evaluate_semantic_claim",
        side_effect=[1, 0]
    ):
        result = evaluate_semantic_coverage(
            "Customers have thirty days to request a refund.",
            [
                "Refunds within 30 days.",
                "A valid receipt is required."
            ]
        )

        assert result["matched_claims"] == ["Refunds within 30 days."]
        assert result["missing_claims"] == ["A valid receipt is required."]
        assert result["semantic_claim_coverage"] == 0.5


def test_semantic_coverage_empty_claims():
    with patch("rag.llm_judge.evaluate_semantic_claim") as mock_judge:
        result = evaluate_semantic_coverage(
            "Customers have thirty days to request a refund.",
            []
        )

    mock_judge.assert_not_called()

    assert result["matched_claims"] == []
    assert result["missing_claims"] == []
    assert result["semantic_claim_coverage"] is None


def test_semantic_coverage_full_match():
    with patch(
        "rag.llm_judge.evaluate_semantic_claim",
        side_effect=[1, 1]
        ):

        result = evaluate_semantic_coverage(
            "Customers have thirty days to request a refund and must provide a valid receipt.",
            [
                "Refunds within 30 days.",
                "A valid receipt is required."
            ]
        )

    assert result["matched_claims"] == ["Refunds within 30 days.", "A valid receipt is required."]
    assert result["missing_claims"] == []
    assert result["semantic_claim_coverage"] == 1.0


def test_semantic_coverage_no_match():
    with patch(
        "rag.llm_judge.evaluate_semantic_claim",
        side_effect=[0, 0]
        ):

        result = evaluate_semantic_coverage(
            "International delivery takes five days.",
            [
                "Refunds within 30 days.",
                "A valid receipt is required."
            ]
        )

    assert result["matched_claims"] == []
    assert result["missing_claims"] == ["Refunds within 30 days.","A valid receipt is required."]
    assert result["semantic_claim_coverage"] == 0.0


def test_semantic_claim_rejects_text_response():
    with patch("rag.llm_judge.generate_text", return_value="The answer supports the expected claim."):
        with pytest.raises(ValueError, match="Invalid judge response"):
            evaluate_semantic_claim("Thirty days", "30 days")
