#!/usr/bin/env python3
"""Check the committed preflight demo verdicts. Standard library only.

From a checkout::

    python examples/verify_preflight_reports.py

Without cloning, fetch the committed files::

    python examples/verify_preflight_reports.py --remote

The 60-second README snippet asserts the same expected hook. Exit 0 if both
saved reports match; exit 1 otherwise. This does not inspect your machine and
does not render Office pages.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from pathlib import Path

REMOTE_BASE = (
    "https://raw.githubusercontent.com/zhuyep/office-diff-action/main/"
    "assets/preflight-demo"
)
EXPECT = {
    "text-change": ("changed", "same_observed", 0),
    "environment-drift": ("no_extracted_text_change", "changed", 2),
}


def repo_root():
    try:
        return Path(__file__).resolve().parents[1]
    except (NameError, OSError):
        return None


def local_summary(name):
    candidates = []
    root = repo_root()
    if root is not None:
        candidates.append(root / "assets" / "preflight-demo" / name / "summary.json")
    cwd = Path.cwd()
    candidates.append(cwd / "assets" / "preflight-demo" / name / "summary.json")
    candidates.append(cwd.parent / "assets" / "preflight-demo" / name / "summary.json")
    for path in candidates:
        if path.is_file():
            return path
    return None


def load_report(name, remote):
    if not remote:
        path = local_summary(name)
        if path is not None:
            return json.loads(path.read_text(encoding="utf-8"))
        raise FileNotFoundError(
            "Local summary.json not found for {0}; pass --remote to fetch it.".format(
                name
            )
        )
    url = "{0}/{1}/summary.json".format(REMOTE_BASE, name)
    with urllib.request.urlopen(url, timeout=30) as resp:
        return json.load(resp)


def verdict(data):
    return (
        data["text"]["status"],
        data["environment_comparison"]["status"],
        len(data["warnings"]),
    )


def format_line(name, text_status, environment_status, warning_count):
    return "{0}: Text: {1}; environment: {2}; warnings: {3}".format(
        name, text_status, environment_status, warning_count
    )


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Check saved preflight demo verdicts (no renderer, no pip)."
    )
    parser.add_argument(
        "--remote",
        action="store_true",
        help="Fetch committed summary.json files from GitHub instead of local files.",
    )
    args = parser.parse_args(argv)
    ok = True
    for name, expected in EXPECT.items():
        got = verdict(load_report(name, args.remote))
        print(format_line(name, *got))
        if got != expected:
            print(
                "  expected " + format_line(name, *expected).split(": ", 1)[1],
                file=sys.stderr,
            )
            ok = False
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

