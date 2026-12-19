import json

import pytest

from main import (
    EvaluationTask,
    EvaluationResult,
    EvaluationSummary,
    EvaluationSuite,
    ExperimentCondition,
    ExperimentResult,
    evaluate_add,
    evaluate_task,
    evaluate_tasks,
    evaluate_suite,
    compare_experiments,
    run_experiment,
    run_experiments,
    save_experiments,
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
                          [{"role": "user", "content": "Check the task."}],
                          "task.py")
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
        "task.py",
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
                    "task.py",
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


def test_run_experiments_preserves_condition_order(monkeypatch):
    first = ExperimentCondition("five_turns", 5)
    second = ExperimentCondition("ten_turns", 10)
    calls = []
    created_models = []

    def fake_run_experiment(condition, suite, model, cost_per_token):
        calls.append((condition, suite, model, cost_per_token))
        return condition

    def model_factory():
        model = object()
        created_models.append(model)
        return model

    monkeypatch.setattr("main.run_experiment", fake_run_experiment)

    results = run_experiments([first, second], "suite", model_factory, 0.2)

    assert results == [first, second]
    assert len(created_models) == 2
    assert [call[0] for call in calls] == [first, second]
    assert [call[2] for call in calls] == created_models
    assert [call[3] for call in calls] == [0.2, 0.2]


def test_run_experiments_rejects_nonpositive_turn_budget():
    with pytest.raises(ValueError, match="max_turns"):
        run_experiments([ExperimentCondition("invalid", 0)], "suite", lambda: "model")


def test_run_experiments_rejects_duplicate_condition_names():
    conditions = [
        ExperimentCondition("same", 5),
        ExperimentCondition("same", 10),
    ]

    with pytest.raises(ValueError, match="names"):
        run_experiments(conditions, "suite", lambda: "model")


def test_compare_experiments_returns_holdout_metrics_in_order():
    empty_results = []
    development = EvaluationSummary(empty_results, 0.5, 2.0, 3.0, 400.0, 0.04)
    holdout = EvaluationSummary(empty_results, 0.75, 1.5, 2.0, 250.0, 0.02)
    experiment = ExperimentResult(
        ExperimentCondition("five_turns", 5),
        development,
        holdout,
    )

    rows = compare_experiments([experiment])

    assert rows == [
        {
            "condition": "five_turns",
            "max_turns": 5,
            "development_success_rate": 0.5,
            "holdout_success_rate": 0.75,
            "average_steps": 2.0,
            "average_tokens": 250.0,
            "average_duration_seconds": 1.5,
            "total_cost_usd": 0.02,
        }
    ]


def test_save_experiments_writes_comparable_json(tmp_path):
    development = EvaluationSummary([], 0.5, 2.0, 3.0, 400.0, 0.04)
    holdout = EvaluationSummary([], 0.75, 1.5, 2.0, 250.0, 0.02)
    experiment = ExperimentResult(
        ExperimentCondition("five_turns", 5),
        development,
        holdout,
    )
    output_path = tmp_path / "experiment.json"

    save_experiments([experiment], str(output_path))

    saved = json.loads(output_path.read_text())
    assert saved[0]["condition"] == "five_turns"
    assert saved[0]["holdout_success_rate"] == 0.75


def test_turn_budget_experiment_distinguishes_five_and_ten_turns(tmp_path):
    fixture_path = tmp_path / "fixture"
    fixture_path.mkdir()
    (fixture_path / "task.py").write_text("value = 1\n")
    (fixture_path / "test_task.py").write_text(
        "from task import value\n\n"
        "def test_value_is_fixed():\n"
        "    assert value == 2\n"
    )

    class DelayedFixModel:
        def __init__(self):
            self.calls = 0

        def complete(self, messages):
            self.calls += 1
            if self.calls < 6:
                return {
                    "id": f"tool-{self.calls}",
                    "choices": [{
                        "message": {
                            "role": "assistant",
                            "content": None,
                            "tool_calls": [{
                                "id": f"call-{self.calls}",
                                "type": "function",
                                "function": {
                                    "name": "run_tests",
                                    "arguments": "{}",
                                },
                            }],
                        }
                    }],
                }

            if self.calls == 6:
                target_path = next(
                    message["content"].split("Target file: ", 1)[1]
                    for message in messages
                    if message.get("content", "").startswith("Target file: ")
                )
                return {
                    "id": "write",
                    "choices": [{
                        "message": {
                            "role": "assistant",
                            "content": None,
                            "tool_calls": [{
                                "id": "call-write",
                                "type": "function",
                                "function": {
                                    "name": "write_file",
                                    "arguments": json.dumps({
                                        "path": target_path,
                                        "content": "value = 2\n",
                                        "overwrite": True,
                                    }),
                                },
                            }],
                        }
                    }],
                }

            return {
                "id": "done",
                "choices": [{
                    "message": {
                        "role": "assistant",
                        "content": "Fixed.",
                    }
                }],
            }

    task = EvaluationTask(
        "delayed-fix",
        str(fixture_path),
        "test_task.py",
        [{"role": "user", "content": "Fix the task."}],
        "task.py",
    )

    short_result = evaluate_task(task, DelayedFixModel(), max_turns=5)
    long_result = evaluate_task(task, DelayedFixModel(), max_turns=10)

    assert short_result.success is False
    assert long_result.success is True
    assert short_result.steps == 5
    assert long_result.steps == 7
