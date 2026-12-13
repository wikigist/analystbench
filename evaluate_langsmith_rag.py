from dotenv import load_dotenv
from langsmith import Client

from rag.answer_eval import evaluate_abstention
from run_rag_answer_benchmark import generate_case_answer
from run_langsmith_experiment import DATASET_NAME


def target(inputs):
    answer = generate_case_answer(inputs)

    return {"answer": answer}


def abstention_accuracy(outputs, reference_outputs):
    result = evaluate_abstention(
        outputs["answer"],
        reference_outputs["should_abstain"]
    )

    return result["abstention_correct"]


if __name__ == "__main__":
    load_dotenv()
    client = Client()

    client.evaluate(
        target,
        data=DATASET_NAME,
        evaluators=[abstention_accuracy],
        experiment_prefix="analystbench-rag-baseline",
        max_concurrency=1
    )