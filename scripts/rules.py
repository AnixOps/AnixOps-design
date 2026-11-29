#!/usr/bin/env python3
"""Keep rule numbers in guidelines/*.md stable and machine readable.

A rule is a list item or line that starts with a bold id (`- **A1** ...`,
`- **W1 Title.** ...`). An id is one or two capital letters and a number.
Table rows such as actions.md's emphasis levels E1-E4, scope levels S1-S4 and
destructive tiers T0-T3 are definitions of a scale, not "must" rules, and are
ignored (actions.md S1-S4 would collide with its scope rules S1-S4). Ids are scoped to their file:
the full id is `<file-stem>:<id>`, so `actions:T1` and `terminology:T1` differ.
Lines inside code fences are ignored.

A retired rule keeps its number in the guideline, with the text starting
"Retired" (optionally in parentheses): `- **A9** Retired. Use A2.` It stays
defined, so the ledger keeps it, but it is left out of rules.json.

Generates guidelines/rules.json (what clients vendor) and appends new ids to
guidelines/rule-ids.txt (append-only ledger of every id ever defined).

Usage:
  rules.py            rewrite rules.json, append new ids to rule-ids.txt
  rules.py --check    fail if the guidelines, rules.json and the ledger disagree
  rules.py --self-test
"""
import argparse
import json
import os
import re
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
RULE = re.compile(r"^\s*(?:[-*]\s+)?\*\*([A-Z]{1,2}[0-9]+)(?=[\s*])(.*)$")
HEADING = re.compile(r"^##\s+(.*?)\s*$")
RETIRED = re.compile(r"^\(?\s*retired\b", re.I)


def strip_md(s):
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = s.replace("**", "").replace("`", "")
    s = re.sub(r"(?<![\w*])\*([^*\s][^*]*)\*(?!\w)", r"\1", s)
    return re.sub(r"\s+", " ", s).strip()


def first_sentence(s):
    s = strip_md(s)
    m = re.search(r"[。！？]|[.!?](?=\s|$)", s)
    return s[: m.end()] if m else s


def parse(stem, text):
    """Return (rules, ids_in_order, retired_ids) for one guideline file."""
    lines = text.split("\n")
    rules, ids, retired = [], [], set()
    section, fence = "", False
    for i, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            fence = not fence
            continue
        if fence:
            continue
        h = HEADING.match(line)
        if h:
            section = strip_md(h.group(1))
            continue
        m = RULE.match(line)
        if not m:
            continue
        rid, rest = m.group(1), m.group(2)
        ids.append(rid)
        body = rest
        j = i + 1
        while j < len(lines) and lines[j].strip() and not RULE.match(lines[j]) \
                and not lines[j].lstrip().startswith(("#", "|", "```")):
            body += " " + lines[j].strip()
            j += 1
        # "**A1** text" or "**W1 Title.** text": the id is not part of the text
        sentence = first_sentence(re.sub(r"^\*\*", "", body.lstrip()))
        if RETIRED.match(sentence):
            retired.add(rid)
        rules.append({"id": stem + ":" + rid, "section": section, "text": sentence})
    return rules, ids, retired


def collect(files):
    """files: {relative path: text}. Return (rules, defined ids, errors)."""
    rules, defined, errors = [], set(), []
    for path in sorted(files):
        stem = os.path.splitext(os.path.basename(path))[0]
        found, ids, retired = parse(stem, files[path])
        for rid in sorted({x for x in ids if ids.count(x) > 1}):
            errors.append("%s defines %s more than once (rule numbers are file-scoped and unique)" % (path, rid))
        for r in found:
            defined.add(r["id"])
            if r["id"].split(":")[1] in retired:
                continue
            r["file"] = path
            rules.append(r)
    rules.sort(key=lambda r: r["id"])
    return rules, defined, errors


def render(rules, version):
    out = [{"id": r["id"], "file": r["file"], "section": r["section"], "text": r["text"]} for r in rules]
    return json.dumps({"version": version, "rules": out}, ensure_ascii=False, indent=2) + "\n"


def parse_ledger(text):
    return [l.strip() for l in text.split("\n") if l.strip()]


