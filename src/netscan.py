"""ARP based discovery of hosts on the local network."""

from __future__ import annotations

import ipaddress
import re
import socket
from collections.abc import Iterable

from src.targets import TargetError, parse_addresses

_ADDRESS_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")


def get_local_ip() -> str | None:
    """Return the local address used for outbound traffic, without sending data."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("10.255.255.255", 1))
        address = sock.getsockname()[0]
    except OSError:
        return None
    finally:
        sock.close()

    try:
        parsed = ipaddress.IPv4Address(address)
    except ipaddress.AddressValueError:
        return None
    if parsed.is_loopback or parsed.is_unspecified:
        return None
    return str(parsed)


def get_ip_range(host_ip: str | None = None) -> str:
    """Return the /24 network containing ``host_ip`` (or this host's address)."""
    if host_ip is not None:
        try:
            host_ip = str(ipaddress.IPv4Address(host_ip))
        except ipaddress.AddressValueError:
            raise ValueError(f"{host_ip!r} is not a valid IPv4 address") from None
    else:
        host_ip = get_local_ip()
    while host_ip is None:
        candidate = input(
            "IP loading failed: please provide your IPv4 address: "
        ).strip()
        try:
            host_ip = str(ipaddress.IPv4Address(candidate))
        except ipaddress.AddressValueError:
            print(f"{candidate!r} is not a valid IPv4 address.")
    return host_ip.rsplit(".", 1)[0] + ".0/24"


def parse_selection(choices: str, targets: Iterable[str]) -> list[str]:
    """Turn ``0 2`` or ``a`` into a list of targets, rejecting bad indices."""
    target_list = list(targets)
    text = choices.strip().lower()
    if text == "a":
        if not target_list:
            raise ValueError("there are no targets to select")
        return target_list

    selected: list[str] = []
    for token in text.replace(",", " ").split():
        try:
            index = int(token)
        except ValueError:
            raise ValueError(
                f"invalid target {token!r}: enter a number from the list or 'a'"
            ) from None
        if not 0 <= index < len(target_list):
            raise ValueError(
                f"target {index} is out of range (0-{len(target_list) - 1})"
            )
        if target_list[index] not in selected:
            selected.append(target_list[index])
    if not selected:
        raise ValueError("no targets selected")
    return selected


def default(host_ip: str | None = None) -> tuple[str, ...]:
    """Discover hosts by ARP and let the user pick which ones to scan."""
    try:
        from scapy.all import ARP, Ether, srp
    except ModuleNotFoundError:
        raise RuntimeError(
            "host discovery requires scapy (pip install scapy); "
            "pass -a/--address to scan explicit hosts"
        ) from None

    packet = Ether(dst="ff:ff:ff:ff:ff:ff") / ARP(pdst=get_ip_range(host_ip))
    answered = srp(packet, timeout=3)[0]
    targets = [received.psrc for _, received in answered]

    if targets:
        for index, address in enumerate(targets):
            print(f"Target {index}:{' ' * 10} {address}")
        while True:
            try:
                return tuple(
                    parse_selection(
                        input(
                            '\nEnter your targets (i.e. "0 1 2" ...) or "a" for all: '
                        ),
                        targets,
                    )
                )
            except ValueError as exc:
                print(exc)

    while True:
        choices = input(
            "\nNo targets found. Please specify targets manually "
            '(i.e. "192.168.1.10 192.168.1.22" ...): '
        )
        matches = _ADDRESS_RE.findall(choices)
        if not matches:
            print("Could not find any IPv4 addresses in that input.")
            continue
        try:
            return tuple(parse_addresses(matches))
        except TargetError as exc:
            print(exc)
