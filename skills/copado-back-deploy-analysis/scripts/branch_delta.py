#!/usr/bin/env python3
"""Compare a lower-environment branch with a higher one and report what a back promotion would bring.

Usage:
    branch_delta.py REPO_DIR LOWER_REF UPPER_REF [--story-regex 'US-\\d+'] [--json]

Example:
    branch_delta.py ./repo origin/dev2 origin/main

Reports:
  1. Commits on UPPER not on LOWER, attributed to user stories (by commit subject).
  2. Components each story changes, and which stories share components.
  3. Custom fields that exist only on UPPER, and which changed files reference them.
  4. The reverse delta (commits only on LOWER), which a back promotion does not carry.

Refs must already be fetched (git fetch origin <branch>). Read-only: never modifies the repo.
"""
import argparse
import collections
import itertools
import json
import os
import re
import subprocess
import sys


def git(repo, *args):
    env = dict(os.environ, GIT_PAGER="cat", GIT_TERMINAL_PROMPT="0")
    p = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, env=env)
    if p.returncode != 0:
        sys.exit(f"git {' '.join(args)} failed: {p.stderr.strip()}")
    return p.stdout


FIELD_RE = re.compile(r"(?:^|/)objects/([^/]+)/fields/([^/]+)\.field-meta\.xml$")


def field_name(path):
    m = FIELD_RE.search(path)
    return f"{m[1]}.{m[2]}" if m else None


def attribute(repo, rng, story_re):
    """Map story id -> set of files, from commits in rng. Merge commits are skipped for attribution."""
    out = git(repo, "log", "--reverse", "--format=@@%h\t%s", "--name-only", rng)
    stories = collections.defaultdict(set)
    commits = []
    cur = None
    for line in out.splitlines():
        if line.startswith("@@"):
            sha, _, subject = line[2:].partition("\t")
            commits.append((sha, subject))
            m = story_re.search(subject)
            cur = m[0] if m and not subject.startswith("Merging") else None
        elif line.strip() and cur:
            stories[cur].add(line.strip())
    return commits, stories


def short(path):
    parts = path.split("/")
    if "lwc" in parts or "aura" in parts:
        i = parts.index("lwc" if "lwc" in parts else "aura")
        return "/".join(parts[i:i + 2])
    return parts[-1].replace("-meta.xml", "")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo")
    ap.add_argument("lower")
    ap.add_argument("upper")
    ap.add_argument("--story-regex", default=r"US-\d+")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    story_re = re.compile(a.story_regex)

    fwd = f"{a.lower}..{a.upper}"
    rev = f"{a.upper}..{a.lower}"
    commits, stories = attribute(a.repo, fwd, story_re)
    rcommits, rstories = attribute(a.repo, rev, story_re)

    upper_files = set(git(a.repo, "ls-tree", "-r", "--name-only", a.upper).splitlines())
    lower_files = set(git(a.repo, "ls-tree", "-r", "--name-only", a.lower).splitlines())
    new_fields = sorted({field_name(f) for f in upper_files if field_name(f)} -
                        {field_name(f) for f in lower_files if field_name(f)})

    # Files changed on UPPER relative to LOWER (added or modified), checked for references to UPPER-only fields.
    status = git(a.repo, "diff", "--name-status", a.lower, a.upper).splitlines()
    changed = [l.split("\t")[-1] for l in status if l and l[0] in "AMR"]
    owner = collections.defaultdict(set)
    for s, fs in stories.items():
        for f in fs:
            owner[f].add(s)
    refs = []
    scan = ("layouts/", "flows/", "lwc/", "aura/", "classes/", "triggers/", "profiles/",
            "permissionsets/", "flexipages/", "validationRules/", "quickActions/")
    for f in changed:
        if f not in upper_files or not any(k in f for k in scan):
            continue
        text = git(a.repo, "show", f"{a.upper}:{f}")
        hit = []
        for nf in new_fields:
            if f.endswith(f"/{nf.split('.')[0]}/fields/{nf.split('.')[1]}.field-meta.xml"):
                continue
            # Qualified match is exact. Bare-name match is a hint only (can be a different object's field).
            if re.search(rf"\b{re.escape(nf)}\b", text):
                hit.append(nf)
            elif re.search(rf"\b{re.escape(nf.split('.')[1])}\b", text):
                hit.append(nf + " (bare name, verify object)")
        if hit:
            refs.append({"file": short(f), "references": hit, "stories": sorted(owner.get(f, []))})

    overlap = []
    for x, y in itertools.combinations(sorted(stories), 2):
        shared = sorted({short(f) for f in stories[x] & stories[y]})
        if shared:
            overlap.append({"stories": [x, y], "shared": shared})

    result = {
        "commits_missing_from_lower": len(commits),
        "stories": {s: sorted(short(f) for f in fs) for s, fs in sorted(stories.items())},
        "overlap": overlap,
        "fields_only_on_upper": new_fields,
        "cross_story_references": refs,
        "reverse_delta_stories": sorted(rstories),
        "reverse_delta_commits": len(rcommits),
    }
    if a.json:
        print(json.dumps(result, indent=2))
        return
    print(f"{len(commits)} commits on {a.upper} are missing from {a.lower}\n")
    print("== Stories and components")
    for s, comps in result["stories"].items():
        print(f"{s}: {len(comps)} files: {', '.join(comps)}")
    print("\n== Stories sharing components")
    for o in overlap:
        print(f"{o['stories'][0]} + {o['stories'][1]}: {', '.join(o['shared'])}")
    print(f"\n== Fields only on {a.upper}\n" + (", ".join(new_fields) or "none"))
    print("\n== Changed files referencing those fields")
    for r in refs:
        print(f"{r['file']} -> {', '.join(r['references'])}  [stories: {', '.join(r['stories']) or 'unattributed'}]")
    print(f"\n== Reverse delta (only on {a.lower}, not carried by a back promotion)")
    print(f"{len(rcommits)} commits; stories: {', '.join(result['reverse_delta_stories']) or 'none'}")


if __name__ == "__main__":
    main()