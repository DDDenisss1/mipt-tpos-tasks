#!/bin/bash
set -e

cat > /etc/netplan/99-hostonly.yaml <<EOF
network:
  version: 2
  ethernets:
    eth1:
      dhcp4: true
EOF

chmod 600 /etc/netplan/99-hostonly.yaml
if [ -f /etc/netplan/01-netcfg.yaml ]; then
    chmod 600 /etc/netplan/01-netcfg.yaml
fi

netplan apply
