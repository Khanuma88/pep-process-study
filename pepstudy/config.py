"""Fixed settings of the study: the pinned snapshot, paths and process-change dates."""

from datetime import date
from pathlib import Path

PINNED_COMMIT = "11c90dd248b4d144a8ded297c40d14685087730f"
REPO_URL = "https://github.com/python/peps.git"

ROOT = Path(__file__).resolve().parent.parent
CLONE_DIR = ROOT / ".work" / "peps"
OUTPUT_DIR = ROOT / "output"
LINKS_PATH = ROOT / "docs" / "links.md"

GENERATED_DOCS = (
    (ROOT / "docs" / "report.template.md", ROOT / "docs" / "report.md"),
    (ROOT / "docs" / "readme.template.md", ROOT / "README.md"),
)


GITHUB_MOVE = date(2017, 2, 10)  
BDFL_STEPS_DOWN = date(2018, 7, 1)  
COUNCIL_ELECTED = date(2019, 2, 5)  
PERIODS: list[tuple[str, date]] = [
    ("P0 BDFL, Mercurial", date.min),
    ("P1 BDFL, GitHub", GITHUB_MOVE),
    ("P2 transition", BDFL_STEPS_DOWN),
    ("P3 Steering Council", COUNCIL_ELECTED),
]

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

HEADER_LINE_LIMIT = 40

AUTHOR_ALIASES = {"seth larson": "seth michael larson"}

GROUP_AUTHORS = frozenset({"the python core team and community"})

SPOT_CHECK_PEPS = (8, 20, 308, 572, 750)

TRACE_PEP = 750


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
