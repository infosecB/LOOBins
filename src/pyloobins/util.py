"""Utility functions that support the CLI and library"""

from __future__ import annotations

import pathlib
from datetime import date

import yaml

import pyloobins
from pyloobins.models import Detection, ExampleUseCase, LOOBin, Resource


def _discover_loobin_files() -> list[pathlib.Path]:
    """Locate the LOOBin YAML corpus for the default (no-path) case.

    Prefers a copy bundled inside the installed package (see the wheel
    ``force-include`` in ``pyproject.toml``), then falls back to walking up
    from the package directory to find a sibling ``LOOBins/`` folder, which
    covers editable installs and running from a source checkout.
    """
    package_dir = pathlib.Path(pyloobins.__file__).parent
    bundled = list((package_dir / "LOOBins").glob("**/*.yml"))
    if bundled:
        return bundled
    for parent in list(package_dir.parents)[:5]:
        candidate = list((parent / "LOOBins").glob("**/*.yml"))
        if candidate:
            return candidate
    return []


class LOOBinLoadError(ValueError):
    """Raised when a LOOBin YAML file cannot be parsed or validated."""


def get_loobins(path: str = "") -> list[LOOBin]:
    """Returns a list of LOOBin objects.

    Raises ``FileNotFoundError`` when an explicit ``path`` does not exist
    or no ``.yml`` files are found, and ``LOOBinLoadError`` when a file
    cannot be parsed or does not match the LOOBin schema. Errors are
    raised instead of silently skipped so callers can surface them.
    """
    if path:
        if not pathlib.Path(path).exists():
            raise FileNotFoundError(f"Path does not exist: {path}")
        yml_files = sorted(pathlib.Path(path).glob("**/*.yml"))
    else:
        yml_files = sorted(_discover_loobin_files())

    if not yml_files:
        raise FileNotFoundError(
            f"No LOOBin YAML files found at: {path or 'auto-discovered location'}"
        )

    loobins = []
    for yml_file in yml_files:
        with open(yml_file, "r", encoding="utf-8") as stream:
            try:
                yml_content = yaml.safe_load(stream)
            except yaml.YAMLError as exc:
                raise LOOBinLoadError(f"Error parsing {yml_file}: {exc}") from exc
        if not isinstance(yml_content, dict):
            raise LOOBinLoadError(
                f"Invalid LOOBin YAML (expected a mapping) in {yml_file}"
            )
        try:
            loobins.append(LOOBin(**yml_content))
        except Exception as exc:
            raise LOOBinLoadError(f"Error loading {yml_file}: {exc}") from exc
    return loobins


def search_loobins(
    loobins: list[LOOBin],
    tactic: str | None = None,
    tag: str | None = None,
    technique: str | None = None,
) -> list[LOOBin]:
    """Filter LOOBins by tactic, tag, or technique (all filters are ANDed).

    Matching is case-insensitive. With no filters, returns ``loobins``
    unchanged.
    """

    def matches(loobin: LOOBin) -> bool:
        if tactic is not None and tactic.lower() not in {
            t.lower() for t in loobin.combine_tactics()
        }:
            return False
        if tag is not None and tag.lower() not in {
            t.lower() for t in loobin.combine_tags()
        }:
            return False
        if technique is not None and technique.upper() not in {
            t.upper() for t in loobin.combine_techniques()
        }:
            return False
        return True

    return [loobin for loobin in loobins if matches(loobin)]


def validate_loobin(yml_path: str) -> bool:
    """Validates LOOBin YAML file"""
    with open(yml_path, "r", encoding="utf-8") as stream:
        try:
            yml_content = yaml.safe_load(stream)
        except yaml.YAMLError as exc:
            print(f"Error parsing {yml_path}: {exc}")
            return False
    try:
        LOOBin(**yml_content)
        return True
    except Exception as exc:
        print(f"Validation error in {yml_path}: {exc}")
        return False


def make_template(name: str = "") -> LOOBin:
    """Creates a template LOOBin object"""
    loobin_template = LOOBin(
        name=name if name else "Template",
        short_description="A short description of the binary goes here.",
        full_description="A full length description of the binary goes here.",
        author="Enter your name or alias here.",
        created=date.today(),
        example_use_cases=[
            ExampleUseCase(
                name="An Example Use Case",
                description="A description of the use case goes here.",
                code="A code snippet goes here.",
                tactics=["Discovery"],
                techniques=["T1082"],
                tags=["example_tag", "another_tag"],
            )
        ],
        paths=["/enter/binary/path/here"],
        detections=[
            Detection(
                name="A detection source (e.g. Sigma)",
                url="https://urltodetection.here",
            )
        ],
        resources=[
            Resource(
                name="Name of resources.",
                url="https://urlofexternalreference.here",
            )
        ],
        acknowledgements=["Enter any acknowledgements here."],
    )
    return loobin_template


def normalize_file_name(title: str) -> str:
    """Accepts a binary title and normalizes it for the file name"""
    return title.lower().replace(" ", "_")
