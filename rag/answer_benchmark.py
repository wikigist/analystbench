from rag.answer_eval import evaluate_answer
import json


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


def validate_unique_case_ids(cases):

    case_ids = []

    for case in cases:
        case_id = case["case_id"]
        case_ids.append(case_id)

    unique_ids = set(case_ids)

    if len(unique_ids) < len(case_ids):
        raise ValueError("Duplicate case identifiers detected")



def evaluate_answer_batch(cases, answers_by_case_id):

    validate_unique_case_ids(cases)

    results = []

    for case in cases:
        case_id = case["case_id"]
        answer = answers_by_case_id[case_id]
        evaluation = evaluate_answer_case(case, answer)
        results.append(evaluation)

    return results


def load_answer_cases(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        cases = json.load(file)

    return cases