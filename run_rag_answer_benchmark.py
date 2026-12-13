import json
from langsmith import traceable
from dotenv import load_dotenv

from rag.answer_benchmark import (
    load_answer_cases,
    evaluate_answer_batch,
)
from rag.semantic_search import index_records
from rag.pipeline import answer_from_index
from rag.generation import generate_text

@traceable(name="Generate Benchmark Answer")
def generate_case_answer(case):
    indexed_records = index_records(case["records"])

    answer = answer_from_index(
        case["question"],
        indexed_records,
        generate_text,
        k=2
    )

    return answer

@traceable(name="RAG Answer Benchmark")
def main():
    cases = load_answer_cases(
        "benchmarks/rag_answer_cases.json"
    )

    answers = {}

    for case in cases:
        indexed_records = index_records(case["records"])

        answer = answer_from_index(
            case["question"],
            indexed_records,
            generate_text,
            k=2
        )

        answers[case["case_id"]] = answer

    results = evaluate_answer_batch(cases, answers)

    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    load_dotenv()
    main()