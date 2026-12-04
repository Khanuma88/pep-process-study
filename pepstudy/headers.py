"""Parsing and cleaning of the RFC 2822-style header at the top of every PEP file."""

import re
import unicodedata
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime

from pepstudy.config import AUTHOR_ALIASES, GROUP_AUTHORS, KNOWN_STATUSES

_FIELD = re.compile(r"^([A-Za-z][A-Za-z-]*):[ \t]*(.*)$")
_EMAIL = re.compile(r"<[^>]*>")
_DATE = re.compile(r"\b(\d{1,2}-[A-Za-z]{3}-\d{4})\b")
_SUFFIXES = frozenset({"jr.", "sr.", "jr", "sr", "ii", "iii"})


@dataclass
class Cleaning:
    """Counts of every cleaning decision, with the PEP numbers it affected."""

    rules: dict[str, list[int]] = field(default_factory=lambda: defaultdict(list))

    def note(self, rule: str, number: int) -> None:
        """Record that `rule` changed or excluded PEP `number`."""
        self.rules[rule].append(number)

    def summary(self, listed_up_to: int = 20) -> list[list[str]]:
        """Table rows (rule, count, PEP numbers); numbers are listed when there are few of them."""
        rows = [["Cleaning decision", "PEPs affected", "PEP numbers"]]
        for rule, nums in sorted(self.rules.items()):
            unique = sorted(set(nums))
            shown = ", ".join(str(n) for n in unique) if len(unique) <= listed_up_to else "many"
            rows.append([rule, str(len(unique)), shown or "none"])
        return rows


@dataclass
class Pep:
    """One proposal as described by its header at the pinned commit."""

    number: int
    title: str
    status: str
    type: str
    created: date | None
    authors: list[str]
    delegate_field: str
    delegates: list[str]
    sponsors: list[str]
    discussions_to: str
    resolution: str
    resolution_date: date | None
    path: str


def parse_header(text: str) -> dict[str, str]:
    """Return the header fields; the header ends at the first blank line."""
    fields: dict[str, str] = {}
    last: str | None = None
    for line in text.splitlines():
        if not line.strip():
            break
        if line[0] in " \t" and last is not None:
            fields[last] += " " + line.strip()
            continue
        match = _FIELD.match(line)
        if match:
            last = match.group(1)
            fields[last] = match.group(2).strip()
    return fields


def _parse_date(value: str) -> date | None:
    try:
        return datetime.strptime(value, "%d-%b-%Y").date()  # noqa: DTZ007 - date only
    except ValueError:
        return None


def person_key(name: str) -> str:
    """Normalise a person's name so that spelling variants compare equal."""
    folded = unicodedata.normalize("NFKD", name)
    folded = "".join(c for c in folded if not unicodedata.combining(c))
    key = re.sub(r"\s+", " ", folded.replace(".", "").casefold()).strip()
    return AUTHOR_ALIASES.get(key, key)


def split_people(value: str, number: int, cleaning: Cleaning) -> list[str]:
    """Split an Author/Delegate field into normalised person keys, dropping groups."""
    if _EMAIL.search(value):
        cleaning.note("author field: e-mail addresses removed", number)
    parts = [p.strip() for p in _EMAIL.sub("", value).split(",")]
    names: list[str] = []
    for part in parts:
        if not part:
            continue
        if part.casefold() in _SUFFIXES and names:
            # "Name, Jr." was split on the comma: glue the suffix back on.
            names[-1] += f" {part}"
            cleaning.note("author field: name suffix re-attached", number)
            continue
        names.append(part)
    people: list[str] = []
    for name in names:
        key = person_key(name)
        if key in GROUP_AUTHORS:
            cleaning.note("author field: group entry excluded from people", number)
            continue
        if key != re.sub(r"\s+", " ", name.replace(".", "").casefold()).strip():
            cleaning.note("author field: accents/spelling variants folded", number)
        people.append(key)
    return people


def build_pep(number: int, path: str, text: str, cleaning: Cleaning) -> Pep:
    """Turn the header of one file into a cleaned `Pep` record."""
    head = parse_header(text)
    if re.search(r"^(Status|Type):[ \t]{2,}\S", text.split("\n\n", 1)[0], re.MULTILINE):
        cleaning.note("header: padded Status/Type values trimmed", number)
    raw_status = head.get("Status", "")
    status = re.sub(r"\s+", " ", raw_status).strip()
    canonical = next((s for s in KNOWN_STATUSES if s.casefold() == status.casefold()), status)
    if canonical != raw_status:
        cleaning.note("status: whitespace/case normalised", number)
    if canonical not in KNOWN_STATUSES:
        cleaning.note(f"status: non-standard value {canonical!r} (excluded from outcomes)", number)
    ptype = re.sub(r"\s+", " ", head.get("Type", "")).strip()
    created = _parse_date(head.get("Created", ""))
    if created is None:
        cleaning.note("created: unparsable date", number)
    if int(head.get("PEP", "-1")) != number:
        cleaning.note("header PEP number differs from file name", number)
    delegate_field = "PEP-Delegate" if "PEP-Delegate" in head else "BDFL-Delegate"
    delegate_raw = head.get(delegate_field)
    resolution = head.get("Resolution", "")
    found = _DATE.search(resolution)
    return Pep(
        number=number,
        title=head.get("Title", ""),
        status=canonical,
        type=ptype,
        created=created,
        authors=split_people(head.get("Author", ""), number, cleaning),
        delegate_field=delegate_field if delegate_raw else "",
        delegates=split_people(delegate_raw, number, cleaning) if delegate_raw else [],
        sponsors=split_people(head["Sponsor"], number, cleaning) if "Sponsor" in head else [],
        discussions_to=head.get("Discussions-To", ""),
        resolution=resolution,
        resolution_date=_parse_date(found.group(1)) if found else None,
        path=path,
    )
