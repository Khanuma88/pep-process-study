<!-- GENERATED FILE: docs/report.md is produced from docs/report.template.md by
     `uv run python -m pepstudy report`. Edit the template, not this file. -->

# Who Decides? How Python changes: a study of the PEP process

**Snapshot.** Everything below is computed from commit
[`{{commit}}`](https://github.com/python/peps/commit/{{commit}}) of
[python/peps](https://github.com/python/peps) (committed {{pin_date}}), and from nothing newer.
Every number in this report is produced by the code in this repository
(`uv run python -m pepstudy report` regenerates this file; `check` fails if a number is stale).
Links to the studied repository are permalinks to that commit. Every link appears in
[links.md](links.md) with its access date; the step-by-step log is in [worklog.md](worklog.md).

**Conventions.** "PEP 1 §Finding a sponsor" means the section of PEP 1 *at the pinned commit*;
the link jumps to the line where that section starts. Roles are described by their public role
(author, sponsor, delegate, council); this report does not collect anything else about people.

---

## 0. Definitions used throughout

* **Scope.** {{n_files}} PEP files exist at the snapshot. {{n_scope}} are analysed; PEP 401 (status
  `April Fool!`, not a status in PEP 1) is excluded from outcomes and timing (see the cleaning table).
* **Accepted / rejected / withdrawn.** Taken from the final `Status:` header. *Accepted* means the
  status is Accepted, Provisional or Final, or Superseded after having been accepted earlier
  ({{n_superseded_accepted}} PEPs). *Rejected* (a "no" by the decision-makers) and *Withdrawn*
  (the authors give up) are counted separately, as the task requires. Draft, Active, Deferred and
  never-accepted Superseded PEPs have no decision.
* **Decision date.** The date of the first Git commit in which the `Status:` header becomes
  Accepted/Provisional/Final (for accepted PEPs), Rejected, or Withdrawn. It is rebuilt from the
  Git history up to the pinned commit (`pepstudy/history.py`); it is the date the decision
  *reached the repository*, not necessarily the date it was taken.
* **Time to decision.** Days from the `Created:` header to the decision date. PEP 1 says
  `Created` records "the date that the PEP was assigned a number"
  ([PEP 1 §PEP Header Preamble]({{section:1:PEP Header Preamble}})), so it starts the clock *after*
  the early idea-vetting phase. A second measure starts at the PEP's first commit.
* **Process periods.** Boundaries are documented in the PEPs themselves: P0 before 2017-02-10
  (Mercurial; the move to GitHub is dated in the note at the top of [PEP 512]({{pep:512}})), P1
  2017-02-10 to 2018-06-30 (BDFL on GitHub), P2 2018-07-01 to 2019-02-04 (the BDFL stepped down in
  July 2018 and the council did not exist yet, see [PEP 13 §Creation of this
  document]({{section:13:Creation of this document}}); voting in the first council election ended
  2019-02-04, see [PEP 8100]({{pep:8100}})), and P3 from 2019-02-05 (Steering Council).

---

## Part 1. Stakeholder map

PEP 1 and PEP 13 are the project's own description of itself. The Developer's Guide adds how the
core team works. Section names refer to PEP 1 unless another document is named.

### 1.1 Who plays which role

| Role | What the documentation says they do | Source |
| --- | --- | --- |
| **Author / champion** | Writes the PEP, "shepherds the discussions in the appropriate forums, and attempts to build community consensus". Responsible for collecting feedback before review. | [Start with an idea]({{section:1:Start with an idea for Python}}), [Discussing a PEP]({{section:1:Discussing a PEP}}) |
| **Sponsor** | A core team member, a member of the GitHub "PEP editors" team, a Typing Council or Packaging Council member, or someone appointed by the Steering or Packaging Councils. Mentors the author through the logistics. Not needed when a co-author already qualifies. Recorded in the `Sponsor:` header. | [Finding a sponsor]({{section:1:Finding a sponsor}}), [PEP Header Preamble]({{section:1:PEP Header Preamble}}) |
| **PEP editors** | Administrative and editorial: review the pull request "for structure, formatting, and other errors", assign numbers, change statuses. They do *not* decide whether a PEP is accepted. Editorship is by invitation of the current editors. | [PEP Editors]({{section:1:PEP Editors}}), [Submitting a PEP]({{section:1:Submitting a PEP}}) |
| **Steering Council** | "The final authority for PEP approval". Five elected people; may accept or reject PEPs, and may delegate. | [PEP Review & Resolution]({{section:1:PEP Review & Resolution}}), [PEP 13 §The steering council]({{section:13:The steering council}}) |
| **PEP-Delegate** | A core developer who volunteers or is approached, approved by the council; then has "the authority to approve or reject that PEP". Called BDFL-Delegate before the rename. | [PEP Review & Resolution]({{section:1:PEP Review & Resolution}}), [Python's BDFL]({{section:1:Python's BDFL}}) |
| **Typing Council** | For typing PEPs it "provides a recommendation to the Steering Council" ([PEP 729]({{pep:729}})). | [PEP Review & Resolution]({{section:1:PEP Review & Resolution}}) |
| **Packaging Council** | Created by [PEP 772]({{pep:772}}) with authority over packaging standards; its members may sponsor PEPs. | [Finding a sponsor]({{section:1:Finding a sponsor}}) |
| **Core team (core developers)** | Trusted volunteers with commit access who "make the decisions that shape the future of the project". They elect the council and vote on new members. Membership needs a two-thirds vote that the council can veto. | [PEP 13 §The core team]({{section:13:The core team}}), [Developer's Guide: core team](https://devguide.python.org/core-team/), [how to join](https://devguide.python.org/core-team/join-team/) |
| **Everyone else** | Python users, maintainers of libraries and tools, and developers of other Python implementations. No formal role, but the "typical primary audience" includes "developers of other implementations" and "other parts of the Python community". | [PEP Audience]({{section:1:PEP Audience}}) |

### 1.2 The seven questions

1. **Who may propose a change?** Formally anyone: a PEP "must have a champion", who first tests the
   idea on Discourse's Ideas category (or a more specialised category) and then "a sponsor must be
   found". In practice the door has a lock: only the listed insiders can sponsor, and a core developer
   among the co-authors replaces the sponsor
   ([Start with an idea]({{section:1:Start with an idea for Python}}),
   [Finding a sponsor]({{section:1:Finding a sponsor}})). The draft then goes in as a GitHub pull
   request reviewed by the editors ([Submitting a PEP]({{section:1:Submitting a PEP}})).
2. **Who supports or champions it?** The author (champion) and, if one is needed, the sponsor.
3. **Who has the authority to accept or reject, and from where?** The Steering Council, or a
   PEP-Delegate it approves. The council's authority "derives from their election by the currently
   active core developers" ([Python's BDFL]({{section:1:Python's BDFL}})); its powers are listed
   in [PEP 13 §Powers]({{section:13:Powers}}), which also says it should use them "as little as
   possible" and prefer defining processes to ruling on single PEPs. Before 2019 the authority came
   from Guido van Rossum as Benevolent Dictator for Life, who "stepped down" in July 2018
   ([PEP 13 §Creation of this document]({{section:13:Creation of this document}})).
4. **Where does discussion happen, and who takes part?** On a public thread that must be linked in the
   `Discussions-To:` header; Discourse's PEPs category is preferred, "historically the Python-Dev
   mailing list was commonly used". The thread must be public "so that all interested parties can
   participate" ([Discussing a PEP]({{section:1:Discussing a PEP}})). The council or delegate weigh
   that feedback.
5. **Who implements accepted changes?** Standards Track PEPs consist "of two parts, a design
   document and a reference implementation" ([Submitting a PEP]({{section:1:Submitting a PEP}})).
   After acceptance "the reference implementation must be completed" and merged before the status becomes
   Final ([PEP Review & Resolution]({{section:1:PEP Review & Resolution}})); the implementation
   "must include test code and documentation" ([What belongs in a successful
   PEP?]({{section:1:What belongs in a successful PEP?}})). The documents do not name an implementer
   role: in practice authors, contributors and core developers (who hold commit access) do this; the
   Developer's Guide lists "Pull request merging" among core-team responsibilities.
6. **Who is affected without a formal role?** Users and maintainers whose code runs on Python, and
   other implementations. PEP 1 makes authors answer for them in the Backwards Compatibility section
   ([What belongs in a successful PEP?]({{section:1:What belongs in a successful PEP?}})).
7. **Who looks after the record?** The editors, via the repository, whose revision history "is the
   historical record of the feature proposal" ([PEP 1 intro]({{pep:1}})).

### 1.3 Lifecycle and statuses

The flow is drawn in PEP 1 (`pep-0001/process_flow.svg`); the text defines each status:

| Status | Meaning according to PEP 1 | Section |
| --- | --- | --- |
| **Draft** | Status of a PEP when submitted by pull request. | [Submitting a PEP]({{section:1:Submitting a PEP}}) |
| **Accepted** | Approved by the Steering Council or its delegate; the reference implementation must now be completed. May still become Rejected or Withdrawn if implementation exposes fundamental flaws *and* nothing has been released. | [PEP Review & Resolution]({{section:1:PEP Review & Resolution}}) |
| **Provisional** | "Provisionally Accepted": accepted for the reference implementation but needing user feedback; may still be Rejected or Withdrawn even after a release. | [PEP Review & Resolution]({{section:1:PEP Review & Resolution}}) |
| **Final** | Accepted and the reference implementation is merged. | [PEP Review & Resolution]({{section:1:PEP Review & Resolution}}) |
| **Rejected** | The decision-makers said no; a record is kept. | [PEP Review & Resolution]({{section:1:PEP Review & Resolution}}) |
| **Withdrawn** | The author decided it is a bad idea or accepted a better competing proposal. | [PEP Review & Resolution]({{section:1:PEP Review & Resolution}}) |
| **Deferred** | No progress is being made; set by the author or an editor, or when no delegate can be found. An editor can move it back to Draft. | [PEP Review & Resolution]({{section:1:PEP Review & Resolution}}) |
| **Superseded** | Made obsolete by a later PEP (the `Superseded-By:` header). | [PEP Review & Resolution]({{section:1:PEP Review & Resolution}}), [PEP Header Preamble]({{section:1:PEP Header Preamble}}) |
| **Active** | For Informational and Process PEPs "never meant to be completed" (PEP 1 itself). | [PEP Review & Resolution]({{section:1:PEP Review & Resolution}}) |

Two more rules: when a PEP-Delegate steps down or is removed, any earlier decision is overruled and
the PEP reverts to Draft; and once a PEP is Accepted, Rejected or Withdrawn the `Resolution:`
header must link the decision post ([PEP Review & Resolution]({{section:1:PEP Review & Resolution}})).
After resolution PEPs are "historical documents"; changes to Accepted PEPs need council approval
([PEP Maintenance]({{section:1:PEP Maintenance}})).

### 1.4 How the documentation itself changed (from PEP 1's Git history)

The table is computed: for each phrase, the oldest commit that introduced it into any historic
path of PEP 1.

{{table.doc_changes}}

---

## Part 2. The process in data

Code: `pepstudy/headers.py` (parsing and cleaning), `pepstudy/history.py` (status history from
Git), `pepstudy/metrics.py` (measurements). Per-PEP results are written to `output/peps.csv`.

### 2.1 Outcomes

{{table.status}}

Of the {{n_scope}} PEPs in scope, {{n_decided}} have a decision: {{n_accepted}} accepted
({{pct_accepted}}), {{n_rejected}} rejected ({{pct_rejected}}) and {{n_withdrawn}} withdrawn
({{pct_withdrawn}}). The other {{n_open}} are Draft, Active, Deferred or never-accepted Superseded.
So the answer is "no" for {{pct_no}} of decided PEPs when rejection and withdrawal are added
together; the decision-makers themselves said no to {{pct_rejected_of_decisions}} of the PEPs
they ruled on (rejected / (accepted + rejected)). By type:

{{table.outcomes_by_type}}

For Process and Informational PEPs "Final" often marks a finished document rather than a contested
vote, so comparisons across types should be read with that in mind.
{{n_reversals}} PEPs were Rejected or Withdrawn at some point and still ended up accepted (for example
PEP 308 below), so a status is not always the end of the story.

### 2.2 Time

Days from `Created` to the decision date. Medians are used because the distributions are very
skewed (the mean is far above the median). "Middle 50%" is the interquartile range.

{{table.time}}

Accepted PEPs reach their decision at a median of {{t_med_accepted}} days (n={{t_n_accepted}}),
rejected ones at {{t_med_rejected}} (n={{t_n_rejected}}) and withdrawn ones at
{{t_med_withdrawn}} (n={{t_n_withdrawn}}): a "yes" comes fastest, a "no" takes about twice as long, and
withdrawals take longest. Standards Track medians ({{t_med_accepted_st}}, {{t_med_rejected_st}} and
{{t_med_withdrawn_st}} days) show the same order. Starting the clock at the first commit instead of
`Created` gives similar results:

{{table.time_first_commit}}

### 2.3 Participation

Names in the `Author:` header were turned into person keys (cleaning below).
{{n_authors}} distinct people appear among {{n_credits}} author credits. The authorship is unequal but
not dominated by a few people: the most prolific author has {{top1_share}} of all credits, the top 10
authors {{top10_share}}, and the top decile ({{n_decile}} authors) {{top_decile_share}}
(Gini coefficient {{gini}}); {{pct_single}} of authors wrote exactly one PEP and
{{pct_multi_author}} of PEPs have several authors. New authors keep arriving every year:

{{table.authors_by_year}}

### 2.4 Change over time

The process changed at documented dates (section 0 and the table in 1.4). The tables use the periods
defined in section 0. First, decisions grouped by *decision date*:

{{table.decisions_by_period}}

The rejected share is {{p0_rej}} before GitHub, {{p1_rej}} in P1, {{p2_rej}} in the transition
(only {{d2_n}} accepted-or-rejected decisions) and {{p3_rej}} under the Steering Council; the median time to decision is {{p0_med}}, {{p1_med}},
{{p2_med}} and {{p3_med}} days. Next, PEPs grouped by *creation date*, to see who writes proposals and
how they are run:

{{table.cohorts_by_period}}

Under the council, {{c3_sponsor}} of new PEPs carry a `Sponsor:` header (against {{c0_sponsor}} before
the concept was introduced, see 1.4), {{c3_discourse}} point to a Discourse thread (against
{{c0_discourse}} before) and only {{c3_nodisc}} have no `Discussions-To:` header (against {{c0_nodisc}}). The council-era cohort has {{c3_peps}} PEPs by {{c3_authors}} authors, of whom {{c3_new}} had never
written a PEP before. Who decides, and where the decision is announced:

{{table.delegate_by_period}}

{{table.resolution_venue}}

{{n_delegated_peps}} PEPs name a delegate ({{n_bdfl_header}} use the older `BDFL-Delegate:` header,
{{n_pepdelegate_header}} the `PEP-Delegate:` header after the 2020 rename); they involve {{n_delegates}}
different delegates, and the most frequent one accounts for {{delegate_top1}} of delegated PEPs, the top three for
{{delegate_top3}}. Finally, the delay between acceptance and Final for Standards Track PEPs (an
implementation measure):

{{table.impl_lag}}

### 2.5 Cleaning decisions

Every cleaning rule, the number of PEPs it touched, and which PEPs when there are few. Rules that
fired zero times are listed too, so absence is visible.

{{table.cleaning}}

Further decisions that are not per-record edits:

* **Renames.** PEP files were renamed (`pep-NNNN.txt` → `.rst` → `peps/pep-NNNN.rst`). The history walk
  does not follow renames; a rename appears as delete + add repeating the same status, and only
  changes of the last known status count.
* **Header region only.** A `Status:` line counts only within the first 40 lines of a file, so text in
  the body cannot be mistaken for a header.
* **History numbers not in the tree.** The history mentions {{n_history}} PEP numbers; {{n_history_extra}}
  have no file at the pinned commit (removed or renumbered) and are ignored.
* **Born decided.** PEPs that entered the repository already Accepted/Final/Rejected cannot be
  timed; they are excluded from the time tables only (listed above, rule "entered the repository already
  decided").

### 2.6 Hand spot-check

The table is generated; I then checked each row by hand against the repository (commands and output
are recorded in [worklog.md](worklog.md), "Spot checks"). It shows a living document (PEP 8, PEP 20), a
reversal (PEP 308: Rejected in 2003, Accepted and Final later), the BDFL-era acceptance of PEP 572, and
the traced PEP 750.

{{table.spot_checks}}

All dates are UTC (taken from the commit timestamp). `git log --format=%cs`, which I used for the manual
check, prints the committer's *local* date, so two rows differ by one day without being wrong: the PEP 572
acceptance commit is dated 2018-07-11 17:54 in UTC-7, i.e. 2018-07-12 UTC, and its first commit
2018-02-28 09:18 in UTC+11, i.e. 2018-02-27 UTC.

### 2.7 Which numbers I trust least, and why

1. **Time to decision, especially for withdrawn PEPs.** The clock starts at `Created`, i.e. when a
   number was assigned, after the idea was already discussed publicly: PEP 750 was discussed on Discourse in July 2022
   (Part 3) but has `Created` {{trace_created}}. The end point is a Git commit, which lags the real decision:
   among the {{lag_n}} PEPs whose `Resolution:` header has a date, the median difference
   (Resolution date minus status-commit date) is {{lag_median}} days (negative: the status was recorded after the
   decision), {{lag_within_week}} agree within a week, but
   {{lag_status_late}} were recorded more than 30 days after the decision. A withdrawal has no
   decision post at all; the date is whenever the author or editor changed the status, often long after
   work stopped.
2. **Roles inferred from headers.** A missing `PEP-Delegate:` does not prove the council decided
   itself (the delegate header is optional and older PEPs predate it), and the `Sponsor:` header is
   omitted when a core developer is a co-author. The figures in 2.4 are lower bounds for delegation and
   sponsorship.
3. **Distinct authors.** People are identified by name strings. I folded accents and two known spelling
   variants, but cannot detect a person who changed their name or two people with the same name, so the
   author counts are approximate.
4. **Small periods.** P1 and especially P2 hold few decisions (see the "Decided" column); percentages there
   move a lot when one PEP changes. I do not run significance tests; the period comparison is descriptive.
5. **`Discussions-To:` was not required in early years.** "No Discussions-To" in P0 means the header is
   absent, not that nothing was discussed (older PEPs list mailing-list threads in `Post-History:`).

---

## Part 3. Tracing one change: PEP 750, Template Strings (t-strings)

PEP 750 is Final ([header]({{pep:750}})), Standards Track, targeted at Python 3.14, and shipped in
Python 3.14. It has no `PEP-Delegate:`; the Steering Council itself decided. Times marked *(code)*
come from this repository's analysis of the Git history; the rest comes from the linked evidence.

| # | Stage | When | Roles | Primary evidence |
| --- | --- | --- | --- | --- |
| 0 | **First public proposal (before any PEP).** The idea appears on Discourse's Ideas category; a core developer says work is under way "towards a PEP that will introduce 'tag strings'" and points to a public repository for the early work | 2022-07-26 | community member (idea), core developer (later co-author) | [Discourse: "Add tagged template literals"](https://discuss.python.org/t/add-tagged-template-literals/17685); [early-work repository issue](https://github.com/jimbaker/tagstr/issues/3) |
| 1 | **Draft PEP merged as "Tag Strings For Writing Domain-Specific Languages".** Number assigned (`Created`) {{trace_created}}; the pull request is merged {{trace_draft_date}} *(code)*. The first version has a `Sponsor:` header | {{trace_draft_date}} | authors, sponsor, reviewers (a later post thanks a reviewer for help "as part of the initial PEP editing process") | [review thanks (thread page 5)](https://discuss.python.org/t/pep-750-tag-strings-for-writing-domain-specific-languages/60408?page=5), [PR #3858](https://github.com/python/peps/pull/3858), [commit `{{trace_draft_commit}}`](https://github.com/python/peps/commit/{{trace_draft_commit}}), [first version of the file](https://github.com/python/peps/blob/{{trace_draft_commit}}/peps/pep-0750.rst) |
| 2 | **Public discussion, first thread.** Opened the same day, long and critical; the authors then rewrite the PEP as "Template Strings" | 2024-08-09 to 2024-10-17 | authors, many community members | [thread (post 1)](https://discuss.python.org/t/60408/1), [revision announcement (post 201)](https://discuss.python.org/t/60408/201) |
| 3 | **Second thread for the rewritten PEP**, as PEP 1 prescribes for major rewrites; an author says they will start "getting on the steering council's radar" | 2024-11-18 (opened) | authors, community | [thread](https://discuss.python.org/t/71594), [post 108](https://discuss.python.org/t/71594/108) |
| 4 | **Review by the Steering Council.** Request for review (council issue); the council announces it "intend[s] to accept" pending changes (2025-03-14), publishes the list of changes, and says implementation may proceed in parallel but cannot land before approval | 2025-03 to 2025-04-09 | Steering Council (decision-makers), authors | [council issue #275](https://github.com/python/steering-council/issues/275), [post 118](https://discuss.python.org/t/71594/118), [list of changes](https://github.com/python/steering-council/issues/275#issuecomment-2781683333), [PEP updated: PR #4351](https://github.com/python/peps/pull/4351) |
| 5 | **Decision: accepted.** "we are formally approving the PEP" (2025-04-10 17:24 UTC); the `Resolution:` header links it; the status change is merged the same day, {{trace_accepted_date}} *(code)*, {{trace_days_to_accept}} days after `Created` | {{trace_accepted_date}} | Steering Council; the status change is recorded in the repository | [decision post](https://discuss.python.org/t/71594/130), [status commit `{{trace_accepted_commit}}`](https://github.com/python/peps/commit/{{trace_accepted_commit}}) |
| 6 | **Implementation.** The reference implementation (issue gh-132661) is merged 20 days after acceptance, before the beta-1 freeze | 2025-04-30 | implementer = the PEP's former sponsor (by then a co-author), who is the commit's author; many co-authors credited | [CPython commit `60202609a2c2d0971aadfa4729ba30b50e89c6ea` (PR #132662)](https://github.com/python/cpython/commit/60202609a2c2d0971aadfa4729ba30b50e89c6ea) |
| 7 | **First release containing it.** First tag that contains the commit is 3.14.0b1 (tag commit dated 2025-05-06; [PEP 745]({{pep:745}}) schedules beta 1 for 2025-05-07), whose release notes list "Implement PEP 750 (Template Strings)" | 2025-05-06 | release manager (named in [PEP 745 §Release manager and crew]({{section:745:Release manager and crew}})); the tag commit's author is that release manager | [tag commit `b092705907c758d4f9742028652c9802f9f03dd3`](https://github.com/python/cpython/commit/b092705907c758d4f9742028652c9802f9f03dd3), [release notes entry](https://github.com/python/cpython/blob/ebf955df7a89ed0c7968f79faec1de49f61ed7cb/Misc/NEWS.d/3.14.0b1.rst?plain=1#L1452) |
| 8 | **Post-acceptance change, with council approval.** A community member objects (and opens a council issue) that `str + Template` concatenation is unsafe; an author reports on 2025-06-21 that the council approved disallowing `Template`/`str` concatenation; the PEP is amended, then CPython is changed | 2025-05-01 to 2025-07-21 | community member (objection), council (approval, as reported by an author in the thread), authors (PEP and code) | [objection thread](https://discuss.python.org/t/pep-750-disallow-str-template/90281), [report of the council's approval (post 28)](https://discuss.python.org/t/92601/28), [PEP commit `18f4d04abe4ec590639711499782a6472edf2441`](https://github.com/python/peps/commit/18f4d04abe4ec590639711499782a6472edf2441), [CPython commit `c5e77af131aa0c8832a9ee50c4410731254e4209`](https://github.com/python/cpython/commit/c5e77af131aa0c8832a9ee50c4410731254e4209) |
| 9 | **Final.** PEP marked Final {{trace_final_date}} *(code)* | {{trace_final_date}} | authors (the commit's author is a co-author) | [commit `{{trace_final_commit}}`](https://github.com/python/peps/commit/{{trace_final_commit}}) |
| 10 | **First stable release.** Python 3.14.0 (2025-10-07); documented in What's New | 2025-10-07 | release manager (as above) | [3.14.0 tag commit `ebf955df7a89ed0c7968f79faec1de49f61ed7cb`](https://github.com/python/cpython/commit/ebf955df7a89ed0c7968f79faec1de49f61ed7cb), [What's New, "Template string literals"](https://github.com/python/cpython/blob/ebf955df7a89ed0c7968f79faec1de49f61ed7cb/Doc/whatsnew/3.14.rst?plain=1#L300) |

(The council's acceptance came before the beta-1 feature freeze, which is why the change could ship
in 3.14: see [LWN, "Template strings accepted for Python 3.14"](https://lwn.net/Articles/1018297/), which
gives May 6 as the cutoff for new features.)

**How the case matches the general process (Part 1).** An author team plus a sponsor (first version's
`Sponsor:` header, [Finding a sponsor]({{section:1:Finding a sponsor}})); a public Discourse thread
in the PEPs category with a new thread after a major rewrite ([Discussing a PEP]({{section:1:Discussing a PEP}}));
no delegate, so the Steering Council decided ([PEP Review & Resolution]({{section:1:PEP Review & Resolution}}));
a `Resolution:` header pointing to the decision post; the implementation merged only after acceptance and the
status moved to Final once it was in ([PEP Review & Resolution]({{section:1:PEP Review & Resolution}})); a
post-acceptance change that needed council approval ([PEP Maintenance]({{section:1:PEP Maintenance}})).

**How it departs.** (a) PEP 1 does not describe the council's "intend to accept, pending changes"
step with a public change list; here it was the real decision point. (b) The idea existed in public
about two years before `Created`, so the time numbers in Part 2 would understate this case.
(c) The `Sponsor:` header was dropped when the sponsor became a co-author, so the header undercounts
sponsorship (Part 2.7). (d) {{trace_days_to_accept}} days from `Created` to acceptance is longer than
the typical accepted PEP (median {{t_med_accepted}} days for all types, {{t_med_accepted_st}} for Standards
Track): a large, contested language change took the slow path.

---

## Part 4. Interpretation

**Where does decision-making power sit?** On paper with the Steering Council, which gets its authority
from the core team's vote ([PEP 13]({{pep:13}}), [PEP 1 §Python's BDFL]({{section:1:Python's BDFL}})).
The data show the practice. In the council period {{d3_without}} of the {{d3_n}} accepted-or-rejected PEPs
have no named delegate, so the council (or the person the header does not name) decided them directly;
before the council the same was true of {{d0_without}} of {{d0_n}} decisions, i.e. most were decided by the
BDFL himself or needed no separate decision at all (many Informational and Process PEPs simply become Final);
both readings are inferences from a missing header, see 2.7. Delegation exists but is concentrated: {{n_delegates}} delegates
over {{n_delegated_peps}} PEPs, and the top three delegates hold {{delegate_top3}} of them. Authorship, by
contrast, is spread across {{n_authors}} people with {{pct_single}} writing a single PEP: the power
to *propose* is widely shared; the power to *decide* sits with a small, elected group.

**How open is it compared with the documentation?** The documents promise a public thread
open to "all interested parties" and a public decision record. The data support that for the council
era: {{c3_discourse}} of new PEPs link a Discourse thread and the `Resolution:` headers of council-era
decisions mostly point to Discourse (table in 2.4). Openness is also visible in
participation: the council-era cohort has {{c3_new}} first-time authors among {{c3_authors}}. But the
documents also describe a gate that the headline does not stress: a sponsor from the core team,
editors who read every draft, and a council that alone accepts. {{c3_sponsor}} of council-era PEPs record a
sponsor (a lower bound, 2.7). Part 3 shows both sides: anyone could comment in two long public threads, while the
decision itself was announced by the council in the thread (PEP 13 says council deliberations are
public "whenever possible"; I did not examine how the council reached it).

**Where are the bottlenecks?** (1) *Time of the few who can decide or merge.* The Developer's Guide itself says
"the current core development process is bottlenecked on core team time" ([Motivations and
affiliations](https://devguide.python.org/core-team/motivations/)). The data are consistent with that: the median
time to decision under the council ({{p3_med}} days) is about the same as before it ({{p0_med}} days),
even though delegation became more common. (2) *Open proposals that linger.* {{n_open_total}} PEPs are Draft or
Deferred at the snapshot and {{n_open_old}} of them were created more than two years before it;
withdrawals take a median {{t_med_withdrawn}} days. (3) *Acceptance to Final.* The median wait from
Accepted to Final grew from the BDFL periods to the council period (table `impl_lag` in 2.4), which fits
the rule that Final needs a merged, released-quality implementation, and the [annual release cycle]({{pep:602}}),
though the data cannot prove that cause.

**Why did the process change when it did, and did the data change as intended?** The first date is
July 2018: the BDFL stepped down, which removed the single source of authority, so the community had to write
down a new one ([PEP 13 §Creation of this document]({{section:13:Creation of this document}})); the
transition period P2 shows the oddity of that time (few decisions, high rejection share; small numbers).
PEP 13 says what the council's design is *meant* to do: "establish appropriate decision-making processes for PEPs", use
its powers "as little as possible", and delegate. The Git history of PEP 1 shows the follow-up: council
wording in February 2019, the sponsor concept in March 2019, the rename to PEP-Delegate in October
2020, and Discourse as the main discussion venue in September 2022 (table 1.4). The data moved partly as
intended: delegation rose from {{d0_with}} to {{d3_with}} of decisions, sponsors appeared, discussion and
resolution moved to Discourse. They did not move on speed or openness of *decision-making*: time to
decision stayed about the same and most decisions still lack a named delegate. The rejected share went
from {{p0_rej}} to {{p3_rej}}, but I cannot say whether that is the effect of the new process or a
change in which proposals are submitted, because sponsorship filters proposals before they are
visible as PEPs (the sponsor gate cannot be separated from the council in this data).

**Vocabulary from the course** (used only to describe, not to map): *roles* are explicit and recorded in
headers (author, sponsor, delegate, editor, council); the *quality gates* are the editor review at
submission, the council's acceptance and the Final gate that requires the reference implementation
with tests and documentation (the closest thing to a *definition of done*, [What belongs in a successful
PEP?]({{section:1:What belongs in a successful PEP?}})); the *cadence* is set from outside the PEP
process by the annual release cycle ([PEP 602]({{pep:602}})) and by council terms of one release
([PEP 13 §Term]({{section:13:Term}})), which sets deadlines that shape when
acceptances happen (in Part 3 the council accepted PEP 750 before the beta-1 freeze); I did not measure whether
acceptances cluster before freezes across all PEPs.

---

*End of report. Generated from the pinned snapshot; see [README](../README.md) for how to reproduce it.*
