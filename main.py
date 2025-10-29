import argparse
import random
import re
import sys
from pathlib import Path

import genanki
import markdown

MODEL_ID: int = 1935647890

STYLES_CSS: str = """
.card {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    font-size: 18px;
    line-height: 1.6;
    text-align: left;
    color: #24292e;
    background-color: #ffffff;
    max-width: 720px;
    margin: 1.5em auto;
    padding: 30px;
    border: 1px solid #e1e4e8;
    border-radius: 8px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.05);
}

.card hr#answer {
    border: 1px dashed #dfe2e5;
    margin: 25px 0;
}

h1, h2, h3, h4, h5, h6 {
    margin-top: 24px;
    margin-bottom: 16px;
    font-weight: 600;
    line-height: 1.25;
    border-bottom: 1px solid #eaecef;
    padding-bottom: 0.3em;
}

h2 { font-size: 1.5em; }
h3 { font-size: 1.25em; }

table {
    border-collapse: collapse;
    margin: 15px 0;
    width: 100%;
    border: 1px solid #dfe2e5;
}
th, td {
    border: 1px solid #dfe2e5;
    padding: 8px 12px;
}
th {
    background-color: #f6f8fa;
    font-weight: 600;
}
tr:nth-child(even) {
    background-color: #f6f8fa;
}

code {
    font-family: "SFMono-Regular", Consolas, "Liberation Mono", Menlo, Courier, monospace;
    font-size: 0.9em;
    background-color: rgba(27,31,35,0.05);
    padding: 0.2em 0.4em;
    margin: 0;
    border-radius: 3px;
}

pre {
    font-family: "SFMono-Regular", Consolas, "Liberation Mono", Menlo, Courier, monospace;
    font-size: 0.85em;
    line-height: 1.45;
    background-color: #f6f8fa;
    border: 1px solid #dfe2e5;
    border-radius: 6px;
    padding: 16px;
    overflow-x: auto;
}

pre code {
    background-color: transparent;
    padding: 0;
    margin: 0;
    border: none;
}

blockquote {
    border-left: 4px solid #dfe2e5;
    padding-left: 15px;
    color: #586069;
    margin-left: 0;
}

/* --- Pygments (Light GitHub-like) --- */
.highlight .hll { background-color: #ffffcc }
.highlight .c { color: #6a737d } /* Comment */
.highlight .err { color: #b31d1a } /* Error */
.highlight .k { color: #d73a49 } /* Keyword */
.highlight .o { color: #d73a49 } /* Operator */
.highlight .p { color: #24292e } /* Punctuation */
.highlight .cm { color: #6a737d } /* Comment.Multiline */
.highlight .cp { color: #6a737d } /* Comment.Preproc */
.highlight .c1 { color: #6a737d } /* Comment.Single */
.highlight .cs { color: #6a737d } /* Comment.Special */
.highlight .gd { color: #b31d1a } /* Generic.Deleted */
.highlight .ge { font-style: italic } /* Generic.Emph */
.highlight .gh { color: #24292e; font-weight: bold } /* Generic.Heading */
.highlight .gi { color: #22863a } /* Generic.Inserted */
.highlight .gs { font-weight: bold } /* Generic.Strong */
.highlight .gu { color: #24292e; font-weight: bold } /* Generic.Subheading */
.highlight .kc { color: #d73a49 } /* Keyword.Constant */
.highlight .kd { color: #d73a49 } /* Keyword.Declaration */
.highlight .kn { color: #d73a49 } /* Keyword.Namespace */
.highlight .kp { color: #d73a49 } /* Keyword.Pseudo */
.highlight .kr { color: #d73a49 } /* Keyword.Reserved */
.highlight .kt { color: #d73a49 } /* Keyword.Type */
.highlight .m { color: #005cc5 } /* Literal.Number */
.highlight .s { color: #032f62 } /* Literal.String */
.highlight .n { color: #24292e } /* Name */
.highlight .na { color: #005cc5 } /* Name.Attribute */
.highlight .nb { color: #005cc5 } /* Name.Builtin */
.highlight .nc { color: #e36209 } /* Name.Class */
.highlight .no { color: #005cc5 } /* Name.Constant */
.highlight .nd { color: #e36209 } /* Name.Decorator */
.highlight .ni { color: #005cc5 } /* Name.Entity */
.highlight .ne { color: #e36209 } /* Name.Exception */
.highlight .nf { color: #6f42c1 } /* Name.Function */
.highlight .nn { color: #e36209 } /* Name.Namespace */
.highlight .nt { color: #22863a } /* Name.Tag */
.highlight .nv { color: #e36209 } /* Name.Variable */
.highlight .ow { color: #d73a49 } /* Operator.Word */
.highlight .w { color: #24292e } /* Text.Whitespace */
.highlight .mf { color: #005cc5 } /* Literal.Number.Float */
.highlight .mh { color: #005cc5 } /* Literal.Number.Hex */
.highlight .mi { color: #005cc5 } /* Literal.Number.Integer */
.highlight .mo { color: #005cc5 } /* Literal.Number.Oct */
.highlight .sb { color: #032f62 } /* Literal.String.Backtick */
.highlight .sc { color: #032f62 } /* Literal.String.Char */
.highlight .sd { color: #032f62 } /* Literal.String.Doc */
.highlight .s2 { color: #032f62 } /* Literal.String.Double */
.highlight .se { color: #032f62 } /* Literal.String.Escape */
.highlight .sh { color: #032f62 } /* Literal.String.Heredoc */
.highlight .si { color: #032f62 } /* Literal.String.Interpol */
.highlight .sx { color: #032f62 } /* Literal.String.Other */
.highlight .sr { color: #032f62 } /* Literal.String.Regex */
.highlight .s1 { color: #032f62 } /* Literal.String.Single */
.highlight .ss { color: #032f62 } /* Literal.String.Symbol */
.highlight .bp { color: #005cc5 } /* Name.Builtin.Pseudo */
.highlight .vc { color: #e36209 } /* Name.Variable.Class */
.highlight .vg { color: #e36209 } /* Name.Variable.Global */
.highlight .vi { color: #e36209 } /* Name.Variable.Instance */
.highlight .il { color: #005cc5 } /* Literal.Number.Integer.Long */


/* --- Dark Mode Overrides (Anki .nightMode) --- */
.nightMode .card {
    background-color: #0d1117;
    color: #c9d1d9;
    border-color: #30363d;
}

.nightMode h1,
.nightMode h2,
.nightMode h3,
.nightMode h4,
.nightMode h5,
.nightMode h6 {
    border-bottom-color: #30363d;
}

.nightMode .card hr#answer {
    border-color: #30363d;
}

.nightMode table {
    border-color: #30363d;
}
.nightMode th, .nightMode td {
    border-color: #30363d;
}
.nightMode th {
    background-color: #161b22;
}
.nightMode tr:nth-child(even) {
    background-color: #161b22;
}

.nightMode code {
    background-color: rgba(22,27,34,0.7);
    color: #c9d1d9;
}

.nightMode pre {
    background-color: #161b22;
    border-color: #30363d;
}

.nightMode pre code {
    background-color: transparent;
}

.nightMode blockquote {
    border-left-color: #30363d;
    color: #8b949e;
}

/* --- Pygments (Dark GitHub-like) --- */
.nightMode .highlight .hll { background-color: #ffffcc }
.nightMode .highlight .c { color: #8b949e } /* Comment */
.nightMode .highlight .err { color: #f85149 } /* Error */
.nightMode .highlight .k { color: #ff7b72 } /* Keyword */
.nightMode .highlight .o { color: #ff7b72 } /* Operator */
.nightMode .highlight .p { color: #c9d1d9 } /* Punctuation */
.nightMode .highlight .cm { color: #8b949e } /* Comment.Multiline */
.nightMode .highlight .cp { color: #8b949e } /* Comment.Preproc */
.nightMode .highlight .c1 { color: #8b949e } /* Comment.Single */
.nightMode .highlight .cs { color: #8b949e } /* Comment.Special */
.nightMode .highlight .gd { color: #f85149 } /* Generic.Deleted */
.nightMode .highlight .ge { font-style: italic } /* Generic.Emph */
.nightMode .highlight .gh { color: #c9d1d9; font-weight: bold } /* Generic.Heading */
.nightMode .highlight .gi { color: #56d364 } /* Generic.Inserted */
.nightMode .highlight .gs { font-weight: bold } /* Generic.Strong */
.nightMode .highlight .gu { color: #c9d1d9; font-weight: bold } /* Generic.Subheading */
.nightMode .highlight .kc { color: #ff7b72 } /* Keyword.Constant */
.nightMode .highlight .kd { color: #ff7b72 } /* Keyword.Declaration */
.nightMode .highlight .kn { color: #ff7b72 } /* Keyword.Namespace */
.nightMode .highlight .kp { color: #ff7b72 } /* Keyword.Pseudo */
.nightMode .highlight .kr { color: #ff7b72 } /* Keyword.Reserved */
.nightMode .highlight .kt { color: #ff7b72 } /* Keyword.Type */
.nightMode .highlight .m { color: #a5d6ff } /* Literal.Number */
.nightMode .highlight .s { color: #a5d6ff } /* Literal.String */
.nightMode .highlight .n { color: #c9d1d9 } /* Name */
.nightMode .highlight .na { color: #a5d6ff } /* Name.Attribute */
.nightMode .highlight .nb { color: #a5d6ff } /* Name.Builtin */
.nightMode .highlight .nc { color: #ffa657 } /* Name.Class */
.nightMode .highlight .no { color: #a5d6ff } /* Name.Constant */
.nightMode .highlight .nd { color: #ffa657 } /* Name.Decorator */
.nightMode .highlight .ni { color: #a5d6ff } /* Name.Entity */
.nightMode .highlight .ne { color: #ffa657 } /* Name.Exception */
.nightMode .highlight .nf { color: #d2a8ff } /* Name.Function */
.nightMode .highlight .nn { color: #ffa657 } /* Name.Namespace */
.nightMode .highlight .nt { color: #7ee787 } /* Name.Tag */
.nightMode .highlight .nv { color: #ffa67b } /* Name.Variable */
.nightMode .highlight .ow { color: #ff7b72 } /* Operator.Word */
.nightMode .highlight .w { color: #c9d1d9 } /* Text.Whitespace */
.nightMode .highlight .mf { color: #a5d6ff } /* Literal.Number.Float */
.nightMode .highlight .mh { color: #a5d6ff } /* Literal.Number.Hex */
.nightMode .highlight .mi { color: #a5d6ff } /* Literal.Number.Integer */
.nightMode .highlight .mo { color: #a5d6ff } /* Literal.Number.Oct */
.nightMode .highlight .sb { color: #a5d6ff } /* Literal.String.Backtick */
.nightMode .highlight .sc { color: #a5d6ff } /* Literal.String.Char */
.nightGMode .highlight .sd { color: #a5d6ff } /* Literal.String.Doc */
.nightMode .highlight .s2 { color: #a5d6ff } /* Literal.String.Double */
.nightMode .highlight .se { color: #a5d6ff } /* Literal.String.Escape */
.nightMode .highlight .sh { color: #a5d6ff } /* Literal.String.Heredoc */
.nightMode .highlight .si { color: #a5d6ff } /* Literal.String.Interpol */
.nightMode .highlight .sx { color: #a5d6ff } /* Literal.String.Other */
.nightMode .highlight .sr { color: #a5d6ff } /* Literal.String.Regex */
.nightMode .highlight .s1 { color: #a5d6ff } /* Literal.String.Single */
.nightMode .highlight .ss { color: #a5d6ff } /* Literal.String.Symbol */
.nightMode .highlight .bp { color: #a5d6ff } /* Name.Builtin.Pseudo */
.nightMode .highlight .vc { color: #ffa657 } /* Name.Variable.Class */
.nightMode .highlight .vg { color: #ffa657 } /* Name.Variable.Global */
.nightMode .highlight .vi { color: #ffa657 } /* Name.Variable.Instance */
.nightMode .highlight .il { color: #a5d6ff } /* Literal.Number.Integer.Long */
"""

