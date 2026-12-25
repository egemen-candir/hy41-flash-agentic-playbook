#!/usr/bin/env bash
# Recommended macOS memory & power settings for Apple Silicon 128 GB Unified Memory
# before launching Sushi 2.0 with Hy4.1-Flash (~85 GB resident, 112 GB budget).
#
# Note: sysctl wired limits reset after reboot; re-run after restarting macOS.
# Review each line before running with sudo.
set -euo pipefail

echo "Setting High Power Mode (powermode=2)..."
sudo pmset -a powermode 2

echo "Raising macOS GPU & user wired memory limits for 128 GB Unified Memory..."
sudo sysctl -w iogpu.wired_limit_mb=125000
sudo sysctl -w vm.global_user_wire_limit=131072000000
sudo sysctl -w vm.user_wire_limit=131072000000

echo "Verifying active settings:"
pmset -g | grep -i powermode || true
sysctl iogpu.wired_limit_mb vm.global_user_wire_limit vm.user_wire_limit vm.swapusage
