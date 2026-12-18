from main import evaluate_add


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