def check(files, rules_json, ledger_text, version):
    rules, defined, errors = collect(files)
    if rules_json != render(rules, version):
        errors.append("guidelines/rules.json is stale: run `python3 scripts/rules.py` and commit it")
    ledger = set(parse_ledger(ledger_text))
    for rid in sorted(ledger - defined):
        errors.append("%s is in guidelines/rule-ids.txt but no longer defined: a retired rule stays in "
                      "its guideline with the text starting \"Retired\"; numbers are never reused" % rid)
    for rid in sorted(defined - ledger):
        errors.append("%s is defined in the guidelines but missing from guidelines/rule-ids.txt: "
                      "run `python3 scripts/rules.py`" % rid)
    return errors


def load(root):
    files = {}
    gdir = os.path.join(root, "guidelines")
    for name in sorted(os.listdir(gdir)):
        if name.endswith(".md"):
            with open(os.path.join(gdir, name), encoding="utf-8") as f:
                files["guidelines/" + name] = f.read()
    with open(os.path.join(root, "package.json"), encoding="utf-8") as f:
        version = json.load(f)["version"]
    return files, version


def read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return ""


def self_test():
    a = "# A\n\n## 1. One\n\n- **A1** First rule. More text\n  on a second line.\n- **A2 Titled.** Body here.\n"
    b = a + "\n| **E1 Primary** | The one thing. Extra | x |\n"
    base = {"guidelines/a.md": a}
    rules, defined, errs = collect(base)
    assert not errs and defined == {"a:A1", "a:A2"}, (defined, errs)
    assert rules[0]["text"] == "First rule." and rules[0]["section"] == "1. One"
    assert rules[1]["text"] == "Titled." and rules[1]["file"] == "guidelines/a.md"
    version = "9.9.9"
    good_json = render(rules, version)
    good_ledger = "a:A1\na:A2\n"
    assert check(base, good_json, good_ledger, version) == []

    def expect(label, errors, needle):
        assert any(needle in e for e in errors), "%s: no error containing %r in %r" % (label, needle, errors)

    expect("duplicate", check({"guidelines/a.md": a + "- **A1** Again.\n"}, good_json, good_ledger, version),
           "more than once")
    expect("stale", check(base, good_json.replace("First rule.", "Old."), good_ledger, version), "stale")
    expect("stale version", check(base, good_json, good_ledger, "1.0.0"), "stale")
    expect("removed", check({"guidelines/a.md": a.replace("- **A2 Titled.** Body here.\n", "")},
                            render(collect({"guidelines/a.md": a.replace("- **A2 Titled.** Body here.\n", "")})[0], version),
                            good_ledger, version), "a:A2 is in")
    expect("unledgered", check(base, good_json, "a:A1\n", version), "a:A2 is defined")
    # ids are file-scoped: the same id in two files is fine
    two = {"guidelines/a.md": a, "guidelines/b.md": "## S\n- **A1** Other.\n"}
    r2, d2, e2 = collect(two)
    assert not e2 and "b:A1" in d2 and "a:A1" in d2
    # retired rules stay defined (ledger keeps them) but leave rules.json
    ret = "## S\n- **A1** Retired. Use A2.\n- **A2** Live.\n"
    r3, d3, e3 = collect({"guidelines/a.md": ret})
    assert [r["id"] for r in r3] == ["a:A2"] and d3 == {"a:A1", "a:A2"} and not e3
    assert check({"guidelines/a.md": ret}, render(r3, version), "a:A1\na:A2\n", version) == []
    # table rows (scale definitions) and code fences do not define rules
    r4, d4, _ = collect({"guidelines/a.md": b + "\n```\n- **Z9** in a fence\n```\n"})
    assert d4 == {"a:A1", "a:A2"}
    print("rules.py self-test: ok")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--root", default=ROOT)
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return
    files, version = load(args.root)
    jpath = os.path.join(args.root, "guidelines", "rules.json")
    lpath = os.path.join(args.root, "guidelines", "rule-ids.txt")
    if args.check:
        errors = check(files, read(jpath), read(lpath), version)
        if errors:
            sys.exit("Rule numbers are not stable:\n  " + "\n  ".join(errors))
        print("rule numbers: ok")
        return
    rules, defined, errors = collect(files)
    if errors:
        sys.exit("\n".join(errors))
    with open(jpath, "w", encoding="utf-8") as f:
        f.write(render(rules, version))
    ledger = set(parse_ledger(read(lpath))) | defined
    with open(lpath, "w", encoding="utf-8") as f:
        f.write("".join(i + "\n" for i in sorted(ledger)))
    print("rules.json: %d rules; rule-ids.txt: %d ids" % (len(rules), len(ledger)))


if __name__ == "__main__":
    main()
