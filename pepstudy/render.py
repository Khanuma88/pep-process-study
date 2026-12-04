"""Turn the analysis results into Markdown tables and fill the report template."""

import re
from functools import cache
from pathlib import Path

from pepstudy import gitio
from pepstudy.config import GENERATED_DOCS, PINNED_COMMIT
from pepstudy.metrics import Results

_PLACEHOLDER = re.compile(r"\{\{\s*([^{}]+?)\s*\}\}")
_URL = re.compile(r"https?://[^\s)>\]`]+")
_UNDERLINE = re.compile(r"^([=\-~^]){3,}$")
_BLOB = f"https://github.com/python/peps/blob/{PINNED_COMMIT}"


def markdown_table(rows: list[list[str]]) -> str:
    """Render rows (first row is the header) as a GitHub-flavoured Markdown table."""
    head, *body = rows
    lines = ["| " + " | ".join(head) + " |", "|" + "|".join(" --- " for _ in head) + "|"]
    lines += ["| " + " | ".join(row) + " |" for row in body]
    return "\n".join(lines)


@cache
def _lines(number: int) -> list[str]:
    path = f"peps/pep-{number:04d}.rst"
    return gitio.read_files([path])[path].splitlines()


def section_link(number: int, heading: str) -> str:
    """Permalink (pinned commit, plain view) to the line where `heading` starts in a PEP.

    Fails when the heading does not exist, so the report cannot cite a section that is not there.
    """
    lines = _lines(number)
    for i, line in enumerate(lines[:-1]):
        if line.strip() == heading and _UNDERLINE.match(lines[i + 1].strip()):
            return f"{_BLOB}/peps/pep-{number:04d}.rst?plain=1#L{i + 1}"
    msg = f"PEP {number} has no section titled {heading!r} at the pinned commit"
    raise KeyError(msg)


def render_template(template_path: Path, results: Results) -> str:
    """Fill the placeholders of one template; an unknown placeholder is an error.

    Forms: `{{key}}` (a number or text), `{{table.name}}`, `{{pep:N}}` (permalink to a PEP file)
    and `{{section:N:Heading}}` (permalink to a section of a PEP).
    """
    template = template_path.read_text(encoding="utf-8")

    def substitute(match: re.Match[str]) -> str:
        key = match.group(1)
        if key.startswith("table."):
            return markdown_table(results.tables[key.removeprefix("table.")])
        if key.startswith("pep:"):
            return f"{_BLOB}/peps/pep-{int(key.removeprefix('pep:')):04d}.rst"
        if key.startswith("section:"):
            number, heading = key.removeprefix("section:").split(":", 1)
            return section_link(int(number), heading)
        return results.scalars[key]

    return _PLACEHOLDER.sub(substitute, template)


def render_all(results: Results) -> dict[Path, str]:
    """Render every generated document: output path -> content."""
    return {out: render_template(template, results) for template, out in GENERATED_DOCS}


def write_all(results: Results) -> list[Path]:
    """Write every generated document and return the paths written."""
    rendered = render_all(results)
    for path, content in rendered.items():
        path.write_text(content, encoding="utf-8", newline="\n")
    return list(rendered)


def urls_in(text: str) -> set[str]:
    """Every http(s) URL in a Markdown text, without trailing punctuation."""
    return {url.rstrip(".,;") for url in _URL.findall(text)}


def links_missing_from(documents: dict[Path, str], links_file: Path) -> dict[Path, set[str]]:
    """For each document, the URLs that docs/links.md does not list."""
    listed = urls_in(links_file.read_text(encoding="utf-8")) if links_file.exists() else set()
    return {
        path: missing for path, text in documents.items() if (missing := urls_in(text) - listed)
    }
