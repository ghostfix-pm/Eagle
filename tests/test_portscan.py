import socket
import time

import pytest

from src import portscan


@pytest.fixture
def open_port():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("127.0.0.1", 0))
    server.listen(16)
    try:
        yield server.getsockname()[1]
    finally:
        server.close()


@pytest.fixture
def closed_port():
    probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    probe.bind(("127.0.0.1", 0))
    port = probe.getsockname()[1]
    probe.close()
    return port


def test_p_scan_detects_open_and_closed_ports(open_port, closed_port):
    assert portscan.p_scan("127.0.0.1", open_port, timeout=1.0) is True
    assert portscan.p_scan("127.0.0.1", closed_port, timeout=1.0) is False


def test_scan_returns_tuples_of_host_and_open_ports(open_port, closed_port):
    results = portscan.scan(["127.0.0.1"], [open_port, closed_port], timeout=5)
    assert results == [("127.0.0.1", [open_port])]


def test_scan_sorts_open_ports(open_port, closed_port):
    second = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    second.bind(("127.0.0.1", 0))
    second.listen(16)
    try:
        first_port, second_port = sorted([open_port, second.getsockname()[1]])
        results = portscan.scan(["127.0.0.1"], [second_port, first_port], timeout=5)
        assert results == [("127.0.0.1", [first_port, second_port])]
    finally:
        second.close()


def test_scan_returns_an_empty_list_when_nothing_is_open(closed_port):
    assert portscan.scan(["127.0.0.1"], [closed_port], timeout=5) == [("127.0.0.1", [])]


def test_scan_stops_at_the_timeout(monkeypatch):
    def slow_scan(ip, port, timeout):
        time.sleep(5)
        return True

    monkeypatch.setattr(portscan, "p_scan", slow_scan)
    started = time.monotonic()
    results = portscan.scan(
        ["127.0.0.1"], range(1, 11), timeout=0.1, connect_timeout=0.1
    )
    elapsed = time.monotonic() - started
    assert elapsed < 1.0
    assert results == [("127.0.0.1", [])]


def test_scan_does_not_wait_when_the_host_answers_quickly(open_port):
    results = portscan.scan(["127.0.0.1"], [open_port], timeout=30)
    assert results == [("127.0.0.1", [open_port])]


@pytest.mark.parametrize(
    "kwargs",
    [
        {"ip_list": []},
        {"ip_list": ["127.0.0.1"], "port_list": []},
        {"ip_list": ["127.0.0.1"], "port_list": [0]},
        {"ip_list": ["127.0.0.1"], "port_list": [65536]},
        {"ip_list": ["127.0.0.1"], "port_list": ["80"]},
        {"ip_list": ["127.0.0.1"], "port_list": [True]},
        {"ip_list": ["127.0.0.1"], "port_list": [80], "timeout": 0},
        {"ip_list": ["127.0.0.1"], "port_list": [80], "timeout": -1},
        {"ip_list": ["127.0.0.1"], "port_list": [80], "workers": 0},
        {"ip_list": ["127.0.0.1"], "port_list": [80], "connect_timeout": 0},
    ],
)
def test_scan_validates_its_arguments(kwargs):
    with pytest.raises(ValueError):
        portscan.scan(**kwargs)


def test_scan_host_validates_its_arguments():
    with pytest.raises(ValueError):
        portscan.scan_host("127.0.0.1", [])
    with pytest.raises(ValueError):
        portscan.scan_host("", [80])
    with pytest.raises(ValueError):
        portscan.scan_host("127.0.0.1", [80], workers=0)


def test_default_ports_covers_both_ends():
    ports = portscan.default_ports()
    assert len(ports) == 65535
    assert ports[0] == 1
    assert ports[-1] == 65535
