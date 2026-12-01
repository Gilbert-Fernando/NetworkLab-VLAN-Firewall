#!/bin/bash

set -e

if [ "$EUID" -ne 0 ]; then
    echo "Please run with sudo."
    exit 1
fi

echo "Removing NetworkLab configuration..."

nft delete table inet networklab 2>/dev/null || true

for ns in admin employees guests; do
    ip netns del "$ns" 2>/dev/null || true
done

for interface in veth-admin veth-emp veth-guest; do
    ip link del "$interface" 2>/dev/null || true
done

ovs-vsctl --if-exists del-br br0

echo "NetworkLab cleanup completed."

