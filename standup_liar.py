#!/usr/bin/env python3
"""standup-liar: commits in, corporate out.

Reads your local git history and translates it into standup speak:
"fix login bug" becomes "remediated an emergent authentication edge
case to protect the end-user journey".

Reverse mode decodes corporate back into English, for when someone
else is talking.

100% local. No server, no account, no AI, no network code. Nothing
is uploaded or stored anywhere. Zero dependencies. Parody, obviously.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import subprocess
import sys
from pathlib import Path

__version__ = "0.1.0"

# first match wins: (pattern, corporate verb phrase, plain meaning)
RULES = [
    (r"\b(hotfix|urgent|please work|final final)\b",
     "executed a time-critical remediation sprint on", "panicked, then fixed it"),
    (r"\brevert\b", "strategically rolled back", "undid it"),
    (r"\bwip\b|\bwork in progress\b", "continued the exploratory spike on",
     "not finished, do not look at it"),
    (r"\btypo\b|\bspelling\b", "optimised stakeholder-facing microcopy in",
     "fixed a typo"),
    (r"\bfix(es|ed)?\b|\bbug\b|\bbroken\b",
     "remediated an emergent edge case in", "fixed a bug"),
    (r"\brefactor\b|\bcleanup\b|\bclean up\b",
     "drove a strategic modernisation of", "moved code around"),
    (r"\btest(s|ing)?\b", "strengthened quality-assurance alignment across",
     "wrote or fixed tests"),
    (r"\bdocs?\b|\breadme\b", "elevated the knowledge-sharing ecosystem around",
     "edited docs"),
    (r"\b(css|ui|style|layout|button|color|colour)\b",
     "polished the end-user visual journey across", "moved pixels"),
    (r"\b(api|endpoint|request|response)\b",
     "advanced the integration surface for", "touched the API"),
    (r"\b(db|database|sql|migration|schema)\b",
     "evolved the data persistence layer for", "touched the database"),
    (r"\b(auth|login|password|session|token)\b",
     "hardened the identity experience around", "touched login"),
    (r"\b(perf|performance|speed|cache|optimi[sz]e)\b",
     "unlocked meaningful performance synergies in", "made it faster, hopefully"),
    (r"\b(deps?|dependencies|upgrade|bump)\b",
     "future-proofed the dependency ecosystem for", "updated packages"),
    (r"\bremove|delete|drop\b", "sunsetted legacy surface area in", "deleted stuff"),
    (r"\bmerge\b", "harmonised parallel workstreams in", "merged a branch"),
    (r"\b(add|feat|feature|implement|introduce|new)\b",
     "shipped net-new value in the form of", "added something"),
    (r"\bupdate|change|tweak\b", "iterated on", "changed something"),
]

TEMPLATES = [
    "{verb} {thing}, unblocking downstream stakeholders",
    "{verb} {thing} to drive cross-functional outcomes",
    "{verb} {thing}, in alignment with the roadmap",
    "{verb} {thing} as part of our ongoing optimisation journey",
    "{verb} {thing}, moving the needle on key deliverables",
    "{verb} {thing} to unlock scalable, robust value",
]

BLOCKERS = [
    "No blockers. Momentum is strong and morale is synergistic.",
    "No blockers, pending alignment from stakeholders who have not replied.",
    "One soft blocker: awaiting input. Circling back at EOD.",
]
TODAYS = [
    "Continuing momentum on the above. Deep dive scheduled, bandwidth permitting.",
    "Pushing the roadmap forward. Will touch base async with learnings.",
    "Iterating based on feedback and driving the next milestone to done.",
]

# corporate -> English, longest phrases first
DECODER = [
    ("per my last email", "as I already told you"),
    ("circle back", "talk about it later"),
    ("circling back", "talking about it later"),
    ("touch base", "talk"),
    ("touching base", "talking"),
    ("low-hanging fruit", "the easy stuff"),
    ("move the needle", "make a difference"),
    ("moving the needle", "making a difference"),
    ("deep dive", "proper look"),
    ("at the end of the day", "in the end"),
    ("going forward", "from now on"),
    ("best practices", "the usual way"),
    ("core competencies", "things we are good at"),
    ("value-add", "useful bit"),
    ("action items", "tasks"),
    ("deliverables", "things to hand over"),
    ("stakeholders", "people involved"),
    ("bandwidth", "time"),
    ("synergize", "work together"), ("synergise", "work together"),
    ("synergies", "benefits"), ("synergy", "benefit"),
    ("leverage", "use"), ("leveraging", "using"),
    ("alignment", "agreement"), ("aligned", "agreed"),
    ("streamline", "simplify"), ("streamlining", "simplifying"),
    ("optimize", "improve"), ("optimise", "improve"),
    ("optimizing", "improving"), ("optimising", "improving"),
    ("robust", "sturdy"), ("scalable", "grows without breaking"),
    ("ecosystem", "collection of stuff"), ("holistic", "whole-picture"),
    ("paradigm", "way of doing things"), ("pivot", "change direction"),
    ("roadmap", "plan"), ("learnings", "lessons"),
    ("sunset", "shut down"), ("sunsetting", "shutting down"),
    ("EOD", "end of today"), ("async", "not in a meeting"),
    ("blocker", "problem"), ("blockers", "problems"),
    ("bandwidth permitting", "if there is time"),
]


def clean(subject: str) -> str:
    s = re.sub(r"^\w+(\([^)]*\))?!?:\s*", "", subject.strip())  # feat(scope):
    s = s.strip(" .")
    return s[0].lower() + s[1:] if s else s


def _pick(options, seed: str) -> str:
    return options[int(hashlib.sha256(seed.encode()).hexdigest(), 16) % len(options)]


def translate(subject: str) -> str:
    thing = clean(subject)
    low = subject.lower()
    for pattern, verb, _plain in RULES:
        if re.search(pattern, low):
            # drop the matched lead verb from the thing when it starts with it
            thing = re.sub(r"\s+bug$", "", thing)
            thing = re.sub(r"^(fix|add|update|remove|delete|refactor|revert|"
                           r"implement|introduce|change|tweak|merge|wip|hotfix)\s+", "",
                           thing, flags=re.I)
            return _pick(TEMPLATES, subject).format(verb=verb.capitalize(),
                                                     thing=thing)
    return _pick(TEMPLATES, subject).format(
        verb="Drove meaningful progress on", thing=thing)


def decode(text: str) -> str:
    out = text
    for phrase, plain in sorted(DECODER, key=lambda kv: -len(kv[0])):
        out = re.sub(rf"\b{re.escape(phrase)}\b", plain, out, flags=re.I)
    return out


def commits(repo: str, since: str, author: str | None, limit: int) -> list[str]:
    cmd = ["git", "-C", repo, "log", f"--since={since}", f"-n{limit}",
           "--no-merges", "--pretty=format:%s"]
    if author:
        cmd.append(f"--author={author}")
    out = subprocess.run(cmd, capture_output=True, text=True)
    if out.returncode != 0:
        sys.exit(f"not a git repo: {repo}\n{out.stderr.strip()}")
    return [l for l in out.stdout.splitlines() if l.strip()]


def standup(subjects: list[str]) -> dict:
    yesterday = [translate(s) for s in subjects]
    panic = sum(1 for s in subjects
                if re.search(r"\b(hotfix|revert|wip|broken|urgent)\b", s, re.I))
    buzz = sum(len(re.findall(
        r"synerg|stakeholder|alignment|roadmap|deliverable|scalable|robust|"
        r"ecosystem|journey|unlock|needle|momentum|bandwidth|learnings",
        line, re.I)) for line in yesterday)
    seed = "|".join(subjects) or "empty"
    return {
        "commits": len(subjects),
        "yesterday": yesterday or [
            "Focused on strategic thinking and stakeholder alignment "
            "(no commits found in the window)"],
        "today": _pick(TODAYS, seed),
        "blockers": BLOCKERS[2] if panic else _pick(BLOCKERS[:2], seed),
        "bs_score": min(100, round(buzz / max(len(yesterday), 1) * 34)),
        "originals": subjects,
    }


def render_text(r: dict, show_originals: bool = False) -> str:
    lines = ["\n  🤥 STANDUP-LIAR  -  your update, corporate edition\n",
             "  Yesterday:"]
    for i, line in enumerate(r["yesterday"]):
        lines.append(f"    - {line}.")
        if show_originals and i < len(r["originals"]):
            lines.append(f"      (actually: {r['originals'][i]})")
    lines += [f"\n  Today:\n    - {r['today']}",
              f"\n  Blockers:\n    - {r['blockers']}",
              f"\n  BS score: {r['bs_score']}/100 across {r['commits']} commits.",
              "\n  Parody. Nothing was uploaded or stored; this ran locally.\n"]
    return "\n".join(lines)


def render_markdown(r: dict) -> str:
    out = ["# 🤥 Standup update\n", "**Yesterday:**"]
    out += [f"- {line}." for line in r["yesterday"]]
    out += [f"\n**Today:** {r['today']}", f"\n**Blockers:** {r['blockers']}",
            f"\n_BS score: {r['bs_score']}/100. Generated locally by "
            "[standup-liar](https://github.com/muditgauniyaal/standup-liar). "
            "Parody, nothing uploaded._"]
    return "\n".join(out)


def render_card(r: dict) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="640" height="330" viewBox="0 0 640 330">
<style>.title{{font:700 30px system-ui,sans-serif;fill:#fff}}
.label{{font:15px system-ui,sans-serif;fill:#aaa}}
.score{{font:700 72px system-ui,sans-serif;fill:#fff}}
.foot{{font:13px system-ui,sans-serif;fill:#888}}</style>
<rect width="640" height="330" rx="16" fill="#141414"/>
<text x="32" y="56" class="title">🤥 Standup-Liar</text>
<text x="32" y="92" class="label">{r["commits"]} commits, translated into corporate</text>
<text x="32" y="196" class="score">{r["bs_score"]}/100</text>
<text x="32" y="232" class="label">BS score</text>
<rect x="32" y="252" width="520" height="14" rx="7" fill="#2a2a2a"/>
<rect x="32" y="252" width="{5.2 * r["bs_score"]:.0f}" height="14" rx="7" fill="#3e9bff"/>
<text x="32" y="306" class="foot">{html.escape(r["blockers"])}</text>
</svg>
'''


def main(argv=None) -> None:
    p = argparse.ArgumentParser(
        prog="standup-liar",
        description="Commits in, corporate out. 100% local parody.")
    p.add_argument("repo", nargs="?", default=".",
                   help="path to a git repo (default: current directory)")
    p.add_argument("--since", default="yesterday",
                   help="git log window, e.g. 'yesterday', '3 days ago' (default yesterday)")
    p.add_argument("--author", help="only your commits (git author pattern)")
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--show-originals", action="store_true",
                   help="show what you actually did, under each line")
    p.add_argument("--reverse", metavar="TEXT",
                   help="decode corporate speak back into English and exit")
    p.add_argument("--demo", action="store_true",
                   help="run on fictional demo commits, no repo needed")
    p.add_argument("--markdown", action="store_true")
    p.add_argument("--json", action="store_true")
    p.add_argument("--card", metavar="PATH", help="write a shareable SVG card")
    p.add_argument("--version", action="version",
                   version=f"standup-liar {__version__}")
    a = p.parse_args(argv)
    if a.reverse:
        print(decode(a.reverse))
        return
    if a.demo:
        subjects = ["fix login bug", "wip checkout page", "refactor api client",
                    "update README", "hotfix: please work",
                    "add dark mode toggle", "fix typo in pricing page"]
    else:
        subjects = commits(a.repo, a.since, a.author, a.limit)
    result = standup(subjects)
    if a.card:
        Path(a.card).write_text(render_card(result), encoding="utf-8")
        print(f"card written: {a.card}", file=sys.stderr)
    if a.json:
        print(json.dumps(result, indent=2))
    elif a.markdown:
        print(render_markdown(result))
    else:
        print(render_text(result, show_originals=a.show_originals))


if __name__ == "__main__":
    main()
