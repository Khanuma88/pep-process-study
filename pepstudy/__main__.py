"""Command line: `python -m pepstudy fetch | analyze | report | check`."""

import argparse
import sys

from pepstudy import gitio, metrics, render
from pepstudy.config import LINKS_PATH


def main(argv: list[str] | None = None) -> int:
    """Run one sub-command and return the process exit code."""
    parser = argparse.ArgumentParser(prog="pepstudy", description=__doc__)
    parser.add_argument(
        "command",
        choices=["fetch", "analyze", "report", "check"],
        help="fetch: clone python/peps; analyze: print all values and tables; "
        "report: regenerate docs/report.md and README.md; "
        "check: fail if either file is out of date",
    )
    command = parser.parse_args(argv).command
    if command == "fetch":
        gitio.fetch()
        sys.stdout.write("python/peps is available and the pinned commit exists.\n")
        return 0
    results = metrics.analyze()
    if command == "analyze":
        sys.stdout.write("## values\n")
        for key, value in results.scalars.items():
            sys.stdout.write(f"{key} = {value}\n")
        for name, rows in results.tables.items():
            sys.stdout.write(f"\n## {name}\n{render.markdown_table(rows)}\n")
        return 0
    if command == "report":
        for path in render.write_all(results):
            sys.stdout.write(f"Wrote {path}\n")
        return 0
    rendered = render.render_all(results)
    stale = [
        path
        for path, content in rendered.items()
        if not path.exists() or path.read_text(encoding="utf-8") != content
    ]
    for path in stale:
        sys.stderr.write(f"{path} differs from what the code produces.\n")
    unlisted = render.links_missing_from(rendered, LINKS_PATH)
    for path, urls in unlisted.items():
        for url in sorted(urls):
            sys.stderr.write(f"{path.name}: link not listed in docs/links.md: {url}\n")
    if stale or unlisted:
        return 1
    sys.stdout.write("Documents match the code's output and every link is listed in links.md.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
