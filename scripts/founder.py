#!/usr/bin/env python3
"""Bridge between app-blueprint and the Founder skill pack.

The Founder pack is eleven separate skills (github.com/Jakeschincariol/founder-skill, MIT) that
test a business idea: a three-lens board, a competitor map, a simulated buyer panel, pricing, the
offer, unit economics, marketing, brand, operations, a launch plan, and a compiled business plan.
They write into <project>/founder/. This script lets app-blueprint see whether the pack is there,
install it, and read what it found.

    founder.py status [project]      is the pack installed, what is in founder/, what to run next
    founder.py digest [project]      the headline results as JSON (board, buyer panel, plan verdict)
    founder.py install [--dest DIR] [--dry-run] [--force]
                                     fetch the pack from its repo and copy its skills into DIR
                                     (default ~/.claude/skills). Never overwrites a skill that
                                     differs unless --force. Run only when the user asks for it.

Standard library only. Exit code 0 = fine, 1 = pack missing or a problem, 2 = usage.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = "https://github.com/Jakeschincariol/founder-skill.git"
ORDER = ["board", "competitors", "consumer", "pricing", "offer", "cfo", "marketing", "brand", "ops", "launch", "plan"]
SKILLS = ["founder-" + n for n in ORDER]
DONE_MARKER = {  # skill -> file in founder/ that shows it ran
    "board": "board.md", "competitors": "competitors.md", "consumer": "panel/results.json",
    "pricing": "pricing.md", "offer": "offer.md", "cfo": "numbers.json", "marketing": "marketing.md",
    "brand": "brand.md", "ops": "ops.md", "launch": "launch.md", "plan": "business-plan.md",
}
PURPOSE = {
    "board": "three-lens vote on the idea", "competitors": "who else does this, from public sources",
    "consumer": "simulated buyers: who buys, who passes, why", "pricing": "the price range buyers accept",
    "offer": "what to bundle so the answer is yes", "cfo": "unit economics and break-even",
    "marketing": "positioning and channels", "brand": "name, voice, one-liner",
    "ops": "how it runs on day one", "launch": "dated launch plan with a cheap first test",
    "plan": "compiled business plan with a computed verdict",
}


def skill_dirs():
    """Folders that can hold the pack's skills: global, plus plugin installs."""
    home = Path.home()
    dirs = [home / ".claude" / "skills"]
    plugins = home / ".claude" / "plugins" / "cache"
    if plugins.is_dir():
        dirs += sorted(p for p in plugins.glob("*/founder-skill*/*/skills") if p.is_dir())
        dirs += sorted(p for p in plugins.glob("*/founder-skill*/skills") if p.is_dir())
    return dirs


def locate(name, project):
    cands = [project / ".claude" / "skills"] + skill_dirs()
    for d in cands:
        if (d / name / "SKILL.md").exists():
            return d / name
    return None


def read(p):
    try:
        return Path(p).read_text(errors="ignore")
    except OSError:
        return ""


def pack_state(project):
    found = {n: locate(n, project) for n in SKILLS}
    return {"installed": sum(1 for v in found.values() if v), "of": len(SKILLS),
            "missing": [n for n, v in found.items() if not v],
            "where": {n: str(v.parent) for n, v in found.items() if v}}


def project_files(project):
    f = project / "founder"
    return {n: (f / DONE_MARKER[n]).exists() for n in ORDER}, (f / "idea.md").exists(), f.is_dir()


def next_step(files, has_idea):
    if not has_idea:
        return "founder-board (it writes founder/idea.md first)"
    for n in ORDER:
        if not files[n]:
            return "founder-" + n
    return "none: the whole pack has run"


def board_head(project):
    lines = read(project / "founder" / "board.md").splitlines()[:40]
    return [l.strip() for l in lines if re.search(r"\b(vote|score|fund|pass)\b", l, re.I)][:5]


def panel_summary(project):
    p = project / "founder" / "panel" / "results.json"
    if not p.exists():
        return None
    try:
        r = json.loads(p.read_text())
    except json.JSONDecodeError:
        return {"error": "results.json is not valid JSON"}
    why = []
    for row in (r.get("why_not") or [])[:5]:
        code, count, quotes = (row + [None, None, None])[:3] if isinstance(row, list) else (None, None, None)
        why.append({"reason": code, "count": count, "quote": (quotes or [""])[0] if quotes else ""})
    return {"answered": r.get("answered"), "buys": r.get("buys"), "passes": r.get("passes"),
            "buy_rate": r.get("buy_rate"), "why_not": why, "flip": (r.get("flip") or [])[:5],
            "simulated": True}


