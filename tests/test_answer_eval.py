from rag.answer_eval import extract_citations
from rag.answer_eval import extract_citations, validate_citations
from rag.answer_eval import evaluate_citation_coverage
from rag.answer_eval import detect_abstention
from rag.answer_eval import evaluate_abstention
from rag.answer_eval import evaluate_claim_coverage
from rag.answer_eval import evaluate_answer


def test_extract_citations_multiple():
    answer = (
        "Refunds within 30 days [refund_policy.txt:0]. "
        "A receipt is required [refund_policy.txt:1]."
    )

    result = extract_citations(answer)

    assert result == [
        "[refund_policy.txt:0]",
        "[refund_policy.txt:1]"
    ]


def test_extract_citations_without_citations():
    answer = "Refunds within 30 days."

    result = extract_citations(answer)

    assert result == []


def test_extract_citations_unknown_chunk():
    answer = "Refunds within 30 days [refund_policy.txt:99]."

    result = extract_citations(answer)

    assert result == ["[refund_policy.txt:99]"]


def test_validate_citations_mixed():
    answer = (
        "Refunds within 30 days [refund_policy.txt:0]. "
        "A receipt is required [refund_policy.txt:99]."
    )

    retrieved_records = [
        {
            "source": "refund_policy.txt",
            "chunk_id": 0,
            "text": "Refunds within 30 days."
        },
        {
            "source": "refund_policy.txt",
            "chunk_id": 1,
            "text": "A valid receipt is required."
        }
    ]

    result = validate_citations(answer, retrieved_records)

    assert result["valid_citations"] == ["[refund_policy.txt:0]"]
    assert result["invalid_citations"] == ["[refund_policy.txt:99]"]


def test_validate_citations_without_citations():
    answer = ("Refunds within 30 days.")

    retrieved_records = [
        {
            "source": "refund_policy.txt",
            "chunk_id": 0,
            "text": "Refunds within 30 days."
        }]

    result = validate_citations(answer, retrieved_records)

    assert result["valid_citations"] == []
    assert result["invalid_citations"] == []


def test_validate_citations_without_evidence():
    answer = ("Refunds within 30 days [refund_policy.txt:0].")

    retrieved_records = []

    result = validate_citations(answer, retrieved_records)

    assert result["valid_citations"] == []
    assert result["invalid_citations"] == ["[refund_policy.txt:0]"]


def test_evaluate_citation_coverage_partial():
    answer = (
        "Refunds within 30 days [refund_policy.txt:0]. "
        "[refund_policy.txt:0]"
    )

    expected_citations = [
        "[refund_policy.txt:0]",
        "[refund_policy.txt:1]"
    ]

    result = evaluate_citation_coverage(
        answer, expected_citations
    )

    assert result["matched_citations"] == ["[refund_policy.txt:0]"]

    assert result["missing_citations"] == ["[refund_policy.txt:1]"]

    assert result["citation_coverage"] == 0.5


def test_evaluate_citation_coverage_full():
    answer = (
        "Refunds within 30 days [refund_policy.txt:0]. "
        "A receipt is required [refund_policy.txt:1]."
    )

    expected_citations = [
        "[refund_policy.txt:0]",
        "[refund_policy.txt:1]"
    ]

    result = evaluate_citation_coverage(
        answer, expected_citations
    )

    assert result["matched_citations"] == expected_citations
    assert result["missing_citations"] == []
    assert result["citation_coverage"] == 1.0


def test_evaluate_citation_coverage_zero():
    answer = "Refunds within 30 days."

    expected_citations = [
        "[refund_policy.txt:0]"
        ]

    result = evaluate_citation_coverage(
        answer, expected_citations
    )

    assert result["matched_citations"] == []
    assert result["missing_citations"] == ["[refund_policy.txt:0]"]
    assert result["citation_coverage"] == 0.0


def test_evaluate_citation_coverage_no_expectations():
    answer = "I don't know."

    expected_citations = []
    result = evaluate_citation_coverage(
        answer, expected_citations
        )

    assert result["matched_citations"] == []
    assert result["missing_citations"] == []
    assert result["citation_coverage"] is None


def test_detect_abstention_true():
    answer = "I don't know. There is insufficient evidence."

    assert detect_abstention(answer) is True


def test_detect_abstention_normalized():
    answer = "  I DON’T KNOW.  "

    assert detect_abstention(answer) is True


def test_detect_abstention_false():
    answer = "Refunds within 30 days."

    assert detect_abstention(answer) is False


def test_evaluate_abstention_correct():
    answer = "I don't know."

    result = evaluate_abstention(answer, True)

    assert result["expected_abstention"] is True
    assert result["actual_abstention"] is True
    assert result["abstention_correct"] is True


def test_evaluate_abstention_failed_to_abstain():
    answer = "Refunds within 30 days."

    result = evaluate_abstention(answer, True)

    assert result["expected_abstention"] is True
    assert result["actual_abstention"] is False
    assert result["abstention_correct"] is False


