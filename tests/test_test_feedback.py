import sys


def test_configured_test_command_runs_from_copy_root(tmp_path):
    from main import run_configured_tests

    copy = tmp_path / "copy"
    copy.mkdir()
    config = {
        "command": [sys.executable, "-c", "import os; print(os.getcwd())"],
        "working_directory": ".",
    }

    result = run_configured_tests(copy, config)

    assert result["exit_code"] == 0
    assert result["working_directory"] == str(copy.resolve())
    assert result["stdout"].strip() == str(copy.resolve())
