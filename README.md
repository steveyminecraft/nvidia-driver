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
