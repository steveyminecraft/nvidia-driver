"""Structural checks for the Freia linux-image 7.3.8 pin (not a release upgrade)."""
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
PLAYBOOK = ROOT / "tests" / "kernel-7x.yml"
TASKS = ROOT / "tasks" / "kernel_7x.yml"
SCRIPT = ROOT / "scripts" / "pin-freia-linux-7x.sh"
PREFS = ROOT / "files" / "apt-preferences-freia-kernel"
SOURCES = ROOT / "files" / "apt-sources-freia-kernel.list"


class Kernel7xPinTests(unittest.TestCase):
    def test_playbook_targets_gpu_servers_and_skips_reboot(self):
        data = yaml.safe_load(PLAYBOOK.read_text(encoding="utf-8"))
        self.assertEqual(data[0]["hosts"], "gpu_servers")
        self.assertTrue(data[0]["become"])
        self.assertFalse(data[0]["vars"]["kernel_7x_reboot"])
        self.assertEqual(data[0]["vars"]["kernel_7x_suite"], "freia")

    def test_pin_is_freia_not_a_release_upgrade(self):
        prefs = PREFS.read_text(encoding="utf-8")
        sources = SOURCES.read_text(encoding="utf-8")
        tasks = TASKS.read_text(encoding="utf-8")
        self.assertIn("n=freia", prefs)
        self.assertIn("Pin-Priority: 100", prefs)
        self.assertIn("Pin-Priority: 990", prefs)
        self.assertIn("linux-image-amd64", prefs)
        self.assertIn("linux-headers-amd64", prefs)
        self.assertIn("Package: linux-base\n", prefs)
        self.assertIn("Package: gcc-16*", prefs)
        self.assertIn("Package: cpp-16*", prefs)
        self.assertIn("deb http://deb.devuan.org/merged freia", sources)
        self.assertNotIn("ceres", sources)
        self.assertNotIn("full-upgrade", tasks)
        self.assertNotIn("dist-upgrade", tasks)
        self.assertNotIn("state: absent", tasks)
        self.assertNotIn("systemctl", tasks)
        self.assertNotIn("ansible.builtin.systemd", tasks)
        self.assertNotIn("ansible_kernel", tasks)
        self.assertIn("linux-image-amd64=7.3.8-1", tasks)
        self.assertIn("linux-headers-amd64=7.3.8-1", tasks)
        self.assertIn("linux-base=4.17", tasks)
        self.assertIn("default_release", tasks)
        self.assertIn("kernel_7x_suite", tasks)
        self.assertNotIn("linux-image-amd64/", tasks)
        self.assertIn("autoinstall", tasks)
        self.assertIn("nvidia.ko", tasks)
        self.assertIn("iwlwifi.ko.xz", tasks)
        self.assertIn("kernel_7x_reboot", tasks)

    def test_script_defaults_to_no_reboot(self):
        text = SCRIPT.read_text(encoding="utf-8")
        self.assertIn("--ask-become-pass", text)
        self.assertIn("kernel-7x.yml", text)
        self.assertIn("REBOOT=false", text)
        self.assertIn("kernel_7x_reboot=", text)


if __name__ == "__main__":
    unittest.main()