my_model: genanki.Model = genanki.Model(
    MODEL_ID,
    "Styled Markdown Model",
    fields=[
        {"name": "Front"},
        {"name": "Back"},
    ],
    templates=[
        {
            "name": "Card 1",
            "qfmt": "{{Front}}",
            "afmt": '{{FrontSide}}<hr id="answer">{{Back}}',
        },
    ],
    css=STYLES_CSS,
)


def parse_markdown_to_cards(md_content: str) -> list[tuple[str, str]]:
    """
    Parses the full markdown content into a list of (front, back) tuples.
    Uses '##' (H2) as the delimiter for new cards.
    """
    chunks = re.split(r"\n(?=##\s+)", md_content)
    cards = []

    if len(chunks) < 2:
        return []

    for chunk in chunks[1:]:
        lines = chunk.strip().split("\n")

        front_md = lines[0].strip().lstrip("#").strip()
        back_md = "\n".join(lines[1:]).strip()

        if front_md and back_md:
            cards.append((front_md, back_md))

    return cards


def parse_arguments() -> argparse.Namespace:
    """Parses and returns command-line arguments."""
    epilog = """
Example usages:
# Process a single file
./main.py notes.md -n "My Notes"

# Process a directory
./main.py ./my_study_files/ -n "Study Deck" -o "study.apkg"
"""
    parser = argparse.ArgumentParser(
        description="Markdown to Anki Deck Generator",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog=epilog
    )

    parser.add_argument("input_path", type=str, help="Path to the markdown file or directory")

    parser.add_argument(
        "-o", "--output", type=str, help="Path for the output Anki deck (.apkg). \n(default: <input_name>.apkg)"
    )

    parser.add_argument("-n", "--name", type=str, help="Name of the root Anki deck. \n(default: input file/dir name)")

    return parser.parse_args()


