#!/usr/bin/env bash
# Brittanto — UFW Firewall Rules
# Run as root on the intake server.
# This is a standalone script; the Ansible playbook (harden.yml) also handles this.
# Use this script for manual verification or emergency reset.

set -euo pipefail

echo "[brittanto] Resetting UFW..."
ufw --force reset

echo "[brittanto] Setting default policies..."
ufw default deny incoming
ufw default allow outgoing
ufw default deny routed

echo "[brittanto] Allowing SSH (rate-limited)..."
ufw limit 22/tcp comment "SSH — rate limited"

echo "[brittanto] Allowing HTTP and HTTPS (for GlobaLeaks clearnet mirror)..."
ufw allow 80/tcp  comment "HTTP"
ufw allow 443/tcp comment "HTTPS"

# Tor runs on localhost only — no external port needed for hidden service
# The Tor daemon connects outbound through allowed outgoing policy

echo "[brittanto] Disabling UFW logging (no IP logging)..."
ufw logging off

echo "[brittanto] Enabling UFW..."
ufw --force enable

echo "[brittanto] Current UFW status:"
ufw status verbose

echo ""
echo "Done. Review the rules above."
echo "Tor hidden service works through outbound Tor connections — no inbound port needed."

