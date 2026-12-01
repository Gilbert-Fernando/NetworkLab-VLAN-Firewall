#!/bin/bash

set -euo pipefail

cd "$(dirname "$0")"

if [ "$EUID" -ne 0 ]; then
    echo "Please run with sudo."
    exit 1
fi

echo "Starting NetworkLab setup..."

systemctl start openvswitch-switch

# Create the virtual switch
ovs-vsctl --may-exist add-br br0
ip link set br0 up

# Function to create a VLAN endpoint
create_endpoint() {
    local ns="$1"
    local host_if="$2"
    local client_if="$3"
    local vlan="$4"

    echo "Configuring $ns - VLAN $vlan"

    # Remove previous endpoint configuration
    ovs-vsctl --if-exists del-port br0 "$host_if"
    ip netns del "$ns" 2>/dev/null || true
    ip link del "$host_if" 2>/dev/null || true

    # Create namespace and virtual Ethernet pair
    ip netns add "$ns"

    ip link add "$host_if" type veth \
        peer name "$client_if"

    ip link set "$client_if" netns "$ns"

    # Connect endpoint to Open vSwitch
    ovs-vsctl add-port br0 "$host_if" tag="$vlan"

    ip link set "$host_if" up

    ip netns exec "$ns" ip link set lo up

    ip netns exec "$ns" ip link set "$client_if" up

    # Configure endpoint IP address
    ip netns exec "$ns" ip addr add \
        "192.168.$vlan.10/24" dev "$client_if"

    # Configure default gateway
    ip netns exec "$ns" ip route add default \
        via "192.168.$vlan.1"
}

create_endpoint admin veth-admin eth-admin 10
create_endpoint employees veth-emp eth-emp 20
create_endpoint guests veth-guest eth-guest 30

# Create router interfaces
for vlan in 10 20 30; do

    ovs-vsctl --may-exist add-port br0 "vlan$vlan" \
        tag="$vlan" -- set Interface "vlan$vlan" \
        type=internal

    ip link set "vlan$vlan" up

    ip addr replace "192.168.$vlan.1/24" \
        dev "vlan$vlan"

done

# Enable inter-VLAN routing
sysctl -w net.ipv4.ip_forward=1

# Restore firewall rules
nft delete table inet networklab 2>/dev/null || true

nft -f backup/firewall.nft

echo ""
echo "NetworkLab setup completed."
echo ""

ip netns list
ovs-vsctl show
nft list table inet networklab

