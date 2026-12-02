#!/usr/bin/env python
# SPDX-FileCopyrightText: Vanessa Aloia
# SPDX-License-Identifier: MIT

"""Build project documentation with zensical, with the build info (version, commit, date)."""

import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path


def get_commit_sha(root: Path) -> str:
    """Return the short SHA of the current commit.

    Parameters
    ----------
    root : Path
        root folder of the repository

    Returns
    -------
    str
        short SHA from the CI variable or from git, "n/a" if it is not available
    """
    sha = os.getenv("CI_COMMIT_SHORT_SHA")
    if sha:
        return sha
    try:
        return subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=root,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "n/a"


def main() -> int:
    """Build documentation with zensical.

    The build info page ``docs/about/build.md`` is rendered from ``tools/build.template.md``
    for the build and restored to its default content afterwards, so the script can be run
    many times and the repository is left unchanged.

    Returns
    -------
    int
        exit code
    """
    root = Path(__file__).resolve().parent.parent

    if (root / "site").exists():
        shutil.rmtree(root / "site")

    tag = os.getenv("CI_COMMIT_TAG") or os.getenv("GITHUB_REF_NAME") or "dev"
    sha = get_commit_sha(root)
    date = datetime.now().strftime("%Y-%m-%d")
    doc_name = f"{date}-{tag}-{sha}-html-doc"

    template = (root / "tools" / "build.template.md").read_text(encoding="utf-8")
    build_page = root / "docs" / "about" / "build.md"
    default_page = build_page.read_text(encoding="utf-8")
    rendered = template.replace("__SHA__", sha).replace("__TAG__", tag).replace("__DATE__", date)

    build_page.write_text(rendered, encoding="utf-8", newline="\n")
    try:
        subprocess.run(
            [sys.executable, "-m", "zensical", "build", "-f", str(root / "zensical.toml")],
            check=True,
        )
    finally:
        build_page.write_text(default_page, encoding="utf-8", newline="\n")

    if os.getenv("CI") == "true":
        shutil.make_archive(f"documentation-{doc_name}", "zip", root_dir=root, base_dir="site")

    return 0


if __name__ == "__main__":
    sys.exit(main())
