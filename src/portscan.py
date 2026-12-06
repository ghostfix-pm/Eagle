"""TCP connect scanning with a bounded worker pool per host."""

from __future__ import annotations

import queue
import socket
import time
from collections.abc import Iterable
from threading import Event, Lock, Thread

DEFAULT_WORKERS = 100
DEFAULT_CONNECT_TIMEOUT = 1.0


def default_ports() -> list[int]:
    """Every valid TCP port, inclusive."""
    return list(range(1, 65536))


def _normalise_ports(port_list: Iterable[int]) -> list[int]:
    ports = list(port_list)
    if not ports:
        raise ValueError("no ports to scan")
    invalid = [
        port
        for port in ports
        if not isinstance(port, int) or isinstance(port, bool) or not 1 <= port <= 65535
    ]
    if invalid:
        raise ValueError(f"ports outside 1-65535: {invalid[:5]}")
    return sorted(set(ports))


def scan(
    ip_list: Iterable[str],
    port_list: Iterable[int] | None = None,
    timeout: float | None = None,
    *,
    connect_timeout: float = DEFAULT_CONNECT_TIMEOUT,
    workers: int = DEFAULT_WORKERS,
) -> list[tuple[str, list[int]]]:
    """Scan each host and return ``[(ip, [open ports...]), ...]``.

    ``timeout`` limits the wall clock time spent on each host.  When it is
    reached the scan moves on with the results collected so far; without it
    every connection attempt is allowed to finish.
    """
    ips = list(ip_list)
    if not ips:
        raise ValueError("no hosts to scan")
    ports = default_ports() if port_list is None else _normalise_ports(port_list)
    if timeout is not None and timeout <= 0:
        raise ValueError("timeout must be greater than zero")
    if connect_timeout <= 0:
        raise ValueError("connect_timeout must be greater than zero")
    if workers < 1:
        raise ValueError("workers must be at least 1")

    return [(ip, scan_host(ip, ports, timeout, connect_timeout, workers)) for ip in ips]


def scan_host(
    ip: str,
    ports: Iterable[int],
    timeout: float | None = None,
    connect_timeout: float = DEFAULT_CONNECT_TIMEOUT,
    workers: int = DEFAULT_WORKERS,
) -> list[int]:
    """Scan one host, returning its open ports in ascending order."""
    if not ip:
        raise ValueError("no host to scan")
    ports = _normalise_ports(ports)
    if timeout is not None and timeout <= 0:
        raise ValueError("timeout must be greater than zero")
    if connect_timeout <= 0:
        raise ValueError("connect_timeout must be greater than zero")
    if workers < 1:
        raise ValueError("workers must be at least 1")

    pending: queue.Queue[int] = queue.Queue()
    for port in ports:
        pending.put(port)

    found: list[int] = []
    lock = Lock()
    stopped = Event()

    def worker() -> None:
        while not stopped.is_set():
            try:
                port = pending.get_nowait()
            except queue.Empty:
                return
            try:
                if p_scan(ip, port, connect_timeout):
                    with lock:
                        found.append(port)
            except OSError:
                continue

    threads = [
        Thread(target=worker, daemon=True) for _ in range(min(workers, pending.qsize()))
    ]
    for thread in threads:
        thread.start()

    deadline = None if timeout is None else time.monotonic() + timeout
    for thread in threads:
        remaining = None if deadline is None else max(0.0, deadline - time.monotonic())
        thread.join(remaining)

    stopped.set()
    # Running workers can spend at most one connection timeout finishing the
    # attempt they already started.  Reap them against one shared deadline so a
    # multi-host scan does not accumulate sleeping threads.
    reap_deadline = time.monotonic() + connect_timeout
    for thread in threads:
        thread.join(max(0.0, reap_deadline - time.monotonic()))

    with lock:
        return sorted(found)


def p_scan(ip: str, port: int, timeout: float = DEFAULT_CONNECT_TIMEOUT) -> bool:
    """Return True when a TCP connection to ``ip:port`` succeeds."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        try:
            return sock.connect_ex((ip, port)) == 0
        except OSError:
            return False
