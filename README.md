# NVIDIA Driver Ansible Role

Installs NVIDIA drivers on Devuan (chimaera, daedalus, **excalibur**).

Default behavior (`nvidia_install_method: auto`):

1. Try the latest official NVIDIA `.run` installer (DKMS, **open** kernel modules by default)
2. If that fails, fall back to the apt `nvidia-driver` path (`contrib` / `non-free` / `non-free-firmware`)

Validated on Devuan Excalibur against `silver-laptop` (RTX 3050 Ti, **sysvinit**, not systemd): `.run` open GPU kernel modules (MIT/GPL). Latest `.run` is resolved from NVIDIA `latest.txt` (currently **620.73.04**). `nvidia-smi` after install requires a reboot; default is **no reboot**.

## Requirements

- Devuan Linux
- Ansible 2.9+
- Target host with SSH and sudo/become
- For `.run` installs: Secure Boot disabled or the module signed/enrolled
- Open kernel modules require Turing or newer GPUs (Maxwell/Pascal/Volta need `nvidia_run_kernel_module_type: proprietary`)

## Role Variables

```yaml
nvidia_install_method: auto   # auto | run | apt
nvidia_fallback_to_apt: true  # used when method is auto

# .run options
nvidia_run_url: ""            # empty = resolve latest from NVIDIA latest.txt
nvidia_run_latest_index_url: "https://download.nvidia.com/XFree86/Linux-x86_64/latest.txt"
nvidia_run_base_url: "https://download.nvidia.com/XFree86/Linux-x86_64"
nvidia_run_dir: /usr/local/src/nvidia
nvidia_run_kernel_module_type: open   # open | proprietary
nvidia_run_no_x_check: true           # allow install while X is running (desktop)
nvidia_run_allow_running_driver: true # allow install with NVIDIA modules loaded (set false on busy compute hosts)
nvidia_run_no_systemd: true           # Devuan sysvinit: do not install systemd units
nvidia_reboot: false                  # install + DKMS only; set true to reboot and require nvidia-smi

# apt-path options
replace_nvidia_persistenced: false  # only applies on apt path; uses /etc/init.d + sysvinit
require_32bit_support: false        # only applies on apt path
```

## Install notes (Excalibur)

### `.run` path

- Resolves the latest installer from NVIDIA `latest.txt` unless `nvidia_run_url` is set
- Purges conflicting apt `nvidia-*` / `libnvidia*` packages first
- Installs silently with DKMS and `--kernel-module-type={{ nvidia_run_kernel_module_type }}`
- Uses `--no-x-check` and `--allow-installation-with-running-driver` by default so desktop sessions do not abort the installer
- Passes `--no-systemd` (Devuan is sysvinit; persistenced stays `/etc/init.d`)
- Does **not** copy this role's custom `nvidia-persistenced` SysV script (that is apt-path only)
- Runs `dkms autoinstall` and asserts the module is registered for the running kernel
- Does **not** reboot unless `nvidia_reboot: true`. `nvidia-smi` is required only after that reboot

### apt fallback path

- Enables `contrib`, `non-free`, and `non-free-firmware`
- Defers service starts during `dpkg` configure via a temporary `/usr/sbin/policy-rc.d` (avoids `nvidia-persistenced` failing before the module is loaded)
- Optionally replaces `/etc/init.d/nvidia-persistenced` when `replace_nvidia_persistenced: true`
- Reboots only when `nvidia_reboot: true`, then verifies with `nvidia-smi`

On Excalibur, apt currently ships an older branch (e.g. 550.x) than NVIDIA's latest `.run` (e.g. 620.x).

## Example Playbook

```yaml
- hosts: gpu_servers
  become: true
  roles:
    - role: nvidia_driver
      vars:
        nvidia_install_method: auto
        nvidia_run_kernel_module_type: open
```

Force proprietary kernel modules (pre-Turing GPUs):

```yaml
nvidia_run_kernel_module_type: proprietary
```

Force apt only:

```yaml
nvidia_install_method: apt
replace_nvidia_persistenced: true
require_32bit_support: true
```

## Local evaluation (silver-laptop)

This role is evaluated from your **local** machine against `silver-laptop` (not from a cloud agent).

1. Copy the example inventory and fill in host/user:

```bash
cp tests/inventory.silver-laptop.ini.example tests/inventory.silver-laptop.ini
```

2. Run with become password prompt (do not commit secrets):

```bash
ansible-playbook -i tests/inventory.silver-laptop.ini tests/site.yml --ask-become-pass
```

`tests/inventory.silver-laptop.ini` and `tests/*.secret.yml` are gitignored.

## Kernel upgrade (after NVIDIA DKMS works)

Devuan `linux-image-amd64` from `excalibur-security` (6.12.x). **Not** kernel.org, Ubuntu 7.0, or systemd. Does not purge older kernels. Default is **no reboot**.

```bash
./scripts/upgrade-devuan-kernel.sh          # no reboot
./scripts/upgrade-devuan-kernel.sh --reboot # only after DKMS reports nvidia*.ko for the target ABI
```

7.x without a Freia **release upgrade**: pin Devuan `freia` at 100, raise only `linux-image-amd64` / `linux-headers-amd64` (7.3.8) to 990, rebuild NVIDIA DKMS, keep 6.12 in GRUB.

```bash
./scripts/pin-freia-linux-7x.sh          # no reboot
./scripts/pin-freia-linux-7x.sh --reboot # only after DKMS reports nvidia.ko for 7.3.8
```

Also pulls Freia `linux-base` 4.17 (PreDepends of the 7.3.8 image) and the gcc-16 toolchain (`gcc-16-for-host`, `libcc1-0`, …) as DKMS build deps. The install uses `apt -t freia` for that transaction only; daily upgrades stay on Excalibur (Freia `*` pin 100). Do not reboot this WiFi-only host until the play succeeds.

## Recent Changes

- Excalibur: default to NVIDIA **open** kernel modules via `--kernel-module-type=open`
- Excalibur: allow `.run` install while X / an existing NVIDIA driver is active
- Excalibur: `--no-systemd` (sysvinit only; no systemd units)
- Excalibur: default `nvidia_reboot: false` so a WiFi-only recovery laptop is not rebooted
- Excalibur: remove invalid `--no-nvidia-persistenced` flag (not supported by current installers)
- Excalibur: apt fallback defers init scripts with `policy-rc.d` so `nvidia-persistenced` configure does not fail mid-install
