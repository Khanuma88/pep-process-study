"""Fixed settings of the study: the pinned snapshot, paths and process-change dates."""

from datetime import date
from pathlib import Path

# The one snapshot of github.com/python/peps used for every result (full 40-character hash).
PINNED_COMMIT = "11c90dd248b4d144a8ded297c40d14685087730f"
REPO_URL = "https://github.com/python/peps.git"

# All paths are resolved relative to the repository root, never to the current directory.
ROOT = Path(__file__).resolve().parent.parent
CLONE_DIR = ROOT / ".work" / "peps"
OUTPUT_DIR = ROOT / "output"
LINKS_PATH = ROOT / "docs" / "links.md"

# Generated documents: (template, output). Numbers in them come from the code, never typed by hand.
GENERATED_DOCS = (
    (ROOT / "docs" / "report.template.md", ROOT / "docs" / "report.md"),
    (ROOT / "docs" / "readme.template.md", ROOT / "README.md"),
)

# Dates at which the documented process changed (sources: PEP 512, PEP 13, PEP 8100).
# Each period starts on the given date. Periods are used for decision dates and creation dates.
GITHUB_MOVE = date(2017, 2, 10)  # PEP 512: CPython development moved to GitHub on 2017-02-10
BDFL_STEPS_DOWN = date(2018, 7, 1)  # PEP 13: Guido van Rossum stepped down in July 2018
COUNCIL_ELECTED = date(2019, 2, 5)  # PEP 8100: first council election voting ended 2019-02-04
PERIODS: list[tuple[str, date]] = [
    ("P0 BDFL, Mercurial", date.min),
    ("P1 BDFL, GitHub", GITHUB_MOVE),
    ("P2 transition", BDFL_STEPS_DOWN),
    ("P3 Steering Council", COUNCIL_ELECTED),
]

# Statuses, as defined in PEP 1 ("PEP Header Preamble" and "PEP Workflow").
KNOWN_STATUSES = (
    "Draft",
    "Active",
    "Accepted",
    "Provisional",
    "Deferred",
    "Rejected",
    "Withdrawn",
    "Final",
    "Superseded",
)
ACCEPTED_STATUSES = frozenset({"Accepted", "Provisional", "Final"})

# Only the header lies in the first lines of a file; changes below this line are body text.
HEADER_LINE_LIMIT = 40

# Names of one person written in two ways (key is the normalised alias, value the canonical key).
AUTHOR_ALIASES = {"seth larson": "seth michael larson"}
# Entries in the Author field that are groups, not people.
GROUP_AUTHORS = frozenset({"the python core team and community"})

# PEPs checked by hand against the repository (see docs/report.md, Part 2).
SPOT_CHECK_PEPS = (8, 20, 308, 572, 750)

# The PEP followed end to end in Part 3.
TRACE_PEP = 750

# Phrases whose first appearance in PEP 1 marks a documented change of the process.
# The file moved (pep-0001.txt -> .rst -> peps/pep-0001.rst), so every historic path is searched.
PEP1_PATHS = ("pep-0001.txt", "pep-0001.rst", "peps/pep-0001.rst")
PEP1_TERMS = (
    "Provisional",
    "Steering Council",
    "Sponsor",
    "PEP-Delegate",
    "Discourse",
    "Typing Council",
    "Packaging Council",
)
