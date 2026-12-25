<div align="center">

<img src="assets/banner.svg" alt="ReadmeRunPlan · Generate a reviewable argv plan from explicitly marked README demos." width="100%">

**Generate a reviewable argv plan from explicitly marked README demos.**

<img src="assets/badges.svg" alt="Python 3.11+, no dependencies, v0.1.0, Ruff 0.17.8, 0BSD" height="22">

**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/ReadmeRunPlan/actions/workflows/ci.yml)

[Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

</div>

## Why ReadmeRunPlan?

- A snippet uses an unlisted program.
- A shell pipe changes meaning.
- A demo block is missing its marker.

<img src="assets/concept.svg" alt="Compare clean and flagged examples · violations" width="100%">

## Quick start

Run the script directly from the checkout with **Python 3.11+**. The runtime uses only the standard library.

```bash
python readmerunplan.py examples/clean.json
python -m pip install .
readmerunplan examples/clean.json --json
```

The next command intentionally exits with code 1. Inspect the report to see why the example needs review.

```bash
readmerunplan examples/flagged.json
```

<img src="assets/demo.svg" alt="ReadmeRunPlan terminal output for both fixtures, exit codes 0 and 1" width="100%">

## How it works

Read Markdown and recognize a standalone <!-- demo-check --> marker immediately before a fenced sh/bash block. Parse individual command lines as POSIX argv, require an allowed executable by exact name, reject obvious shell operators and expansion syntax. Never execute the plan.

## Integration

### A single change that triggers review

Modify the passing example in memory. The original file stays intact.

```python
import json
from pathlib import Path
from readmerunplan import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["readme"] = "bad.md"
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

Expected summary

```json
{
  "blocks": 1,
  "planned_commands": 0,
  "violations": 1
}
```

### CI check

After installation, use a passing fixture for the job and save the JSON for inspection. Replace the path with your input to enforce the same check.

```bash
readmerunplan examples/clean.json --json > report.json
```

## Input and output

readme relative path, allowed_programs array exact names. Marked blocks use triple backticks and sh/bash; one plain command per line, no continuation, shell substitutions, pipelines, redirects or variables.

The table describes [clean.json](examples/clean.json) and [flagged.json](examples/flagged.json). Counts in parentheses give collection sizes. A dash marks an omitted field.

| Input field | clean | flagged |
| --- | --- | --- |
| `readme` | `good.md` | `bad.md` |
| `allowed_programs` | array (1) | array (1) |

The report contains `schema_version`, a boolean `ok`, measures in `summary` and supporting evidence in `details`.

| Summary field | clean | flagged |
| --- | --- | --- |
| `blocks` | `1` | `1` |
| `planned_commands` | `1` | `0` |
| `violations` | `0` | `1` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## CLI reference

```text
readmerunplan [-h] [--version] [--json] input
```

Use `--json` for structured output, `--version` for the installed version and `-h` for help.

| Exit | Meaning |
| ---: | --- |
| 0 | The input passed the configured check. |
| 1 | A valid input needs review. Inspect `details`. |
| 2 | Usage or input error. Read stderr before retrying. |

## Scope and limits

Not a security sandbox: approved executable arguments can still have side effects, so this emits a preview only. Complex shell and Markdown nesting are unsupported.

## Development

The [workflow](.github/workflows/ci.yml) checks Python 3.11 and 3.12 on Linux, Windows and macOS. In a fresh environment, run these commands from the repository root in Bash.

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[Tests](tests/) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## License

[Zero-Clause BSD (0BSD)](LICENSE)
