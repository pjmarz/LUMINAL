"""Run only the actual LAN and Docker shell fragments against isolated fakes."""
from pathlib import Path
import configparser
import os
import shlex
import subprocess
import tempfile
import unittest


class HealthchecksWait(unittest.TestCase):
    def test_delayed_lan_failed_start_and_retry(self):
        unit = configparser.ConfigParser(interpolation=None)
        self.assertTrue(unit.read(Path(__file__).with_name("luminal-healthchecks.service")))
        svc = unit["Service"]
        self.assertEqual(svc["Restart"], "always")
        self.assertGreater(int(svc["RestartSec"]), 0)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for cmd, fake in {
                "ip": 'echo ip >> "$TRACE"; test -f ready && echo " inet "',
                "sleep": 'echo delay >> "$TRACE"; touch ready',
                "docker": 'echo "$*" >> "$TRACE"; if test "$1" = wait; then echo 0; else exit "$FAIL"; fi',
            }.items():
                file = root / cmd
                file.write_text("#!/bin/sh\n" + fake + "\n")
                file.chmod(0o700)

            def run(key, fail=0):
                argv = shlex.split(svc[key].replace("$$", "$"))
                self.assertEqual(argv[:2], ["/bin/sh", "-ec"])
                argv[2] = argv[2].replace("/usr/sbin/ip ", "ip ").replace("/usr/bin/docker ", "docker ")
                self.assertNotIn("/docker", argv[2])
                self.assertNotIn("/ip ", argv[2])
                result = subprocess.run(argv, cwd=root, capture_output=True, timeout=4,
                                        env=dict(TRACE=str(root / "calls"), FAIL=str(fail),
                                                 PATH=d + os.pathsep + "/usr/bin:/bin"))
                self.assertEqual(result.returncode, fail)

            run("ExecStartPre")
            run("ExecStart", 1)
            run("ExecStartPre")
            run("ExecStart")
            self.assertEqual((root / "calls").read_text().splitlines(),
                             ["ip", "delay", "ip", "start healthchecks", "ip",
                              "start healthchecks", "wait healthchecks"])


if __name__ == "__main__":
    unittest.main()
