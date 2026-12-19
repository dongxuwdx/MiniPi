from main import (
    EvaluationResult,
    evaluate_add,
    is_successful,
    prepare_workspace,
    summarize_evaluations,
)


def test_evaluate_add_reports_exception_and_checks_remaining_cases():
    def example_add(a, b):
        if a < 0:
            raise ValueError("Negative input failed")
        return a + b

    cases = [
        {"a": 2, "b": 3, "expected": 5},
        {"a": -2, "b": 3, "expected": 1},
        {"a": 0, "b": 7, "expected": 7},
    ]

    result = evaluate_add(example_add, cases)

    assert result["passed"] is False
    assert [case["passed"] for case in result["results"]] == [True, False, True]
    assert result["results"][1]["actual"] is None
    assert result["results"][1]["error"] == "Negative input failed"
    assert result["results"][2]["error"] is None


def test_is_successful_accepts_exhausted_budget_when_tests_pass():
    assert is_successful({"kind": "budget_exhausted"}, tests_passed=True) is True


def test_prepare_workspace_copies_fixture_without_mutating_it(tmp_path):
    fixture_path = tmp_path / "fixture"
    workspace_path = tmp_path / "workspace"
    fixture_path.mkdir()
    original_file = fixture_path / "task.py"
    original_file.write_text("return 1")

    prepare_workspace(str(fixture_path), str(workspace_path))
    (workspace_path / "task.py").write_text("return 2")

    assert (workspace_path / "task.py").read_text() == "return 2"
    assert original_file.read_text() == "return 1"


def test_summarize_evaluations_calculates_metrics_and_keeps_results():
    results = [
        EvaluationResult("add", True, 2.0, 2, 100, 0.01),
        EvaluationResult("divide", False, 4.0, 6, 300, 0.03),
    ]

    summary = summarize_evaluations(results)

    assert summary.results is results
    assert summary.success_rate == 0.5
    assert summary.average_duration_seconds == 3.0
    assert summary.average_steps == 4.0
    assert summary.average_tokens == 200.0
    assert summary.total_cost_usd == 0.04
