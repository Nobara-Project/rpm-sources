#!/usr/bin/python3
"""Source the dracut configuration as dracut does."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


CONF = Path(__file__).with_name('90-drm-awaiter.conf')
NVIDIA = {'nouveau', 'nova_core', 'nova_drm', 'nvidia', 'nvidia_modeset', 'nvidia_drm', 'nvidia_uvm'}


class DracutConfTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.sysfs = self.root / 'sys'
        (self.sysfs / 'bus/pci/devices').mkdir(parents=True)
        # modprobe -R stand-in: resolves the test modaliases, logs its arguments
        self.bin = self.root / 'bin'
        self.bin.mkdir()
        modprobe = self.bin / 'modprobe'
        modprobe.write_text('#!/bin/bash\n'
                            f'echo "$*" >> {self.root}/modprobe.log\n'
                            'case "${@: -1}" in pci:v00008086*) echo i915; echo xe ;; *) exit 1 ;; esac\n')
        modprobe.chmod(0o755)

    def device(self, slot, vendor, cls='0x030000', boot_vga=None, driver=None, modalias=None):
        dev = self.sysfs / 'devices/pci0000:00' / slot
        dev.mkdir(parents=True)
        (dev / 'vendor').write_text(vendor + '\n')
        (dev / 'class').write_text(cls + '\n')
        if boot_vga is not None:
            (dev / 'boot_vga').write_text(f'{int(boot_vga)}\n')
        if modalias:
            (dev / 'modalias').write_text(modalias + '\n')
        if driver:
            drv = self.sysfs / 'bus/pci/drivers' / driver
            mod = self.sysfs / 'module' / driver
            mod.mkdir(parents=True, exist_ok=True)
            if not drv.exists():
                drv.mkdir(parents=True)
                (drv / 'module').symlink_to(mod)
            (dev / 'driver').symlink_to(drv)
        (self.sysfs / 'bus/pci/devices' / slot).symlink_to(dev)

    def omitted(self, setup='hostonly=yes'):
        env = dict(os.environ, DRM_AWAITER_SYSFS=str(self.sysfs), PATH=f'{self.bin}:{os.environ["PATH"]}')
        script = f'set -u; omit_drivers=" ide-cd "; {setup}; . {CONF}; printf "%s" "$omit_drivers"; ' \
                 'declare -F _drm_awaiter_nvidia_boot_vga_omits >&2 || true'
        result = subprocess.run(['bash', '-c', script], capture_output=True, text=True, env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        # Nothing on stderr: no errors, and the helper function is not left defined.
        self.assertEqual(result.stderr, '')
        # dracut warns when an appended value lacks surrounding spaces.
        self.assertTrue(result.stdout.startswith(' ') and result.stdout.endswith(' '), repr(result.stdout))
        return set(result.stdout.split())

    def test_dracut_lint(self):
        # dracut's check_conf_file: += values need surrounding spaces
        result = subprocess.run(['grep', '-H', '-e', '^[^#]*[+]=\\("[^ ]\\|.*[^ ]"\\)', str(CONF)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 1, result.stdout)

    def test_only_nvidia_nouveau_and_nova_are_omitted(self):
        self.device('0000:01:00.0', '0x1002', boot_vga=True, driver='amdgpu')
        self.assertEqual(self.omitted(), NVIDIA | {'ide-cd'})

    def test_nvidia_boot_vga_omits_the_igpu_driver(self):
        # Desktop: monitor on the NVIDIA card, Ryzen iGPU enabled with no monitor
        self.device('0000:01:00.0', '0x10de', boot_vga=True, driver='nvidia')
        self.device('0000:01:00.1', '0x10de', cls='0x040300', driver='snd_hda_intel')
        self.device('0000:0e:00.0', '0x1002', boot_vga=False, driver='amdgpu')
        self.device('0000:0e:00.1', '0x1002', cls='0x040300', driver='snd_hda_intel')
        self.assertEqual(self.omitted(), NVIDIA | {'ide-cd', 'amdgpu'})

    def test_unbound_display_device_uses_its_modalias(self):
        self.device('0000:01:00.0', '0x10de', boot_vga=True)
        self.device('0000:00:02.0', '0x8086', boot_vga=False, modalias='pci:v00008086d0000A780sv0sd0bc03sc00i00')
        self.assertEqual(self.omitted('hostonly=yes; kernel=7.3.8-201.nobara.fc44.x86_64'),
                         NVIDIA | {'ide-cd', 'i915', 'xe'})
        self.assertIn('-S 7.3.8-201.nobara.fc44.x86_64 -R pci:v00008086', (self.root / 'modprobe.log').read_text())

    def test_display_controller_class_counts(self):
        # Some iGPUs are a display controller (0x0380), not VGA (0x0300)
        self.device('0000:01:00.0', '0x10de', boot_vga=True, driver='nvidia')
        self.device('0000:00:02.0', '0x8086', cls='0x038000', driver='i915')
        self.assertEqual(self.omitted(), NVIDIA | {'ide-cd', 'i915'})

    def test_igpu_boot_vga_keeps_every_driver(self):
        # Laptop: internal panel on the AMD iGPU, NVIDIA as the offload GPU
        self.device('0000:01:00.0', '0x10de', cls='0x030200', driver='nvidia')
        self.device('0000:05:00.0', '0x1002', boot_vga=True, driver='amdgpu')
        self.assertEqual(self.omitted(), NVIDIA | {'ide-cd'})

    def test_nvidia_only(self):
        self.device('0000:01:00.0', '0x10de', boot_vga=True, driver='nvidia')
        self.assertEqual(self.omitted(), NVIDIA | {'ide-cd'})

    def test_no_boot_vga(self):
        self.device('0000:01:00.0', '0x10de', cls='0x030200', driver='nvidia')
        self.device('0000:0e:00.0', '0x1002', driver='amdgpu')
        self.assertEqual(self.omitted(), NVIDIA | {'ide-cd'})

    def test_generic_images_keep_every_driver(self):
        self.device('0000:01:00.0', '0x10de', boot_vga=True, driver='nvidia')
        self.device('0000:0e:00.0', '0x1002', boot_vga=False, driver='amdgpu')
        for setup in ('true', 'hostonly=""', 'hostonly=yes; hostonly_l=no'):
            with self.subTest(setup=setup):
                self.assertEqual(self.omitted(setup), NVIDIA | {'ide-cd'})
        # --hostonly on the command line, with no hostonly configured
        self.assertEqual(self.omitted('hostonly_l=yes'), NVIDIA | {'ide-cd', 'amdgpu'})


if __name__ == '__main__':
    unittest.main()
