# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

LOOBins (Living Off the Orchard: macOS Binaries) is a cybersecurity resource that documents macOS built-in binaries that can be abused by threat actors. The project consists of:

1. **YAML Database**: Collection of LOOBin definitions in `/LOOBins/` directory
2. **Python SDK**: PyLOOBins package in `/src/pyloobins/` for programmatic access
3. **Web Application**: Data consumed at https://loobins.io

**Important**: This project does NOT include Unix binaries covered by GTFOBins unless they have macOS-specific use cases (e.g., sqlite3).

**Python version**: `^3.9` (tested against 3.9, 3.10, 3.11, 3.12 via tox)

## Development Commands

### Python Development (PyLOOBins SDK)
```bash
# Install dependencies with uv
uv sync --group dev

# Run all tests
uv run pytest

# Run specific test file
uv run pytest tests/test_data.py
uv run pytest tests/test_models.py -v

# Lint and format code
uv run black src/
uv run isort src/ --profile black
uv run pylint src/pyloobins/

# Run pre-commit hooks
pre-commit run --all-files

# Validate LOOBin YAML files
uv run pyloobins validate --path LOOBins/example.yml

# Create new LOOBin template
uv run pyloobins create --name "BinaryName"
uv run pyloobins create --name "BinaryName" --path LOOBins/

# Get LOOBin data as JSON
uv run pyloobins get --name "osascript"

# Export STIX bundle (--path controls output directory, not input)
uv run pyloobins export-stix --file-name loobins_stix.json --path .

# Run multi-version tests with tox (Python 3.9–3.12)
uv run tox
```

## LOOBin YAML Schema

Each LOOBin must follow the schema defined in `/docs/schema.md`:

**Required fields:**
- `name`: Binary name
- `author`: Author of the LOOBin entry
- `short_description`: Brief description for card display (used in search results and cards)
- `full_description`: Detailed description (displays on LOOBin's page)
- `created`: Date in YYYY-MM-DD format
- `example_use_cases`: Array of use cases with name, description, optional code, tactics, techniques (ATT&CK IDs like `T1059.002`), and tags
- `paths`: Array of binary paths on macOS (e.g., `/usr/bin/osascript`)
- `detections`: Array of detection sources with name and URL

**Optional fields:**
- `resources`: External references (name and URL)
- `acknowledgements`: Array of acknowledgement strings

**MITRE ATT&CK Tactics** (ATT&CK v20; use exact spelling):
- Reconnaissance, Resource Development, Initial Access, Execution
- Persistence, Privilege Escalation, Stealth, Defense Impairment, Credential Access
- Discovery, Lateral Movement, Collection, Exfiltration
- Command and Control, Impact

## Architecture

### Core Components

1. **Models** (`src/pyloobins/models.py`):
   - Pydantic v2 models: `LOOBin`, `ExampleUseCase`, `Detection`, `Resource`, `LOOBinsGroup`
   - Methods: `to_yaml()`, `to_md()`, `to_stix()`, `combine_tactics()`, `combine_techniques()`, `combine_tags()`
   - STIX2 integration for exporting threat intelligence data

2. **Utilities** (`src/pyloobins/util.py`):
   - `get_loobins(path="")`: Loads LOOBins from YAML files (searches parent directories if no path); raises `FileNotFoundError`/`LOOBinLoadError` instead of silently skipping bad files
   - `validate_loobin(yml_path)`: Validates YAML against schema
   - `make_template(name)`: Creates template LOOBin object
   - `normalize_file_name(title)`: Converts binary name to lowercase with underscores

3. **CLI** (`src/pyloobins/cli.py`):
   - Click-based command interface with commands: `validate`, `create` (`--force` to overwrite), `get` (case-insensitive), `list`, `search` (`--tactic`/`--tag`/`--technique`), `export-json`, `export-stix`

### Data Flow

1. **Loading**: `get_loobins()` searches for `/LOOBins/*.yml` files up to 5 parent directories
2. **Parsing**: YAML files parsed and validated against Pydantic models
3. **Output**: LOOBin objects can be exported as JSON, YAML, Markdown, or STIX2 bundles

### Validation Pipeline

- **CI/CD**: `.github/workflows/validate_loobins.yml` validates changed YAML files on PRs (uses `pip install pyloobins` from PyPI, not local source)
- **Auto-release**: `.github/workflows/auto-release.yml` nightly (06:00 UTC, or manual `workflow_dispatch` with optional `force`) — skips if nothing in `LOOBins/`, `src/`, or `pyproject.toml` changed since the tag matching the current version; otherwise runs tox via uv, bumps patch version, builds with `uv build`, publishes to PyPI with `uv publish`, creates GitHub release, commits version bump with `[skip ci]`
- **STIX refresh**: `.github/workflows/update-stix.yml` regenerates the committed `src/loobins_stix.json` on pushes to `main` touching `LOOBins/**` or `src/pyloobins/**`, plus a daily 07:00 UTC schedule and manual `workflow_dispatch`. Export is deterministic (UUIDv5 IDs from the LOOBin URL, `modified` = `created`, objects sorted by name), so it commits only when the bundle actually changes, using `PAT_TOKEN` like auto-release.
- **Pre-commit hooks**: `check-yaml`, `check-toml`, `end-of-file-fixer`, `mixed-line-ending`, `black`, `isort --profile black` (note: pylint is not a pre-commit hook, run it separately)
- **Schema validation**: Pydantic models ensure YAML files match schema
- **VS Code integration**: SchemaStore provides YAML validation in VS Code (requires YAML extension)

## Gotchas

- **`create` refuses to overwrite**: Re-running `create` for an existing file exits 1 unless `--force` is passed.
- **`export-stix --path` is output-only**: The `--path` flag controls where the STIX JSON file is written; input LOOBins are always loaded via auto-discovery (`get_loobins()` with no args)
- **Detection URLs can be `"N/A"`**: The `loobin.md.j2` template handles `"N/A"` as a sentinel value, rendering detections without a link
- **`polyfactory` is a dev dependency**: Listed under `[dependency-groups] dev` (and in the tox testenv deps) and only used in tests (`tests/test_data.py`)
- **`uv.lock` is not committed**: Gitignored per library convention — dependency resolution happens at install time

## Contributing Guidelines

Follow `/CONTRIBUTING.md` for adding new LOOBins. Key steps:
1. Check existing issues to avoid duplicate work
2. Create issue using "New LOOBin" template
3. Fork repository and create branch
4. Create YAML file in `/LOOBins/` directory following schema
5. Validate with `pyloobins validate --path filename.yml`
6. Submit PR with descriptive message
