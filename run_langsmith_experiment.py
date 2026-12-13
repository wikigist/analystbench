from dotenv import load_dotenv
from langsmith import Client

from rag.answer_benchmark import load_answer_cases


DATASET_NAME = "AnalystBench RAG v1"


def main():
    load_dotenv()
    client = Client()

    cases = load_answer_cases(
        "benchmarks/rag_answer_cases.json"
    )

    if client.has_dataset(dataset_name=DATASET_NAME):
        print("Dataset already exists.")
        return

    dataset = client.create_dataset(
        dataset_name=DATASET_NAME,
        description="Evidence-grounded RAG answer evaluation"
    )

    examples = []

    for case in cases:
        example = {
            "inputs": {
                "case_id": case["case_id"],
                "question": case["question"],
                "records": case["records"]
            },
            "outputs": {
                "expected_claims": case["expected_claims"],
                "expected_citations": case["expected_citations"],
                "should_abstain": case["should_abstain"]
            }
        }

        examples.append(example)

    client.create_examples(
        dataset_id=dataset.id,
        examples=examples
    )

    print(f"Uploaded {len(examples)} examples.")


if __name__ == "__main__":
    main()