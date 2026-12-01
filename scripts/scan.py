#!/usr/bin/env python3
"""Static scan for the app-blueprint skill: leads on what is unwired, dead, orphaned or stubbed.

    scan.py <repo>            print a markdown report
    scan.py <repo> --json     print the same findings as JSON

Understands Next.js (app and pages routers), React Router `path=` routes, and Convex functions.
On other stacks it still reports stub markers and cross-cutting checks, and says what it could not map.

Everything here is a heuristic lead, not a finding. A function with no client reference may be a
webhook or a scheduled job; a route with no inbound link may be reached by a redirect. Open the file.
Standard library only.
"""
import json
import os
import re
import sys
from pathlib import Path

SKIP_DIRS = {
    "node_modules", ".git", ".next", "dist", "build", "out", "coverage", ".netlify", ".turbo",
    ".vercel", ".cache", "_generated", ".expo", "Pods", "DerivedData", ".venv", "venv", "vendor",
    ".claude", ".specify", "openspec", "playwright-report", "test-results", ".img2threejs",
}
ROOT_ONLY_SKIP = {"tools", "scripts", "docs", "specs", "design", "e2e", "tests", "test"}
SRC_EXT = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".vue", ".svelte", ".swift", ".astro", ".mdx"}
PAGE_EXT = ("tsx", "jsx", "ts", "js", "mdx")
TEST_RE = re.compile(r"(\.test\.|\.spec\.|__tests__|/tests?/|/e2e/|/__mocks__/|\.stories\.)")

LINK_PATTERNS = [
    re.compile(r"""\b(?:href|to|url|redirectTo|callbackUrl|fallbackRedirectUrl|afterSignOutUrl)\s*[=:]\s*\{?\s*["'`](/[^"'`\s]*)["'`]"""),
    re.compile(r"""\b(?:push|replace|redirect|permanentRedirect|navigate|prefetch)\(\s*["'`](/[^"'`\s]*)["'`]"""),
]
ANY_PATH_LITERAL = re.compile(r"""(?:["'`]|\$\{[^}]{1,80}\})(/[A-Za-z0-9_\-./\[\]:${}()]*)["'`?#]""")

STUB_PATTERNS = [
    ("todo", re.compile(r"(//|/\*|\{/\*|#)\s*.*\b(TODO|FIXME|HACK|XXX)\b")),
    ("placeholder text", re.compile(r"coming soon|not (yet )?implemented|under construction|lorem ipsum", re.I)),
    ("dead href", re.compile(r"""href=\{?["'`](#|)["'`]\}?""")),
    ("empty handler", re.compile(r"""\bon[A-Z]\w*=\{\s*(?:async\s*)?\(\s*\w*\s*\)\s*=>\s*(\{\s*\}|undefined|null|void 0)\s*\}""")),
    ("console-only handler", re.compile(r"""\bon[A-Z]\w*=\{\s*(?:async\s*)?\(\s*\w*\s*\)\s*=>\s*console\.\w+\(""")),
    ("alert()", re.compile(r"""(?<![\w.])alert\(""")),
    ("always disabled", re.compile(r"""\bdisabled=\{true\}""")),
    ("mock data", re.compile(r"""\b(?:const|let|var)\s+(?:mock|dummy|fake|sample|placeholder)[A-Z_]\w*\s*[=:]""", re.I)),
]

SIGNALS_FILE = Path(__file__).resolve().parent.parent / "assets" / "catalog-signals.json"
SIGNAL_LABELS = {"auth": "accounts", "teams": "roles or teams", "uploads": "file uploads",
                 "email": "email sending", "payments": "payments", "ai": "AI features"}


def load_catalog():
    """Completeness-catalog checks: which catalog items does this codebase appear to have?"""
    try:
        data = json.loads(SIGNALS_FILE.read_text())
    except (OSError, json.JSONDecodeError):
        return {}, []
    signals = {k: re.compile(v, re.I) for k, v in data.get("signals", {}).items()}
    checks = [dict(c, rx=re.compile(c["pattern"], re.I)) for c in data.get("checks", [])]
    return signals, checks


