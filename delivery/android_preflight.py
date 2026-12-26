#!/usr/bin/env python3
"""Fail fast on malformed Android source snapshots; select one CI preview variant."""

import argparse
import re
import sys
from pathlib import Path


MARKDOWN_HEADING = re.compile(r"^#{1,6}\s+\S")
VERSION_FIELD = re.compile(
    r'(?m)^\s*(versionCode|versionName)\s*(?:=\s*)?("([^"\n]*)"|[0-9]+)\s*(?://[^\n]*)?$'
)


def source_problems(root: Path) -> list[str]:
    problems = []
    source = root / "app" / "src"
    paths = sorted(p for p in source.rglob("*") if p.suffix in {".kt", ".java"})
    if not paths:
        return ["app/src contains no .kt or .java files; check the source export"]
    for path in paths:
        try:
            with path.open(encoding="utf-8-sig") as handle:
                first = next((line.strip() for line in handle if line.strip()), "")
        except (OSError, UnicodeError) as exc:
            problems.append(f"{path.relative_to(root)}: unreadable source ({exc})")
            continue
        if MARKDOWN_HEADING.match(first) or first.startswith("\x60\x60\x60"):
            problems.append(
                f"{path.relative_to(root)}: starts with Markdown, not compilable source; "
                "restore the actual frozen implementation"
            )
    return problems


def version_description(root: Path) -> str:
    for name in ("build.gradle.kts", "build.gradle"):
        path = root / "app" / name
        if path.is_file():
            matches = VERSION_FIELD.findall(path.read_text(encoding="utf-8"))
            metadata = ", ".join(f"{key}={quoted or raw}" for key, raw, quoted in matches)
            return f"{path.relative_to(root)}: {metadata or 'version not literal; inspect build config'}"
    return "app/build.gradle(.kts) unavailable"


def select_variant(tasks: str) -> str:
    available = {
        line.split(" - ", 1)[0].strip()
        for line in tasks.splitlines()
    }
    for variant in ("PublicTester", "PublicTesterDebug", "Debug"):
        assemble = f"assemble{variant}"
        test = f"test{variant}UnitTest"
        if assemble in available:
            if test not in available:
                raise ValueError(f"{assemble} exists but {test} is missing; refusing untested preview")
            return variant
    raise ValueError(
        "No supported preview variant: require assemblePublicTester, "
        "assemblePublicTesterDebug or assembleDebug with matching unit-test task"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--tasks", type=Path, help="Gradle :app:tasks --all output; print selected variant")
    args = parser.parse_args()
    if args.tasks:
        try:
            print(select_variant(args.tasks.read_text(encoding="utf-8")))
        except (ValueError, OSError, UnicodeError) as exc:
            print(f"Android preview selection failed: {exc}", file=sys.stderr)
            return 1
        return 0
    print(f"Android snapshot: {version_description(args.root)}")
    problems = source_problems(args.root)
    if problems:
        print("Android source preflight failed:", file=sys.stderr)
        print("\n".join(problems), file=sys.stderr)
        print("See issue #3 for the frozen-source recovery gate.", file=sys.stderr)
        return 1
    print("Source format preflight passed (not a compilation or runtime certificate).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
