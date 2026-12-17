# casepath

Preflight local wiki and Markdown paths for case-sensitive publishing.

```sh
casepath my-vault
```

Scan UTF-8 `.md` notes for inline links, images and `[[wiki targets|aliases]]`. Resolve plain wiki filenames vault-wide; use root paths for slash-separated wiki links and `/` paths, source-relative paths for Markdown and explicit `./` or `../`. Try exact names before `.md`, then `index.md` for extensionless links. Compare NFC case-folded names and report exact disk spellings, not blind replacements.

## Quick start

Python 3.11+ with no runtime dependencies. From this folder, use a virtual environment if installing. The demo creates synthetic inputs in a temporary directory, runs the real CLI and cleans up.

```sh
python demo.py
python casepath.py --help
python -m pip install .
casepath --version
```

## Scope and exit codes

Exit 1 for missing, mis-cased, colliding, ambiguous or escaping paths; 0 otherwise. Ignores anchors, external URLs, dot entries, node_modules, symlinks and simple code spans/fences. Not a complete Markdown parser: embedded HTML, reference-style destinations, multiline targets and site-specific aliases are not supported. Use on a stable ordinary folder, not a changing or junction-mounted tree. Use `--compact` for JSON Lines pipelines. Exit 2 means invalid input or usage. Review filenames or other identifiers before sharing output.

## Why this exists

[Quartz #1122, May 2024](https://github.com/jackyzha0/quartz/issues/1122) gives a reproducible 404. [Basic Memory #1253](https://github.com/basicmachines-co/basic-memory/issues/1253) discusses ambiguous filename handling. Complement [lychee](https://github.com/lycheeverse/lychee) with local suggestions and ambiguous note-name diagnostics without HTTP checks or config.

## Development

```sh
python -m unittest -v
python demo.py --installed
```

The latter runs the installed command from a clean working directory. CI uses Linux, Windows and macOS. MIT licensed.