def line_of(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


COMMENT_LINE = re.compile(r"\s*(//|/\*|\*|\{/\*|#\s)")
SERVER_PATH = re.compile(r"(^|/)(convex|api|server|actions|functions|supabase|backend)/")
COPY_PATH = re.compile(r"(privacy|terms|polic|faq|legal|about|sitemap|returns|shipping|readme|content|copy)", re.I)


def path_rank(rpath: str) -> int:
    """Lower is stronger evidence: server code, then app code, then pages that are mostly prose."""
    if COPY_PATH.search(rpath):
        return 2
    return 0 if SERVER_PATH.search(rpath) else 1

CONVEX_EXPORT = re.compile(r"export\s+const\s+(\w+)\s*=\s*(\w+)\s*\(")
ENV_RE = re.compile(r"(?:process\.env\.|import\.meta\.env\.)([A-Z][A-Z0-9_]+)")


def walk(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".git")]
        if Path(dirpath) == root:
            # dev tooling at the repo root is not part of the app
            dirnames[:] = [d for d in dirnames if d not in ROOT_ONLY_SKIP]
        for name in filenames:
            p = Path(dirpath) / name
            if p.suffix in SRC_EXT:
                yield p


def read(p: Path) -> str:
    try:
        return p.read_text(errors="ignore")
    except OSError:
        return ""


def rel(root: Path, p: Path) -> str:
    return str(p.relative_to(root))


# ---------- routes ----------

def seg_kind(seg: str):
    if seg.startswith("[[...") or seg.startswith("[...") or seg == "*":
        return "rest"
    if (seg.startswith("[") and seg.endswith("]")) or seg.startswith(":"):
        return "dyn"
    return "lit"


def split(path: str):
    path = path.split("?")[0].split("#")[0]
    return [s for s in path.split("/") if s]


def link_matches(link: str, route: str) -> bool:
    ls, rs = split(link), split(route)
    i = 0
    for i, r in enumerate(rs):
        kind = seg_kind(r)
        if kind == "rest":
            return True
        if i >= len(ls):
            return False
        l = ls[i]
        if kind == "dyn" or "${" in l or l == "*":
            continue
        if l != r:
            return False
    return len(ls) == len(rs)


def find_routes(root: Path, files):
    pages, apis, notes = {}, {}, []
    for p in files:
        parts = p.relative_to(root).parts
        # Next app router
        for i, part in enumerate(parts[:-1]):
            if part == "app" and (i == 0 or parts[i - 1] in ("src",) or True):
                stem, ext = p.stem, p.suffix.lstrip(".")
                if ext in PAGE_EXT and stem in ("page", "route"):
                    segs = [s for s in parts[i + 1:-1] if not (s.startswith("(") and s.endswith(")")) and not s.startswith("@") and not s.startswith("_")]
                    route = "/" + "/".join(segs)
                    (pages if stem == "page" else apis).setdefault(route, rel(root, p))
                break
        # Next pages router
        for i, part in enumerate(parts[:-1]):
            if part == "pages" and "app" not in parts[:i] and p.suffix.lstrip(".") in PAGE_EXT:
                sub = list(parts[i + 1:-1])
                stem = p.stem
                if stem.startswith("_"):
                    break
                if stem != "index":
                    sub.append(stem)
                route = "/" + "/".join(sub)
                (apis if sub[:1] == ["api"] else pages).setdefault(route, rel(root, p))
                break
    # React Router style
    rr = re.compile(r"""<Route[^>]*\bpath=\{?["'`]([^"'`]+)["'`]|\bpath:\s*["'`](/[^"'`]*)["'`]""")
    for p in files:
        if p.suffix not in (".tsx", ".jsx", ".ts", ".js"):
            continue
        text = read(p)
        if "Route" not in text and "createBrowserRouter" not in text and "path:" not in text:
            continue
        if "react-router" not in text and "createBrowserRouter" not in text and "<Route" not in text:
            continue
        for m in rr.finditer(text):
            path = m.group(1) or m.group(2)
            if not path.startswith("/"):
                path = "/" + path
            pages.setdefault(path, rel(root, p))
    if not pages:
        notes.append("No routes mapped: not Next.js or React Router, or routes are defined another way. Route and link checks skipped.")
    return pages, apis, notes


