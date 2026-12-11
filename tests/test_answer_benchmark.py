from rag.answer_benchmark import evaluate_answer_case
from rag.answer_benchmark import evaluate_answer_batch
import pytest
from rag.answer_benchmark import load_answer_cases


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


def test_evaluate_answer_case_abstention():
    case = {
        "case_id": "answer_003",
        "question": "What is the refund period?",
        "records": [],
        "expected_citations": [],
        "expected_claims": [],
        "should_abstain": True
    }

    answer = "I don't know."

    result = evaluate_answer_case(case, answer)

    assert result["case_id"] == "answer_003"

    assert result["answer"] == "I don't know."

    assert result["evaluation"]["citation_coverage"]["citation_coverage"] is None

    assert result["evaluation"]["claim_coverage"]["claim_coverage"] is None

    assert result["evaluation"]["abstention"]["abstention_correct"] is True


def test_evaluate_answer_batch_multiple_cases():
    cases = [
        {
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
        },
        {
            "case_id": "answer_003",
            "question": "What is the refund period?",
            "records": [],
            "expected_citations": [],
            "expected_claims": [],
            "should_abstain": True
        }
    ]

    answers_by_case_id = {
        "answer_003": "I don't know.",
        "answer_001": "Refunds within 30 days [refund_policy.txt:0]."
    }

    results = evaluate_answer_batch(
        cases, answers_by_case_id
    )

    assert len(results) == 2

    assert results[0]["case_id"] == "answer_001"

    assert results[1]["case_id"] == "answer_003"

    assert results[0]["answer"] == "Refunds within 30 days [refund_policy.txt:0]."

    assert results[1]["evaluation"]["abstention"]["abstention_correct"] is True


def test_evaluate_answer_batch_empty():
    cases = []

    answers_by_case_id = {}

    results = evaluate_answer_batch(
        cases, answers_by_case_id
    )

    assert results == []


def test_evaluate_answer_batch_missing_answer():
        cases = [{
        "case_id": "answer_001",
        "question": "What is the refund period?",
        "records": [],
        "expected_citations": [],
        "expected_claims": [],
        "should_abstain": True
        }]

        answers_by_case_id = {}

        with pytest.raises(KeyError, match="answer_001"):
             evaluate_answer_batch(cases, answers_by_case_id)


def test_evaluate_answer_batch_duplicate_ids():

         cases = [
        {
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
        },
        {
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
            }]

         answers_by_case_id = {}

         with pytest.raises(
              ValueError,
              match="Duplicate case identifiers detected"
              ):
              evaluate_answer_batch(cases, answers_by_case_id)


def test_evaluate_batch_from_json():
    cases = load_answer_cases(
        "benchmarks/rag_answer_cases.json"
    )

    answers = {
        "answer_001": (
            "Refunds within 30 days. "
            "[refund_policy.txt:0] "
            "A valid receipt is required. "
            "[refund_policy.txt:1]"
        ),
        "answer_002": "I don't know.",
        "answer_003": "I don't know."
    }

    results = evaluate_answer_batch(cases, answers)

    assert len(results) == 3
    assert results[0]["case_id"] == "answer_001"
    assert results[2]["case_id"] == "answer_003"