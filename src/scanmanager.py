"""Console and Markdown reporting for completed scans."""

from __future__ import annotations

import datetime
from collections.abc import Callable, Iterable, Sequence
from pathlib import Path

Results = Sequence[tuple[str, Sequence[int]]]


def render_console(results: Results) -> str:
    """Render results in the on-screen format documented in the README."""
    blocks: list[str] = []
    for ip, ports in results:
        lines = [f"{'-' * 15}{ip}{'-' * 15}"]
        if ports:
            lines.extend(f"--> ACTIVE: {port}" for port in ports)
        else:
            lines.append("None")
        blocks.append("\n".join(lines))
    return "\n".join(blocks)


def render_markdown(
    results: Results, timestamp: datetime.datetime | None = None
) -> str:
    """Render results as the Markdown report written to disk."""
    stamp = timestamp or datetime.datetime.now()
    blocks = [f"# Eagle Scan: {stamp}"]
    for ip, ports in results:
        block = f"---\n## {ip}:\n---"
        if ports:
            block += "\n" + "\n".join(f"> ACTIVE: {port}" for port in ports)
        blocks.append(block)
    return "\n\n".join(blocks) + "\n"


def report_path(
    directory: str | Path | None = None,
    now: datetime.datetime | None = None,
) -> Path:
    """Return the default report path inside ``directory`` (the cwd by default)."""
    stamp = now or datetime.datetime.now()
    return Path(directory or Path.cwd()) / f"{stamp}.md"


def save_report(
    results: Results,
    path: str | Path,
    now: datetime.datetime | None = None,
) -> Path:
    """Write the Markdown report and return the path that was written."""
    destination = Path(path)
    destination.write_text(render_markdown(results, now), encoding="utf-8")
    return destination


def main(
    ip_list: Iterable[str],
    port_list: Iterable[int] | None = None,
    timeout: float | None = None,
    *,
    scanner: Callable[..., Iterable] | None = None,
    input_fn: Callable[[str], str] = input,
    now_fn: Callable[[], datetime.datetime] = datetime.datetime.now,
) -> list[tuple[str, list[int]]]:
    """Run a scan, print the results and offer to save the Markdown report."""
    if scanner is None:
        from src.portscan import scan as scanner

    results = list(scanner(ip_list, port_list, timeout))
    print(render_console(results))

    path = report_path(now=now_fn())
    while True:
        try:
            answer = (
                input_fn(f"\nWould you like to save results to {path} ? y/n ")
                .strip()
                .lower()
            )
        except EOFError:
            print("\nNo input received; results were not saved.")
            break
        if answer in ("y", "yes"):
            save_report(results, path, now=now_fn())
            print(f'\nFile "{path}" created successfully.')
            break
        if answer in ("n", "no"):
            break
        print("\n Please enter a valid argument: y/n ? ")

    return results
