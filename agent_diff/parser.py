"""Parse unified diff format into structured hunks."""
from __future__ import annotations
import re
from dataclasses import dataclass, field


@dataclass
class Hunk:
    file: str
    added_lines: list[str] = field(default_factory=list)
    removed_lines: list[str] = field(default_factory=list)
    context_lines: list[str] = field(default_factory=list)

    @property
    def all_added(self) -> str:
        return "\n".join(self.added_lines)

    @property
    def net_lines(self) -> int:
        return len(self.added_lines) - len(self.removed_lines)


def parse_diff(diff_text: str) -> list[Hunk]:
    """Parse a unified diff string into a list of Hunk objects."""
    hunks: list[Hunk] = []
    current_file = "unknown"
    current_hunk: Hunk | None = None

    for line in diff_text.splitlines():
        if line.startswith("--- ") or line.startswith("+++ "):
            if line.startswith("+++ "):
                # strip b/ prefix from git diffs
                current_file = re.sub(r"^b/", "", line[4:]).strip()
                current_hunk = Hunk(file=current_file)
                hunks.append(current_hunk)
        elif line.startswith("@@"):
            if current_hunk is None:
                current_hunk = Hunk(file=current_file)
                hunks.append(current_hunk)
        elif current_hunk is not None:
            if line.startswith("+") and not line.startswith("+++"):
                current_hunk.added_lines.append(line[1:])
            elif line.startswith("-") and not line.startswith("---"):
                current_hunk.removed_lines.append(line[1:])
            else:
                current_hunk.context_lines.append(line.lstrip(" "))

    return [h for h in hunks if h.added_lines or h.removed_lines]
