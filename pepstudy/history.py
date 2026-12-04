"""Status history of every PEP, reconstructed from the Git log up to the pinned commit."""

import re
from dataclasses import dataclass, field
from datetime import UTC, date, datetime

from pepstudy.config import HEADER_LINE_LIMIT
from pepstudy.gitio import stream_log

_MARKER = "@@COMMIT@@ "
_DIFF = re.compile(r"^diff --git a/.+ b/(.+)$")
_HUNK = re.compile(r"^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@")
_PEP_FILE = re.compile(r"(?:^|/)pep-(\d{4})\.(?:txt|rst)$")
_STATUS = re.compile(r"^[+-]Status:\s*(.*?)\s*$")


@dataclass
class StatusEvent:
    """A change of the Status header that reached the repository."""

    when: date
    status: str
    commit: str
    initial: bool  # True when the PEP first appeared in the repository with this status


@dataclass
class PepHistory:
    """First appearance and status changes of one PEP."""

    first_seen: date
    events: list[StatusEvent] = field(default_factory=list)

    def first_date_of(self, statuses: frozenset[str] | set[str]) -> StatusEvent | None:
        """Return the earliest event whose status is in `statuses`."""
        return next((e for e in self.events if e.status in statuses), None)


def _day(epoch: int) -> date:
    return datetime.fromtimestamp(epoch, UTC).date()


def collect_history() -> dict[int, PepHistory]:
    """Walk the whole history (oldest first) and record every change of a `Status:` header line.

    Files were renamed several times (pep-NNNN.txt -> .rst -> peps/pep-NNNN.rst). Renames are
    not followed explicitly: a rename shows up as a deletion plus an addition that repeats the
    same status, and only *changes* of the last known status are recorded.
    """
    log = stream_log(
        "--reverse",
        "--no-renames",
        "-U0",
        "-p",
        f"--format={_MARKER}%H %ct",
        "--",
        ":(glob)**/pep-[0-9][0-9][0-9][0-9].txt",
        ":(glob)**/pep-[0-9][0-9][0-9][0-9].rst",
    )
    histories: dict[int, PepHistory] = {}
    last_status: dict[int, str] = {}
    commit = ""
    when = date.min
    pending: dict[int, str] = {}
    touched: list[int] = []
    number: int | None = None
    old_line = new_line = 0

    def flush() -> None:
        for num in touched:
            history = histories.setdefault(num, PepHistory(first_seen=when))
            new = pending.get(num)
            if new is not None and new != last_status.get(num):
                initial = num not in last_status
                history.events.append(StatusEvent(when, new, commit, initial))
                last_status[num] = new
        pending.clear()
        touched.clear()

    for line in log:
        line = line.rstrip("\n")  # noqa: PLW2901
        if line.startswith(_MARKER):
            flush()
            commit, epoch = line[len(_MARKER) :].split()
            when = _day(int(epoch))
            number = None
            continue
        diff = _DIFF.match(line)
        if diff:
            found = _PEP_FILE.search(diff.group(1))
            number = int(found.group(1)) if found and int(found.group(1)) else None
            if number is not None and number not in touched:
                touched.append(number)
            continue
        hunk = _HUNK.match(line)
        if hunk:
            old_line, new_line = int(hunk.group(1)), int(hunk.group(2))
            continue
        if number is None:
            continue
        if line.startswith("+") and not line.startswith("+++"):
            status = _STATUS.match(line)
            if status and new_line <= HEADER_LINE_LIMIT:
                pending[number] = status.group(1)
            new_line += 1
        elif line.startswith("-") and not line.startswith("---"):
            old_line += 1
    flush()
    return histories
