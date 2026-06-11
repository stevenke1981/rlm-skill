#!/usr/bin/env python3
"""RLM engine — programmatic index, peek, and chunk for large codebases."""

import argparse
import fnmatch
import glob
import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional

SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", "dist", "build"}


class RLMContext:
    def __init__(self, root_dir: str = "."):
        self.root = Path(root_dir).resolve()
        self.index: Dict[str, str] = {}
        self.chunk_size = 5000

    def load_context(self, pattern: str = "**/*", recursive: bool = True) -> str:
        files = glob.glob(str(self.root / pattern), recursive=recursive)
        loaded_count = 0
        for f in files:
            path = Path(f)
            if not path.is_file():
                continue
            if any(part in SKIP_DIRS for part in path.parts):
                continue
            try:
                self.index[str(path)] = path.read_text(encoding="utf-8", errors="ignore")
                loaded_count += 1
            except OSError:
                pass
        total_chars = sum(len(c) for c in self.index.values())
        return (
            f"RLM: Loaded {loaded_count} files into hidden context. "
            f"Total size: {total_chars} chars."
        )

    def peek(self, query: str, context_window: int = 200) -> List[str]:
        results: List[str] = []
        for path, content in self.index.items():
            if query not in content:
                continue
            start = 0
            while True:
                idx = content.find(query, start)
                if idx == -1:
                    break
                snippet_start = max(0, idx - context_window)
                snippet_end = min(len(content), idx + len(query) + context_window)
                snippet = content[snippet_start:snippet_end]
                results.append(f"[{path}]: ...{snippet}...")
                start = idx + 1
                if len(results) >= 20:
                    return results
        return results

    def get_chunks(self, file_pattern: Optional[str] = None) -> List[Dict[str, Any]]:
        chunks: List[Dict[str, Any]] = []
        targets = list(self.index.keys())

        if file_pattern:
            targets = [
                f for f in targets
                if fnmatch.fnmatch(Path(f).name, file_pattern)
                or fnmatch.fnmatch(f, file_pattern)
                or file_pattern in f
            ]

        for path in targets:
            content = self.index[path]
            total_chunks = math.ceil(len(content) / self.chunk_size) or 1
            for i in range(total_chunks):
                start = i * self.chunk_size
                end = min((i + 1) * self.chunk_size, len(content))
                chunks.append({
                    "source": path,
                    "chunk_id": i,
                    "total_chunks": total_chunks,
                    "content": content[start:end],
                })
        return chunks


def main() -> None:
    parser = argparse.ArgumentParser(description="RLM Engine")
    subparsers = parser.add_subparsers(dest="command", required=True)

    scan_parser = subparsers.add_parser("scan", help="Load files into hidden index")
    scan_parser.add_argument("--path", default=".", help="Root directory to scan")

    peek_parser = subparsers.add_parser("peek", help="Find query snippets across indexed files")
    peek_parser.add_argument("query")
    peek_parser.add_argument("--path", default=".", help="Root directory to scan first")

    chunk_parser = subparsers.add_parser("chunk", help="Split indexed files into chunks")
    chunk_parser.add_argument("--pattern", default=None, help="Glob pattern (e.g. '*.log')")
    chunk_parser.add_argument("--path", default=".", help="Root directory to scan first")

    args = parser.parse_args()
    root = getattr(args, "path", ".")

    ctx = RLMContext(root_dir=root)

    if args.command == "scan":
        print(ctx.load_context())
    elif args.command == "peek":
        ctx.load_context()
        results = ctx.peek(args.query)
        print(json.dumps(results, indent=2))
    elif args.command == "chunk":
        ctx.load_context()
        chunks = ctx.get_chunks(args.pattern)
        print(json.dumps(chunks))


if __name__ == "__main__":
    main()