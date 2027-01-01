"""Model for CLI functions"""

import json
import os
import sys

import click

from .models import LOOBinsGroup
from .util import (
    LOOBinLoadError,
    get_loobins,
    make_template,
    normalize_file_name,
    search_loobins,
    validate_loobin,
)


def _load_loobins(path: str = ""):
    """Load LOOBins, exiting 1 with an error message instead of a traceback."""
    try:
        return get_loobins(path=path) if path else get_loobins()
    except (LOOBinLoadError, FileNotFoundError, OSError) as exc:
        click.echo(f"Error loading LOOBins: {exc}", err=True)
        sys.exit(1)


def _write_output(file_name: str, path: str, content: str) -> None:
    if path and not os.path.exists(path):
        click.echo(
            f"The specified path did not exist. "
            f"Creating the {file_name} file in the current directory."
        )
    file_path = path if path and os.path.exists(path) else "./"
    with open(os.path.join(file_path, file_name), mode="w", encoding="utf-8") as f:
        f.write(content)


@click.group()
@click.version_option(prog_name="PyLOOBins")
def cli():
    """Create, validate, and view LOOBin objects."""


@cli.command()
@click.option(
    "--path",
    type=str,
    required=True,
    help="The path of the LOOBin YAML file to validate.",
)
def validate(path: str) -> None:
    """Validate a LOOBin YAML file."""
    if validate_loobin(yml_path=path):
        print(f"LOOBin at {path} is valid.")
        sys.exit(0)
    else:
        print(f"LOOBin at {path} is NOT valid.")
        sys.exit(1)


@cli.command()
@click.option("--name", type=str, required=False, help="Enter the name of the binary")
@click.option(
    "--path",
    type=str,
    required=False,
    help="Enter the path where you would like to create the template YAML file.",
)
@click.option(
    "--force",
    is_flag=True,
    default=False,
    help="Overwrite an existing file with the same name.",
)
def create(name: str, path: str, force: bool) -> None:
    """Create a YAML template file for a new LOOBin."""
    template = make_template(name=name).to_yaml()
    file_name = normalize_file_name(name) if name else "template"
    if path and not os.path.exists(path):
        click.echo(
            f"The specified path did not exist. "
            f"Creating the {file_name}.yml file in the current directory."
        )
    file_path = path if path and os.path.exists(path) else "./"
    target = os.path.join(file_path, f"{file_name}.yml")
    if os.path.exists(target) and not force:
        raise click.ClickException(
            f"{target} already exists. Re-run with --force to overwrite it."
        )
    with open(target, mode="w", encoding="utf-8") as out_file:
        out_file.write(template)


@cli.command()
@click.option("--name", type=str, required=True, help="Enter the name of the binary")
@click.option(
    "--path",
    type=str,
    required=False,
    help="Enter the path where you would like to search for the LOOBin.",
)
def get(name: str, path: str = "") -> None:
    """Get a LOOBin object (name matching is case-insensitive)."""
    loobins = _load_loobins(path=path)
    res = [loobin for loobin in loobins if loobin.name.lower() == name.lower()]

    if len(res) == 0:
        print(f"No LOOBin found for {name}.")
        sys.exit(1)
    print(res[0].model_dump_json(indent=True, exclude_none=True))


@cli.command(name="list")
@click.option(
    "--path",
    type=str,
    required=False,
    help="Enter the directory containing the LOOBin YAML files.",
    default="",
)
def list_cmd(path: str) -> None:
    """List the names of all LOOBins (sorted alphabetically)."""
    for loobin in sorted(_load_loobins(path=path), key=lambda l: l.name.lower()):
        print(loobin.name)


@cli.command()
@click.option(
    "--path",
    type=str,
    required=False,
    help="Enter the directory containing the LOOBin YAML files.",
    default="",
)
@click.option(
    "--tactic",
    type=str,
    required=False,
    default=None,
    help="Filter by ATT&CK tactic (case-insensitive).",
)
@click.option(
    "--tag",
    type=str,
    required=False,
    default=None,
    help="Filter by tag (case-insensitive).",
)
@click.option(
    "--technique",
    type=str,
    required=False,
    default=None,
    help="Filter by ATT&CK technique ID, e.g. T1059.002 (case-insensitive).",
)
def search(path: str, tactic: str, tag: str, technique: str) -> None:
    """Search LOOBins by tactic, tag, and/or technique (filters are ANDed)."""
    matches = search_loobins(
        _load_loobins(path=path), tactic=tactic, tag=tag, technique=technique
    )
    for loobin in sorted(matches, key=lambda l: l.name.lower()):
        print(loobin.name)
    if not matches:
        sys.exit(1)


@cli.command()
@click.option(
    "--path",
    type=str,
    required=False,
    help="Enter the directory where you would like to write the JSON file.",
    default=".",
)
@click.option(
    "--file-name",
    type=str,
    required=False,
    help="Enter the file name for the exported JSON file.",
    default="loobins.json",
)
def export_json(file_name: str, path: str) -> None:
    """Export all LOOBins as a JSON array file."""
    payload = json.dumps(
        [
            loobin.model_dump(mode="json", exclude_none=True)
            for loobin in sorted(_load_loobins(), key=lambda l: l.name)
        ],
        indent=2,
    )
    _write_output(file_name, path, payload)


@cli.command()
@click.option(
    "--path",
    type=str,
    required=False,
    help="Enter the directory where you would like to write the STIX bundle file.",
    default=".",
)
@click.option(
    "--file-name",
    type=str,
    required=False,
    help="Enter the file name for the exported STIX bundle.",
    default="loobins_stix.json",
)
def export_stix(file_name: str, path: str) -> None:
    """Export the LOOBins STIX bundle file."""
    stix_bundle = LOOBinsGroup(_load_loobins())
    _write_output(file_name, path, stix_bundle.to_stix_bundle().serialize(pretty=True))


if __name__ == "__main__":
    sys.exit(cli())