def collect_files_to_process(input_path: str) -> tuple[list[tuple[Path, list[str]]], str]:
    """Scans the input path and returns a list of files to process and a default deck name."""
    abs_path = Path(input_path).resolve()
    files_to_process = []
    default_deck_name = ""

    if not abs_path.exists():
        print(f"Error: Input path not found at '{input_path}'", file=sys.stderr)
        sys.exit(1)

    if abs_path.is_dir():
        default_deck_name = abs_path.name
        print(f"Scanning directory: {abs_path}")
        for file_path in abs_path.rglob("*"):
            if file_path.is_file() and file_path.suffix.lower() in [".md", ".markdown"]:
                rel_path = file_path.relative_to(abs_path)
                rel_path_no_ext = rel_path.with_suffix("")
                sub_deck_parts = list(rel_path_no_ext.parts)
                files_to_process.append((file_path, sub_deck_parts))

    elif abs_path.is_file():
        if abs_path.suffix.lower() not in [".md", ".markdown"]:
            print(f"Error: Input file '{input_path}' is not a Markdown file (.md, .markdown).", file=sys.stderr)
            sys.exit(1)

        default_deck_name = abs_path.stem
        files_to_process.append((abs_path, []))

    if not files_to_process:
        print("Warning: No Markdown files found in the specified path.", file=sys.stderr)
        sys.exit(0)

    return files_to_process, default_deck_name


