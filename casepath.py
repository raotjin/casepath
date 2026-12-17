import argparse
import json
import os
import posixpath
import re
import unicodedata
from collections import defaultdict
from pathlib import Path
from urllib.parse import unquote

LINK = re.compile(
    r"\[\[([^\]|]+)(?:\|[^\]]*)?\]\]|\[[^\]\n]*\]\(\s*(?:<([^>]+)>|((?:[^\s()]|\([^()]*\))+))(?:\s+\"[^\"]*\")?\s*\)"
)


def fold(s):
    return unicodedata.normalize("NFC", s).casefold()


def links(file):
    fence = None
    with file.open(encoding="utf-8-sig") as src:
        for i, line in enumerate(src, 1):
            marker = re.match(r"^ {0,3}(\x60{3,}|~{3,})", line)
            if marker:
                block = marker[1]
                if not fence:
                    fence = block
                elif block.startswith(fence):
                    fence = None
                continue
            if fence:
                continue
            for match in LINK.finditer(re.sub(r"\x60+[^\x60]*\x60+", "", line)):
                target = next(x for x in match.groups() if x)
                target = unquote(re.split("[?#]", target.strip(), 1)[0])
                if (
                    target
                    and not target.startswith("//")
                    and not re.match(r"^[A-Za-z][\w+.-]*:", target)
                ):
                    yield i, target, bool(match[1])


def run(args):
    root = Path(args.folder)
    if not root.is_dir():
        raise ValueError("expected a notes directory")
    paths = defaultdict(list)
    names = defaultdict(list)
    notes = []
    issues = []

    def fail(error):
        raise error

    for folder, dirs, files in os.walk(root, onerror=fail):
        base = Path(folder)
        dirs[:] = sorted(
            d
            for d in dirs
            if not d.startswith(".")
            and d != "node_modules"
            and not (base / d).is_symlink()
        )
        for file in sorted(files):
            full = base / file
            if file.startswith(".") or full.is_symlink() or not full.is_file():
                continue
            path = full.relative_to(root).as_posix()
            paths[fold(path)].append(path)
            names[fold(file)].append(path)
            if file.lower().endswith(".md"):
                notes.append(path)
    for choices in paths.values():
        if len(choices) > 1:
            issues.append({"problem": "path collision", "choices": choices})
    checked = 0
    for note in notes:
        for line, target, wiki in links(root / note):
            checked += 1
            query = target
            leaf_only = wiki and "/" not in target
            if not leaf_only:
                folder = (
                    ""
                    if target.startswith("/") or (wiki and not target.startswith("."))
                    else posixpath.dirname(note)
                )
                query = posixpath.normpath(posixpath.join(folder, target.lstrip("/")))
            meta = {"file": note, "line": line, "target": target}
            if query.startswith("../") or query == "..":
                issues.append(dict(problem="outside root", **meta))
                continue
            index = names if leaf_only else paths
            candidates = [query]
            if wiki or not posixpath.splitext(query)[1]:
                candidates += [query + ".md", posixpath.join(query, "index.md")]
            for key in candidates:
                hits = index.get(fold(key), [])
                if hits:
                    break
            if not hits:
                issues.append(dict(problem="not found", **meta))
            elif len(hits) > 1:
                issues.append(dict(problem="ambiguous", choices=hits, **meta))
            elif key != (posixpath.basename(hits[0]) if leaf_only else hits[0]):
                issues.append(dict(problem="spelling", actual=hits[0], **meta))
    return {"notes": len(notes), "checked": checked, "issues": issues}, bool(issues)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Preflight local wiki and Markdown paths for case-sensitive publishing."
    )
    parser.add_argument("--version", action="version", version="casepath 0.1.0")
    parser.add_argument("--compact", action="store_true", help="emit single-line JSON")
    parser.add_argument("folder", help="notes root")
    args = parser.parse_args(argv)
    try:
        data, flagged = run(args)
        print(json.dumps(data, indent=None if args.compact else 2, allow_nan=False))
        return 1 if flagged else 0
    except (
        ValueError,
        KeyError,
        TypeError,
        IndexError,
        AttributeError,
        OSError,
        OverflowError,
        RecursionError,
    ) as exc:
        parser.error(
            str(exc)
            if isinstance(exc, (ValueError, OSError))
            else "invalid input structure: " + type(exc).__name__
        )


if __name__ == "__main__":
    raise SystemExit(main())
