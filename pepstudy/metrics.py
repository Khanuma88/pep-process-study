"""Measurements of the PEP process: outcomes, time, participation, and change over time."""

import csv
import re
import statistics
from collections import Counter
from dataclasses import dataclass, field
from datetime import date
from urllib.parse import urlparse

from pepstudy import gitio
from pepstudy.config import (
    ACCEPTED_STATUSES,
    KNOWN_STATUSES,
    OUTPUT_DIR,
    PEP1_PATHS,
    PEP1_TERMS,
    PERIODS,
    PINNED_COMMIT,
    SPOT_CHECK_PEPS,
    TRACE_PEP,
)
from pepstudy.headers import Cleaning, Pep, build_pep
from pepstudy.history import PepHistory, StatusEvent, collect_history

_URL = re.compile(r"https?://[^\s>)`]+")
DECIDED = ("accepted", "rejected", "withdrawn")
ALWAYS_REPORTED_RULES = (
    "created: unparsable date",
    "header PEP number differs from file name",
    "no Git history found for the PEP",
    "participation: no Created date (left out of yearly table)",
    "time: decision dated before Created header (excluded)",
)


@dataclass
class Results:
    """Everything the report needs: formatted scalar values and tables (first row = header)."""

    scalars: dict[str, str] = field(default_factory=dict)
    tables: dict[str, list[list[str]]] = field(default_factory=dict)


@dataclass
class Decision:
    """The decision a PEP reached, and the date it reached the repository."""

    kind: str  # "accepted", "rejected" or "withdrawn"
    event: StatusEvent | None


def pct(part: int, whole: int) -> str:
    """Format a percentage with one decimal; 'n/a' when the whole is zero."""
    return f"{100 * part / whole:.1f}%" if whole else "n/a"


def period_of(day: date) -> str:
    """Return the name of the process period that contains `day`."""
    name = PERIODS[0][0]
    for label, start in PERIODS:
        if day >= start:
            name = label
    return name


def quartiles(values: list[int]) -> tuple[float, float, float]:
    """Return (p25, median, p75) with the inclusive method; needs at least two values."""
    p25, med, p75 = statistics.quantiles(values, n=4, method="inclusive")
    return p25, med, p75


def gini(values: list[int]) -> float:
    """Gini coefficient of a list of non-negative counts (0 = equal, 1 = one holds everything)."""
    xs = sorted(values)
    n, total = len(xs), sum(xs)
    weighted = sum((i + 1) * x for i, x in enumerate(xs))
    return 2 * weighted / (n * total) - (n + 1) / n


def classify(pep: Pep, hist: PepHistory | None, cleaning: Cleaning) -> Decision | None:
    """Decide whether a PEP was accepted, rejected or withdrawn, and when (first such event)."""
    if hist is None:
        cleaning.note("no Git history found for the PEP", pep.number)
        return None
    accepted_event = hist.first_date_of(ACCEPTED_STATUSES)
    if pep.status in ACCEPTED_STATUSES or (pep.status == "Superseded" and accepted_event):
        return Decision("accepted", accepted_event)
    if pep.status in ("Rejected", "Withdrawn"):
        return Decision(pep.status.lower(), hist.first_date_of({pep.status}))
    return None


def load() -> tuple[dict[int, Pep], dict[int, PepHistory], Cleaning]:
    """Read and clean every PEP header at the pinned commit and reconstruct the histories."""
    cleaning = Cleaning()
    for rule in ALWAYS_REPORTED_RULES:  # show rules that fired zero times, too
        cleaning.rules[rule] = []
    paths = gitio.pep_paths()
    texts = gitio.read_files(list(paths.values()))
    peps = {n: build_pep(n, p, texts[p], cleaning) for n, p in sorted(paths.items())}
    return peps, collect_history(), cleaning


def describe(values: list[int]) -> list[str]:
    """Format n, median, quartiles and mean of day counts for a table row."""
    if len(values) < 2:
        return [str(len(values)), "n/a", "n/a", "n/a"]
    p25, med, p75 = quartiles(values)
    return [
        str(len(values)),
        f"{med:.0f}",
        f"{p25:.0f}-{p75:.0f}",
        f"{statistics.mean(values):.0f}",
    ]


