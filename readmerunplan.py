"""Generate a reviewable argv plan from explicitly marked README demos."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

__version__ = "0.1.0"


def num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("expected finite number")
    return float(value)


def integer(value, lo, hi):
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise ValueError(f"expected integer between {lo} and {hi}")
    return value


def rows(data, key):
    value = data[key]
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ValueError(f"{key} must be a list of objects")
    return value


def report(ok, summary, details):
    return {"schema_version": 1, "ok": bool(ok), "summary": summary, "details": details}


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _finite_float(value):
    parsed = float(value)
    if not math.isfinite(parsed):
        raise ValueError(f"number out of range: {value}")
    return parsed


def _constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


PROJECT = "ReadmeRunPlan"
TAGLINE = "Generate a reviewable argv plan from explicitly marked README demos."


def _opening(line):
    """Recognize top-level Markdown fences, including longer example wrappers."""
    import re

    match = re.fullmatch(r" {0,3}(\x60{3,}|~{3,})(.*)", line)
    if not match or (match[1][0] == chr(96) and chr(96) in match[2]):
        return None
    return match[1], match[2].strip()


def _closes(line, fence):
    text = line.lstrip(" ")
    if len(line) - len(text) > 3:
        return False
    marker = text.rstrip(" \t")
    return len(marker) >= len(fence) and not marker.strip(fence[0])


def _prefixes(data, allowed):
    if "allowed_prefixes" not in data:
        return None
    prefixes = data["allowed_prefixes"]
    if (
        not isinstance(prefixes, list)
        or not prefixes
        or any(
            not isinstance(p, list)
            or not p
            or any(not isinstance(x, str) or not x for x in p)
            or p[0] not in allowed
            for p in prefixes
        )
    ):
        raise ValueError("allowed_prefixes must be argv arrays beginning with an allowed program")
    return prefixes


def analyze(data, base_dir):
    import shlex

    p = data["readme"]
    allowed = data["allowed_programs"]
    if (
        not isinstance(allowed, list)
        or not allowed
        or any(not isinstance(x, str) or not x for x in allowed)
        or not isinstance(p, str)
        or not p
        or any(x in p for x in ("\\", ":"))
        or any(x in ("", ".", "..") for x in p.split("/"))
    ):
        raise ValueError("invalid plan input")
    prefixes = _prefixes(data, allowed)
    base = base_dir.resolve()
    path = (base / p).resolve()
    if not path.is_relative_to(base) or path.stat().st_size > 2_000_000:
        raise ValueError("unsafe README")
    lines = path.read_text(encoding="utf8").splitlines()
    plan = []
    issues = []
    i = 0
    blocks = 0
    while i < len(lines):
        wrapper = _opening(lines[i])
        if wrapper:
            # Do not interpret a tutorial's literal demo marker as an instruction.
            i += 1
            while i < len(lines) and not _closes(lines[i], wrapper[0]):
                i += 1
            i += 1
            continue
        if lines[i].strip() != "<!-- demo-check -->" or lines[i].startswith(("    ", "\t")):
            i += 1
            continue
        opening = _opening(lines[i + 1]) if i + 1 < len(lines) else None
        if not opening or opening[1] not in ("sh", "bash"):
            issues.append({"line": i + 1, "reason": "marker_without_shell_block"})
            i += 1
            continue
        blocks += 1
        i += 2
        commands = 0
        while i < len(lines) and not _closes(lines[i], opening[0]):
            line = lines[i].strip()
            i += 1
            if not line or line.startswith("#"):
                continue
            commands += 1
            if any(c in line for c in (";", "|", "&", ">", "<", "$", "`", "\\", "*", "?", "~")):
                issues.append({"line": i, "reason": "shell_syntax"})
                continue
            try:
                argv = shlex.split(line, posix=True)
            except ValueError:
                issues.append({"line": i, "reason": "quoting"})
                continue
            if not argv or argv[0] not in allowed:
                issues.append({"line": i, "reason": "program_not_allowed"})
                continue
            if prefixes and not any(argv[: len(p)] == p for p in prefixes):
                issues.append({"line": i, "reason": "argv_prefix_not_allowed"})
                continue
            plan.append({"line": i, "argv": argv})
        if i == len(lines):
            issues.append({"line": i, "reason": "unclosed_block"})
        if not commands:
            issues.append({"line": i + 1, "reason": "empty_block"})
        i += 1
    if not blocks:
        issues.append({"reason": "no_marked_demos"})
    return report(
        not issues,
        {"blocks": blocks, "planned_commands": len(plan), "violations": len(issues)},
        {"plan": plan, "violations": issues},
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=TAGLINE)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON input")
    parser.add_argument("--json", action="store_true", help="machine-readable JSON")
    ns = parser.parse_args(argv)
    try:
        data = json.loads(
            ns.input.read_text(encoding="utf-8"),
            object_pairs_hook=_object,
            parse_constant=_constant,
            parse_float=_finite_float,
        )
        if not isinstance(data, dict):
            raise ValueError("input must be JSON object")
        result = analyze(data, ns.input.parent)
        rendered = json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2)
    except (ValueError, KeyError, TypeError, ArithmeticError, OSError, RecursionError) as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2
    if ns.json:
        print(rendered)
    else:
        print(f"{PROJECT}  |  {'PASS' if result['ok'] else 'REVIEW'}")
        for key, val in result["summary"].items():
            print(f"  {key:<26} {val}")
        print("  use --json for diagnostic details")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
