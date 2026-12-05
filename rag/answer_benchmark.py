from rag.answer_eval import evaluate_answer


def evaluate_answer_case(case, answer):
    evaluation = evaluate_answer(
        answer,
        case["records"],
        case["expected_citations"],
        case["expected_claims"],
        case["should_abstain"]
    )

    return {
        "case_id": case["case_id"],
        "question": case["question"],
        "answer": answer,
        "evaluation": evaluation
    }