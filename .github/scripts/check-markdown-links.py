#!/usr/bin/env python3
"""Check that relative file links in the project's Markdown files exist."""

from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
MARKDOWN_FILES = [
    ROOT / "README.md",
    ROOT / "CONTRIBUTING.md",
    ROOT / ".github" / "PULL_REQUEST_TEMPLATE.md",
    ROOT / ".github" / "ISSUE_TEMPLATE" / "improvement.md",
]

errors: list[str] = []
checked = 0

for markdown_file in MARKDOWN_FILES:
    if not markdown_file.is_file():
        errors.append(f"Missing Markdown file: {markdown_file.relative_to(ROOT)}")
        continue

    for line_number, line in enumerate(markdown_file.read_text(encoding="utf-8").splitlines(), 1):
        for match in LINK_RE.finditer(line):
            destination = match.group(1).strip().split(maxsplit=1)[0].strip("<>")
            parsed = urlsplit(destination)

            if parsed.scheme or parsed.netloc or not parsed.path:
                continue

            target = (markdown_file.parent / unquote(parsed.path)).resolve()
            try:
                target.relative_to(ROOT)
            except ValueError:
                errors.append(
                    f"{markdown_file.relative_to(ROOT)}:{line_number}: link escapes repository: {destination}"
                )
                continue

            checked += 1
            if not target.exists():
                errors.append(
                    f"{markdown_file.relative_to(ROOT)}:{line_number}: missing local target: {destination}"
                )

if errors:
    print("Markdown link check failed:")
    for error in errors:
        print(f"- {error}")
    raise SystemExit(1)

print(f"Markdown link check passed ({checked} local file links checked).")
