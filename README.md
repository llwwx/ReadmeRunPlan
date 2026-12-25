# ReadmeRunPlan

**Generate a reviewable argv plan from explicitly marked README demos.**

![Actual fixture results](assets/demo.svg)

[中文说明](README.zh-CN.md) · [Input examples](examples/) · [Tests](tests/) · [License](LICENSE)

## Why

Read Markdown and recognize a standalone <!-- demo-check --> marker immediately before a fenced sh/bash block. Parse individual command lines as POSIX argv, require an allowed executable by exact name, reject obvious shell operators and expansion syntax. Never execute the plan.

## Quick start

Python 3.11+, no runtime dependencies, GPU, API keys, or network calls.

```bash
python -m pip install .
readmerunplan examples/clean.json
readmerunplan examples/flagged.json --json
```

Or run without installing: `python readmerunplan.py examples/clean.json`.

## Input contract

readme relative path, allowed_programs array exact names. Marked blocks use triple backticks and sh/bash; one plain command per line, no continuation, shell substitutions, pipelines, redirects or variables. See [clean](examples/clean.json) and [flagged](examples/flagged.json).
The analysis API returns a JSON-serializable report with `schema_version`, `ok`, `summary`, and `details`.

```python
import json
from pathlib import Path
from readmerunplan import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

## Real outputs (synthetic inputs)

### Clean fixture

```text
blocks: 1
planned_commands: 1
violations: 0
exit: 0
```
### Flagged fixture

```text
blocks: 1
planned_commands: 0
violations: 1
exit: 1
```


Exit codes: **0** means policy passed, **1** means valid input flagged a policy failure, **2** means invalid input.
Use `--json` for automation; reports are also committed in `examples/`.

## Limits

Not a security sandbox: approved executable arguments can still have side effects, so this emits a preview only. Complex shell and Markdown nesting are unsupported.

## Development

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

The workflow tests Linux, Windows, and macOS after installing a built wheel. See [CONTRIBUTING](CONTRIBUTING.md).
No remote services or physical devices are required. Licensed 0BSD.
