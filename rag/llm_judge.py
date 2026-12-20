from rag.generation import generate_text

def build_judge_prompt(answer, expected_claim):
    prompt = f"""
You are an AI evaluation judge.

Generated answer:
{answer}

Expected claim:
{expected_claim}

Return 1 if the answer supports the expected claim.
Return 0 if the answer contradicts or omits it.

Accept equivalent wording.
Return only 1 or 0.
"""

    return prompt


def evaluate_semantic_claim(answer, expected_claim):
    prompt = build_judge_prompt(answer, expected_claim)

    response = generate_text(prompt)

    if response not in ("0", "1"):
        raise ValueError("Invalid judge response")

    return int(response)


def evaluate_semantic_coverage(answer, expected_claims):
    matched_claims = []
    missing_claims = []

    for claim in expected_claims:
        score = evaluate_semantic_claim(answer, claim)

        if score == 1:
            matched_claims.append(claim)

        else:
            missing_claims.append(claim)


    total_claims = len(expected_claims)
    if total_claims == 0:
        coverage = None
    else:
        coverage = len(matched_claims) / total_claims

    return {
        "matched_claims": matched_claims,
        "missing_claims": missing_claims,
        "semantic_claim_coverage": coverage
    }