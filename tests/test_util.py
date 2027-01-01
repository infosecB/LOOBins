"""Tests for the pyloobins.util module."""

import pytest

from pyloobins.util import (
    LOOBinLoadError,
    get_loobins,
    make_template,
    normalize_file_name,
    search_loobins,
    validate_loobin,
)


def test_get_loobins():
    """Test the get_loobins function."""
    assert len(get_loobins(path="./LOOBins")) > 0


def test_make_template():
    """Test the make_template function."""
    assert make_template()


def test_validate_loobin(tmp_path):
    """Test the validate_loobin function."""
    test_file = tmp_path / "test.yml"
    test_file.write_text(make_template().to_yaml(), encoding="utf-8")
    assert validate_loobin(yml_path=str(test_file))


def test_normalize_file_name():
    """Names are lowercased and spaces become underscores."""
    assert normalize_file_name("My Bin") == "my_bin"


def test_get_loobins_missing_path_raises(tmp_path):
    """A nonexistent explicit path raises instead of returning an empty list."""
    with pytest.raises(FileNotFoundError):
        get_loobins(path=str(tmp_path / "missing"))


def test_get_loobins_empty_dir_raises(tmp_path):
    """A directory with no YAML files raises instead of returning an empty list."""
    with pytest.raises(FileNotFoundError):
        get_loobins(path=str(tmp_path))


def test_get_loobins_invalid_yaml_raises(tmp_path):
    """Malformed YAML and schema-invalid files raise LOOBinLoadError."""
    bad = tmp_path / "bad.yml"
    bad.write_text("name: OnlyName\n", encoding="utf-8")
    with pytest.raises(LOOBinLoadError):
        get_loobins(path=str(tmp_path))


def test_get_loobins_malformed_yaml_raises(tmp_path):
    bad = tmp_path / "bad.yml"
    bad.write_text("name: [unclosed\n", encoding="utf-8")
    with pytest.raises(LOOBinLoadError):
        get_loobins(path=str(tmp_path))


def test_search_loobins_filters_case_insensitively():
    """Tactic/tag/technique filters match case-insensitively and are ANDed."""
    loobins = [make_template(name="Alpha"), make_template(name="Beta")]
    assert [l.name for l in search_loobins(loobins, tactic="discovery")] == [
        "Alpha",
        "Beta",
    ]
    assert [l.name for l in search_loobins(loobins, tag="EXAMPLE_TAG")] == [
        "Alpha",
        "Beta",
    ]
    assert [l.name for l in search_loobins(loobins, technique="t1082")] == [
        "Alpha",
        "Beta",
    ]
    assert search_loobins(loobins, tactic="Impact") == []
    assert search_loobins(loobins, tactic="Discovery", technique="T9999") == []
    assert search_loobins(loobins) == loobins
