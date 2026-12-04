<!-- GENERATED FILE: README.md is produced from docs/readme.template.md by
     `python3 -m pepstudy report`. Edit the template, not this file. -->

# Who decides? An analysis of the Python PEP process

A small, reproducible study of how Python changes: who proposes, who decides and how that has
shifted over time. It reads the [Python Enhancement Proposals (PEPs)](https://github.com/python/peps)
repository at one pinned commit, extracts every proposal from its files and Git history, and measures
outcomes, time to decision, participation and change over time. Homework 1 of *Applied DevOps*
(Algebra Bernays University, 2026/27).

**Full analysis: [docs/report.md](docs/report.md)** (stakeholder map, data, one traced change, interpretation).

## Main findings

Pinned snapshot: commit `{{commit}}` of python/peps ({{pin_date}}).

* Of {{n_scope}} PEPs, {{n_decided}} reached a decision: {{pct_accepted}} accepted, {{pct_rejected}}
  rejected by the decision-makers and {{pct_withdrawn}} withdrawn by their authors.
* A "yes" is quick and a "no" is slow: median days from number assignment to decision are
  {{t_med_accepted}} (accepted), {{t_med_rejected}} (rejected) and {{t_med_withdrawn}} (withdrawn).
* Authorship is open but unequal: {{n_authors}} people wrote the proposals; the top 10 authors hold
  {{top10_share}} of author credits and {{pct_single}} of authors wrote a single PEP.
* Decisions are concentrated: under the Steering Council (since 2019), {{d3_without}} of accepted or rejected
  PEPs name no delegate, so the council decided them itself; delegation grew from {{d0_with}} (BDFL era) to
  {{d3_with}} of decisions, and the median time to decision stayed about the same ({{p0_med}} vs {{p3_med}} days).
* The documented process changed visibly: {{c3_sponsor}} of new PEPs now carry a sponsor and
  {{c3_discourse}} are discussed on Discourse.

## Toolchain (tested versions)

The analysis uses only the Python standard library and `git`. `uv` is needed only for the code-quality
checks (it installs the pinned Ruff).

| Component | Version |
| --- | --- |
| Linux distribution | Ubuntu 24.04.5 LTS (x86_64) |
| Python | 3.13.18 (any 3.13.x) |
| git | 2.43.0 |
| uv (code-quality checks only) | 0.11.32 |
| Ruff (formatter and linter) | 0.16.9, pinned in `uv.lock`, installed by `uv sync` |

Network access: `github.com` (to clone python/peps) and, for the quality checks only, the Python package
index. No accounts, keys or root privileges are needed.

## Run the analysis

From a fresh clone, in the repository root:

```sh
git clone <URL of this repository>
cd <repository directory>

python3 -m pepstudy fetch     # clone python/peps into .work/peps (about 100 MB) and verify the pinned commit
python3 -m pepstudy analyze   # print every value and table; write output/peps.csv
python3 -m pepstudy report    # regenerate docs/report.md and README.md from their templates
git diff --exit-code docs/report.md README.md   # no output = every number matches the committed report
python3 -m pepstudy check     # alternative to the previous line: exits non-zero if a number is stale
```

Every number in `docs/report.md` and in this README is produced by `pepstudy`; the committed
text only changes through `docs/*.template.md`. The studied repository is never checked out: files are read with
`git cat-file` / `git show <pinned commit>:<path>` and history with `git log <pinned commit>`.

Everything the program downloads or generates stays inside the repository directory
(`.work/`, `output/`, and the regenerated `docs/report.md` and `README.md`); deleting the directory
removes it all. Nothing is installed globally and the user's git configuration is not read or changed.

## Run the code-quality checks

```sh
uv sync --frozen              # creates .venv and installs the pinned Ruff
uv run ruff format --check .
uv run ruff check .
```

Both must report no problems. Rules and their rationale are in `pyproject.toml`.

## What is where

| Path | Content |
| --- | --- |
| `pepstudy/config.py` | the pinned commit, paths, the process-change dates |
| `pepstudy/gitio.py` | all `git` calls (clone, read files, stream the log), always bound to the pinned commit |
| `pepstudy/headers.py` | parsing and cleaning of PEP headers, with a log of every cleaning decision |
| `pepstudy/history.py` | status history of every PEP, rebuilt from the Git log |
| `pepstudy/metrics.py` | outcomes, time, participation, change over time |
| `pepstudy/render.py` | fills the Markdown templates with the computed values |
| `docs/report.md` | the analysis, Parts 1 to 4 (generated from `docs/report.template.md`) |
| `docs/worklog.md` | step-by-step log of the work, including dead ends |
| `docs/links.md` | every external source, with access date and use |
| `pyproject.toml`, `uv.lock` | project metadata, Ruff configuration, pinned dependency |
| `.gitattributes`, `.editorconfig`, `.gitignore`, `LICENSE` | LF line endings, editor settings, ignored files, MIT license |

## Limits

This is an observational study of public records; it does not contact, comment on or contribute to the
studied project, and reports roles and patterns rather than information about individuals.
