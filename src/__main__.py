"""Command line entry point for Eagle."""

from __future__ import annotations

import argparse
import os
import sys
from collections.abc import Sequence

from src.scanmanager import main as run_scan
from src.targets import (
    TargetError,
    parse_addresses,
    parse_ports,
    read_addresses_file,
    read_ports_file,
)

BANNER = """
⠀⣰⣄⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣀⣴⡾
⠀⠀⣿⡍⠛⠲⣶⣄⣀⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣀⣠⡴⠞⠉⣠⡞⠀⠀
⠀⠀⠘⣽⢷⣦⣌⣈⠋⡚⠿⣦⡀⠀⠀⣴⣶⡄⠀⠀⣠⡶⠚⠛⣙⣭⠠⣤⣶⣯⠆⠀⠀⠀
⠀⠀⠀⣼⣷⣀⠀⠀⠈⠀⠀⠀⢻⡇⠺⡿⠛⣿⡅⠀⢿⠀⠀⣼⠿⣫⣭⣠⣤⡶⠂⠀⠀⠀
⠀⠀⠀⠀⠉⠛⠿⣹⣾⠔⠃⠀⠈⠳⠾⠏⠀⠻⣷⡺⠋⠀⣤⣸⣷⣶⡾⠖⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠈⠒⠷⣿⡻⣞⣀⣄⣀⣀⡄⠀⠀⣠⣄⣸⡿⣾⣿⡽⡄⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠛⠟⠯⣽⢿⡿⠃⠀⢀⣿⡙⠑⠙⠛⠉⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢰⣯⣦⣾⣿⠃⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⣼⣿⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⣿⢩⡿⠘⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⣽⡃⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
"""


def positive_float(text: str) -> float:
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a number") from None
    if value <= 0:
        raise argparse.ArgumentTypeError("timeout must be greater than zero")
    return value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="eagle",
        description="A simple TCP port scanner with local network discovery.",
        epilog=(
            "Ports accept single numbers, ranges and comma separated lists "
            "(for example: -p 22 80 1-1024 or -p 22,80,443)."
        ),
    )
    parser.add_argument(
        "-a",
        "--address",
        action="extend",
        nargs="+",
        metavar="IP",
        help="IPv4 addresses to scan (space separated, repeatable)",
    )
    parser.add_argument(
        "-p",
        "--ports",
        action="extend",
        nargs="+",
        metavar="PORT",
        help="ports to scan: N, N-M or comma separated (default: 1-65535)",
    )
    parser.add_argument(
        "-t",
        "--timeout",
        type=positive_float,
        metavar="SECONDS",
        help="maximum time to spend on each host (must be greater than zero)",
    )
    parser.add_argument(
        "-aF",
        "--address-file",
        metavar="FILE",
        help="read IPv4 addresses from FILE (one per line or separated by spaces)",
    )
    parser.add_argument(
        "-pF",
        "--ports-file",
        metavar="FILE",
        help="read ports from FILE (same syntax as --ports)",
    )
    return parser


def _targets(
    args: argparse.Namespace, parser: argparse.ArgumentParser
) -> tuple[list[str] | None, list[int] | None]:
    """Resolve addresses and ports, reporting usage errors through argparse."""
    try:
        if args.address_file:
            addresses = read_addresses_file(args.address_file)
        elif args.address:
            addresses = parse_addresses(args.address)
        else:
            addresses = None

        if args.ports_file:
            ports = read_ports_file(args.ports_file)
        elif args.ports:
            ports = parse_ports(args.ports)
        else:
            ports = None
    except TargetError as exc:
        parser.error(str(exc))

    return addresses, ports


def main(argv: Sequence[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    print(BANNER)
    addresses, ports = _targets(args, parser)

    if addresses is None:
        if hasattr(os, "geteuid") and os.geteuid() != 0:
            parser.error(
                "host discovery requires root; pass -a/--address to scan explicit hosts"
            )
        from src.netscan import default

        try:
            addresses = list(default())
        except (RuntimeError, OSError) as exc:
            parser.error(str(exc))

    run_scan(addresses, ports, args.timeout)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