# ---------- convex ----------

def find_convex(root: Path, files):
    funcs = []
    convex_dirs = [p for p in root.rglob("convex") if p.is_dir() and not (set(p.relative_to(root).parts) & SKIP_DIRS)]
    for cdir in convex_dirs:
        for p in cdir.rglob("*"):
            if p.suffix not in (".ts", ".js", ".mjs") or "_generated" in p.parts or p.name.endswith(".d.ts"):
                continue
            if TEST_RE.search("/" + rel(root, p)):
                continue
            module = "/".join(p.relative_to(cdir).with_suffix("").parts)
            text = read(p)
            for m in CONVEX_EXPORT.finditer(text):
                name, wrapper = m.group(1), m.group(2)
                low = wrapper.lower()
                if not any(k in low for k in ("query", "mutation", "action")):
                    continue
                kind = "internal" if "internal" in low else ("http" if "http" in low else "public")
                line = text.count("\n", 0, m.start()) + 1
                funcs.append({"module": module, "name": name, "wrapper": wrapper, "kind": kind,
                              "file": rel(root, p), "line": line})
    return funcs


def convex_references(funcs, files, root: Path):
    corpus = []
    for p in files:
        if "_generated" in p.parts:
            continue
        corpus.append((rel(root, p), read(p)))
    out = []
    for f in funcs:
        dotted = f["module"].replace("/", ".")
        pats = [
            re.compile(r"\b(?:api|internal|components\.\w+)\." + re.escape(dotted) + r"\." + re.escape(f["name"]) + r"\b"),
            re.compile(r"""["'`]""" + re.escape(f["module"]) + ":" + re.escape(f["name"]) + r"""["'`]"""),
        ]
        callers = []
        for path, text in corpus:
            for pat in pats:
                m = pat.search(text)
                if m:
                    callers.append(f"{path}:{text.count(chr(10), 0, m.start()) + 1}")
                    break
        client = [c for c in callers if not c.split(":")[0].split("/")[0] == "convex" and "/convex/" not in c]
        f = dict(f, callers=callers, client_callers=client)
        out.append(f)
    return out


# ---------- main scan ----------

