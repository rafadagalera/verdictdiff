"""Paired regression checks on recorded model outputs."""

import json
import math


def read(stream):
    result = {}
    for i, line in enumerate(stream, 1):
        row = json.loads(line)
        if (
            not isinstance(row, dict)
            or not isinstance(row.get("id"), str)
            or not row["id"]
            or row["id"] in result
        ):
            raise ValueError(f"invalid or duplicate id at line {i}")
        result[row["id"]] = row
    if not result:
        raise ValueError("empty input")
    return result


def failures(case, run):
    output = run["output"]
    if not isinstance(output, str):
        raise TypeError("expected text output")
    errors = []
    if not set(case) - {"id", "group"} or set(case) - {
        "id",
        "group",
        "contains",
        "excludes",
        "json_keys",
    }:
        raise ValueError("missing or unknown rule")
    for name in ("contains", "excludes", "json_keys"):
        if name not in case:
            continue
        terms = case[name]
        if (
            not isinstance(terms, list)
            or not terms
            or not all(isinstance(t, str) and t for t in terms)
        ):
            raise ValueError("expected nonempty list of strings")
        if name == "json_keys":
            try:
                obj = json.loads(output)
            except ValueError:
                obj = None
            if not isinstance(obj, dict) or not set(terms) <= obj.keys():
                errors.append(name)
        elif any(
            (term.casefold() in output.casefold()) != (name == "contains")
            for term in terms
        ):
            errors.append(name)
    return errors


def evaluate(cases, base, candidate):
    if cases.keys() != base.keys() or cases.keys() != candidate.keys():
        raise ValueError("unpaired case ids")
    groups = {}
    changes = []
    for key, case in cases.items():
        group = case.get("group", "default")
        if not isinstance(group, str):
            raise TypeError("invalid group")
        stats = groups.setdefault(
            group, {"total": 0, "baseline_pass": 0, "candidate_pass": 0}
        )
        a, b = failures(case, base[key]), failures(case, candidate[key])
        stats["total"] += 1
        stats["baseline_pass"] += int(not a)
        stats["candidate_pass"] += int(not b)
        if bool(a) != bool(b):
            changes.append(
                {"id": key, "change": "regression" if b else "fix", "rules": a or b}
            )
    losses = sum(r["change"] == "regression" for r in changes)
    n = len(changes)
    # Exact two-sided McNemar test, conditional on discordant pairs.
    probability = (
        1.0
        if not n
        else min(
            1,
            2
            * sum(math.comb(n, k) for k in range(min(losses, n - losses) + 1))
            / (1 << n),
        )
    )
    return {
        "groups": groups,
        "changes": changes,
        "regressions": losses,
        "p_value": probability,
    }


def main():
    import argparse

    p = argparse.ArgumentParser(description=__doc__)
    for name in ("cases", "baseline", "candidate"):
        p.add_argument(name)
    p.add_argument("--budget", type=int, default=0)
    args = p.parse_args()
    if args.budget < 0:
        p.error("negative budget")
    try:
        inputs = []
        for path in (args.cases, args.baseline, args.candidate):
            with open(path, encoding="utf8") as stream:
                inputs.append(read(stream))
        report = evaluate(*inputs)
    except (OSError, ValueError, TypeError, KeyError) as e:
        p.error(str(e))
    print(json.dumps(report, indent=2))
    return int(report["regressions"] > args.budget)


if __name__ == "__main__":
    raise SystemExit(main())
