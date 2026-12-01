import subprocess
import json
import time

from datetime import datetime
from rich.live import Live
from rich.table import Table
from rich.panel import Panel
from rich.console import Group


def run_command(command):
    return subprocess.check_output(
        command, text=True
    )


def get_firewall_rules():
    output = run_command([
        "nft", "-j", "list", "table",
        "inet", "networklab"
    ])

    data = json.loads(output)

    return [
        item["rule"]
        for item in data["nftables"]
        if "rule" in item
    ]


def get_interface_status(namespace, interface):
    try:
        output = run_command([
            "ip", "netns", "exec", namespace,
            "ip", "-j", "link", "show", interface
        ])

        data = json.loads(output)
        flags = data[0].get("flags", [])

        if "UP" in flags and "LOWER_UP" in flags:
            return "[green]UP[/green]"

        return "[red]DOWN[/red]"

    except Exception:
        return "[red]ERROR[/red]"


def create_dashboard():
    accepted = 0
    blocked = 0

    traffic = Table(title="Firewall Traffic")

    traffic.add_column("Source")
    traffic.add_column("Destination")
    traffic.add_column("Action")
    traffic.add_column("Packets", justify="right")
    traffic.add_column("Bytes", justify="right")

    names = {
        "vlan10": "Admin",
        "vlan20": "Employees",
        "vlan30": "Guests"
    }

    for rule in get_firewall_rules():

        source = "Any"
        destination = "Any"
        action = ""
        packets = 0
        byte_count = 0

        for expression in rule.get("expr", []):

            if "match" in expression:
                match = expression["match"]
                left = match.get("left", {})
                right = match.get("right")

                meta = left.get("meta", {}).get("key")

                if meta == "iifname":
                    if isinstance(right, str):
                        source = names.get(right, right)
                    else:
                        source = "Lab VLANs"

                elif meta == "oifname":
                    if isinstance(right, str):
                        destination = names.get(right, right)

                elif "ct" in left:
                    source = "Established"
                    destination = "Related traffic"

            if "counter" in expression:
                counter = expression["counter"]
                packets = counter.get("packets", 0)
                byte_count = counter.get("bytes", 0)

            if "accept" in expression:
                action = "ACCEPT"

            elif "drop" in expression:
                action = "DROP"

        if action == "ACCEPT":
            accepted += packets
            color = "green"

        elif action == "DROP":
            blocked += packets
            color = "red"

        else:
            continue

        traffic.add_row(
            source,
            destination,
            f"[{color}]{action}[/{color}]",
            str(packets),
            str(byte_count)
        )

    interfaces = Table(title="Network Interfaces")

    interfaces.add_column("Department")
    interfaces.add_column("VLAN")
    interfaces.add_column("IP Address")
    interfaces.add_column("Status")

    devices = [
        ("Admin", "10", "192.168.10.10",
         "admin", "eth-admin"),

        ("Employees", "20", "192.168.20.10",
         "employees", "eth-emp"),

        ("Guests", "30", "192.168.30.10",
         "guests", "eth-guest")
    ]

    for name, vlan, address, namespace, interface in devices:
        interfaces.add_row(
            name,
            vlan,
            address,
            get_interface_status(namespace, interface)
        )

    summary = Panel(
        f"[green]Accepted packets: {accepted}[/green]\n"
        f"[red]Blocked packets: {blocked}[/red]\n"
        f"Total matched packets: {accepted + blocked}\n"
        f"Last update: {datetime.now():%H:%M:%S}",
        title="Network Statistics"
    )

    return Group(
        Panel(
            "[bold cyan]NetworkLab Monitor[/bold cyan]\n"
            "VLAN Segmentation and Stateful Firewall\n"
            "Press Ctrl+C to exit"
        ),
        summary,
        interfaces,
        traffic
    )


try:
    with Live(
        create_dashboard(),
        refresh_per_second=2
    ) as live:

        while True:
            time.sleep(1)
            live.update(create_dashboard())

except KeyboardInterrupt:
    print("\nMonitoring stopped.")

