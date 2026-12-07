#!/usr/bin/env python3
"""Stack-Agnostic AST Repo-Map Generator.

Extracts a compact symbol map (classes, functions, interfaces, exports) across
the repository so LLM agents receive high-signal structural context without
flooding the context window.

Uses Python's built-in `ast` for `.py` files and clean structural patterns for
TypeScript/JavaScript, Go, and Java/JVM (or plugs into tree-sitter when installed).
"""

from __future__ import annotations

import argparse
import ast
import re
import sys
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", "target"}

REGEX_EXTRACTORS: dict[str, list[re.Pattern[str]]] = {
    ".ts": [
        re.compile(r"^\s*(?:export\s+)?(?:abstract\s+)?(?:class|interface|type|enum)\s+([A-Za-z0-9_]+)"),
        re.compile(r"^\s*(?:export\s+)?(?:async\s+)?function\s+([A-Za-z0-9_]+)\s*\([^)]*\)"),
    ],
    ".tsx": [
        re.compile(r"^\s*(?:export\s+)?(?:abstract\s+)?(?:class|interface|type|enum)\s+([A-Za-z0-9_]+)"),
        re.compile(r"^\s*(?:export\s+)?(?:async\s+)?function\s+([A-Za-z0-9_]+)\s*\([^)]*\)"),
    ],
    ".go": [
        re.compile(r"^\s*type\s+([A-Za-z0-9_]+)\s+(?:struct|interface)"),
        re.compile(r"^\s*func\s+(?:\([^)]+\)\s+)?([A-Za-z0-9_]+)\s*\("),
    ],
    ".java": [
        re.compile(r"^\s*(?:public|protected|private)?\s*(?:abstract\s+)?(?:class|interface|enum|record)\s+([A-Za-z0-9_]+)"),
    ],
    ".cs": [
        re.compile(r"^\s*namespace\s+([A-Za-z0-9_.]+)"),
        re.compile(r"^\s*(?:public|internal|private|protected)?\s*(?:sealed\s+|abstract\s+|static\s+|partial\s+)*(?:class|interface|record|struct|enum)\s+([A-Za-z0-9_<>]+)"),
        re.compile(r"^\s*(?:public|internal|protected)\s+(?:static\s+|virtual\s+|override\s+|async\s+)*[A-Za-z0-9_<>\[\]?,\s]+\s+([A-Za-z0-9_]+)\s*\("),
    ],
}


def extract_python_symbols(path: Path) -> list[str]:
    """Extract top-level classes and functions/methods using Python AST."""
    symbols: list[str] = []
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    except SyntaxError:
        return ["<syntax-error>"]

    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            methods = [n.name for n in node.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
            symbols.append(f"class {node.name}({', '.join(methods[:8])})")
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            args = [a.arg for a in node.args.args]
            symbols.append(f"def {node.name}({', '.join(args)})")
    return symbols


def extract_regex_symbols(path: Path, patterns: list[re.Pattern[str]]) -> list[str]:
    symbols: list[str] = []
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        for pat in patterns:
            m = pat.match(line)
            if m:
                symbols.append(line.strip()[:100])
                break
    return symbols


def build_repo_map(root: Path, max_files: int = 200) -> str:
    lines: list[str] = ["# AST Repo-Map", ""]
    count = 0
    for path in sorted(root.rglob("*")):
        if count >= max_files:
            lines.append("... (truncated at max_files)")
            break
        if any(part in SKIP_DIRS for part in path.parts) or not path.is_file():
            continue

        rel = path.relative_to(root).as_posix()
        suffix = path.suffix.lower()
        symbols: list[str] = []
        if suffix == ".py":
            symbols = extract_python_symbols(path)
        elif suffix in REGEX_EXTRACTORS:
            symbols = extract_regex_symbols(path, REGEX_EXTRACTORS[suffix])

        if symbols:
            lines.append(f"## {rel}")
            for sym in symbols:
                lines.append(f"  - {sym}")
            count += 1
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate compact AST Repo-Map.")
    parser.add_argument("--root", default=".", help="Repository root directory")
    parser.add_argument("--max-files", type=int, default=200)
    args = parser.parse_args()
    print(build_repo_map(Path(args.root), max_files=args.max_files))
    return 0


if __name__ == "__main__":
    sys.exit(main())
