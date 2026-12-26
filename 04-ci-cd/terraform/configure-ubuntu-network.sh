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
chmod 600 /etc/netplan/01-netcfg.yaml

netplan apply