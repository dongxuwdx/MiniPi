import sys


def test_configured_test_command_runs_from_project_root(tmp_path):
    from main import run_configured_tests

    project = tmp_path / "project"
    project.mkdir()
    config = {
        "command": [sys.executable, "-c", "import os; print(os.getcwd())"],
    }

    result = run_configured_tests(project, config)

    assert result["exit_code"] == 0
    assert result["working_directory"] == str(project.resolve())
    assert result["stdout"].strip() == str(project.resolve())