def analyze() -> Results:
    """Run the whole analysis and write the per-PEP table to the output directory."""
    peps, histories, cleaning = load()
    res = Results()
    for n, pep in peps.items():
        if pep.status not in KNOWN_STATUSES:
            cleaning.note("excluded from outcomes and time: status not in PEP 1 list", n)
    in_scope = {n: p for n, p in peps.items() if p.status in KNOWN_STATUSES}
    decisions = {n: classify(p, histories.get(n), cleaning) for n, p in in_scope.items()}
    res.scalars.update(
        commit=PINNED_COMMIT,
        n_files=str(len(peps)),
        n_scope=str(len(in_scope)),
        n_history=str(len(histories)),
        n_history_extra=str(len(set(histories) - set(peps))),
    )
    _outcomes(res, in_scope, decisions)
    times = _times(res, in_scope, histories, decisions, cleaning)
    _participation(res, peps, cleaning)
    _periods(res, peps, in_scope, decisions, times)
    _delegates(res, in_scope, decisions)
    _resolution(res, in_scope, decisions)
    _extras(res, in_scope, histories, decisions)
    _spot_checks(res, peps, histories, decisions)
    _documentation(res, peps, histories)
    _write_csv(peps, histories, decisions, times)
    res.tables["cleaning"] = cleaning.summary()
    return res


def _outcomes(
    res: Results,
    peps: dict[int, Pep],
    decisions: dict[int, Decision | None],
) -> None:
    by_status = Counter(p.status for p in peps.values())
    total = len(peps)
    rows = [["Final status in the header", "PEPs", "Share"]]
    for status in sorted(by_status, key=lambda s: (-by_status[s], s)):
        rows.append([status, str(by_status[status]), pct(by_status[status], total)])
    rows.append(["**All PEPs in scope**", str(total), "100.0%"])
    res.tables["status"] = rows

    kinds = Counter(d.kind for d in decisions.values() if d)
    n_decided = sum(kinds.values())
    superseded_accepted = sum(
        1
        for n, p in peps.items()
        if p.status == "Superseded" and decisions[n] and decisions[n].kind == "accepted"
    )
    res.scalars.update(
        n_decided=str(n_decided),
        n_accepted=str(kinds["accepted"]),
        n_rejected=str(kinds["rejected"]),
        n_withdrawn=str(kinds["withdrawn"]),
        n_open=str(total - n_decided),
        pct_accepted=pct(kinds["accepted"], n_decided),
        pct_rejected=pct(kinds["rejected"], n_decided),
        pct_withdrawn=pct(kinds["withdrawn"], n_decided),
        pct_no=pct(kinds["rejected"] + kinds["withdrawn"], n_decided),
        pct_rejected_of_decisions=pct(kinds["rejected"], kinds["rejected"] + kinds["accepted"]),
        n_superseded_accepted=str(superseded_accepted),
        n_no_decision_event=str(sum(1 for d in decisions.values() if d and d.event is None)),
    )
    rows = [
        ["PEP type", "Decided", "Accepted", "Rejected", "Withdrawn", "Rejected share", "'No' share"]
    ]
    for ptype in ("Standards Track", "Process", "Informational"):
        sub = [d for n, d in decisions.items() if d and peps[n].type == ptype]
        k = Counter(d.kind for d in sub)
        rows.append(
            [
                ptype,
                str(len(sub)),
                str(k["accepted"]),
                str(k["rejected"]),
                str(k["withdrawn"]),
                pct(k["rejected"], len(sub)),
                pct(k["rejected"] + k["withdrawn"], len(sub)),
            ]
        )
    res.tables["outcomes_by_type"] = rows


