"""Devuan is sysvinit. NVIDIA install must not assume systemd, and must not reboot by default."""
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
DEFAULTS = ROOT / "defaults" / "main.yml"
TASKS = ROOT / "tasks"
HANDLERS = ROOT / "handlers" / "main.yml"
PERSISTENCED = ROOT / "files" / "nvidia-persistenced"
ROLE_TEXT_PATHS = [
    DEFAULTS,
    HANDLERS,
    PERSISTENCED,
    *sorted(TASKS.glob("*.yml")),
]


def _load_yaml(path: Path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


class SysVInitAndRebootTests(unittest.TestCase):
    def test_role_never_uses_systemd(self):
        for path in ROLE_TEXT_PATHS:
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("systemctl", text, path)
            self.assertNotIn("ansible.builtin.systemd", text, path)
            self.assertNotIn("/etc/systemd", text, path)
            self.assertNotIn("--systemd", text.replace("--no-systemd", ""), path)

    def test_persistenced_is_sysv_init_script(self):
        handlers = HANDLERS.read_text(encoding="utf-8")
        self.assertIn("ansible.builtin.sysvinit", handlers)
        script = PERSISTENCED.read_text(encoding="utf-8")
        self.assertIn("start)", script)
        self.assertIn("stop)", script)
        self.assertIn("restart)", script)
        self.assertNotIn("systemctl", script)

    def test_defaults_skip_reboot_and_systemd_units(self):
        defaults = _load_yaml(DEFAULTS)
        self.assertFalse(defaults["nvidia_reboot"])
        self.assertTrue(defaults["nvidia_run_no_systemd"])
        self.assertEqual(defaults["nvidia_run_kernel_module_type"], "open")

    def test_run_installer_passes_no_systemd(self):
        text = (TASKS / "install_run.yml").read_text(encoding="utf-8")
        self.assertIn("--no-systemd", text)
        self.assertIn("nvidia_run_no_systemd", text)

    def test_reboots_are_gated(self):
        for name in ("install_run.yml", "install_apt.yml"):
            text = (TASKS / name).read_text(encoding="utf-8")
            self.assertIn("nvidia_reboot", text, name)
        handlers = HANDLERS.read_text(encoding="utf-8")
        self.assertIn("nvidia_reboot", handlers)

    def test_headers_meta_installed_for_dkms(self):
        text = (TASKS / "common.yml").read_text(encoding="utf-8")
        self.assertIn("linux-headers-amd64", text)
        self.assertIn('linux-headers-{{ ansible_facts["kernel"] }}', text)

    def test_tasks_use_ansible_facts_not_injected_vars(self):
        for path in sorted(TASKS.glob("*.yml")):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("ansible_kernel", text, path)
            self.assertNotIn("ansible_distribution_release", text, path)
            self.assertNotIn("ansible_distribution", text, path)

    def test_run_path_asserts_dkms_without_requiring_smi_when_not_rebooting(self):
        text = (TASKS / "install_run.yml").read_text(encoding="utf-8")
        self.assertIn("/usr/sbin/dkms", text)
        self.assertIn("autoinstall", text)
        self.assertIn("status", text)


if __name__ == "__main__":
    unittest.main()
