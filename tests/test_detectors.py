from agent_diff.parser import Hunk
from agent_diff.detectors import detect, Finding


def _hunk(lines: list[str], file: str = "test.py") -> Hunk:
    h = Hunk(file=file)
    h.added_lines = lines
    return h


def test_what_comment_detected():
    findings = detect([_hunk(["    # this returns the value"])])
    assert any(f.rule == "what-comment" for f in findings)


def test_todo_detected():
    findings = detect([_hunk(["    # TODO: fix this later"])])
    assert any(f.rule == "over-build" for f in findings)


def test_task_reference_comment_detected():
    findings = detect([_hunk(["    # added for issue #42"])])
    assert any(f.rule == "anti-pattern" for f in findings)


def test_bare_except_detected():
    findings = detect([_hunk(["    except:"])])
    assert any(f.rule == "under-build" for f in findings)


def test_debug_print_detected():
    findings = detect([_hunk(['    print("debug value", x)'])])
    assert any(f.rule == "anti-pattern" for f in findings)


def test_clean_code_no_findings():
    findings = detect([_hunk([
        "def calculate_total(items):",
        "    return sum(item.price for item in items)",
    ])])
    assert findings == []


def test_empty_hunks_no_findings():
    assert detect([]) == []


def test_finding_has_file():
    findings = detect([_hunk(["    # TODO: remove"], file="src/auth.py")])
    assert all(f.file == "src/auth.py" for f in findings)
