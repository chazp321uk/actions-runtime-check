#!/usr/bin/env python3
"""actions-runtime-check: list the GitHub Actions in a repository that still declare a removed Node runtime.

usage: python3 check.py [repo-dir]        (default: current directory)

For every `uses: owner/repo@ref` in .github/workflows/*.yml it reads that action's own action.yml AT THE PINNED REF
and reports the runtime it declares. Composite actions are followed, so an action that looks fine but calls an old
one inside is reported too. Nothing is changed. Exit code 1 if anything on a removed runtime is found, else 0.
Standard library only; reads public repositories over HTTPS. Private actions and Docker actions are listed as
"not checked", never guessed.
"""
import glob, os, re, sys, urllib.request

REMOVED = {"node12", "node16", "node20"}
USES = re.compile(r"^\s*-?\s*uses:\s*['\"]?([\w.-]+)/([\w.-]+)((?:/[\w./-]+)?)@([\w./-]+)", re.M)
USING = re.compile(r"^\s*using:\s*['\"]?([\w.-]+)", re.M)
_cache = {}


def action_file(owner, repo, sub, ref):
    key = (owner, repo, sub, ref)
    if key not in _cache:
        _cache[key] = None
        for name in ("action.yml", "action.yaml"):
            try:
                with urllib.request.urlopen(f"https://raw.githubusercontent.com/{owner}/{repo}/{ref}{sub}/{name}", timeout=20) as r:
                    _cache[key] = r.read().decode("utf-8", "replace"); break
            except Exception:
                continue
    return _cache[key]


def runtime(text):
    m = USING.search(text or "")
    return m.group(1) if m else None


def walk(owner, repo, sub, ref, trail, out, depth=0):
    """Append (trail, runtime) for this action; follow composite actions up to 4 levels."""
    text = action_file(owner, repo, sub, ref); name = f"{owner}/{repo}{sub}@{ref}"
    if text is None: out.append((trail + [name], "not checked (private, missing, or a reusable workflow)")); return
    rt = runtime(text); out.append((trail + [name], rt or "not declared"))
    if rt == "composite" and depth < 4:
        for o, r, s, f in USES.findall(text): walk(o, r, s, f, trail + [name], out, depth + 1)


def check(repo_dir):
    rows = []
    for path in sorted(glob.glob(os.path.join(repo_dir, ".github", "workflows", "*.y*ml"))):
        seen = set()
        for o, r, s, f in USES.findall(open(path, encoding="utf-8", errors="replace").read()):
            if (o, r, s, f) in seen or s.startswith("/.github/workflows"): continue
            seen.add((o, r, s, f)); found = []; walk(o, r, s, f, [], found)
            rows += [(os.path.relpath(path, repo_dir), trail, rt) for trail, rt in found]
    return rows


def main():
    rows = check(sys.argv[1] if len(sys.argv) > 1 else ".")
    bad = [r for r in rows if r[2] in REMOVED]; unknown = [r for r in rows if r[2].startswith("not checked")]
    for path, trail, rt in bad: print(f"REMOVED RUNTIME  {rt:<7} {path}: {' -> '.join(trail)}")
    for path, trail, rt in unknown: print(f"not checked      {path}: {' -> '.join(trail)}")
    print(f"\n{len(rows)} action references read, {len(bad)} on a removed runtime ({', '.join(sorted(REMOVED))}), {len(unknown)} not checked.")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
