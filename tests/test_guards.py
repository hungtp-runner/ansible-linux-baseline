import json
import os
from pathlib import Path
import shutil
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
ANSIBLE = shutil.which('ansible-playbook')


@unittest.skipUnless(ANSIBLE, 'Optional Ansible controller not installed')
class GuardTests(unittest.TestCase):
    def reject(self, variables, extra=()):
        result = subprocess.run([ANSIBLE, '-i', 'tests/guard-inventory.ini', 'playbooks/apply.yml',
                                 '-e', json.dumps(variables), *extra], cwd=ROOT, text=True,
                                capture_output=True, timeout=30, env=dict(os.environ, ANSIBLE_NOCOLOR='1'))
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn('One lab host, apply opt-in', result.stdout)
        self.assertNotIn('TASK [Read host facts', result.stdout)

    def values(self):
        return dict(baseline_allow_apply=True, baseline_confirmation='APPLY-baseline-01.lab.example.com',
                    baseline_expected_machine_id='1' * 32)

    def test_no_implicit_apply(self):
        self.reject({})

    def test_multiple_hosts_refused(self):
        self.reject(self.values())

    def test_check_mode_is_not_live_permission(self):
        self.reject(self.values(), ['--limit', 'baseline-01.lab.example.com', '--check'])

    def test_wrong_confirmation_refused(self):
        values = self.values(); values['baseline_confirmation'] = 'APPLY-other'
        self.reject(values, ['--limit', 'baseline-01.lab.example.com'])

    def test_missing_identity_refused(self):
        values = self.values(); del values['baseline_expected_machine_id']
        self.reject(values, ['--limit', 'baseline-01.lab.example.com'])

    def test_file_only_exception_cannot_be_used_in_apply_entry_point(self):
        values = self.values(); values['baseline_container_test'] = True
        self.reject(values, ['--limit', 'baseline-01.lab.example.com'])


if __name__ == '__main__':
    unittest.main()
