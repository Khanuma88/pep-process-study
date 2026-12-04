# Worklog

Step-by-step log of the work, in the order it happened, with the commands, decisions, problems and checks.
All work was done on 2026-12-04, with an AI assistant (Claude) writing code and text; every claim was
checked against the primary sources named below, and the numbers come from the program, not from the assistant.
Times are not recorded; the order is.

## 1. Understand the assignment

* Read the homework: four report parts (stakeholder map, process in data, trace one change, interpretation)
  plus the repository part (layout, pinned commit, Linux toolchain, lockfile, Ruff, worklog, links).
* Decisions:
  * Language: **Python 3.13, standard library only** for the analysis. Reason: the README toolchain must be
    complete and exact, and fewer dependencies means fewer ways for the reviewer's container to differ.
    The only third-party package is Ruff (formatter and linter), pinned in `uv.lock`.
  * The studied repository is **never checked out**. Files are read with `git cat-file --batch` at the
    pinned commit and history with `git log <pinned commit>`, which satisfies the "three things" check
    in section 3.1 of the assignment.
  * The report is **generated from a template**, so that "every number comes from the code" is enforced rather
    than promised: an unknown placeholder fails the build and `check` fails when a committed number is stale.

## 2. Choose the snapshot (pinned commit)

```sh
mkdir -p work && cd work
git clone --quiet https://github.com/python/peps.git peps
cd peps && git log -1 --format='%H %cI' && git rev-list --count HEAD
# 11c90dd248b4d144a8ded297c40d14685087730f 2026-12-01T18:03:37+00:00
# 11735
```

* Pinned `11c90dd248b4d144a8ded297c40d14685087730f` (latest commit of the default branch on 2026-12-04, dated 2026-12-01).
* Hard-coded in `pepstudy/config.py`, written in the README and the report.

## 3. Explore the data (dead ends included)

```sh
P=11c90dd248b4d144a8ded297c40d14685087730f
git ls-tree --name-only $P peps/ | sed 's/.*\.//' | sort | uniq -c    # 749 .rst, 17 png, 6 svg, ...
for f in $(git ls-tree --name-only $P peps/ | grep 'pep-[0-9]*\.rst$'); do git show $P:$f | awk '/^$/{exit} {print}'; done > /tmp/headers.txt
grep -c '^PEP:' /tmp/headers.txt                    # 748
grep '^Status:' /tmp/headers.txt | sort | uniq -c | sort -rn
```

* 749 `.rst` files in `peps/`, 748 of them PEPs (the other is `contents.rst`). All have the full header.
* Status values: 9 official ones plus **`April Fool!`** (PEP 401) and three entries padded with extra spaces
  (`Status:         Superseded`, same for Type) in PEPs 354, 3143, 3148.