def _times(
    res: Results,
    peps: dict[int, Pep],
    histories: dict[int, PepHistory],
    decisions: dict[int, Decision | None],
    cleaning: Cleaning,
) -> dict[int, int]:
    """Days from the Created header to the decision; also fills the time tables."""
    days: dict[int, int] = {}
    since_first_commit: dict[int, int] = {}
    for n, dec in decisions.items():
        if dec is None or dec.event is None:
            continue
        if dec.event.initial:
            cleaning.note("time: PEP entered the repository already decided (excluded)", n)
            continue
        created = peps[n].created
        if created is None or dec.event.when < created:
            cleaning.note("time: decision dated before Created header (excluded)", n)
            continue
        days[n] = (dec.event.when - created).days
        since_first_commit[n] = (dec.event.when - histories[n].first_seen).days
    rows = [["Decision", "Type", "n", "Median days", "Middle 50% (days)", "Mean days"]]
    rows_alt = [["Decision", "n", "Median days (from first commit)", "Middle 50% (days)"]]
    for kind in DECIDED:
        for label, ptype in (("all types", None), ("Standards Track", "Standards Track")):
            vals = [d for n, d in days.items() if decisions[n].kind == kind and _is(peps[n], ptype)]
            rows.append([kind.capitalize(), label, *describe(vals)])
            suffix = "" if ptype is None else "_st"
            res.scalars[f"t_med_{kind}{suffix}"] = describe(vals)[1]
            res.scalars[f"t_n_{kind}{suffix}"] = describe(vals)[0]
        alt = [since_first_commit[n] for n in days if decisions[n].kind == kind]
        d = describe(alt)
        rows_alt.append([kind.capitalize(), d[0], d[1], d[2]])
    res.tables["time"] = rows
    res.tables["time_first_commit"] = rows_alt
    res.scalars["n_time"] = str(len(days))
    return days


def _is(pep: Pep, ptype: str | None) -> bool:
    return ptype is None or pep.type == ptype


