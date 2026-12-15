def test_configured_test_command_runs_from_project_root(tmp_path):
    from main import run_configured_tests

    project = tmp_path / "project"
    project.mkdir()
    (project / "test_example.py").write_text("def test_example():\n    assert True\n")
    config = {"test_file": "test_example.py"}

    result = run_configured_tests(project, config)

    assert result["exit_code"] == 0
    assert "1 passed" in result["stdout"]
