from rag.answer_benchmark import evaluate_answer_case


def test_evaluate_answer_case_supported():
    case = {
        "case_id": "answer_001",
        "question": "What is the refund period?",
        "records": [
            {
                "source": "refund_policy.txt",
                "chunk_id": 0,
                "text": "Refunds within 30 days."
            }
        ],
        "expected_citations": ["[refund_policy.txt:0]"],
        "expected_claims": ["30 days"],
        "should_abstain": False
    }

    answer = "Refunds within 30 days [refund_policy.txt:0]."

    result = evaluate_answer_case(case, answer)

    assert result["case_id"] == "answer_001"

    assert result["question"] == "What is the refund period?"

    assert result["answer"] == "Refunds within 30 days [refund_policy.txt:0]."

    assert result["evaluation"]["claim_coverage"]["claim_coverage"] == 1.0

    assert result["evaluation"]["abstention"]["abstention_correct"] is True