def _participation(res: Results, peps: dict[int, Pep], cleaning: Cleaning) -> None:
    author_credits = Counter(a for p in peps.values() for a in p.authors)
    total = sum(author_credits.values())
    ranked = [c for _, c in author_credits.most_common()]
    multi = sum(1 for p in peps.values() if len(p.authors) > 1)
    res.scalars.update(
        n_authors=str(len(author_credits)),
        n_credits=str(total),
        top1_share=pct(ranked[0], total),
        top5_share=pct(sum(ranked[:5]), total),
        top10_share=pct(sum(ranked[:10]), total),
        top_decile_share=pct(sum(ranked[: len(ranked) // 10]), total),
        n_decile=str(len(ranked) // 10),
        gini=f"{gini(ranked):.2f}",
        pct_single=pct(sum(1 for c in ranked if c == 1), len(ranked)),
        pct_multi_author=pct(multi, len(peps)),
    )
    seen: set[str] = set()
    by_year: dict[int, list[Pep]] = {}
    for p in sorted(peps.values(), key=lambda q: (q.created or date.max, q.number)):
        if p.created is None:
            cleaning.note("participation: no Created date (left out of yearly table)", p.number)
            continue
        by_year.setdefault(p.created.year, []).append(p)
    rows = [["Year", "PEPs created", "Authors active", "New authors", "Authors so far"]]
    for year, group in sorted(by_year.items()):
        active = {a for p in group for a in p.authors}
        new = active - seen
        seen |= active
        rows.append([str(year), str(len(group)), str(len(active)), str(len(new)), str(len(seen))])
    res.tables["authors_by_year"] = rows


def _periods(
    res: Results,
    peps: dict[int, Pep],
    in_scope: dict[int, Pep],
    decisions: dict[int, Decision | None],
    days: dict[int, int],
) -> None:
    names = [name for name, _ in PERIODS]
    rows = [["Period (by decision date)", "Decided", "Accepted", "Rejected", "Withdrawn"]]
    rows[0] += ["Rejected share", "'No' share", "Median days to decision"]
    stats: dict[str, dict[str, str]] = {}
    for name in names:
        sub = {
            n: d for n, d in decisions.items() if d and d.event and period_of(d.event.when) == name
        }
        k = Counter(d.kind for d in sub.values())
        vals = [days[n] for n in sub if n in days]
        med = f"{statistics.median(vals):.0f}" if vals else "n/a"
        rows.append(
            [
                name,
                str(len(sub)),
                str(k["accepted"]),
                str(k["rejected"]),
                str(k["withdrawn"]),
                pct(k["rejected"], len(sub)),
                pct(k["rejected"] + k["withdrawn"], len(sub)),
                med,
            ]
        )
        stats[name] = {
            "rej": pct(k["rejected"], len(sub)),
            "no": pct(k["rejected"] + k["withdrawn"], len(sub)),
            "med": med,
        }
    res.tables["decisions_by_period"] = rows
    for i, name in enumerate(names):
        res.scalars[f"p{i}_rej"] = stats[name]["rej"]
        res.scalars[f"p{i}_no"] = stats[name]["no"]
        res.scalars[f"p{i}_med"] = stats[name]["med"]

    # Creation cohorts: who writes proposals, and how are they run?
    rows = [
        [
            "Period (by creation date)",
            "PEPs",
            "Distinct authors",
            "New authors",
            "Top-5 author share",
        ]
    ]
    rows[0] += [
        "With Sponsor header",
        "With Delegate header",
        "Discussions-To: mailing list",
        "Discussions-To: Discourse",
        "No Discussions-To",
    ]
    seen: set[str] = set()
    for name in names:
        sub = [p for p in peps.values() if p.created and period_of(p.created) == name]
        sub.sort(key=lambda p: (p.created, p.number))
        authors = {a for p in sub for a in p.authors}
        new = authors - seen
        seen |= authors
        i = names.index(name)
        res.scalars[f"c{i}_peps"] = str(len(sub))
        res.scalars[f"c{i}_authors"] = str(len(authors))
        res.scalars[f"c{i}_new"] = str(len(new))
        res.scalars[f"c{i}_sponsor"] = pct(sum(1 for p in sub if p.sponsors), len(sub))
        res.scalars[f"c{i}_delegate"] = pct(sum(1 for p in sub if p.delegates), len(sub))
        res.scalars[f"c{i}_discourse"] = pct(
            sum(1 for p in sub if _venue(p.discussions_to) == "Discourse"), len(sub)
        )
        res.scalars[f"c{i}_nodisc"] = pct(
            sum(1 for p in sub if _venue(p.discussions_to) == "none"), len(sub)
        )
        author_credits = Counter(a for p in sub for a in p.authors).most_common()
        total = sum(c for _, c in author_credits)
        venue = Counter(_venue(p.discussions_to) for p in sub)
        rows.append(
            [
                name,
                str(len(sub)),
                str(len(authors)),
                str(len(new)),
                pct(sum(c for _, c in author_credits[:5]), total),
                pct(sum(1 for p in sub if p.sponsors), len(sub)),
                pct(sum(1 for p in sub if p.delegates), len(sub)),
                pct(venue["mailing list"], len(sub)),
                pct(venue["Discourse"], len(sub)),
                pct(venue["none"], len(sub)),
            ]
        )
    res.tables["cohorts_by_period"] = rows
    del in_scope


def _venue(discussions_to: str) -> str:
    if not discussions_to:
        return "none"
    host = discussions_to.casefold()
    if "discuss.python.org" in host:
        return "Discourse"
    if "@" in host or "mail.python.org" in host or "python.org/pipermail" in host:
        return "mailing list"
    return "other"


def _delegates(
    res: Results,
    peps: dict[int, Pep],
    decisions: dict[int, Decision | None],
) -> None:
    rows = [
        [
            "Period (by decision date)",
            "Accepted or rejected",
            "With a named delegate",
            "Without delegate",
        ]
    ]
    council_without = 0
    council_total = 0
    for name, _ in PERIODS:
        sub = [
            n
            for n, d in decisions.items()
            if d
            and d.kind in ("accepted", "rejected")
            and d.event
            and period_of(d.event.when) == name
        ]
        with_delegate = sum(1 for n in sub if peps[n].delegates)
        rows.append(
            [
                name,
                str(len(sub)),
                pct(with_delegate, len(sub)),
                pct(len(sub) - with_delegate, len(sub)),
            ]
        )
        idx = [n for n, _ in PERIODS].index(name)
        res.scalars[f"d{idx}_n"] = str(len(sub))
        res.scalars[f"d{idx}_with"] = pct(with_delegate, len(sub))
        res.scalars[f"d{idx}_without"] = pct(len(sub) - with_delegate, len(sub))
        if name == PERIODS[-1][0]:
            council_total, council_without = len(sub), len(sub) - with_delegate
    res.tables["delegate_by_period"] = rows
    delegated = Counter(d for p in peps.values() for d in p.delegates)
    total = sum(delegated.values())
    ranked = [c for _, c in delegated.most_common()]
    res.scalars.update(
        n_delegated_peps=str(sum(1 for p in peps.values() if p.delegates)),
        n_delegates=str(len(delegated)),
        delegate_top1=pct(ranked[0], total),
        delegate_top3=pct(sum(ranked[:3]), total),
        n_council_decided=str(council_total),
        n_council_no_delegate=str(council_without),
    )


def _resolution(
    res: Results,
    peps: dict[int, Pep],
    decisions: dict[int, Decision | None],
) -> None:
    rows = [
        [
            "Period (by decision date)",
            "PEPs with Resolution link",
            "mailing list",
            "Discourse",
            "other",
        ]
    ]
    for name, _ in PERIODS:
        sub = [
            peps[n]
            for n, d in decisions.items()
            if d and d.event and period_of(d.event.when) == name and peps[n].resolution
        ]
        hosts = Counter(_resolution_host(p.resolution) for p in sub)
        rows.append(
            [
                name,
                str(len(sub)),
                str(hosts["mailing list"]),
                str(hosts["Discourse"]),
                str(hosts["other"]),
            ]
        )
    res.tables["resolution_venue"] = rows
    lags = [
        (p.resolution_date - decisions[n].event.when).days
        for n, p in peps.items()
        if decisions[n] and decisions[n].event and p.resolution_date
    ]
    close = sum(1 for lag in lags if abs(lag) <= 7)
    res.scalars.update(
        lag_n=str(len(lags)),
        lag_median=f"{statistics.median(lags):.0f}" if lags else "n/a",
        lag_within_week=pct(close, len(lags)),
        lag_status_late=pct(sum(1 for lag in lags if lag < -30), len(lags)),
    )


def _resolution_host(resolution: str) -> str:
    match = _URL.search(resolution)
    host = urlparse(match.group(0)).netloc.casefold() if match else ""
    if host == "discuss.python.org":
        return "Discourse"
    if host in ("mail.python.org", "mail.python.org:443") or "pipermail" in resolution:
        return "mailing list"
    return "other"


def _extras(
    res: Results,
    peps: dict[int, Pep],
    histories: dict[int, PepHistory],
    decisions: dict[int, Decision | None],
) -> None:
    """Reversals, long-open proposals and the delay between acceptance and Final."""
    pin_date = date.fromisoformat(gitio.run("show", "-s", "--format=%cs", PINNED_COMMIT).strip())
    cutoff = pin_date.replace(year=pin_date.year - 2)
    open_peps = [p for p in peps.values() if p.status in ("Draft", "Deferred")]
    old = [p for p in open_peps if p.created and p.created < cutoff]
    reversals = [
        n
        for n, d in decisions.items()
        if d
        and d.kind == "accepted"
        and any(e.status in ("Rejected", "Withdrawn") for e in histories[n].events)
    ]
    res.scalars.update(
        pin_date=pin_date.isoformat(),
        n_open_total=str(len(open_peps)),
        n_open_old=str(len(old)),
        n_reversals=str(len(reversals)),
    )
    lag_by_period: dict[str, list[int]] = {name: [] for name, _ in PERIODS}
    for n, p in peps.items():
        events = histories[n].events
        accepted = next((e for e in events if e.status in ("Accepted", "Provisional")), None)
        final = next(
            (e for e in events if e.status == "Final" and accepted and e.when >= accepted.when),
            None,
        )
        if p.type == "Standards Track" and accepted and final and not accepted.initial:
            lag_by_period[period_of(accepted.when)].append((final.when - accepted.when).days)
    rows = [["Period of acceptance", "n", "Median days", "Middle 50% (days)", "Mean days"]]
    for name, vals in lag_by_period.items():
        d = describe(vals)
        rows.append([name, d[0], d[1], d[2], d[3]])
    res.tables["impl_lag"] = rows


def _documentation(res: Results, peps: dict[int, Pep], histories: dict[int, PepHistory]) -> None:
    """Dated changes of PEP 1 itself, header-name usage and the facts of the traced PEP."""
    rows = [["Phrase first added to PEP 1", "Date", "Commit", "Commit message"]]
    for term in PEP1_TERMS:
        out = gitio.run(
            "log", PINNED_COMMIT, "--reverse", "--no-renames", "--format=%H|%cs|%s",
            "-S", term, "--", *PEP1_PATHS,
        )  # fmt: skip
        sha, day, subject = out.splitlines()[0].split("|", 2)
        link = f"[{sha[:8]}](https://github.com/python/peps/commit/{sha})"
        rows.append([f"`{term}`", day, link, subject.replace("|", "/")])
    out = gitio.run(
        "log", PINNED_COMMIT, "--reverse", "--no-renames", "--format=%H|%cs|%s",
        "--fixed-strings", "--grep", "Python-Dev to Discourse", "--", *PEP1_PATHS,
    )  # fmt: skip
    sha, day, subject = out.splitlines()[0].split("|", 2)
    link = f"[{sha[:8]}](https://github.com/python/peps/commit/{sha})"
    rows.append(["(commit message) `Python-Dev to Discourse`", day, link, subject])
    res.tables["doc_changes"] = rows
    fields = Counter(p.delegate_field for p in peps.values() if p.delegate_field)
    res.scalars.update(
        n_bdfl_header=str(fields["BDFL-Delegate"]),
        n_pepdelegate_header=str(fields["PEP-Delegate"]),
        n_sponsor_header=str(sum(1 for p in peps.values() if p.sponsors)),
    )
    events = histories[TRACE_PEP].events
    accepted = next(e for e in events if e.status == "Accepted")
    final = next(e for e in events if e.status == "Final")
    for name, event in (("draft", events[0]), ("accepted", accepted), ("final", final)):
        res.scalars[f"trace_{name}_date"] = event.when.isoformat()
        res.scalars[f"trace_{name}_commit"] = event.commit
    res.scalars["trace_created"] = str(peps[TRACE_PEP].created)
    res.scalars["trace_days_to_accept"] = str((accepted.when - peps[TRACE_PEP].created).days)


def _spot_checks(
    res: Results,
    peps: dict[int, Pep],
    histories: dict[int, PepHistory],
    decisions: dict[int, Decision | None],
) -> None:
    rows = [
        [
            "PEP",
            "Header status",
            "Created",
            "First commit",
            "Status history (date: status)",
            "Decision (computed)",
        ]
    ]
    for n in SPOT_CHECK_PEPS:
        pep, hist, dec = peps[n], histories[n], decisions.get(n)
        history = "; ".join(f"{e.when.isoformat()}: {e.status}" for e in hist.events)
        decision = f"{dec.kind} on {dec.event.when.isoformat()}" if dec and dec.event else "none"
        rows.append(
            [str(n), pep.status, str(pep.created), hist.first_seen.isoformat(), history, decision]
        )
    res.tables["spot_checks"] = rows


def _write_csv(
    peps: dict[int, Pep],
    histories: dict[int, PepHistory],
    decisions: dict[int, Decision | None],
    days: dict[int, int],
) -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    with (OUTPUT_DIR / "peps.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(
            [
                "number",
                "type",
                "status",
                "created",
                "first_commit",
                "decision",
                "decision_date",
                "days_to_decision",
                "n_authors",
            ]
        )
        for n, p in peps.items():
            dec = decisions.get(n)
            writer.writerow(
                [
                    n,
                    p.type,
                    p.status,
                    p.created or "",
                    histories[n].first_seen if n in histories else "",
                    dec.kind if dec else "",
                    dec.event.when if dec and dec.event else "",
                    days.get(n, ""),
                    len(p.authors),
                ]
            )
