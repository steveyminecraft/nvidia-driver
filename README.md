# NVIDIA Driver Ansible Role

Installs NVIDIA drivers on Devuan (chimaera, daedalus, **excalibur**).

Default behavior (`nvidia_install_method: auto`):

1. Try the latest official NVIDIA `.run` installer (DKMS, **without** the custom `nvidia-persistenced` init script)
2. If that fails, fall back to the existing apt `nvidia-driver` path

## Requirements

- Devuan Linux
- Ansible 2.9+
- Target host with SSH and sudo/become
- For `.run` installs: Secure Boot disabled or the module signed/enrolled

## Role Variables

```yaml
nvidia_install_method: auto   # auto | run | apt
nvidia_fallback_to_apt: true  # used when method is auto

# .run options
nvidia_run_url: ""            # empty = resolve latest from NVIDIA latest.txt
nvidia_run_latest_index_url: "https://download.nvidia.com/XFree86/Linux-x86_64/latest.txt"
nvidia_run_base_url: "https://download.nvidia.com/XFree86/Linux-x86_64"
nvidia_run_dir: /usr/local/src/nvidia

# apt-path options
replace_nvidia_persistenced: false  # only applies on apt path
require_32bit_support: false        # only applies on apt path
```

## Example Playbook

```yaml
- hosts: gpu_servers
  become: true
  roles:
    - role: nvidia_driver
      vars:
        nvidia_install_method: auto
        replace_nvidia_persistenced: false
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

## Devuan kernel upgrade (silver-laptop)

Use **Debian/Devuan `linux-image-amd64`** from `excalibur-security` (same 6.12 ABI, DSA-6688-1). Do **not** install kernel.org mainline; that is what breaks NVIDIA DKMS and sometimes Intel `iwlwifi`.

Live pattern on silver-laptop (14 Dec 2026): Intel Tiger Lake `iwlwifi` is in-tree (safe on 6.12.121). NVIDIA is **apt** `nvidia-kernel-dkms` **550.163.01**, built only for 6.12.115. Running 6.12.118 and installed 6.12.121 have **no** NVIDIA module until headers + `dkms autoinstall`. Display is Intel i915, so the desktop still works without NVIDIA.

```bash
# Default: install image/headers, rebuild DKMS, do not reboot
./scripts/upgrade-devuan-kernel.sh

# Only after the playbook reports NVIDIA modules for the target ABI:
./scripts/upgrade-devuan-kernel.sh --reboot
```

Or:

```bash
ansible-playbook -i tests/inventory.silver-laptop.ini tests/kernel-upgrade.yml --ask-become-pass
ansible-playbook -i tests/inventory.silver-laptop.ini tests/kernel-upgrade.yml --ask-become-pass -e kernel_upgrade_reboot=true
```

GRUB still has older images. **6.12.115** is the last ABI that already has `nvidia-current` DKMS if you need to pick an older entry.
