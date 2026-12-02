#!/usr/bin/env python3
"""Self-check for the app-blueprint skill: do its files agree with each other?

    selfcheck.py            check the skill this script lives in
    selfcheck.py <dir>      check another copy

It does not test whether the skill produces good plans or audits. It catches the mechanical
failures that make a skill silently misbehave: a reference to a file that does not exist, a brief
nothing points at, a command the docs name and the script lacks, a description too long to be
listed in full, a vocabulary that differs between the docs and the tool.
Exit code 0 = clean, 1 = problems. Standard library only.
"""
import ast
import json
import re
import sys
from pathlib import Path

DESCRIPTION_LIMIT = 1024
BODY_LINE_LIMIT = 500


def main(argv) -> int:
    root = Path(argv[1]).resolve() if len(argv) > 1 else Path(__file__).resolve().parent.parent
    errors, warnings, passed = [], [], []

    def ok(msg):
        passed.append(msg)

    skill = root / "SKILL.md"
    if not skill.exists():
        print(f"ERROR  no SKILL.md in {root}")
        return 1
    text = skill.read_text()

    # 1. frontmatter
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        errors.append("SKILL.md: no frontmatter block")
        front, body = "", text
    else:
        front, body = m.group(1), text[m.end():]
    name = re.search(r"^name:\s*(.+)$", front, re.M)
    desc = re.search(r"^description:\s*(.+)$", front, re.M)
    if not name:
        errors.append("SKILL.md: frontmatter has no name")
    elif name.group(1).strip() != root.name and root.name != "skill":
        warnings.append(f"SKILL.md: name '{name.group(1).strip()}' differs from folder '{root.name}'")
    if not desc:
        errors.append("SKILL.md: frontmatter has no description")
    else:
        n = len(desc.group(1).strip())
        if n > DESCRIPTION_LIMIT:
            errors.append(f"SKILL.md: description is {n} characters; over {DESCRIPTION_LIMIT} it is cut off in the skill listing")
        else:
            ok(f"description is {n} characters (limit {DESCRIPTION_LIMIT})")
    lines = body.count("\n")
    if lines > BODY_LINE_LIMIT:
        warnings.append(f"SKILL.md: body is {lines} lines; over {BODY_LINE_LIMIT} it should move detail into references/")
    else:
        ok(f"SKILL.md body is {lines} lines (limit {BODY_LINE_LIMIT})")

    # 2. every file a doc points at exists
    docs = [skill, root / "README.md"] + sorted((root / "references").glob("*.md")) + sorted((root / "agents").glob("*.md"))
    docs = [d for d in docs if d.exists()]
    path_re = re.compile(r"(?<![\w/.-])((?:references|agents|scripts|assets)/[\w./-]+\.(?:md|py|json))")
    mentioned = {}
    for d in docs:
        for ref in path_re.findall(d.read_text()):
            mentioned.setdefault(ref, set()).add(d.relative_to(root).as_posix())
    missing = sorted(r for r in mentioned if not (root / r).exists())
    for r in missing:
        errors.append(f"{r}: named in {', '.join(sorted(mentioned[r]))} and does not exist")
    if not missing:
        ok(f"{len(mentioned)} file references all resolve")

    # short names inside the same folder (references/x.md mentioned as `x.md`)
    ref_names = {p.name for p in (root / "references").glob("*.md")}
    for d in docs:
        if d.parent.name != "references":
            continue
        for short in re.findall(r"`([\w-]+\.md)`", d.read_text()):
            if short not in ref_names and not (root / "assets" / "templates" / short).exists() \
                    and short.lower() not in {"prd.md", "technical.md", "design.md", "skill.md", "readme.md", "grilled.md",
                                              "claude.md", "agents.md", "gap-report.md", "coverage.md", "audit.md", "scan.md",
                                              "fix-report.md", "owner-questions.md", "review.md",
                                              # files the Founder pack writes into <project>/founder/
                                              "idea.md", "board.md", "competitors.md", "results.md", "pricing.md",
                                              "pricing-curve.md", "offer.md", "cfo.md", "ops.md", "launch.md",
                                              "marketing.md", "brand.md", "summary.md", "business-plan.md"}:
                warnings.append(f"{d.relative_to(root)}: mentions `{short}`, which is not a reference file")

    # 3. nothing is orphaned
    skill_and_refs = text + "".join(p.read_text() for p in (root / "references").glob("*.md"))
    for folder in ("agents", "references"):
        for p in sorted((root / folder).glob("*.md")):
            rel = f"{folder}/{p.name}"
            if rel not in skill_and_refs:
                errors.append(f"{rel}: no instruction ever points at it, so it will never be read")
    for p in sorted((root / "scripts").glob("*.py")):
        if p.name not in skill_and_refs and p.name != "selfcheck.py":
            errors.append(f"scripts/{p.name}: never mentioned in SKILL.md or references/")
    ok("every brief, reference and script is pointed at by an instruction")

    # 4. scripts parse, and the commands the docs name exist
    sources = {}
    for p in sorted((root / "scripts").glob("*.py")):
        try:
            sources[p.name] = p.read_text()
            ast.parse(sources[p.name])
        except SyntaxError as e:
            errors.append(f"scripts/{p.name}: does not parse ({e})")
    all_docs = "".join(d.read_text() for d in docs)
    for script in ("checklist.py", "stack.py", "founder.py"):
        src = sources.get(script, "")
        # only real invocations: on a `python3 ...` line, or as inline code like `checklist.py merge`
        used = set(re.findall(r"python3 [^\n]*?" + re.escape(script) + r"\s+([a-z]+)\b", all_docs))
        used |= set(re.findall(r"`" + re.escape(script) + r"\s+([a-z]+)\b", all_docs))
        absent = [cmd for cmd in sorted(used) if f'"{cmd}"' not in src]
        for cmd in absent:
            errors.append(f"docs call `{script} {cmd}`, and {script} has no such command")
        if used and not absent:
            ok(f"{script}: all {len(used)} documented commands exist ({', '.join(sorted(used))})")

    # 5. JSON assets
    for p in sorted((root / "assets").rglob("*.json")) + sorted((root / "evals").glob("*.json")):
        try:
            data = json.loads(p.read_text())
        except json.JSONDecodeError as e:
            errors.append(f"{p.relative_to(root)}: not valid JSON ({e})")
            continue
        if p.name == "catalog-signals.json":
            signals = data.get("signals", {})
            for key, pattern in signals.items():
                try:
                    re.compile(pattern)
                except re.error as e:
                    errors.append(f"catalog-signals.json: signal '{key}' is not a valid pattern ({e})")
            for c in data.get("checks", []):
                try:
                    re.compile(c.get("pattern", ""))
                except re.error as e:
                    errors.append(f"catalog-signals.json: check '{c.get('item')}' is not a valid pattern ({e})")
                if c.get("needs") and c["needs"] not in signals:
                    errors.append(f"catalog-signals.json: check '{c.get('item')}' needs unknown signal '{c['needs']}'")
            ok(f"catalog-signals.json: {len(data.get('checks', []))} checks, all patterns compile")
        if p.name == "stack-presets.json":
            layers = set(data.get("layers", []))
            for pname, preset in data.get("presets", {}).items():
                gap = layers - set(preset)
                if gap:
                    errors.append(f"stack-presets.json: preset '{pname}' has no value for {', '.join(sorted(gap))}")
            ok(f"stack-presets.json: {len(data.get('presets', {}))} presets cover all {len(layers)} layers")

    # 6. the docs and the tool use the same words
    src = sources.get("checklist.py", "")

    def py_set(var):
        mm = re.search(var + r"\s*=\s*\{([^}]*)\}", src)
        return set(re.findall(r'"([a-z-]+)"', mm.group(1))) if mm else set()

    def table_values(path, field):
        mm = re.search(r"^\|\s*`" + field + r"`\s*\|([^|]*)\|", (root / path).read_text(), re.M)
        return {v.strip() for v in mm.group(1).split(",")} if mm else set()

    for var, path, field in (("STATUSES", "references/checklist.md", "status"),
                             ("SEVERITIES", "references/checklist.md", "severity"),
                             ("KINDS", "references/checklist.md", "kind"),
                             ("REQ_STATES", "references/team-sync.md", "state")):
        tool, doc = py_set(var), table_values(path, field)
        if not tool or not doc:
            warnings.append(f"could not compare {field} values between {path} and checklist.py")
        elif tool != doc:
            errors.append(f"{field}: {path} lists {sorted(doc)} and checklist.py accepts {sorted(tool)}")
        else:
            ok(f"{field} values match between {path} and checklist.py ({len(tool)})")

    # 7. every mode the front door names has a section
    modes = re.findall(r"^\|[^|]*\|\s*\*\*(\w+)\*\*\s*\|", body, re.M)
    for mode in dict.fromkeys(modes):
        if not re.search(r"^## " + mode.capitalize() + r" mode", body, re.M):
            errors.append(f"SKILL.md: the table offers **{mode}** mode and there is no '## {mode.capitalize()} mode' section")
    if modes:
        ok(f"all {len(dict.fromkeys(modes))} modes in the front-door table have a section")

    # 8. templates the skill tells people to fill
    for t in ("PRD.md", "TECHNICAL.md", "DESIGN.md"):
        if not (root / "assets" / "templates" / t).exists():
            errors.append(f"assets/templates/{t}: missing")

    for msg in passed:
        print(f"ok     {msg}")
    for msg in warnings:
        print(f"warn   {msg}")
    for msg in errors:
        print(f"ERROR  {msg}")
    print(f"{len(passed)} checks passed, {len(warnings)} warnings, {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
