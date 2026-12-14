#!/bin/sh
# Install Devuan linux-image-amd64 (security/main) and rebuild NVIDIA DKMS.
# Devuan is sysvinit. Does not install kernel.org mainline. Does not purge older kernels.
# Default: no reboot. Pass --reboot only after DKMS succeeds and you have console access.
set -eu

ROOT="$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)"
REBOOT=false
case "${1:-}" in
  --reboot) REBOOT=true ;;
  ""|--no-reboot) REBOOT=false ;;
  -h|--help)
    echo "Usage: $0 [--reboot|--no-reboot]"
    echo "Runs tests/kernel-upgrade.yml against tests/inventory.silver-laptop.ini"
    exit 0
    ;;
  *)
    echo "Unknown option: $1" >&2
    exit 2
    ;;
esac

export PATH="/usr/bin:/bin:/usr/sbin:/sbin${PATH:+:$PATH}"
cd "$ROOT/tests"
exec ansible-playbook \
  -i inventory.silver-laptop.ini \
  kernel-upgrade.yml \
  --ask-become-pass \
  -e "kernel_upgrade_reboot=${REBOOT}"