* `Author:` fields are `Name <email>` lists separated by commas; one group entry ("The Python core team and
  community", PEP 13) and two names with ", Jr." that a naive comma split would break (PEPs 160, 205).
* 373 distinct raw names; near-duplicates found by comparing last names: *Seth Larson / Seth Michael Larson*
  (same person, merged by an explicit alias) and *Marc-André / Marc-Andre* (merged by accent folding).
  Other same-surname pairs (e.g. two different Smiths) are different people and stay separate.

## 4. Rebuild status history from Git

* Problem: the PEP files moved (`pep-NNNN.txt` -> `.rst` -> `peps/pep-NNNN.rst`), and `Status:` changes are
  the only record of when a decision happened.
* Dead end 1: `git log --follow -S'text' -- peps/pep-0001.rst` printed **nothing** (pickaxe and `--follow`
  do not combine reliably here). Fix: pass all three historic paths explicitly
  (`-- pep-0001.txt pep-0001.rst peps/pep-0001.rst`) and use `--no-renames`.
* Decision: one pass over `git log --reverse --no-renames -U0 -p` restricted to `pep-NNNN.txt|rst`, parsing
  `Status:` lines in diff hunks that start in the first 40 lines of the file (header only). A rename shows up as
  delete + add with the same status, so only *changes* of the last known status are recorded.
* Dates use the commit timestamp in **UTC**.
* Result: 753 PEP numbers in history, 5 without a file at the pinned commit (ignored). Runs in about 5 seconds.

## 5. Write the code

Order: `config.py` (pinned commit, paths, process dates) -> `gitio.py` (all git calls, ignoring global git config)
-> `headers.py` (parsing, cleaning log) -> `history.py` -> `metrics.py` -> `render.py` and `__main__.py`.
Decisions on definitions are in the report, section 0. Notes on things that went wrong:

* A first version counted "variants folded" for every name containing a period (e.g. "Eric V. Smith"). Fixed by
  comparing with the same normalisation minus accents/alias, so only real accent or alias changes are counted.
* The first strict render failed with `KeyError: 'd2_n'`: a scalar I referenced in the template had never been
  created (my edit to `metrics.py` had silently not applied). Strict rendering caught it; fixed in `_delegates`.
* Ruff findings: en dashes in strings (replaced by `n/a` and ASCII hyphens), a variable named `credits` shadowing a
  builtin (renamed `author_credits`), unsorted imports (fixed).

## 6. Process-change dates and PEP 1's own history

* Dates are taken from the PEPs, not from memory: GitHub move 2017-02-10 (note at the top of PEP 512), the BDFL
  stepped down July 2018 (PEP 13, "Creation of this document"), first council election voting ended 2019-02-04
  (PEP 8100).
* Documentation changes are found by pickaxe on PEP 1's three historic paths:

```sh
git log $P --reverse --no-renames --format='%h %cs %s' -S'Steering Council' -- pep-0001.txt pep-0001.rst peps/pep-0001.rst | head -2
```

  Results (reproduced by the code, table 1.4 of the report): Provisional 2018-07-08, Steering Council wording
  2019-02-20, sponsors 2019-03-04, PEP-Delegate 2020-10-26, Discourse as main venue 2022-09-20, Typing Council 2023-11-29.

## 7. Spot checks (done by hand with plain git, independent of the code)

```sh
P=11c90dd248b4d144a8ded297c40d14685087730f
git show $P:peps/pep-0008.rst | sed -n '/^Status:/p;/^Created:/p'      # Active, 05-Jul-2001
git log $P --reverse --format='%cs %h' -- pep-0008.txt pep-0008.rst peps/pep-0008.rst | head -1   # 2001-07-05
git log $P --reverse --no-renames --format='%cs %h %s' -S'Status: Rejected' -- pep-0308.txt pep-0308.rst peps/pep-0308.rst | head -1
# 2003-08-13 83923d53 Indicate the rejection of PEP 308 for an if-then-else expression.
git log $P --reverse --no-renames --format='%cs %h %s' -S'Status: Accepted' -- pep-0308.txt pep-0308.rst peps/pep-0308.rst | head -1
# 2005-09-30 14e9b49d Record pronouncement on conditional expressions.
git log $P --reverse --no-renames --format='%cs %h %s' -S'Status: Final' -- pep-0308.txt pep-0308.rst peps/pep-0308.rst | head -1
# 2006-02-27 df7a33af PEP 308 is final.  A great many thanks go to Thomas Wouters!
```

| PEP | Manual result | Program result | Agrees |
| --- | --- | --- | --- |
| 8 | Active; first commit 2001-07-05 | Active 2001-07-05, no decision | yes |
| 20 | Active; first commit 2004-08-23 (Created 2004-08-19) | Active 2004-08-23, no decision | yes |
| 308 | Active 2003-02-07, Draft 2003-02-09, Rejected 2003-08-13, Accepted 2005-09-30, Final 2006-02-27 | same sequence; decision "accepted on 2005-09-30" | yes |
| 572 | Draft 2018-02-28, Accepted **2018-07-11**, Final 2022-11-06 | Draft 2018-02-27, Accepted **2018-07-12**, Final 2022-11-06 | yes, see below |
| 750 | Draft 2024-08-09, Accepted 2025-04-10, Final 2025-08-17 | same | yes |

* The one-day differences for PEP 572 are not errors: `git log --format=%cs` prints the committer's **local**
  date (acceptance commit 2018-07-11T17:54:47-07:00 = 2018-07-12 UTC; first commit 2018-02-28T09:18:52+11:00 =
  2018-02-27 UTC). The code uses UTC everywhere; this is stated in the report, section 2.6.
* PEP 308 was a surprise: Rejected in 2003, Accepted in 2005. It shows that "final status" and "first
  decision" differ, so the code classifies by final status and takes the date of the first event of that kind.

## 8. Choose and trace one change (Part 3)

* Candidates: a recent, well-documented, accepted and released PEP. Chose **PEP 750 (Template Strings)**: it
  was accepted by the Steering Council (no delegate), implemented in CPython and released in 3.14, and its
  discussion is public on Discourse.
* Evidence gathering:
  * python/peps history from the same clone (draft, accepted, final commits; reproduced by the code).
  * CPython: `git clone --filter=blob:none --no-checkout https://github.com/python/cpython.git` and
    `git log --all -i --grep='PEP 750'` (implementation commit 60202609a2, 2025-04-30),
    `git tag --contains 60202609a2` (first tag: v3.14.0b1), `git show v3.14.0:Misc/NEWS.d/3.14.0b1.rst`
    (release-notes entry) and `git show v3.14.0:Doc/whatsnew/3.14.rst`.
  * Discourse and GitHub discussion pages through the web fetch/search tools.
* Dead ends:
  * The web fetch tool **refused** `github.com/python/steering-council/issues/275` and several other GitHub
    pages that were not in a search result. Those links (council issue, two PR pages) are marked *not opened*
    in `links.md`; their numbers come from the Discourse posts and from commit messages (`#3858`, `#4351`).
  * `gh api` is not available for python/cpython in this environment, so PR pages were not read; commits were.
  * Direct access to discuss.python.org from the shell is blocked; thread facts come from fetched pages.
* Fact checks: the first public proposal (2022-07-26, Discourse "Add tagged template literals", with a core
  developer pointing to early work) predates `Created` (2024-07-08) by about two years; the council's
  acceptance (2025-04-10 17:24 UTC) was followed by the status commit the same day; the post-acceptance change
  (`Template` + `str`) is reported as council-approved by an author in thread 92601, not by the council
  itself, which the report says explicitly.

## 9. Reproducibility and safety checks

* Generated documents: `python3 -m pepstudy report` writes `docs/report.md` and `README.md` from templates;
  `check` fails if either differs, or if a link in them is missing from `docs/links.md`.
* Fresh-clone test (see section 10 for the result).
* Quality: `uv run ruff format --check .` and `uv run ruff check .` pass with the rule set in `pyproject.toml`
  (pycodestyle, pyflakes, isort, naming, pydocstyle, pyupgrade, bugbear, builtins, comprehensions, simplify,
  pathlib, pylint, ruff-specific, unused arguments, bandit, naive datetimes).
  Ignored rules, with reasons, are in `pyproject.toml` comments.

## 10. Final verification (fresh clone)

```sh
git clone <this repository> repo && cd repo        # clean directory, HOME pointed at an empty directory
python3 -m pepstudy fetch                          # 5.7 s; clone of python/peps is 51 MB
python3 -m pepstudy analyze > analyze.txt          # 267 lines
python3 -m pepstudy report
git diff --exit-code docs/report.md README.md      # no difference: every number is reproduced
python3 -m pepstudy check                          # documents match and every link is in docs/links.md
uv sync --frozen && uv run ruff format --check . && uv run ruff check .   # 14 files formatted, all checks passed
```

* Result: identical numbers in a second, independent clone of python/peps (the development run used an earlier
  clone), so the analysis does not depend on when the studied repository is cloned.
* Created inside the repository only: `.work/` (clone), `output/` (CSV), `__pycache__/`, `.venv/`, all ignored.
  Files changed elsewhere during the run: only uv's own temporary lock file in `/tmp`, an ordinary tool cache.
  Nothing in the home directory, no sudo, no global git configuration touched (the program sets
  `GIT_CONFIG_GLOBAL=/dev/null` for its git calls).
* Not tested: a literal container image containing only the declared toolchain. The environment used is
  Ubuntu 24.04.5 with the versions listed in the README. Before submitting, repeat the README steps once in your
  own clean Linux container (or WSL), as the assignment recommends.
