"""Format and print findings."""
from __future__ import annotations
from dataclasses import dataclass
from agent_diff.detectors import Finding

SEVERITY_ICONS = {
    "error": "✗",
    "warning": "⚠",
    "info": "ℹ",
}

SEVERITY_ORDER = {"error": 0, "warning": 1, "info": 2}


@dataclass
class Reporter:
    show_info: bool = True

    def format(self, findings: list[Finding]) -> str:
        if not findings:
            return "✓ No agent-specific issues found.\n"

        sorted_findings = sorted(findings, key=lambda f: (SEVERITY_ORDER.get(f.severity, 9), f.file))
        visible = [f for f in sorted_findings if f.severity != "info" or self.show_info]

        if not visible:
            return "✓ No agent-specific issues found.\n"

        lines = [f"\n{len(visible)} finding(s):\n"]
        by_file: dict[str, list[Finding]] = {}
        for f in visible:
            by_file.setdefault(f.file, []).append(f)

        for fname, file_findings in by_file.items():
            lines.append(f"  {fname}")
            for f in file_findings:
                icon = SEVERITY_ICONS.get(f.severity, "·")
                lines.append(f"    {icon} [{f.rule}] {f.message}")
                if f.line:
                    lines.append(f"      {f.line[:120]}")
            lines.append("")

        counts = {"error": 0, "warning": 0, "info": 0}
        for f in visible:
            counts[f.severity] = counts.get(f.severity, 0) + 1
        summary_parts = []
        if counts["error"]: summary_parts.append(f"{counts['error']} error(s)")
        if counts["warning"]: summary_parts.append(f"{counts['warning']} warning(s)")
        if counts["info"]: summary_parts.append(f"{counts['info']} info(s)")
        lines.append("Summary: " + ", ".join(summary_parts))

        return "\n".join(lines) + "\n"

    def print(self, findings: list[Finding]) -> None:
        print(self.format(findings))
