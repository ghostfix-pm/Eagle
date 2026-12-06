<!--
Source - https://stackoverflow.com/a/14747656
Posted by Tieme, modified by community. See post 'Timeline' for change history
Retrieved 2026-12-06, License - CC BY-SA 4.0
-->

<img src="emblem.png" alt="LOGO" width="400" height="280"/>


# Eagle

Simplistic TCP scanner for home networks.

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Scope and Limitations](#scope-and-limitations)
- [Requirements](#requirements)
- [Installation](#installation)
- [Tests](#tests)
- [Usage](#usage)
- [Options](#options)
- [Examples](#examples)
- [Output Format](#output-format)
- [How It Works](#how-it-works)
- [Legal and Ethical Use](#legal-and-ethical-use)

## Overview

Eagle is a simple TCP port scanner with a built-in local network discovery tool. Results are displayed on screen and can be saved as a Markdown file.

It is designed for anyone who wants to document a scan of their home network without having to combine several tools or commands. Run without arguments, Eagle discovers the hosts on your local subnet, lets you choose which to scan, and reports their open ports.

Ports can also be scanned on remote servers, provided the address is supplied with the `-a` option and you are authorised to scan it (see [Options](#options)).

## Features

- Network scanner used by default to identify live hosts on the local subnet
- Interactive target selection: pick individual hosts or scan all of them
- Ports 1–65535 scanned on each host by default, or any ports you specify
- Up to 100 worker threads per host, with open ports reported in ascending order
- Addresses and ports can be supplied on the command line or read from files
- Open ports are formatted and, optionally, saved to a **.md** file once the scan completes

## Scope and Limitations

**In scope:**

- IPv4 host discovery on the local network
- TCP connect scanning of selected hosts and ports
- Reporting open ports on screen and in a Markdown file

**Out of scope:**

- UDP scanning
- IPv6
- Service or version detection and OS fingerprinting
- Vulnerability assessment
- Host discovery using a VPN

**Known limitations:**

- Host discovery assumes a `/24` subnet derived from the host's own address (for example `192.168.1.0/24`)
- Discovery uses ARP, so it only finds hosts on the same layer 2 network
- Eagle uses full TCP connections (`connect`), not SYN scanning; it is reliable but easily logged by the target
- The default scan covers all 65,535 TCP ports; use `-p` to narrow it
- `-t` limits the time spent on each host. If the limit is reached, the scan moves on and results for that host may be incomplete
- Each connection attempt uses a one-second socket timeout
- Address and port files are read relative to the current working directory

## Requirements

- Python 3.12 or later
- [Scapy](https://scapy.net/) (used for ARP host discovery)
- Linux or macOS. **Windows is not supported.** Root privileges are needed only for ARP discovery; scanning explicit addresses with `-a` works as an unprivileged user

## Installation

```bash
git clone <repository-url>
cd eagle
python3 -m venv .venv
.venv/bin/pip install -e .
```

**or (Recommended):**

```
pipx install git+https://github.com/samuelkerr40/eagle.git
```

## Tests

```bash
.venv/bin/pip install -e ".[dev]"
.venv/bin/python -m pytest
```

The suite is hermetic: it scans loopback listeners and never touches the network.

## Usage

Root is only needed for network discovery. When using a virtual environment, call its interpreter directly so that `sudo` can find Scapy:

```bash
sudo .venv/bin/python . [OPTIONS]        # discovery needs raw sockets
.venv/bin/python . -a 192.168.1.10 -p 22 80 443   # explicit hosts need no root
```

**If installed using pipx:**

```
sudo eagle [OPTIONS]
```

With no options, Eagle scans the local network for hosts and prompts you to choose targets.

## Options

| Flag                    | Description                                                                   | Default                        | Required |
| ----------------------- | ----------------------------------------------------------------------------- | ------------------------------ | -------- |
| `-a`, `--address`       | One or more IPv4 addresses to scan (space separated). Skips network discovery | Network discovery              | No       |
| `-p`, `--ports`         | Ports to scan: `N`, `N-M`, or comma separated (`22,80,443`)                   | 1–65535                        | No       |
| `-t`, `--timeout`       | Maximum time in seconds to spend scanning each host (must be > 0)            | None (scan runs to completion) | No       |
| `-aF`, `--address-file` | Read IPv4 addresses from a file (one per line or separated by spaces)         | None                           | No       |
| `-pF`, `--ports-file`   | Read ports from a file (same syntax as `--ports`)                             | None                           | No       |
| `-h`, `--help`          | Show help and exit                                                            | n/a                            | No       |

**Notes on files:** Files may contain comments starting with `#`. An address file contributes every IPv4 address it contains; a ports file accepts the same `N`, `N-M` and comma separated syntax as `--ports`. A missing or empty file is an error. If both a file and the equivalent inline option are given, the file takes precedence.

## Examples

**Discover and scan hosts on the local network**

```bash
sudo .venv/bin/python .
```

Eagle lists the hosts found on the subnet and prompts for a selection (for example `0 2`, or `a` for all). The selected hosts are scanned on all 65,535 ports.

**Scan specific ports on a single host**

```bash
.venv/bin/python . -a 192.168.1.10 -p 22 80 443
```

Network discovery is skipped. Only the three listed ports are checked.

**Scan multiple hosts from a file**

```bash
sudo .venv/bin/python . -aF targets.txt
```

`targets.txt` contains one address per line:

```
192.168.1.10
192.168.1.22
```

**Scan a port range**

```bash
.venv/bin/python . -a 192.168.1.10 -p 1-1024
```

**Scan a list of ports from a file**

```bash
.venv/bin/python . -a 192.168.1.10 -pF ports.txt
```

`ports.txt` can use the same syntax as `--ports`, one entry or range per line:

```
22
80 443
8000-8100
```

**Limit the time spent on each host**

```bash
sudo .venv/bin/python . -a 192.168.1.10 -t 30
```

## Output Format

**On screen**, each host is shown under a banner followed by its open ports. Hosts with no open ports are marked `None`:

```
---------------192.168.1.1---------------
--> ACTIVE: 53
--> ACTIVE: 80
---------------192.168.1.23---------------
None
```

Scapy also prints its own progress messages during host discovery.

After the results are displayed, Eagle asks whether to save them. The file is written to the current working directory and named with the current date and time (for example `2026-12-05 14:30:12.123456.md`).

**In the file**, results are formatted as Markdown. Hosts with no open ports appear as a heading only:

```markdown
# Eagle Scan: 2026-12-05 14:30:12.123456

---
## 192.168.1.1:
---
> ACTIVE: 53
> ACTIVE: 80

---
## 192.168.1.23:
---
```

## How It Works

1. **Argument handling** (`__main__.py`): parses the command-line options, validates addresses, ports and timeouts, and reads any address or ports files. Invalid input exits with a usage error instead of starting a scan.
2. **Target selection** (`netscan.py`): if no addresses were given, Eagle determines the host's local IP by opening a UDP socket (no traffic is sent) and derives a `/24` range from it. Scapy then broadcasts an ARP request across the range with a three-second timeout. Responding hosts are listed and the user chooses which to scan. If none respond, addresses can be entered manually.
3. **Port scanning** (`portscan.py`): for each host, the target ports are placed in a queue and consumed by up to 100 worker threads. Each worker attempts a TCP connection using `connect_ex` with a one-second socket timeout; a return value of `0` means the port is open. Without `-t`, Eagle waits for all workers to finish. With `-t`, it moves on once the time limit is reached, keeping the results collected so far.
4. **Reporting** (`scanmanager.py`): collects the results, prints them and, if requested, writes them to a Markdown file.

```mermaid
flowchart TD
    A[Start] --> C[Parse options, validate input and read files]
    C --> D{Addresses supplied?}
    D -- Yes --> I[Build target list]
    D -- No --> R{Root privileges?}
    R -- No --> X[Exit: pass -a to scan explicit hosts]
    R -- Yes --> E[Derive /24 subnet and send ARP requests]
    E --> F{Hosts found?}
    F -- Yes --> G[User selects targets]
    F -- No --> H[User enters targets manually]
    G --> I
    H --> I
    I --> J[For each host: queue ports]
    J --> K[Up to 100 worker threads attempt TCP connections]
    K --> L[Collect open ports]
    L --> M[Display results]
    M --> N{Save to file?}
    N -- Yes --> O[Write Markdown file]
    N -- No --> P[End]
    O --> P
```

## Legal and Ethical Use

Eagle is provided for educational purposes and for auditing networks that you own or have explicit written permission to test. Scanning systems without authorisation may be illegal in your country and may breach the terms of your internet service provider or hosting provider.

The author accepts no liability for misuse of this software or for any damage arising from its use. You are solely responsible for ensuring that your use of Eagle is lawful.
