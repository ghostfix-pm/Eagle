import pytest

from src.targets import (
    MAX_PORT,
    MIN_PORT,
    TargetError,
    parse_addresses,
    parse_ports,
    read_addresses_file,
    read_ports_file,
)


def test_parse_single_ports():
    assert parse_ports(["22", "80", "443"]) == [22, 80, 443]


def test_parse_ports_sorts_and_deduplicates():
    assert parse_ports(["443", "22", "443", "80"]) == [22, 80, 443]


def test_parse_ports_accepts_integers():
    assert parse_ports([22, 80]) == [22, 80]


def test_parse_ports_accepts_ranges():
    assert parse_ports(["1-3", "5"]) == [1, 2, 3, 5]


def test_parse_ports_accepts_comma_separated_tokens():
    assert parse_ports(["22,80,443"]) == [22, 80, 443]
    assert parse_ports(["1-3,10", "20"]) == [1, 2, 3, 10, 20]


def test_parse_ports_accepts_the_full_range():
    ports = parse_ports([f"{MIN_PORT}-{MAX_PORT}"])
    assert len(ports) == MAX_PORT
    assert ports[0] == MIN_PORT
    assert ports[-1] == MAX_PORT


@pytest.mark.parametrize(
    "token", ["0", "-1", "65536", "1-65536", "10-5", "abc", "", "1-"]
)
def test_parse_ports_rejects_invalid_tokens(token):
    with pytest.raises(TargetError):
        parse_ports([token])


def test_parse_ports_rejects_an_empty_list():
    with pytest.raises(TargetError, match="no ports"):
        parse_ports([])


def test_parse_addresses_validates_and_deduplicates():
    assert parse_addresses(["192.168.1.10", "192.168.1.10", "10.0.0.1"]) == [
        "192.168.1.10",
        "10.0.0.1",
    ]


def test_parse_addresses_accepts_commas_and_spaces():
    assert parse_addresses(["192.168.1.10,192.168.1.11 10.0.0.1"]) == [
        "192.168.1.10",
        "192.168.1.11",
        "10.0.0.1",
    ]


@pytest.mark.parametrize("token", ["999.1.1.1", "192.168.1", "host.example", ""])
def test_parse_addresses_rejects_invalid_input(token):
    with pytest.raises(TargetError):
        parse_addresses([token])


def test_parse_addresses_rejects_an_empty_list():
    with pytest.raises(TargetError, match="no addresses"):
        parse_addresses([])


def test_read_ports_file_handles_comments_ranges_and_spaces(tmp_path):
    path = tmp_path / "ports.txt"
    path.write_text("# common ports\n22\n80 443\n1-3\n", encoding="utf-8")
    assert read_ports_file(path) == [1, 2, 3, 22, 80, 443]


def test_read_ports_file_rejects_a_file_without_ports(tmp_path):
    path = tmp_path / "empty.txt"
    path.write_text("# nothing here\n", encoding="utf-8")
    with pytest.raises(TargetError, match="no ports found"):
        read_ports_file(path)


def test_read_ports_file_names_the_file_in_errors(tmp_path):
    path = tmp_path / "broken.txt"
    path.write_text("10-5\n", encoding="utf-8")
    with pytest.raises(TargetError, match=str(path)):
        read_ports_file(path)


def test_read_addresses_file_extracts_addresses(tmp_path):
    path = tmp_path / "hosts.txt"
    path.write_text(
        "router 192.168.1.1 # gateway\nworkstation 192.168.1.10\n"
        "duplicate 192.168.1.10\n"
        "not an address: 999.1.1.1\n",
        encoding="utf-8",
    )
    with pytest.raises(TargetError, match=str(path)):
        read_addresses_file(path)

    path.write_text("192.168.1.1\n192.168.1.10 192.168.1.10\n", encoding="utf-8")
    assert read_addresses_file(path) == ["192.168.1.1", "192.168.1.10"]


def test_read_addresses_file_rejects_a_file_without_addresses(tmp_path):
    path = tmp_path / "hosts.txt"
    path.write_text("no hosts here\n", encoding="utf-8")
    with pytest.raises(TargetError, match="no IPv4 addresses"):
        read_addresses_file(path)


@pytest.mark.parametrize("reader", [read_ports_file, read_addresses_file])
def test_file_readers_report_missing_files(tmp_path, reader):
    path = tmp_path / "missing.txt"
    with pytest.raises(TargetError, match="cannot read"):
        reader(path)
