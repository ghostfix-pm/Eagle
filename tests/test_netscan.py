import pytest

from src import netscan


def test_parse_selection_accepts_indices_and_commas():
    targets = ["192.168.1.1", "192.168.1.2", "192.168.1.3"]
    assert netscan.parse_selection("0 2", targets) == [
        "192.168.1.1",
        "192.168.1.3",
    ]
    assert netscan.parse_selection("1,1", targets) == ["192.168.1.2"]


def test_parse_selection_accepts_all():
    targets = ["192.168.1.1", "192.168.1.2"]
    assert netscan.parse_selection("a", targets) == targets


@pytest.mark.parametrize("choice", ["3", "-1", "zero", "", "1-2"])
def test_parse_selection_rejects_bad_input(choice):
    with pytest.raises(ValueError):
        netscan.parse_selection(choice, ["192.168.1.1"])


def test_get_ip_range_derives_the_local_slash_24():
    assert netscan.get_ip_range("192.168.1.10") == "192.168.1.0/24"
    assert netscan.get_ip_range("10.0.0.1") == "10.0.0.0/24"


def test_get_ip_range_rejects_invalid_addresses():
    with pytest.raises(ValueError, match="not a valid IPv4 address"):
        netscan.get_ip_range("not-an-address")