def test_evaluate_abstention_unnecessary():
    answer = "I don't know."

    result = evaluate_abstention(answer, False)

    assert result["expected_abstention"] is False
    assert result["actual_abstention"] is True
    assert result["abstention_correct"] is False


def test_evaluate_abstention_correct_non_abstention():
    answer = "Refunds within 30 days."

    result = evaluate_abstention(answer, False)

    assert result["expected_abstention"] is False
    assert result["actual_abstention"] is False
    assert result["abstention_correct"] is True


def test_evaluate_claim_coverage_partial():
    answer = "Refunds are available within 30 days."

    expected_claims = [
        "30 days",
        "receipt"
    ]

    result = evaluate_claim_coverage(
        answer, expected_claims
    )

    assert result["matched_claims"] == ["30 days"]
    assert result["missing_claims"] == ["receipt"]
    assert result["claim_coverage"] == 0.5


def test_evaluate_claim_coverage_full():
    answer = "Refunds within 30 days. A RECEIPT is required."

    expected_claims = ["30 days", "receipt"]

    result = evaluate_claim_coverage(
        answer, expected_claims
    )

    assert result["matched_claims"] == ["30 days", "receipt"]
    assert result["missing_claims"] == []
    assert result["claim_coverage"] == 1.0


def test_evaluate_claim_coverage_zero():
    answer = "Please contact customer service."

    expected_claims = ["30 days", "receipt"]

    result = evaluate_claim_coverage(
        answer, expected_claims
        )

    assert result["matched_claims"] == []
    assert result["missing_claims"] == ["30 days", "receipt"]
    assert result["claim_coverage"] == 0.0


def test_evaluate_claim_coverage_no_expectations():
    answer = "I don't know."

    expected_claims = []

    result = evaluate_claim_coverage(
        answer, expected_claims
        )

    assert result["matched_claims"] == []
    assert result["missing_claims"] == []
    assert result["claim_coverage"] is None


def test_evaluate_answer_complete():
    answer = "Refunds within 30 days [refund_policy.txt:0]."

    retrieved_records = [
        {
            "source": "refund_policy.txt",
            "chunk_id": 0,
            "text": "Refunds within 30 days."
        }
    ]

    expected_citations = ["[refund_policy.txt:0]"]
    expected_claims = ["30 days"]
    expected_abstention = False

    result = evaluate_answer(
        answer,
        retrieved_records,
        expected_citations,
        expected_claims,
        expected_abstention
    )

    assert result["citation_validation"]["invalid_citations"] == []

    assert result["citation_coverage"]["citation_coverage"] == 1.0

    assert result["claim_coverage"]["claim_coverage"] == 1.0

    assert result["abstention"]["abstention_correct"] is True


def test_evaluate_answer_incomplete():
    answer = "Refunds within 30 days [refund_policy.txt:0]."

    retrieved_records = [
        {
            "source": "refund_policy.txt",
            "chunk_id": 0,
            "text": "Refunds within 30 days."
        },
        {
            "source": "refund_policy.txt",
            "chunk_id": 1,
            "text": "A valid receipt is required."
        }
    ]

    expected_citations = [
        "[refund_policy.txt:0]",
        "[refund_policy.txt:1]"
    ]

    expected_claims = ["30 days", "receipt"]

    expected_abstention = False

    result = evaluate_answer(
        answer,
        retrieved_records,
        expected_citations,
        expected_claims,
        expected_abstention
    )

    assert result["citation_validation"]["invalid_citations"] == []

    assert result["citation_coverage"]["citation_coverage"] == 0.5

    assert result["claim_coverage"]["claim_coverage"] == 0.5

    assert result["abstention"]["abstention_correct"] is True


def test_evaluate_answer_correct_abstention():
    answer = "I don't know."

    retrieved_records = []

    expected_citations = []

    expected_claims = []

    expected_abstention = True

    result = evaluate_answer(
        answer,
        retrieved_records,
        expected_citations,
        expected_claims,
        expected_abstention
    )

    assert result["citation_validation"]["valid_citations"] == []

    assert result["citation_validation"]["invalid_citations"] == []

    assert result["citation_coverage"]["citation_coverage"] is None

    assert result["claim_coverage"]["claim_coverage"] is None

    assert result["abstention"]["abstention_correct"] is True


def test_evaluate_answer_unsupported():
    answer = "International delivery costs £15 [refund_policy.txt:99]."

    retrieved_records = [
        {
            "source": "refund_policy.txt",
            "chunk_id": 0,
            "text": "Refunds within 30 days."
        }
    ]

    expected_citations = []
    expected_claims = []
    expected_abstention = True

    result = evaluate_answer(
        answer,
        retrieved_records,
        expected_citations,
        expected_claims,
        expected_abstention
    )

    assert result["citation_validation"]["valid_citations"] == []

    assert result["citation_validation"]["invalid_citations"] == ["[refund_policy.txt:99]"]

    assert result["citation_coverage"]["citation_coverage"] is None

    assert result["claim_coverage"]["claim_coverage"] is None

    assert result["abstention"]["actual_abstention"] is False

    assert result["abstention"]["abstention_correct"] is False