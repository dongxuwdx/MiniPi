from main import (
    dispatch_tool,
    edit_file,
    list_directory,
    read_file,
    search_content,
    write_file,
)


def test_read_file_succeeds_inside_authorized_root(tmp_path):
    target = tmp_path / "note.txt"
    target.write_text("Practice note.\n", encoding="utf-8")

    result = read_file(str(target), [str(tmp_path)])

    assert result["ok"]
    assert result["content"] == "Practice note.\n"


def test_read_file_rejects_path_outside_authorized_root(tmp_path):
    allowed = tmp_path / "allowed"
    denied = tmp_path / "denied"
    allowed.mkdir()
    denied.mkdir()
    target = denied / "note.txt"
    target.write_text("private", encoding="utf-8")

    result = read_file(str(target), [str(allowed)])

    assert not result["ok"]
    assert result["error"]["code"] == "unauthorized"


def test_read_file_reports_missing_file_and_directory(tmp_path):
    missing = read_file(str(tmp_path / "missing.txt"), [str(tmp_path)])
    directory = read_file(str(tmp_path), [str(tmp_path)])

    assert missing["error"]["code"] == "not_found"
    assert directory["error"]["code"] == "is_directory"


def test_list_directory_returns_entries_and_rejects_file(tmp_path):
    (tmp_path / "note.txt").write_text("hello", encoding="utf-8")

    listed = list_directory(str(tmp_path), [str(tmp_path)])
    rejected = list_directory(str(tmp_path / "note.txt"), [str(tmp_path)])

    assert listed["ok"]
    assert "note.txt" in listed["contents"]
    assert rejected["error"]["code"] == "not_directory"


def test_search_content_finds_lines_in_files_recursively(tmp_path):
    nested = tmp_path / "nested"
    nested.mkdir()
    (tmp_path / "one.txt").write_text("alpha\nbeta\n", encoding="utf-8")
    (nested / "two.txt").write_text("beta again\n", encoding="utf-8")

    result = search_content(str(tmp_path), "beta", [str(tmp_path)])

    assert result["ok"]
    assert len(result["matches"]) == 2
    assert [match["line"] for match in result["matches"]] == [2, 1]


def test_edit_file_requires_exactly_one_match(tmp_path):
    target = tmp_path / "note.txt"
    target.write_text("alpha beta alpha", encoding="utf-8")

    ambiguous = edit_file(str(target), "alpha", "ALPHA", [str(tmp_path)])
    edited = edit_file(str(target), "beta", "BETA", [str(tmp_path)])

    assert ambiguous["error"]["code"] == "ambiguous_match"
    assert edited["ok"]
    assert target.read_text(encoding="utf-8") == "alpha BETA alpha"


def test_write_file_protects_existing_file_until_overwrite_requested(tmp_path):
    target = tmp_path / "note.txt"
    target.write_text("original", encoding="utf-8")

    protected = write_file(str(target), "replacement", [str(tmp_path)])
    overwritten = write_file(
        str(target), "replacement", [str(tmp_path)], overwrite=True
    )

    assert protected["error"]["code"] == "file_exists"
    assert overwritten["ok"]
    assert target.read_text(encoding="utf-8") == "replacement"


def test_dispatch_tool_reports_unknown_and_missing_arguments(tmp_path):
    unknown = dispatch_tool("unknown_tool", {}, [str(tmp_path)], tmp_path, {})
    missing = dispatch_tool("read_file", {}, [str(tmp_path)], tmp_path, {})

    assert unknown["error"]["code"] == "unknown_tool"
    assert missing["error"]["code"] == "missing_arguments"


def test_dispatch_tool_rejects_non_object_arguments(tmp_path):
    result = dispatch_tool("read_file", None, [str(tmp_path)], tmp_path, {})

    assert result["error"]["code"] == "invalid_arguments"
