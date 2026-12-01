# NetworkLab - VLAN Segmentation and Firewall

## Project Overview

This project implements a virtual network using
Ubuntu Server, Open vSwitch, Linux network namespaces,
and nftables.

The objective is to demonstrate network segmentation,
inter-VLAN routing, stateful firewall filtering, and
real-time network traffic monitoring.

## Technologies Used

- Oracle VirtualBox
- Ubuntu Server 26.04.1 LTS
- Open vSwitch
- Linux Network Namespaces
- Virtual Ethernet Interfaces
- nftables
- Python 3
- Rich
- systemd

## Network Configuration

| Department | VLAN | IP Address | Gateway |
|---|---|---|---|
| Admin | 10 | 192.168.10.10/24 | 192.168.10.1 |
| Employees | 20 | 192.168.20.10/24 | 192.168.20.1 |
| Guests | 30 | 192.168.30.10/24 | 192.168.30.1 |

## Firewall Policy

| Source | Destination | Action |
|---|---|---|
| Admin | Employees | Allow |
| Admin | Guests | Allow |
| Employees | Admin | Block |
| Employees | Guests | Block |
| Guests | Admin | Block |
| Guests | Employees | Block |

Established and related traffic is permitted.

## Installation

Install the required dependencies:

    sudo apt update
    sudo apt install -y openvswitch-switch nftables iproute2 iputils-ping python3-rich

Make the scripts executable:

    chmod +x setup.sh cleanup.sh

Create the virtual network:

    sudo ./setup.sh

## Live Monitoring

Start the Python monitoring dashboard:

    sudo python3 monitor.py

The dashboard displays accepted and blocked packets,
interface status, and firewall statistics.

## Testing

Authorized traffic:

    sudo ip netns exec admin ping -c 4 192.168.20.10

Unauthorized traffic:

    sudo ip netns exec guests ping -c 4 -W 1 192.168.10.10

## Results

Authorized connections achieved 0% packet loss,
while unauthorized connections experienced
100% packet loss.

During the monitoring demonstration, the dashboard
displayed 76 accepted packets and 60 blocked packets.

## Cleanup

Remove the virtual network:

    sudo ./cleanup.sh

## References

- https://docs.openvswitch.org/
- https://wiki.nftables.org/
- https://documentation.ubuntu.com/server/
- https://rich.readthedocs.io/
- https://www.virtualbox.org/manual/

## Academic Purpose

Developed as a final project for a Computer
Networks course.


## Network Topology

```mermaid
flowchart TD
    R["Linux Router + nftables Firewall"]
    S["Open vSwitch - br0"]
    M["Python Monitoring Dashboard"]

    R --- S
    R -. Firewall Counters .-> M

    S --- V10["VLAN 10 - Admin"]
    S --- V20["VLAN 20 - Employees"]
    S --- V30["VLAN 30 - Guests"]

    V10 --- A["192.168.10.10"]
    V20 --- E["192.168.20.10"]
    V30 --- G["192.168.30.10"]
```
