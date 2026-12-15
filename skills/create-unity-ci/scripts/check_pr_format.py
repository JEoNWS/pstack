#!/usr/bin/env python3
"""Check a pull request's title and body against the pstack PR format.

Reads PR_TITLE and PR_BODY, plus the repo's settings PR_LANG (a key of
LETTERS) and PR_REQUIRED_HEADINGS (comma-separated names from HEADINGS, may be
empty), all from the environment. Prints one line per problem, each saying how
to fix it, and exits 1 if there is any. A bad setting exits 2. Standard
library only, so it runs on a bare GitHub runner.
"""

import os
import re
import sys

TYPES = ("feat", "fix", "refactor", "docs", "test", "build", "chore", "ci", "perf", "style", "revert")
# The `##` headings of skills/poteto-mode/playbooks/opening-a-pr.md, in order.
HEADINGS = ("Why", "What changed", "Scope", "Tradeoffs", "Blast Radius", "Verification")
LETTERS = {
    "ko": re.compile(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]"),  # Hangul syllables and jamo
    "en": re.compile(r"[A-Za-z]"),
}
# Korean PR bodies in JEoNWS/pstack measured 0.65 and 0.72 Hangul; OpenSea PR #2 (English) measured 0.02.
MIN_SHARE = 0.5
FENCED_CODE = re.compile(r"(?s)```.*?```|~~~.*?~~~")


def check_title(title):
    m = re.fullmatch(r"(\w+)(?:\(([^()]*)\))?!?: (\S.*)", title.strip())
    if not m:
        return [f"title `{title}` is not `type(scope): subject`: write it like `fix(login): reject empty passwords`."]
    kind, scope, subject = m.groups()
    errors = []
    if kind not in TYPES:
        errors.append(f"title type `{kind}` is not one of {', '.join(TYPES)}: pick the one that fits.")
    if not scope or not scope.strip():
        errors.append(f"title has no scope: put the area in parentheses, like `{kind}(<scope>): {subject}`.")
    return errors


def check_headings(body, required):
    found = re.findall(r"(?m)^## +(.+?)\s*$", FENCED_CODE.sub("", body))
    errors = []
    last = -1
    for name in found:
        if name not in HEADINGS:
            errors.append(f"heading `## {name}` is not in the list: use only {', '.join('`## ' + h + '`' for h in HEADINGS)}.")
            continue
        index = HEADINGS.index(name)
        if index <= last:
            errors.append(f"heading `## {name}` is out of order or repeated: keep one of each, in the order {', '.join(HEADINGS)}.")
        last = max(last, index)
    for name in required:
        if name not in found:
            errors.append(f"heading `## {name}` is missing: add it, it is required.")
    return errors


def check_language(body, lang):
    # Code, URLs and headings are not prose in the PR's language, so they don't count.
    prose = re.sub(r"`[^`\n]*`|https?://\S+|^#+ .*$", "", FENCED_CODE.sub("", body), flags=re.M)
    letters = [c for c in prose if c.isalpha()]
    if not letters:
        return []
    share = sum(1 for c in letters if LETTERS[lang].match(c)) / len(letters)
    if share >= MIN_SHARE:
        return []
    return [f"body is not written in `{lang}`: {share:.0%} of its letters outside code, URLs and headings are `{lang}`, under the {MIN_SHARE:.0%} minimum. Rewrite the prose in `{lang}`, with code, paths and identifiers in backticks."]


def check(title, body, lang, required):
    return check_title(title) + check_headings(body, required) + check_language(body, lang)


def bad_setting(message):
    print(message, file=sys.stderr)
    return 2


def main():
    lang = os.environ.get("PR_LANG", "")
    if lang not in LETTERS:
        return bad_setting(f"PR_LANG is `{lang}`: set it to one of {', '.join(LETTERS)} in the workflow env.")
    if "PR_REQUIRED_HEADINGS" not in os.environ:
        return bad_setting("PR_REQUIRED_HEADINGS is not set: set it in the workflow env, like `Why,Verification`.")
    required = [h.strip() for h in os.environ["PR_REQUIRED_HEADINGS"].split(",") if h.strip()]
    unknown = [h for h in required if h not in HEADINGS]
    if unknown:
        return bad_setting(f"PR_REQUIRED_HEADINGS names {', '.join(unknown)}, which are not in {', '.join(HEADINGS)}.")
    errors = check(os.environ.get("PR_TITLE", ""), os.environ.get("PR_BODY", ""), lang, required)
    for e in errors:
        print(f"PR format: {e}")
    if not errors:
        print("PR format: ok")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
