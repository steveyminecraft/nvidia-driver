#!/bin/sh
# Pin Devuan Freia linux-image-amd64 7.3.8 on an Excalibur host.
# Not a release upgrade. Does not purge older kernels. Default: no reboot.
set -eu

ROOT="$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)"
REBOOT=false
case "${1:-}" in
  --reboot) REBOOT=true ;;
  ""|--no-reboot) REBOOT=false ;;
  -h|--help)
    echo "Usage: $0 [--reboot|--no-reboot]"
    echo "Runs tests/kernel-7x.yml against tests/inventory.silver-laptop.ini"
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
  kernel-7x.yml \
  --ask-become-pass \
  -e "kernel_7x_reboot=${REBOOT}"
