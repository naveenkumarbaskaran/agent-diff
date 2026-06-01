"""Detection rules for AI-generated code anti-patterns."""
from __future__ import annotations
import re
from dataclasses import dataclass
from agent_diff.parser import Hunk


@dataclass
class Finding:
    rule: str
    severity: str   # "warning" | "error" | "info"
    file: str
    message: str
    line: str = ""


# ── Pattern definitions ──────────────────────────────────────────

# Comments that describe WHAT code does (not WHY) — agent tendency
WHAT_COMMENT_PATTERNS = [
    r"#\s*(this|the|we|here|now|then|it|function|method|class|loop|check|get|set|add|remove|return|call|create|update|delete|handle|process|convert|parse|build|init|initialize)\b",
    r"//\s*(this|the|we|here|now|then|it|function|method|class|loop|check|get|set|add|remove|return|call|create|update|delete|handle|process|convert|parse|build|init|initialize)\b",
]

# Verbose docstring/comment blocks — agents over-document
VERBOSE_DOCSTRING_MIN_LINES = 5

# Over-build signals: new files/classes not obviously needed
OVER_BUILD_PATTERNS = [
    (r"class\s+\w*(Manager|Handler|Factory|Registry|Controller|Service|Helper|Util|Utils)\b", "Utility class added — verify it was requested"),
    (r"def\s+\w*(helper|util|setup|teardown|init|initialize|bootstrap)\b", "Helper function added — verify it was requested"),
    (r"TODO|FIXME|HACK|XXX", "Agent left TODO/FIXME in added code"),
]

# Agent-specific anti-patterns
ANTI_PATTERNS = [
    (r"#\s*added for", "Comment references task context — remove before merging"),
    (r"#\s*used by", "Comment references callers — remove before merging"),
    (r"#\s*called from", "Comment references callers — remove before merging"),
    (r"#\s*(fix|fixes|fixed|handles?|addresses?)\s+(issue|bug|pr|ticket|task)\s*#?\d*", "Task-reference comment — belongs in PR description, not code"),
    (r'"""[\s\S]{0,500}"""', None),  # handled separately for length
    (r"print\(.*debug|print\(.*log|print\(.*trace", "Debug print statement in added code"),
    (r"import\s+\*", "Wildcard import added"),
]

# Under-build signals (common patterns that suggest missing error handling or tests)
UNDER_BUILD_PATTERNS = [
    (r"except\s*:", "Bare except clause — may swallow errors silently"),
    (r"pass\s*$", "Empty except/else block (pass) in added code"),
]


def detect(hunks: list[Hunk]) -> list[Finding]:
    findings: list[Finding] = []

    for hunk in hunks:
        for line in hunk.added_lines:
            # What-comments
            for pattern in WHAT_COMMENT_PATTERNS:
                if re.search(pattern, line, re.IGNORECASE):
                    findings.append(Finding(
                        rule="what-comment",
                        severity="info",
                        file=hunk.file,
                        message="Comment describes WHAT not WHY — consider removing",
                        line=line.strip(),
                    ))
                    break

            # Over-build patterns
            for pattern, msg in OVER_BUILD_PATTERNS:
                if re.search(pattern, line, re.IGNORECASE):
                    findings.append(Finding(
                        rule="over-build",
                        severity="warning",
                        file=hunk.file,
                        message=msg,
                        line=line.strip(),
                    ))

            # Anti-patterns
            for pattern, msg in ANTI_PATTERNS:
                if msg and re.search(pattern, line, re.IGNORECASE):
                    findings.append(Finding(
                        rule="anti-pattern",
                        severity="warning",
                        file=hunk.file,
                        message=msg,
                        line=line.strip(),
                    ))

            # Under-build
            for pattern, msg in UNDER_BUILD_PATTERNS:
                if re.search(pattern, line):
                    findings.append(Finding(
                        rule="under-build",
                        severity="warning",
                        file=hunk.file,
                        message=msg,
                        line=line.strip(),
                    ))

        # Verbose docstring check (multi-line added block)
        added_block = "\n".join(hunk.added_lines)
        docstrings = re.findall(r'"""([\s\S]+?)"""', added_block)
        for ds in docstrings:
            if ds.count("\n") >= VERBOSE_DOCSTRING_MIN_LINES:
                findings.append(Finding(
                    rule="verbose-docstring",
                    severity="info",
                    file=hunk.file,
                    message=f"Long docstring ({ds.count(chr(10))+1} lines) — consider trimming",
                    line="",
                ))

    return findings
