import os

import pytest

import src.__main__ as cli


def test_parser_accepts_range_and_comma_ports():
    args = cli.build_parser().parse_args(["-p", "22", "1-3", "80,443"])
    assert args.ports == ["22", "1-3", "80,443"]


def test_parser_accumulates_repeated_address_options():
    args = cli.build_parser().parse_args(["-a", "192.168.1.10", "-a", "192.168.1.11"])
    assert args.address == ["192.168.1.10", "192.168.1.11"]


@pytest.mark.parametrize("value", ["0", "-1", "abc"])
def test_parser_rejects_invalid_timeouts(value):
    with pytest.raises(SystemExit):
        cli.build_parser().parse_args(["-t", value])


def test_help_works_without_root(capsys):
    with pytest.raises(SystemExit) as excinfo:
        cli.build_parser().parse_args(["--help"])
    assert excinfo.value.code == 0
    assert "usage: eagle" in capsys.readouterr().out


def test_main_passes_validated_targets_to_the_scanner(monkeypatch):
    captured = {}

    def fake_run(addresses, ports, timeout):
        captured.update(addresses=addresses, ports=ports, timeout=timeout)

    monkeypatch.setattr(cli, "run_scan", fake_run)
    cli.main(["-a", "192.168.1.10", "192.168.1.11", "-p", "22", "80,443", "-t", "2.5"])

    assert captured == {
        "addresses": ["192.168.1.10", "192.168.1.11"],
        "ports": [22, 80, 443],
        "timeout": 2.5,
    }


def test_address_and_ports_files_take_precedence(tmp_path, monkeypatch):
    hosts = tmp_path / "hosts.txt"
    hosts.write_text("10.0.0.5\n10.0.0.6\n", encoding="utf-8")
    ports = tmp_path / "ports.txt"
    ports.write_text("1-3\n", encoding="utf-8")

    captured = {}
    monkeypatch.setattr(
        cli,
        "run_scan",
        lambda addresses, port_list, timeout: captured.update(
            addresses=addresses, ports=port_list
        ),
    )
    cli.main(
        [
            "-a",
            "192.168.1.10",
            "-aF",
            str(hosts),
            "-p",
            "80",
            "-pF",
            str(ports),
        ]
    )

    assert captured == {
        "addresses": ["10.0.0.5", "10.0.0.6"],
        "ports": [1, 2, 3],
    }


def test_main_reports_a_missing_address_file(tmp_path, capsys):
    missing = tmp_path / "missing.txt"
    with pytest.raises(SystemExit) as excinfo:
        cli.main(["-aF", str(missing)])
    assert excinfo.value.code == 2
    assert "cannot read" in capsys.readouterr().err


def test_main_reports_an_invalid_port(capsys):
    with pytest.raises(SystemExit) as excinfo:
        cli.main(["-a", "192.168.1.10", "-p", "70000"])
    assert excinfo.value.code == 2
    assert "outside 1-65535" in capsys.readouterr().err


def test_main_reports_an_invalid_address(capsys):
    with pytest.raises(SystemExit) as excinfo:
        cli.main(["-a", "999.168.1.10", "-p", "80"])
    assert excinfo.value.code == 2
    assert "invalid IPv4 address" in capsys.readouterr().err


@pytest.mark.skipif(
    not hasattr(os, "geteuid") or os.geteuid() == 0,
    reason="only non-root POSIX needs an explicit discovery guard",
)
def test_discovery_without_root_names_the_fix(capsys):
    with pytest.raises(SystemExit) as excinfo:
        cli.main([])
    assert excinfo.value.code == 2
    assert "requires root" in capsys.readouterr().err
