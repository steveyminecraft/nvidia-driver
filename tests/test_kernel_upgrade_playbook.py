"""Structural checks for the Devuan kernel upgrade playbook (sysvinit)."""
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
PLAYBOOK = ROOT / "tests" / "kernel-upgrade.yml"
TASKS = ROOT / "tasks" / "kernel_upgrade.yml"
SCRIPT = ROOT / "scripts" / "upgrade-devuan-kernel.sh"


class KernelUpgradePlaybookTests(unittest.TestCase):
    def test_playbook_exists_and_targets_gpu_servers(self):
        data = yaml.safe_load(PLAYBOOK.read_text(encoding="utf-8"))
        self.assertIsInstance(data, list)
        self.assertEqual(data[0]["hosts"], "gpu_servers")
        self.assertTrue(data[0]["become"])
        self.assertFalse(data[0]["vars"]["kernel_upgrade_reboot"])

    def test_tasks_keep_old_kernels_and_require_iwlwifi_and_nvidia_dkms(self):
        text = TASKS.read_text(encoding="utf-8")
        self.assertIn("linux-image-amd64", text)
        self.assertIn("linux-headers-amd64", text)
        self.assertIn("firmware-iwlwifi", text)
        self.assertIn("kernel_upgrade_reboot", text)
        self.assertIn("autoinstall", text)
        self.assertIn("nvidia.ko", text)
        self.assertNotIn("nvidia-kernel-dkms", text)
        self.assertNotIn("autoremove: true", text)
        self.assertNotIn("state: absent", text)
        self.assertNotIn("systemctl", text)
        self.assertNotIn("ansible.builtin.systemd", text)
        self.assertNotIn("ansible_kernel", text)
        self.assertIn('ansible_facts["kernel"]', text)

    def test_script_defaults_to_no_reboot_and_uses_ask_become(self):
        text = SCRIPT.read_text(encoding="utf-8")
        self.assertIn("--ask-become-pass", text)
        self.assertIn("kernel-upgrade.yml", text)
        self.assertIn("kernel_upgrade_reboot=", text)
        self.assertIn("--reboot", text)
        self.assertIn("REBOOT=false", text)


if __name__ == "__main__":
    unittest.main()
