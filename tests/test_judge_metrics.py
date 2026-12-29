from rag.judge_metrics import calculate_judge_metrics
import pytest


def test_calculate_judge_metrics():
    evaluation = {
        "correct_passes": 18,
        "correct_fails": 6,
        "false_passes": 4,
        "false_fails": 2
    }

    result = calculate_judge_metrics(evaluation)

    assert result["total_cases"] == 30
    assert result["accuracy"] == 0.8
    assert result["false_pass_rate"] == 0.4
    assert result["false_fail_rate"] == 0.1


def test_calculate_judge_metrics_perfect_accuracy():
    evaluation = {
        "correct_passes": 12,
        "correct_fails": 8,
        "false_passes": 0,
        "false_fails": 0
        }

    result = calculate_judge_metrics(evaluation)

    assert result["total_cases"] == 20
    assert result["accuracy"] == 1.0
    assert result["false_pass_rate"] == 0.0
    assert result["false_fail_rate"] == 0.0


def test_calculate_judge_metrics_empty():
    evaluation = {
        "correct_passes": 0,
        "correct_fails": 0,
        "false_passes": 0,
        "false_fails": 0
        }

    result = calculate_judge_metrics(evaluation)

    assert result["total_cases"] == 0
    assert result["accuracy"] is None
    assert result["false_pass_rate"] is None
    assert result["false_fail_rate"] is None


def test_calculate_judge_metrics_all_pass():
    evaluation = {
        "correct_passes": 8,
        "correct_fails": 0,
        "false_passes": 0,
        "false_fails": 2
        }

    result = calculate_judge_metrics(evaluation)

    assert result["total_cases"] == 10
    assert result["accuracy"] == 0.8
    assert result["false_pass_rate"] is None
    assert result["false_fail_rate"] == 0.2


def test_calculate_judge_metrics_all_fail():
    evaluation = {
        "correct_passes": 0,
        "correct_fails": 15,
        "false_passes": 5,
        "false_fails": 0
        }

    result = calculate_judge_metrics(evaluation)

    assert result["total_cases"] == 20
    assert result["accuracy"] == 0.75
    assert result["false_pass_rate"] == 0.25
    assert result["false_fail_rate"] is None


def test_calculate_judge_metrics_negative_count():
    evaluation = {
        "correct_passes": 8,
        "correct_fails": 6,
        "false_passes": -3,
        "false_fails": 2
    }

    with pytest.raises(ValueError):
        calculate_judge_metrics(evaluation)


def test_calculate_judge_metrics_non_integer_count():
    evaluation = {
        "correct_passes": 8,
        "correct_fails": 6,
        "false_passes": 2.5,
        "false_fails": 2
    }

    with pytest.raises(TypeError):
        calculate_judge_metrics(evaluation)


def test_calculate_judge_metrics_rejects_boolean_value():
    evaluation = {
        "correct_passes": 8,
        "correct_fails": 6,
        "false_passes": 3,
        "false_fails": True
    }

    with pytest.raises(TypeError):
        calculate_judge_metrics(evaluation)