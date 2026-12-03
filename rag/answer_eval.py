import re


def extract_citations(answer):
    return re.findall(r"\[[^:\[\]\n]+:\d+\]", answer)

def validate_citations(answer, retrieved_records):
    valid_labels = set()

    for record in retrieved_records:
        label = f"[{record['source']}:{record['chunk_id']}]"
        valid_labels.add(label)

    citations = extract_citations(answer)

    valid_citations = []
    invalid_citations = []

    for citation in citations:
        if citation in valid_labels:
            valid_citations.append(citation)
        else:
            invalid_citations.append(citation)

    return {
        "valid_citations": valid_citations,
        "invalid_citations": invalid_citations
    }


def evaluate_citation_coverage(answer, expected_citations):
    actual = set(extract_citations(answer))
    expected = set(expected_citations)

    matched = expected.intersection(actual)
    missing = expected.difference(actual)

    if not expected:
        coverage = None
    else:
        coverage = len(matched) / len(expected)

    return {
        "matched_citations": sorted(matched),
        "missing_citations": sorted(missing),
        "citation_coverage": coverage
    }


def detect_abstention(answer):
    normalized = answer.strip().lower()
    normalized = normalized.replace("’", "'")

    return normalized.startswith("i don't know.")


def evaluate_abstention(answer, expected_abstention):
    actual_abstention = detect_abstention(answer)

    return {
        "expected_abstention": expected_abstention,
        "actual_abstention": actual_abstention,
        "abstention_correct": (
            actual_abstention == expected_abstention
        )
    }


def evaluate_claim_coverage(answer, expected_claims):
    normalized_answer = answer.lower()

    matched_claims = []
    missing_claims = []

    for claim in expected_claims:
        if claim.lower() in normalized_answer:
            matched_claims.append(claim)
        else:
            missing_claims.append(claim)

    if not expected_claims:
        coverage = None
    else:
        coverage = len(matched_claims) / len(expected_claims)

    return {
        "matched_claims": matched_claims,
        "missing_claims": missing_claims,
        "claim_coverage": coverage
    }


def evaluate_answer(
    answer,
    retrieved_records,
    expected_citations,
    expected_claims,
    expected_abstention
):
    return {
        "citation_validation": validate_citations(
            answer, retrieved_records
        ),
        "citation_coverage": evaluate_citation_coverage(
            answer, expected_citations
        ),
        "claim_coverage": evaluate_claim_coverage(
            answer, expected_claims
        ),
        "abstention": evaluate_abstention(
            answer, expected_abstention
        )
    }