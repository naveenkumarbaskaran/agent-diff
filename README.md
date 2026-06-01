<p align="center">
  <img src="assets/banner.svg" alt="agent-diff banner" width="800"/>
</p>

<p align="center">
  <a href="https://pypi.org/project/agent-diff/"><img src="https://img.shields.io/pypi/v/agent-diff?color=f97316&label=pypi" alt="PyPI"/></a>
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/python-3.11%2B-blue" alt="Python 3.11+"/></a>
  <img src="https://img.shields.io/badge/license-MIT-green" alt="MIT License"/>
  <img src="https://img.shields.io/badge/built%20for-AI%20agents-f97316" alt="Built for AI agents"/>
</p>

# agent-diff

**PR reviewer built for AI-generated code.**

AI coding agents have failure modes that normal diff review misses:
- They **over-build** — adding managers, factories, helpers nobody asked for
- They **under-build** — skipping error handling, edge cases, or whole requirements
- They **over-comment** — documenting *what* code does rather than *why*
- They **leave traces** — TODO notes, task references, debug prints that don't belong

`agent-diff` catches all of these in seconds.

---

## Quick Start

```bash
pip install agent-diff
```

### Review a local diff file

```bash
git diff main...my-branch > changes.diff
agent-diff review --diff changes.diff
```

### Review a GitHub PR (requires `gh` CLI)

```bash
agent-diff review --pr 42
```

### Pipe from git

```bash
git diff HEAD~1 | agent-diff review --stdin
```

### Suppress info-level findings

```bash
agent-diff review --diff changes.diff --no-info
```

---

## What It Detects

| Rule | Severity | What it catches |
|---|---|---|
| `what-comment` | info | Comments that describe WHAT code does — sign of over-explanation by agents |
| `over-build` | warning | Manager/Handler/Factory classes, helper functions, TODO/FIXME left in code |
| `anti-pattern` | warning | Task-reference comments (`# added for issue #42`), debug prints, wildcard imports |
| `under-build` | warning | Bare `except:` clauses, empty `pass` blocks — missing error handling |
| `verbose-docstring` | info | Docstrings 5+ lines long — agents over-document |

---

## Example Output

```
5 finding(s):

  src/auth.py
    ⚠ [over-build] Utility class added — verify it was requested
      class TokenManager:
    ⚠ [anti-pattern] Comment references task context — remove before merging
      # added for issue #88
    ℹ [what-comment] Comment describes WHAT not WHY — consider removing
      # this validates the token

  src/utils.py
    ⚠ [over-build] Agent left TODO/FIXME in added code
      # TODO: handle refresh tokens
    ⚠ [under-build] Bare except clause — may swallow errors silently
      except:

Summary: 3 warning(s), 2 info(s)
```

---

## Exit Codes

| Code | Meaning |
|---|---|
| `0` | No errors (warnings/info are non-blocking) |
| `1` | One or more `error`-severity findings |

---

## Contributing

1. Fork + clone
2. `pip install -e ".[dev]"`
3. Write a failing test in `tests/`
4. Implement in `agent_diff/`
5. `pytest tests/ -v` — all green
6. Open a PR

New detection rules go in `agent_diff/detectors.py` — add a pattern tuple to the appropriate list and a corresponding test.

---

## License

MIT — see [LICENSE](LICENSE).
