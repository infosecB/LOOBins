from tests.test_data import LOOBinFactory
from pyloobins.models import LOOBinsGroup


def test_to_stix():
    loobins = LOOBinFactory.batch(5)
    tools = [loobin.to_stix() for loobin in loobins]

    assert len(tools) == len(loobins), "Mismatch in number of tools converted"

    for i, tool in enumerate(tools):
        assert tool.type == "tool", "Type field should always be 'tool'"
        assert tool.name == loobins[i].name, f"Tool name mismatch for index {i}"
        assert (
            tool.description == loobins[i].full_description
        ), f"Description mismatch for index {i}"
        # Deterministic timestamps: modified mirrors the LOOBin's created date.
        assert tool.modified == tool.created


def test_to_stix_bundle_is_deterministic():
    """Regenerating a bundle from the same corpus is byte-identical.

    This is what lets CI regenerate src/loobins_stix.json routinely
    without producing a spurious commit when nothing changed.
    """
    loobins = LOOBinFactory.batch(5)
    group = LOOBinsGroup(loobins)

    first = group.to_stix_bundle().serialize(pretty=True)
    second = group.to_stix_bundle().serialize(pretty=True)

    assert first == second, "Bundle serialization must be deterministic"
    assert [obj.name for obj in group.to_stix_bundle().objects] == sorted(
        loobin.name for loobin in loobins
    ), "Bundle objects must be sorted by name"
