#!/usr/bin/env python3
"""Checks and safe edits for feature_list.json (app-blueprint skill).

    checklist.py validate <file>            schema, duplicate IDs, weak test steps
    checklist.py summary  <file>            counts by area, kind, priority, status
    checklist.py coverage <file>            per area: how many items are there, partly there, absent
    checklist.py guard    <old> <new>       fail if an existing item was removed or its
                                            description / test_steps changed
    checklist.py merge    <file> <adds>     append new items, giving each a free ID

Accepts a top-level array, or an object with a "features" array.
Exit code 0 = clean, 1 = problems found, 2 = usage or unreadable file.
Standard library only.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

REQUIRED = ("id", "priority", "description", "test_steps", "passes")
KINDS = {"core", "implied", "edge", "launch"}
RISKS = {"low", "medium", "high"}
STATUSES = {"untested", "pass", "missing", "stub", "unwired", "broken", "partial", "unchecked"}
SEVERITIES = {"blocker", "major", "minor"}
ID_RE = re.compile(r"^([A-Z][A-Z0-9]*)-(\d+)$")
BUNDLE_RE = re.compile(r"\b(manage|crud|handle all|full support for)\b", re.I)


def load(path: str):
    try:
        data = json.loads(Path(path).read_text())
    except FileNotFoundError:
        print(f"{path}: not found", file=sys.stderr)
        sys.exit(2)
    except json.JSONDecodeError as e:
        print(f"{path}: not valid JSON ({e})", file=sys.stderr)
        sys.exit(2)
    if isinstance(data, dict) and isinstance(data.get("features"), list):
        return data, data["features"]
    if isinstance(data, list):
        return data, data
    print(f"{path}: expected an array of features, or an object with a 'features' array", file=sys.stderr)
    sys.exit(2)


def dump(path: str, root) -> None:
    Path(path).write_text(json.dumps(root, indent=2, ensure_ascii=False) + "\n")


def validate(path: str) -> int:
    _, items = load(path)
    errors, warnings = [], []
    seen = Counter()
    for i, it in enumerate(items):
        where = it.get("id") if isinstance(it, dict) and it.get("id") else f"item #{i + 1}"
        if not isinstance(it, dict):
            errors.append(f"{where}: not an object")
            continue
        for field in REQUIRED:
            if field not in it:
                errors.append(f"{where}: missing '{field}'")
        fid = it.get("id", "")
        if fid:
            seen[fid] += 1
            if not ID_RE.match(str(fid)):
                warnings.append(f"{where}: id should look like AREA-001")
        if "passes" in it and not isinstance(it["passes"], bool):
            errors.append(f"{where}: 'passes' must be true or false")
        if it.get("priority") not in (1, 2, 3):
            errors.append(f"{where}: 'priority' must be 1, 2 or 3")
        desc = it.get("description", "")
        if not isinstance(desc, str) or len(desc.strip()) < 15:
            errors.append(f"{where}: description is missing or too short to test against")
        elif BUNDLE_RE.search(desc):
            warnings.append(f"{where}: description bundles behaviors ('{BUNDLE_RE.search(desc).group(0)}'); split it")
        steps = it.get("test_steps")
        if not isinstance(steps, list) or not steps or not all(isinstance(s, str) and s.strip() for s in steps):
            errors.append(f"{where}: test_steps must be a non-empty list of strings")
        else:
            if len(steps) < 2:
                warnings.append(f"{where}: only one test step")
            if len(steps) > 10:
                warnings.append(f"{where}: {len(steps)} steps; probably more than one feature")
            if not any(re.match(r"\s*(expect|verify|confirm|see|assert)\b", s, re.I) for s in steps):
                errors.append(f"{where}: no step states an expected result (start one with 'Expect')")
            elif not re.match(r"\s*(expect|verify|confirm|see|assert)\b", steps[-1], re.I):
                warnings.append(f"{where}: last step is an action, not a check")
        if "kind" in it and it["kind"] not in KINDS:
            errors.append(f"{where}: kind '{it['kind']}' not in {sorted(KINDS)}")
        if "risk" in it and it["risk"] not in RISKS:
            errors.append(f"{where}: risk '{it['risk']}' not in {sorted(RISKS)}")
        if "status" in it and it["status"] not in STATUSES:
            errors.append(f"{where}: status '{it['status']}' not in {sorted(STATUSES)}")
        if it.get("severity") not in (None, "") and it["severity"] not in SEVERITIES:
            errors.append(f"{where}: severity '{it['severity']}' not in {sorted(SEVERITIES)}")
        if it.get("status") in ("missing", "stub", "unwired", "broken", "partial") and not str(it.get("evidence", "")).strip():
            warnings.append(f"{where}: status '{it['status']}' with no evidence")
        if it.get("passes") is True:
            if not str(it.get("evidence", "")).strip():
                errors.append(f"{where}: passes is true with no evidence")
            if it.get("status") not in (None, "pass"):
                errors.append(f"{where}: passes is true but status is '{it.get('status')}'")
        if it.get("status") == "pass" and it.get("passes") is not True:
            errors.append(f"{where}: status is 'pass' but passes is not true")
    for fid, n in seen.items():
        if n > 1:
            errors.append(f"{fid}: id used {n} times")
    total = len(items)
    p1 = sum(1 for it in items if isinstance(it, dict) and it.get("priority") == 1)
    if total >= 12 and p1 / total > 0.4:
        warnings.append(f"{p1} of {total} items are priority 1; the cut line is probably not drawn")
    edge = sum(1 for it in items if isinstance(it, dict) and it.get("kind") == "edge")
    if total >= 12 and edge == 0:
        warnings.append("no 'edge' items: unhappy paths are not on the list")
    for w in warnings:
        print(f"warn   {w}")
    for e in errors:
        print(f"ERROR  {e}")
    print(f"{total} items, {len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


def table(title: str, counter: Counter, order=None) -> None:
    if not counter:
        return
    print(f"\n{title}")
    keys = order if order else sorted(counter, key=lambda k: (-counter[k], str(k)))
    for k in keys:
        if counter.get(k):
            print(f"  {str(k).ljust(14)} {counter[k]}")


def summary(path: str) -> int:
    _, items = load(path)
    items = [it for it in items if isinstance(it, dict)]
    total = len(items)
    passing = sum(1 for it in items if it.get("passes") is True)
    print(f"{path}: {total} items, {passing} passing ({(passing * 100 // total) if total else 0}%)")
    table("By priority", Counter(it.get("priority") for it in items), [1, 2, 3])
    table("By kind", Counter(it.get("kind", "unset") for it in items))
    table("By area", Counter(it.get("area", "unset") for it in items))
    table("By risk", Counter(it.get("risk", "unset") for it in items), ["high", "medium", "low", "unset"])
    table("By status", Counter(it.get("status", "untested") for it in items))
    table("By source", Counter(it.get("source", "unset") for it in items))
    gaps = [it for it in items if it.get("status") in ("missing", "stub", "unwired", "broken", "partial")]
    if gaps:
        print("\nOpen gaps (priority, id, status, description)")
        for it in sorted(gaps, key=lambda x: (x.get("priority", 9), str(x.get("id")))):
            print(f"  P{it.get('priority')} {it.get('id')} [{it.get('status')}] {it.get('description', '')[:90]}")
    return 0


def coverage(path: str) -> int:
    """Per-area table of what is there. 'there' = pass, or untested with evidence recorded."""
    _, items = load(path)
    items = [it for it in items if isinstance(it, dict)]
    cols = ("there", "partial", "stub", "unwired", "broken", "missing", "unchecked")
    areas = {}
    for it in items:
        status = it.get("status")
        has_evidence = bool(str(it.get("evidence", "")).strip())
        if status == "pass" or (status == "untested" and has_evidence):
            col = "there"
        elif status in cols:
            col = status
        else:
            # no status recorded (or a foreign format): nobody has checked this item yet
            col = "unchecked"
        areas.setdefault(str(it.get("area") or it.get("category") or "unset"), Counter())[col] += 1
    total = Counter()
    for c in areas.values():
        total.update(c)
    width = max([len(a) for a in areas] + [5])
    print(f"{'area'.ljust(width)}  " + "  ".join(c.rjust(9) for c in cols) + "      total")
    for area in sorted(areas):
        c = areas[area]
        print(f"{area.ljust(width)}  " + "  ".join(str(c[k] or '.').rjust(9) for k in cols) + f"  {sum(c.values()):>9}")
    print(f"{'TOTAL'.ljust(width)}  " + "  ".join(str(total[k] or '.').rjust(9) for k in cols) + f"  {len(items):>9}")
    n = len(items)
    if n:
        print(f"\n{total['there']} of {n} items are there ({total['there'] * 100 // n}%). "
              f"{total['unchecked']} not checked yet. 'There' means present with evidence, not tested;"
              f" only status 'pass' means it was exercised.")
    absent = [it for it in items if it.get("status") in ("missing", "stub", "unwired")]
    if absent:
        print("\nNot there (priority, id, status, description)")
        for it in sorted(absent, key=lambda x: (x.get("priority", 9), str(x.get("id")))):
            print(f"  P{it.get('priority')} {it.get('id')} [{it.get('status')}] {it.get('description', '')[:90]}")
    return 0


def guard(old_path: str, new_path: str) -> int:
    _, old = load(old_path)
    _, new = load(new_path)
    new_by_id = {it.get("id"): it for it in new if isinstance(it, dict)}
    problems = []
    for it in old:
        if not isinstance(it, dict):
            continue
        fid = it.get("id")
        if fid not in new_by_id:
            problems.append(f"{fid}: removed")
            continue
        cur = new_by_id[fid]
        if cur.get("description") != it.get("description"):
            problems.append(f"{fid}: description changed")
        if cur.get("test_steps") != it.get("test_steps"):
            problems.append(f"{fid}: test_steps changed")
    added = len(new_by_id) - sum(1 for it in old if isinstance(it, dict) and it.get("id") in new_by_id)
    for p in problems:
        print(f"ERROR  {p}")
    print(f"{len(old)} existing items checked, {added} added, {len(problems)} violations")
    return 1 if problems else 0


def merge(path: str, adds_path: str) -> int:
    root, items = load(path)
    _, adds = load(adds_path)
    used = {it.get("id") for it in items if isinstance(it, dict)}
    highest = Counter()
    for fid in used:
        m = ID_RE.match(str(fid or ""))
        if m:
            highest[m.group(1)] = max(highest[m.group(1)], int(m.group(2)))
    descriptions = {str(it.get("description", "")).strip().lower() for it in items if isinstance(it, dict)}
    appended = skipped = 0
    for it in adds:
        if not isinstance(it, dict):
            continue
        if str(it.get("description", "")).strip().lower() in descriptions:
            skipped += 1
            continue
        prefix = None
        m = ID_RE.match(str(it.get("id", "")))
        if m:
            prefix = m.group(1)
        if not prefix:
            prefix = re.sub(r"[^A-Z0-9]", "", str(it.get("area", "misc")).upper())[:8] or "MISC"
        if it.get("id") in used or not m:
            highest[prefix] += 1
            it["id"] = f"{prefix}-{highest[prefix]:03d}"
        else:
            highest[prefix] = max(highest[prefix], int(m.group(2)))
        it.setdefault("passes", False)
        it.setdefault("status", "untested")
        it.setdefault("evidence", "")
        used.add(it["id"])
        descriptions.add(str(it.get("description", "")).strip().lower())
        items.append(it)
        appended += 1
    dump(path, root)
    print(f"appended {appended}, skipped {skipped} duplicates; {len(items)} items now")
    return 0


def main(argv: list) -> int:
    if len(argv) == 3 and argv[1] == "validate":
        return validate(argv[2])
    if len(argv) == 3 and argv[1] == "summary":
        return summary(argv[2])
    if len(argv) == 3 and argv[1] == "coverage":
        return coverage(argv[2])
    if len(argv) == 4 and argv[1] == "guard":
        return guard(argv[2], argv[3])
    if len(argv) == 4 and argv[1] == "merge":
        return merge(argv[2], argv[3])
    print(__doc__)
    return 0 if len(argv) > 1 and argv[1] in ("-h", "--help", "help") else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
