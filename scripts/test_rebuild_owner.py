"""Mock systemd, Compose and the host lock. Do not touch a real service."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

SCRIPT = Path(__file__).with_name("docker-rebuild.sh")


class Ownership(unittest.TestCase):
    def check(self, state, args=(), fail=False, dry=False):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            code = SCRIPT.read_text()
            self.assertNotIn("check_plex_update", code)
            marker = "# One updater per VM"
            self.assertIn(marker, code)
            # Execute just the preflight. No real rebuild code can run.
            code = code.split(marker)[0] + "exit 99\n"
            for name, body in {
                "systemctl": 'echo "$*" >> "$LAB/calls"\necho "$LOAD"\nexit "$RC"',
                "docker": 'echo "$*" >> "$LAB/calls"\n[ "$*" = "compose config --quiet" ]'
            }.items():
                path = root / name
                path.write_text("#!/bin/sh\n" + body + "\n")
                path.chmod(0o700)
            (root / "probe").write_text(code)
            res = subprocess.run(["bash", str(root / "probe"), "--project-dir", d, *args],
                                 env=dict(PATH=d+":/usr/bin:/bin", LAB=d,
                                          RC=str(int(fail)), LOAD=state),
                                 capture_output=True, timeout=10)
            self.assertEqual(res.returncode, 0 if dry else 99 if state == "not-found" and not fail else 2)
            trace = (root / "calls").read_text().splitlines()
            self.assertEqual(trace, ["compose config --quiet"] if dry else
                             ["show --property=LoadState --value luminal-healthchecks.service"])

    def test_managed_or_unknown(self):
        for state in ("loaded", "masked", "error", ""):
            self.check(state, ["--skip-health-check", "--skip-prune"])
        self.check("not-found", fail=True)

    def test_no_unit(self):
        self.check("not-found")

    def test_dry_run_is_compose_only(self):
        self.check("loaded", ["--dry-run"], dry=True)


if __name__ == "__main__":
    unittest.main()
