import pytest

from main import (
    EvaluationTask,
    EvaluationResult,
    EvaluationSuite,
    ExperimentCondition,
    ExperimentResult,
    evaluate_add,
    evaluate_task,
    evaluate_tasks,
    evaluate_suite,
    run_experiment,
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


def test_evaluate_task_runs_agent_and_independent_tests(tmp_path):
    fixture_path = tmp_path / "fixture"
    fixture_path.mkdir()
    (fixture_path / "task.py").write_text("value = 1\n")
    (fixture_path / "test_task.py").write_text(
        "from task import value\n\n"
        "def test_value_is_correct():\n"
        "    assert value == 1\n"
    )

    class TextModel:
        def complete(self, messages):
            return {
                "id": "evaluation-response",
                "choices": [{"message": {"role": "assistant", "content": "Task complete"}}],
            }

    task = EvaluationTask("task", str(fixture_path), "test_task.py",
                          [{"role": "user", "content": "Check the task."}])
    result = evaluate_task(task, TextModel())

    assert result.task_id == "task"
    assert result.success is True
    assert result.steps == 1
    assert result.total_tokens == 0
    assert result.cost_usd == 0.0
    assert result.duration_seconds >= 0


def test_evaluate_task_records_agent_failure_when_independent_tests_fail(tmp_path):
    fixture_path = tmp_path / "fixture"
    fixture_path.mkdir()
    (fixture_path / "task.py").write_text("value = 1\n")
    (fixture_path / "test_task.py").write_text(
        "from task import value\n\n"
        "def test_value_is_wrong():\n"
        "    assert value == 2\n"
    )

    class TextModel:
        def complete(self, messages):
            return {
                "id": "failure-response",
                "choices": [{"message": {"role": "assistant", "content": "Done"}}],
                "usage": {"total_tokens": 17},
            }

    task = EvaluationTask(
        "failing-task",
        str(fixture_path),
        "test_task.py",
        [{"role": "user", "content": "Check the task."}],
    )

    result = evaluate_task(task, TextModel(), cost_per_token=0.01)

    assert result.success is False
    assert result.steps == 1
    assert result.total_tokens == 17
    assert result.cost_usd == 0.17


def test_evaluate_tasks_returns_summary_for_each_task(tmp_path):
    class TextModel:
        def complete(self, messages):
            return {
                "id": "batch-response",
                "choices": [{"message": {"role": "assistant", "content": "Done"}}],
            }

    tasks = []
    for task_id in ("first", "second"):
        fixture_path = tmp_path / task_id
        fixture_path.mkdir()
        (fixture_path / "task.py").write_text("value = 1\n")
        (fixture_path / "test_task.py").write_text(
            "from task import value\n\n"
            "def test_value():\n"
            "    assert value == 1\n"
        )
        tasks.append(
            EvaluationTask(
                task_id,
                str(fixture_path),
                "test_task.py",
                [{"role": "user", "content": "Check the task."}],
            )
        )

    summary = evaluate_tasks(tasks, TextModel())

    assert [result.task_id for result in summary.results] == ["first", "second"]
    assert summary.success_rate == 1.0


def test_evaluate_suite_keeps_development_and_holdout_separate(monkeypatch):
    development_task = object()
    holdout_task = object()
    calls = []

    def fake_evaluate_tasks(tasks, model, cost_per_token, max_turns):
        calls.append((tasks, model, cost_per_token, max_turns))
        return tasks

    monkeypatch.setattr("main.evaluate_tasks", fake_evaluate_tasks)
    suite = EvaluationSuite([development_task], [holdout_task])

    summaries = evaluate_suite(suite, "model", cost_per_token=0.2, max_turns=4)

    assert summaries == {
        "development": [development_task],
        "holdout": [holdout_task],
    }
    assert calls == [
        ([development_task], "model", 0.2, 4),
        ([holdout_task], "model", 0.2, 4),
    ]


def test_evaluate_suite_rejects_empty_holdout_tasks():
    suite = EvaluationSuite([object()], [])

    with pytest.raises(ValueError, match="Holdout task set cannot be empty"):
        evaluate_suite(suite, "model")


def test_run_experiment_uses_condition_max_turns(monkeypatch):
    condition = ExperimentCondition("five_turns", 5)
    suite = object()
    development = object()
    holdout = object()
    calls = []

    def fake_evaluate_suite(suite_arg, model, cost_per_token, max_turns):
        calls.append((suite_arg, model, cost_per_token, max_turns))
        return {"development": development, "holdout": holdout}

    monkeypatch.setattr("main.evaluate_suite", fake_evaluate_suite)

    result = run_experiment(condition, suite, "model", cost_per_token=0.2)

    assert result == ExperimentResult(condition, development, holdout)
    assert calls == [(suite, "model", 0.2, 5)]
