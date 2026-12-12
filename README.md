<p align="center"><img src="assets/logo.svg" alt="standup-liar" width="720"></p>

**Commits in, corporate out.**

Point it at a repo and it translates your actual git history into standup speak. `fix login bug` becomes *"Remediated an emergent edge case in login, moving the needle on key deliverables."* `wip checkout page` becomes *"Continued the exploratory spike on checkout page to unlock scalable, robust value."*

Reverse mode decodes corporate back into English, for when someone else is talking.

![Example card](examples/standup-card.svg)

## Run it

```bash
git clone https://github.com/muditgauniyaal/standup-liar
cd standup-liar
python3 standup_liar.py /path/to/repo
python3 standup_liar.py --demo              # fictional commits, no repo needed
python3 standup_liar.py . --show-originals  # corporate line, truth underneath
python3 standup_liar.py --reverse "Let's circle back and leverage synergies, bandwidth permitting."
# -> Let's talk about it later and use benefits, if there is time.
```

Or install it:

```bash
pipx install git+https://github.com/muditgauniyaal/standup-liar
standup-liar . --since "3 days ago" --author yourname
```

Python 3.10+, zero dependencies. Output is deterministic: same commits, same lies, every run. No AI involved, just an honest dictionary of dishonest phrases.

You get Yesterday (translated), Today (momentum, obviously), Blockers (none, unless your commits contain `hotfix`, `revert` or `wip`, in which case there is one soft blocker), and a BS score out of 100. `--markdown` for pasting into Slack, `--json` for machines, `--card` for a shareable SVG.

## Privacy

Local only. There is no server, no account, no telemetry and no network call in this tool. Nothing you run it on is uploaded, stored, logged or seen by anyone but you. The only file it ever writes is a card you explicitly ask for with `--card`.

## Tests

```bash
python3 -m unittest discover -s tests
```

## Disclaimer

Provided "as is", without warranty of any kind. This is a parody tool for information and entertainment. The author is not responsible for anything that follows from using it: not for decisions you make, conclusions you draw, standups you give, data you lose, or outcomes of any kind, including your manager recognising the output. You use it entirely at your own risk. Tell your team the truth; use this for the laugh.

## Support

If this was useful or made you laugh, there is a tip jar at [ko-fi.com/muditgauniyaal](https://ko-fi.com/muditgauniyaal).

MIT. Roast responsibly.
