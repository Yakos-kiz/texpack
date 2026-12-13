import argparse
import re
from pathlib import Path

AUX_EXTENSIONS = {
    ".aux", ".log", ".out", ".toc", ".lof", ".lot",
    ".bbl", ".blg", ".bcf", ".run.xml",
    ".nav", ".snm", ".vrb",
    ".fls", ".fdb_latexmk", ".synctex.gz", ".synctex",
    ".idx", ".ilg", ".ind", ".glo", ".gls", ".glg",
}

INCLUDE_PATTERN = re.compile(r"^(?P<indent>[ \t]*)\\(?:input|include)\{(?P<target>[^}]+)\}")

def clean_directory(root: Path, dry_run: bool = False) -> list[Path]:
    removed = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(path.name.endswith(ext) for ext in AUX_EXTENSIONS):
            removed.append(path)
            if not dry_run:
                path.unlink()
    return removed

def resolve_tex_path(base_dir: Path, target: str) -> Path | None:
    candidate = (base_dir / target).resolve()
    if candidate.is_file():
        return candidate
    if not candidate.suffix:
        with_ext = candidate.with_suffix(".tex")
        if with_ext.is_file():
            return with_ext
    return None

def flatten_tex(entry_file: Path, visited: set[Path] | None = None) -> str:
    if visited is None:
        visited = set()

    entry_file = entry_file.resolve()
    if entry_file in visited:
        return f"% [texpack] Skipped circular include: {entry_file.name}\n"
    visited.add(entry_file)

    output_lines = []
    base_dir = entry_file.parent

    for raw_line in entry_file.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True):
        stripped = raw_line.lstrip()
        if stripped.startswith("%"):
            output_lines.append(raw_line)
            continue

        match = INCLUDE_PATTERN.match(raw_line)
        if match:
            target = match.group("target").strip()
            included_path = resolve_tex_path(base_dir, target)
            if included_path:
                output_lines.append(f"% --- BEGIN {included_path.name} ---\n")
                output_lines.append(flatten_tex(included_path, visited.copy()))
                if not output_lines[-1].endswith("\n"):
                    output_lines.append("\n")
                output_lines.append(f"% --- END {included_path.name} ---\n")
                continue

        output_lines.append(raw_line)

    return "".join(output_lines)

def main():
    parser = argparse.ArgumentParser(
        prog="texpack",
        description="Clean LaTeX build artifacts and flatten multi-file LaTeX projects.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    #clean
    clean_parser = subparsers.add_parser("clean", help="Remove temporary LaTeX build files")
    clean_parser.add_argument("path", nargs="?", default=".", help="Target directory (default: current)")
    clean_parser.add_argument("--dry-run", action="store_true", help="List files without deleting them")

    #flatten
    flat_parser = subparsers.add_parser("flatten", help="Merge \\input and \\include files into one .tex file")
    flat_parser.add_argument("entry", help="Main .tex file (e.g., main.tex)")
    flat_parser.add_argument("-o", "--output", default="submission.tex", help="Output .tex filename")

    args = parser.parse_args()

    if args.command == "clean":
        target_dir = Path(args.path).resolve()
        if not target_dir.is_dir():
            raise SystemExit(f"Error: '{target_dir}' is not a valid directory.")
        files = clean_directory(target_dir, dry_run=args.dry_run)
        action = "Would remove" if args.dry_run else "Removed"
        print(f"{action} {len(files)} auxiliary file(s) in '{target_dir.name}'.")

    elif args.command == "flatten":
        entry_path = Path(args.entry).resolve()
        if not entry_path.is_file():
            raise SystemExit(f"Error: '{entry_path}' not found.")
        merged = flatten_tex(entry_path)
        out_path = Path(args.output).resolve()
        out_path.write_text(merged, encoding="utf-8")
        print(f"Flattened '{entry_path.name}' -> '{out_path.name}' ({len(merged.splitlines()):,} lines)")

if __name__ == "__main__":
    main()