def plan_check(project, pack):
    folder = project / "founder"
    if not folder.is_dir():
        return None
    where = pack["where"].get("founder-plan")
    if not where:
        return None
    script = Path(where) / "founder-plan" / "compile.py"
    if not script.exists():
        return None
    try:
        r = subprocess.run([sys.executable, str(script), "--dir", str(folder), "--check"],
                           capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    out = r.stdout.strip().splitlines()
    return {"verdict": out[0].replace("Verdict:", "").strip() if out else "unknown", "checks": [l.strip() for l in out[1:]]}


def digest(project):
    pack = pack_state(project)
    files, has_idea, has_dir = project_files(project)
    return {"project": str(project), "pack": pack, "founder_folder": has_dir, "idea": has_idea,
            "ran": files, "next": next_step(files, has_idea), "board": board_head(project),
            "panel": panel_summary(project), "plan": plan_check(project, pack)}


def cmd_status(project):
    d = digest(project)
    pack = d["pack"]
    print(f"Founder pack: {pack['installed']} of {pack['of']} skills installed")
    if pack["missing"]:
        print("  missing: " + ", ".join(pack["missing"]))
        print("  install: python3 <skill>/scripts/founder.py install   (from " + REPO + ")")
    print(f"\nProject: {project}")
    if not d["founder_folder"]:
        print("  no founder/ folder: the pack has not been run here")
    else:
        print(f"  founder/idea.md: {'yes' if d['idea'] else 'no'}")
        for n in ORDER:
            print(f"  {'done   ' if d['ran'][n] else 'not run'}  founder-{n:<12} {PURPOSE[n]}")
    print(f"\nNext: {d['next']}")
    if d["board"]:
        print("\nBoard:")
        for l in d["board"]:
            print("  " + l[:140])
    p = d["panel"]
    if p and "buy_rate" in p and p["buy_rate"] is not None:
        print(f"\nBuyer panel (simulated, an upper bound): {p['buys']} buy, {p['passes']} pass, {p['buy_rate']*100:.0f}% buy rate")
        for w in p["why_not"][:3]:
            print(f"  why not: {w['reason']} ({w['count']}): {str(w['quote'])[:110]}")
    if d["plan"]:
        print(f"\nPlan verdict: {d['plan']['verdict']}")
        for c in d["plan"]["checks"]:
            print("  " + c[:140])
    return 0 if pack["installed"] == pack["of"] else 1


def same_tree(a, b):
    def files(root):
        return {p.relative_to(root): p for p in root.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
    fa, fb = files(a), files(b)
    return fa.keys() == fb.keys() and all(fa[k].read_bytes() == fb[k].read_bytes() for k in fa)


def cmd_install(args):
    dest = Path.home() / ".claude" / "skills"
    dry = "--dry-run" in args
    force = "--force" in args
    if "--dest" in args:
        i = args.index("--dest")
        if i + 1 >= len(args):
            print("--dest needs a folder", file=sys.stderr)
            return 2
        dest = Path(args[i + 1]).expanduser()
    with tempfile.TemporaryDirectory(prefix="founder-skill-") as tmp:
        clone = Path(tmp) / "repo"
        r = subprocess.run(["git", "clone", "--depth", "1", "-q", REPO, str(clone)], capture_output=True, text=True)
        if r.returncode != 0:
            print("could not fetch " + REPO + ": " + r.stderr.strip()[:200], file=sys.stderr)
            return 1
        src = clone / "skills"
        missing_upstream = [s for s in SKILLS if not (src / s / "SKILL.md").exists()]
        if missing_upstream:
            print("the repo no longer has: " + ", ".join(missing_upstream) + ". Stopping; check the repo.", file=sys.stderr)
            return 1
        sha = subprocess.run(["git", "-C", str(clone), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
        lic = read(clone / "LICENSE").splitlines()[:1]
        print(f"Founder pack {sha} ({lic[0] if lic else 'license: see repo'}) -> {dest}{'  [dry run]' if dry else ''}")
        copied = skipped = blocked = 0
        for s in SKILLS:
            target = dest / s
            if target.exists() and same_tree(src / s, target):
                print(f"  same     {s}")
                skipped += 1
            elif target.exists() and not force:
                print(f"  DIFFERS  {s}  (left alone; --force replaces it)")
                blocked += 1
            else:
                print(f"  {'would copy' if dry else 'copy'}  {s}")
                if not dry:
                    dest.mkdir(parents=True, exist_ok=True)
                    if target.exists():
                        shutil.rmtree(target)
                    shutil.copytree(src / s, target, ignore=shutil.ignore_patterns("__pycache__"))
                copied += 1
        print(f"{copied} {'to copy' if dry else 'copied'}, {skipped} already identical, {blocked} left alone")
        return 1 if blocked else 0


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help", "help"):
        print(__doc__)
        return 0
    cmd = argv[1]
    if cmd in ("status", "digest"):
        project = Path(argv[2]).expanduser().resolve() if len(argv) > 2 else Path.cwd()
        if not project.is_dir():
            print(f"{project}: not a folder", file=sys.stderr)
            return 2
        if cmd == "status":
            return cmd_status(project)
        print(json.dumps(digest(project), indent=2, ensure_ascii=False))
        return 0
    if cmd == "install":
        return cmd_install(argv[2:])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
