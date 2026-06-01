"""CLI entry point for agent-diff."""
from __future__ import annotations
import argparse
import sys
from agent_diff.parser import parse_diff
from agent_diff.detectors import detect
from agent_diff.reporter import Reporter


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="agent-diff",
        description="PR reviewer for AI-generated code",
    )
    sub = parser.add_subparsers(dest="command")

    review = sub.add_parser("review", help="Review a diff for agent anti-patterns")
    review.add_argument("--diff", help="Path to a unified diff file")
    review.add_argument("--stdin", action="store_true", help="Read diff from stdin")
    review.add_argument("--no-info", action="store_true", help="Hide info-level findings")
    review.add_argument("--pr", help="GitHub PR number (requires gh CLI)", type=int)

    args = parser.parse_args()

    if args.command == "review":
        diff_text = ""
        if args.pr:
            import subprocess
            result = subprocess.run(
                ["gh", "pr", "diff", str(args.pr)],
                capture_output=True, text=True
            )
            if result.returncode != 0:
                print(f"Error fetching PR {args.pr}: {result.stderr}", file=sys.stderr)
                sys.exit(1)
            diff_text = result.stdout
        elif args.diff:
            with open(args.diff) as f:
                diff_text = f.read()
        elif args.stdin or not sys.stdin.isatty():
            diff_text = sys.stdin.read()
        else:
            parser.print_help()
            sys.exit(1)

        hunks = parse_diff(diff_text)
        findings = detect(hunks)
        reporter = Reporter(show_info=not args.no_info)
        reporter.print(findings)
        has_errors = any(f.severity == "error" for f in findings)
        sys.exit(1 if has_errors else 0)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