def build_decks_and_notes(
    files_to_process: list[tuple[Path, list[str]]], root_deck_name: str, model: genanki.Model
) -> tuple[list[genanki.Deck], int]:
    """Builds all Anki decks and notes from the collected files."""
    all_decks = []
    total_cards = 0
    md = markdown.Markdown(extensions=["fenced_code", "codehilite", "tables"])

    print(f"\nGenerating deck '{root_deck_name}'...")

    for full_path, sub_deck_parts in files_to_process:
        deck_name_parts = [root_deck_name, *sub_deck_parts]
        current_deck_name = "::".join(filter(None, deck_name_parts))

        try:
            md_content = full_path.read_text(encoding="utf-8")
        except Exception as e:
            print(f"Error reading file '{full_path}': {e}", file=sys.stderr)
            continue

        cards = parse_markdown_to_cards(md_content)

        if not cards:
            print(f"  - No cards found in '{full_path.name}'. Skipping.")
            continue

        print(f"  + Adding {current_deck_name} ({len(cards)} cards)")

        current_deck_id = random.randrange(1 << 30, 1 << 31)
        current_deck = genanki.Deck(current_deck_id, current_deck_name)

        for front_md, back_md in cards:
            front_html = md.convert(front_md)
            back_html = md.convert(back_md)
            md.reset()

            note = genanki.Note(model=model, fields=[front_html, back_html])
            current_deck.add_note(note)

        all_decks.append(current_deck)
        total_cards += len(cards)

    return all_decks, total_cards


def main() -> None:
    args = parse_arguments()

    files_to_process, default_deck_name = collect_files_to_process(args.input_path)

    root_deck_name = args.name if args.name else default_deck_name
    output_file_str = args.output if args.output else f"{default_deck_name}.apkg"

    output_path = Path(output_file_str)
    if output_path.suffix.lower() != ".apkg":
        output_path = output_path.with_suffix(".apkg")

    all_decks, _ = build_decks_and_notes(files_to_process, root_deck_name, my_model)

    if not all_decks:
        print("Warning: No cards were found in any files.", file=sys.stderr)
        sys.exit(0)

    try:
        genanki.Package(all_decks).write_to_file(output_path)

    except Exception as e:
        print(f"\nError creating Anki package: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