def scan(root: Path):
    files = [p for p in walk(root)]
    result = {"root": str(root), "files_scanned": len(files), "notes": []}

    pages, apis, notes = find_routes(root, files)
    result["notes"] += notes
    result["routes"] = [{"route": r, "file": f} for r, f in sorted(pages.items())]
    result["api_routes"] = [{"route": r, "file": f} for r, f in sorted(apis.items())]

    public = root / "public"
    explicit_links, loose_refs = [], {}
    stubs, env = [], {}
    signals, checks = load_catalog()
    signal_hits, check_hits = {}, {}
    pkg = read(root / "package.json")
    for key, rx in signals.items():
        if pkg and rx.search(pkg):
            signal_hits[key] = "package.json"
    for p in files:
        text = read(p)
        rpath = rel(root, p)
        is_test = bool(TEST_RE.search("/" + rpath))
        lines = text.split("\n")
        if not is_test and len(text) < 400_000:
            for key, rx in signals.items():
                if key not in signal_hits:
                    m = rx.search(text)
                    if m:
                        signal_hits[key] = f"{rpath}:{line_of(text, m.start())}"
            rank = path_rank(rpath)
            for i, c in enumerate(checks):
                best = check_hits.get(i)
                if best and best[0] <= rank:
                    continue
                for n_hit, m in enumerate(c["rx"].finditer(text)):
                    if n_hit >= 8:
                        break
                    start = text.rfind("\n", 0, m.start()) + 1
                    end = text.find("\n", m.end())
                    if COMMENT_LINE.match(text[start:end if end != -1 else len(text)]):
                        continue
                    check_hits[i] = (rank, f"{rpath}:{line_of(text, m.start())}")
                    break
        for n, line in enumerate(lines, 1):
            if len(line) > 600:
                continue
            for pat in LINK_PATTERNS:
                for m in pat.finditer(line):
                    explicit_links.append({"target": m.group(1), "file": rpath, "line": n})
            for m in ANY_PATH_LITERAL.finditer(line):
                loose_refs.setdefault(m.group(1).split("?")[0].split("#")[0], set()).add(rpath)
            if not is_test:
                for label, pat in STUB_PATTERNS:
                    if pat.search(line):
                        stubs.append({"kind": label, "file": rpath, "line": n, "text": line.strip()[:140]})
                        break
            for m in ENV_RE.finditer(line):
                env.setdefault(m.group(1), f"{rpath}:{n}")

    if pages:
        dead, seen = [], set()
        for link in explicit_links:
            t = link["target"].split("?")[0].split("#")[0]
            if not t or t.startswith("//") or t == "/":
                continue
            key = (t, link["file"])
            if key in seen:
                continue
            seen.add(key)
            if any(link_matches(t, r) for r in pages) or any(link_matches(t, r) for r in apis):
                continue
            if t.startswith("/api/") and not apis:
                continue
            if public.exists() and (public / t.lstrip("/")).exists():
                continue
            if re.search(r"\.[a-z0-9]{2,5}$", t):
                dead.append(dict(link, note="looks like a static file that is not in public/"))
                continue
            dead.append(link)
        result["dead_links"] = dead

        orphans = []
        for route, file in sorted(pages.items()):
            if route == "/":
                continue
            linked = False
            for target, sources in loose_refs.items():
                if sources == {file}:
                    continue
                if link_matches(target, route):
                    linked = True
                    break
            if not linked:
                orphans.append({"route": route, "file": file})
        result["orphan_routes"] = orphans
    else:
        result["dead_links"], result["orphan_routes"] = [], []

    funcs = find_convex(root, files)
    if funcs:
        refs = convex_references(funcs, files, root)
        result["convex_functions"] = len(refs)
        result["convex_unreferenced"] = [
            {k: f[k] for k in ("module", "name", "wrapper", "kind", "file", "line")}
            for f in refs if not f["callers"]
        ]
        result["convex_server_only"] = [
            {k: f[k] for k in ("module", "name", "wrapper", "kind", "file", "line")}
            for f in refs if f["callers"] and not f["client_callers"] and f["kind"] == "public"
        ]
    else:
        result["convex_functions"] = 0
        result["convex_unreferenced"], result["convex_server_only"] = [], []
        result["notes"].append("No Convex functions found. Backend-to-client wiring was not checked; do it by hand for this stack.")

    not_found = any((root / d / f"not-found.{e}").exists() for d in ("app", "src/app") for e in PAGE_EXT) or \
        any((root / d / f"404.{e}").exists() for d in ("pages", "src/pages") for e in PAGE_EXT)
    err_file = next((f"{d}/{n}.{e}" for d in ("app", "src/app") for n in ("error", "global-error") for e in PAGE_EXT
                     if (root / d / f"{n}.{e}").exists()), None)
    if not err_file:
        for p in files:
            m = re.search(r"ErrorBoundary|componentDidCatch", read(p))
            if m:
                err_file = rel(root, p)
                break
    loading = [rel(root, p) for p in files if p.stem == "loading" and "app" in p.parts]
    icon = next((str(p.relative_to(root)) for d in ("app", "src/app", "public") if (root / d).is_dir()
                 for p in sorted((root / d).iterdir()) if re.match(r"(favicon|icon|apple-icon)\.", p.name)), None)
    robots = next((str(p.relative_to(root)) for d in ("app", "src/app", "public") if (root / d).is_dir()
                   for p in sorted((root / d).iterdir()) if re.match(r"(sitemap|robots)\.", p.name)), None)
    example = next((n for n in (".env.example", ".env.sample", ".env.template", ".env.local.example") if (root / n).exists()), None)

    coverage = []
    for i, c in enumerate(checks):
        needs = c.get("needs")
        if needs and needs not in signal_hits:
            coverage.append({"section": c["section"], "item": c["item"], "state": "n/a", "evidence": f"no {SIGNAL_LABELS.get(needs, needs)} detected"})
        else:
            hit = check_hits.get(i)
            route = None
            if c.get("route"):
                rx = re.compile(c["route"], re.I)
                route = next((f for r, f in sorted(pages.items()) if rx.search(r)), None)
            if route:
                coverage.append({"section": c["section"], "item": c["item"], "state": "detected", "evidence": route})
            elif not hit:
                coverage.append({"section": c["section"], "item": c["item"], "state": "not found", "evidence": ""})
            elif hit[0] == 2 and not c.get("copy_ok"):
                # only seen in prose (a policy page, FAQ, README): the app talks about it, which is not the same as doing it
                coverage.append({"section": c["section"], "item": c["item"], "state": "mentioned only", "evidence": hit[1]})
            else:
                coverage.append({"section": c["section"], "item": c["item"], "state": "detected", "evidence": hit[1]})
    readme = next((read(root / n) for n in ("README.md", "readme.md", "README") if (root / n).exists()), "")
    if not example and env and sum(1 for name in env if name in readme) >= max(2, len(env) // 2):
        example = "README.md (variables documented there, no example file)"
    for section, item, hit in (
        ("11 Navigation and shell", "Not-found page", "present" if not_found else None),
        ("11 Navigation and shell", "Error boundary / error page", err_file),
        ("11 Navigation and shell", "Route-level loading files", f"{len(loading)} found" if loading else None),
        ("14 Admin and operations", "Example env file listing the variables", example),
        ("18 Launch readiness", "Site icon", icon),
        ("18 Launch readiness", "Sitemap or robots file", robots),
    ):
        coverage.append({"section": section, "item": item, "state": "detected" if hit else "not found", "evidence": hit or ""})
    coverage.sort(key=lambda c: (int(re.match(r"\d+", c["section"]).group(0)), c["section"]))
    result["signals"] = {SIGNAL_LABELS.get(k, k): signal_hits.get(k) for k in signals}
    result["coverage"] = coverage

    documented = set()
    if example:
        documented = set(re.findall(r"^\s*#?\s*([A-Z][A-Z0-9_]+)\s*=", read(root / example), re.M))
    result["env"] = {"example_file": example,
                     "referenced": [{"name": k, "first_seen": v, "in_example": k in documented} for k, v in sorted(env.items())]}
    result["stubs"] = stubs
    return result


def md(r) -> str:
    out = [f"# Static scan: {Path(r['root']).name}", "",
           f"{r['files_scanned']} source files scanned. Every line below is a lead to confirm by opening the file.", ""]
    for n in r["notes"]:
        out.append(f"> {n}")
    if r["notes"]:
        out.append("")

    out += [f"## Routes ({len(r['routes'])} pages, {len(r['api_routes'])} API)", ""]
    if r["routes"]:
        out += ["| Route | File |", "|---|---|"] + [f"| `{x['route']}` | {x['file']} |" for x in r["routes"]]
        out += [f"| `{x['route']}` (API) | {x['file']} |" for x in r["api_routes"]]
    out.append("")

    out += [f"## Links to routes that do not exist ({len(r['dead_links'])})", ""]
    if r["dead_links"]:
        out += ["| Target | Where | Note |", "|---|---|---|"]
        out += [f"| `{x['target']}` | {x['file']}:{x['line']} | {x.get('note', '')} |" for x in r["dead_links"]]
    else:
        out.append("None found.")
    out.append("")

    out += [f"## Routes nothing links to ({len(r['orphan_routes'])})", "",
            "May still be reached by a redirect, middleware, an email link, or an external site.", ""]
    if r["orphan_routes"]:
        out += ["| Route | File |", "|---|---|"] + [f"| `{x['route']}` | {x['file']} |" for x in r["orphan_routes"]]
    else:
        out.append("None found.")
    out.append("")

    if r["convex_functions"]:
        out += [f"## Convex functions with no reference anywhere ({len(r['convex_unreferenced'])} of {r['convex_functions']})", "",
                "Webhook handlers, cron targets and functions called by string name elsewhere are legitimately absent here.", ""]
        if r["convex_unreferenced"]:
            out += ["| Function | Kind | Where |", "|---|---|---|"]
            out += [f"| `{x['module']}:{x['name']}` | {x['kind']} {x['wrapper']} | {x['file']}:{x['line']} |" for x in r["convex_unreferenced"]]
        else:
            out.append("None found.")
        out += ["", f"## Public Convex functions only called from other server code ({len(r['convex_server_only'])})", "",
                "Public but no screen calls them: either unwired, or should be internal.", ""]
        if r["convex_server_only"]:
            out += ["| Function | Where |", "|---|---|"]
            out += [f"| `{x['module']}:{x['name']}` | {x['file']}:{x['line']} |" for x in r["convex_server_only"]]
        else:
            out.append("None found.")
        out.append("")

    cov = r.get("coverage", [])
    applicable = [c for c in cov if c["state"] != "n/a"]
    found = [c for c in applicable if c["state"] == "detected"]
    out += [f"## Checklist coverage ({len(found)} of {len(applicable)} scanned items detected)", "",
            "A head start, not the whole checklist: these are the catalog items a pattern can look for.",
            "The rest of the catalog, and anything specific to this product type, needs a search by hand.",
            "\"Detected\" means matching code exists at that line, not that the feature works or is reachable.",
            "\"Mentioned only\" means the only match is prose (a policy page, FAQ or README), so the app",
            "talks about it and may not do it. \"Not found\" means no match under the usual names:",
            "search before reporting it missing.", ""]
    out.append("What the app appears to have: " + ", ".join(
        f"{k} ({'yes' if v else 'no'})" for k, v in r.get("signals", {}).items()) + ".")
    out += ["", "| Catalog section | Item | State | First evidence |", "|---|---|---|---|"]
    out += [f"| {c['section']} | {c['item']} | {'detected' if c['state'] == 'detected' else '**' + c['state'] + '**'} | {c['evidence']} |"
            for c in applicable]
    skipped = sorted({c["evidence"] for c in cov if c["state"] == "n/a"})
    if skipped:
        out += ["", "Sections skipped: " + "; ".join(skipped) + "."]
    out.append("")

    env = r["env"]
    missing = [e for e in env["referenced"] if not e["in_example"]]
    out += [f"## Environment variables ({len(env['referenced'])} referenced)", "",
            f"Example file: {env['example_file'] or '**none**'}. Not listed in it: {len(missing)}.", ""]
    if env["referenced"]:
        out += ["| Name | First seen | In example file |", "|---|---|---|"]
        out += [f"| `{e['name']}` | {e['first_seen']} | {'yes' if e['in_example'] else 'no'} |" for e in env["referenced"]]
    out.append("")

    stubs = r["stubs"]
    out += [f"## Stub markers ({len(stubs)})", ""]
    if stubs:
        by = {}
        for s in stubs:
            by.setdefault(s["kind"], []).append(s)
        for kind, items in sorted(by.items(), key=lambda kv: -len(kv[1])):
            out += [f"### {kind} ({len(items)})", ""]
            out += [f"- {s['file']}:{s['line']}  `{s['text'].replace('`', chr(39))}`" for s in items[:60]]
            if len(items) > 60:
                out.append(f"- ... {len(items) - 60} more")
            out.append("")
    else:
        out.append("None found.")
    return "\n".join(out) + "\n"


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    if not args or "-h" in argv or "--help" in argv:
        print(__doc__)
        return 0 if len(argv) > 1 else 2
    root = Path(args[0]).expanduser().resolve()
    if not root.is_dir():
        print(f"{root}: not a directory", file=sys.stderr)
        return 2
    result = scan(root)
    print(json.dumps(result, indent=2) if "--json" in argv else md(result))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
