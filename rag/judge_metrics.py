def calculate_judge_metrics(evaluation):

    correct_passes = validate_evaluation_count(
        evaluation["correct_passes"]
    )
    correct_fails = validate_evaluation_count(
        evaluation["correct_fails"]
        )
    false_passes = validate_evaluation_count(
        evaluation["false_passes"])

    false_fails = validate_evaluation_count(
        evaluation["false_fails"])

    total_cases = correct_passes + correct_fails + false_passes + false_fails
    actual_failures = false_passes + correct_fails
    actual_passes = false_fails + correct_passes

    accuracy = (
        (correct_passes + correct_fails) / total_cases
        if total_cases > 0
        else None
        )

    false_pass_rate = (
        false_passes / actual_failures
        if actual_failures > 0
        else None
        )

    false_fail_rate = (
        false_fails / actual_passes
        if actual_passes > 0
        else None
        )

    return {
        "total_cases": total_cases,
        "accuracy": accuracy,
        "false_pass_rate": false_pass_rate,
        "false_fail_rate": false_fail_rate,
        }


def validate_evaluation_count(count):
    if type(count) != int:
        raise TypeError("Evaluation count must be an integer")

    if count < 0:
        raise ValueError("Evaluation count cannot be negative")

    return count
