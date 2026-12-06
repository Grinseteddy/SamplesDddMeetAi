#!/usr/bin/env python3
"""
Regenerate README.md's skills section from each SKILL.md's YAML frontmatter.

Usage:
    python3 generate_readme.py            # write README.md
    python3 generate_readme.py --check    # exit 1 if README.md is out of date (for CI)
    python3 generate_readme.py --print-only

Run from the repo root (next to Chapter02, Chapter04, ...).
"""

import argparse
import pathlib
import re
import sys

try:
    import yaml  # PyYAML
except ImportError:
    print("This script needs PyYAML: pip install pyyaml --break-system-packages", file=sys.stderr)
    sys.exit(1)

REPO_ROOT = pathlib.Path(__file__).resolve().parent

INTRO = """# Samples DDD Meets AI

This repository contains the samples used for the book 'DDD Meets AI' by Annegret Junker.
Besides AI examples, the repository contains skills that are useful when creating software from the very first idea up to an implemented application.

"""

OUTRO = """

The samples are collected per chapter.

E.g., prompts as md or even generated code bases in corresponding sub-folders.
"""

# (folder, heading) in the order they should appear. Add a chapter here the
# day you add a Chapter0X folder with its own Skills/ directory.
CHAPTERS = [
    ("Chapter02", "Chapter 2—How not to design software"),
    ("Chapter04", "Chapter 4—Ideation Process"),
    ("Chapter05", "Chapter 5—Capability Map and Core Domain"),
    ("Chapter06", "Chapter 6—Domain Storytelling"),
    ("Chapter07", "Chapter 7—Visual Glossary"),
    ("Chapter08", "Chapter 8—Event Storming"),
    ("Chapter09", "Chapter 9—Event Modeling"),
    ("Chapter10", "Chapter 10—Context Map"),
    ("Chapter11", "Chapter 11—Knowledge Graph & Lightweight ADRs"),
    ("Chapter12", "Chapter 12—API Specifications"),
]


def read_frontmatter(skill_md_path: pathlib.Path):
    """Return (name, description) parsed from a SKILL.md's YAML frontmatter."""
    text = skill_md_path.read_text(encoding="utf-8")
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.DOTALL)
    if not match:
        return None, None
    data = yaml.safe_load(match.group(1)) or {}
    return data.get("name"), data.get("description")


def find_skill_dirs(chapter_dir: pathlib.Path):
    """Every immediate subfolder of <chapter>/Skills that contains a SKILL.md, sorted by name."""
    skills_dir = chapter_dir / "Skills"
    if not skills_dir.is_dir():
        return []
    return sorted(
        p.parent for p in skills_dir.glob("*/SKILL.md")
    )


def render_chapter(chapter_folder: str, chapter_title: str) -> str:
    chapter_dir = REPO_ROOT / chapter_folder
    lines = [f"**[{chapter_title}](./{chapter_folder})**", ""]

    skill_dirs = find_skill_dirs(chapter_dir)
    if not skill_dirs:
        return "\n".join(lines) + "\n"

    for skill_dir in skill_dirs:
        skill_file = skill_dir / "SKILL.md"
        name, description = read_frontmatter(skill_file)
        rel_path = skill_file.relative_to(REPO_ROOT).as_posix()
        display_name = name or skill_dir.name
        lines.append(f"- **{display_name}** — [{skill_dir.name}](./{rel_path})")
        lines.append("  <details>")
        lines.append("  <summary>ℹ️ description</summary>")
        lines.append("")
        if description:
            lines.append(f"  {description}")
        else:
            lines.append("  *(no description found in SKILL.md frontmatter)*")
        lines.append("  </details>")
        lines.append("")

    return "\n".join(lines)


def build_readme() -> str:
    blocks = [render_chapter(folder, title) for folder, title in CHAPTERS]
    return INTRO + "\n".join(blocks) + OUTRO


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--print-only", action="store_true", help="Print instead of writing README.md")
    parser.add_argument("--check", action="store_true", help="Exit 1 if README.md would change (for CI)")
    parser.add_argument("--output", default="README.md")
    args = parser.parse_args()

    new_readme = build_readme()

    if args.print_only:
        print(new_readme)
        return

    output_path = REPO_ROOT / args.output

    if args.check:
        current = output_path.read_text(encoding="utf-8") if output_path.exists() else ""
        if current != new_readme:
            print(f"{args.output} is out of date. Run: python3 generate_readme.py", file=sys.stderr)
            sys.exit(1)
        print(f"{args.output} is up to date.")
        return

    output_path.write_text(new_readme, encoding="utf-8")
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
