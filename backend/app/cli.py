"""
ColorFocus command-line interface (local use only).

Usage:
    uv run python -m backend.app.cli workbook --languages zh-TW --name Mom -o mom.pdf
    uv run python -m backend.app.cli workbook --languages vietnamese,zh-TW,english,spanish --puzzles 2 -o dad.pdf
    uv run python -m backend.app.cli workbook-trace --languages vietnamese,english --steps 4 -o trace.pdf
"""

import argparse

from backend.app.constants.color_labels import Language
from backend.app.services.tracing import STEPS, TRACING_LANGUAGES, build_tracing_html
from backend.app.services.workbook import build_workbook_html, write_pdf

LANGUAGE_CODES = [lang.value for lang in Language]


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(prog="colorfocus", description="ColorFocus local tools")
    commands = parser.add_subparsers(dest="command", required=True)

    workbook = commands.add_parser("workbook", help="Generate a printable PDF workbook")
    workbook.add_argument(
        "--languages",
        default="zh-TW",
        help=f"Comma-separated languages, one section each. Choices: {', '.join(LANGUAGE_CODES)}",
    )
    workbook.add_argument("--seed", type=int, default=1, help="Change the seed to get a fresh workbook")
    workbook.add_argument("--name", help="Reader's name for the cover page")
    workbook.add_argument(
        "--level",
        choices=["standard", "challenge"],
        default="standard",
        help="challenge = larger grids, more colors, fewer matching words",
    )
    workbook.add_argument("--puzzles", type=int, help="Puzzles per language, easiest first (default: 4)")
    workbook.add_argument("-o", "--output", default="workbook.pdf", help="Output PDF path")

    trace = commands.add_parser("workbook-trace", help="Generate a two-hand mirror tracing workbook")
    trace.add_argument(
        "--languages",
        default="vietnamese,english",
        help=f"Comma-separated languages; pages use the first. Choices: {', '.join(TRACING_LANGUAGES)}",
    )
    trace.add_argument("--name", help="Reader's name for the cover page")
    trace.add_argument("--steps", type=int, help=f"Print steps up to this one (1-{len(STEPS)}, default: all)")
    trace.add_argument("--start", type=int, default=1, help="First step to print (default: 1)")
    trace.add_argument("-o", "--output", default="tracing.pdf", help="Output PDF path")

    args = parser.parse_args(argv)

    if args.command == "workbook-trace":
        languages = [code.strip() for code in args.languages.split(",") if code.strip()]
        unknown = [code for code in languages if code not in TRACING_LANGUAGES]
        if unknown or not languages:
            parser.error(f"Unknown language(s): {', '.join(unknown) or '(none given)'}. Choices: {', '.join(TRACING_LANGUAGES)}")
        last = len(STEPS) if args.steps is None else args.steps
        if not 1 <= args.start <= last <= len(STEPS):
            parser.error(f"Need 1 <= --start <= --steps <= {len(STEPS)}")
        write_pdf(build_tracing_html(languages, name=args.name, steps=args.steps, start=args.start), args.output)
        print(f"Wrote {args.output}")
        return

    languages = [code.strip() for code in args.languages.split(",") if code.strip()]
    unknown = [code for code in languages if code not in LANGUAGE_CODES]
    if unknown or not languages:
        parser.error(
            f"Unknown language(s): {', '.join(unknown) or '(none given)'}. Choices: {', '.join(LANGUAGE_CODES)}"
        )

    write_pdf(build_workbook_html(languages, seed=args.seed, name=args.name, level=args.level, puzzles=args.puzzles), args.output)
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
