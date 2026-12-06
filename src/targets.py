"""Parsing and validation for scan targets and ports.

Ports may be given as single numbers, inclusive ranges, or comma separated
lists: ``80``, ``1-1024``, ``22,80,443`` and ``1-1024,3306`` are all valid.
Addresses must be IPv4.  File readers accept one entry per line, ignore blank
lines and ``#`` comments, and name the file in every error message.
"""

from __future__ import annotations

import ipaddress
import re
from collections.abc import Iterable, Iterator
from pathlib import Path

MIN_PORT = 1
MAX_PORT = 65535

_ADDRESS_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
_PORT_TOKEN_RE = re.compile(r"\d+(?:-\d+)?", re.ASCII)
_PORT_RE = re.compile(r"(\d+)(?:-(\d+))?", re.ASCII)


class TargetError(ValueError):
    """Raised when user supplied targets or ports cannot be used."""


def _parse_port_token(token: str) -> range:
    match = _PORT_RE.fullmatch(token)
    if match is None:
        raise TargetError(
            f"invalid port {token!r}: expected a number, a range like 1-1024, "
            "or a comma separated list"
        )
    first = int(match.group(1))
    last = int(match.group(2)) if match.group(2) is not None else first
    if first > last:
        raise TargetError(f"port range {token!r} is reversed")
    if first < MIN_PORT or last > MAX_PORT:
        raise TargetError(f"port {token!r} is outside {MIN_PORT}-{MAX_PORT}")
    return range(first, last + 1)


def parse_ports(values: Iterable[str | int]) -> list[int]:
    """Return a sorted, duplicate-free list of ports from user supplied values."""
    ports: set[int] = set()
    for value in values:
        for token in str(value).split(","):
            token = token.strip()
            if not token:
                raise TargetError(f"empty port token in {value!r}")
            ports.update(_parse_port_token(token))
    if not ports:
        raise TargetError("no ports to scan")
    return sorted(ports)


def parse_addresses(values: Iterable[str]) -> list[str]:
    """Return a duplicate-free list of validated IPv4 addresses."""
    addresses: list[str] = []
    for value in values:
        for token in str(value).replace(",", " ").split():
            try:
                address = str(ipaddress.IPv4Address(token))
            except ipaddress.AddressValueError:
                raise TargetError(f"invalid IPv4 address {token!r}") from None
            if address not in addresses:
                addresses.append(address)
    if not addresses:
        raise TargetError("no addresses to scan")
    return addresses


def _entries(path: str | Path) -> Iterator[str]:
    file_path = Path(path)
    try:
        text = file_path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        reason = exc.strerror or str(exc)
        raise TargetError(f"cannot read {file_path}: {reason}") from None
    for line in text.splitlines():
        yield line.split("#", 1)[0]


def read_ports_file(path: str | Path) -> list[int]:
    """Read ports from a file, accepting the same syntax as ``--ports``."""
    tokens: list[str] = []
    for line in _entries(path):
        tokens.extend(_PORT_TOKEN_RE.findall(line))
    if not tokens:
        raise TargetError(f"no ports found in {Path(path)}")
    try:
        return parse_ports(tokens)
    except TargetError as exc:
        raise TargetError(f"{Path(path)}: {exc}") from None


def read_addresses_file(path: str | Path) -> list[str]:
    """Read IPv4 addresses from a file, ignoring anything that is not an address."""
    matches: list[str] = []
    for line in _entries(path):
        matches.extend(_ADDRESS_RE.findall(line))
    if not matches:
        raise TargetError(f"no IPv4 addresses found in {Path(path)}")
    try:
        return parse_addresses(matches)
    except TargetError as exc:
        raise TargetError(f"{Path(path)}: {exc}") from None
