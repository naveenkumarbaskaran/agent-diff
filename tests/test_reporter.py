from agent_diff.detectors import Finding
from agent_diff.reporter import Reporter


def _finding(rule="test", severity="warning", file="f.py", msg="test msg") -> Finding:
    return Finding(rule=rule, severity=severity, file=file, message=msg)


def test_no_findings_shows_success():
    r = Reporter()
    out = r.format([])
    assert "No agent-specific issues found" in out


def test_findings_shown():
    r = Reporter()
    out = r.format([_finding(msg="something wrong")])
    assert "something wrong" in out


def test_info_hidden_when_no_info():
    r = Reporter(show_info=False)
    findings = [_finding(severity="info", msg="info msg")]
    out = r.format(findings)
    assert "No agent-specific issues found" in out


def test_summary_line_present():
    r = Reporter()
    out = r.format([_finding(severity="warning")])
    assert "warning" in out.lower()


def test_grouped_by_file():
    r = Reporter()
    findings = [
        _finding(file="a.py", msg="issue 1"),
        _finding(file="b.py", msg="issue 2"),
    ]
    out = r.format(findings)
    assert "a.py" in out
    assert "b.py" in out
