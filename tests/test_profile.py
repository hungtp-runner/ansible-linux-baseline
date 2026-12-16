import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from baseline.__main__ import main, plan, validate


ROOT = Path(__file__).resolve().parents[1]


def profile():
    return json.loads((ROOT / 'examples/baseline.json').read_text())


class ProfileTests(unittest.TestCase):
    def test_default_plan_is_offline_and_leaves_ssh_alone(self):
        with patch('subprocess.run', side_effect=AssertionError('forbidden')), \
                patch('socket.create_connection', side_effect=AssertionError('forbidden')):
            result = plan(profile())
        self.assertFalse(result['changes_applied'])
        self.assertEqual(result['ssh'], 'unchanged')
        self.assertEqual(len(result['managed_files']), 3)

    def test_ssh_is_an_explicit_extra_owned_file(self):
        result = plan(dict(profile(), ssh_key_only=True))
        self.assertEqual(len(result['managed_files']), 4)
        self.assertIn('Separate confirmation', result['ssh'])

    def test_packages_are_minimal_not_application_stack(self):
        self.assertEqual(plan(profile())['packages'], ['ca-certificates', 'curl', 'logrotate'])

    def test_invalid_host_or_bootstrap_user_is_rejected(self):
        for field, value in [('host', 'localhost'), ('host', '-bad.example.test'), ('host', 'a;cmd.example.test'),
                             ('bootstrap_user', 'root'), ('bootstrap_user', 'bad user'), ('controller_host', 'short')]:
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                validate(dict(profile(), **{field: value}))

    def test_options_require_real_booleans(self):
        for field in ('ssh_key_only', 'verify_time_sync'):
            for value in ('true', 1, None):
                with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                    validate(dict(profile(), **{field: value}))

    def test_resource_policy_is_bounded(self):
        for field, value in [('nofile_soft', 100), ('nofile_hard', True), ('nofile_soft', 1048577),
                             ('journal_max_mib', 4096), ('retention_days', 0), ('retention_days', 91)]:
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                validate(dict(profile(), **{field: value}))

    def test_soft_limit_cannot_exceed_hard_limit(self):
        with self.assertRaises(ValueError):
            validate(dict(profile(), nofile_soft=16384))

    def test_timezone_and_context_address_are_validated(self):
        for field, value in [('timezone', '/etc/passwd'), ('timezone', '../UTC'), ('timezone', 'Missing/Zone'),
                             ('controller_address', '0.0.0.0'), ('controller_address', '224.0.0.1')]:
            with self.subTest(field=field, value=value), self.assertRaises((ValueError, KeyError)):
                validate(dict(profile(), **{field: value}))

    def test_unknown_privilege_and_secret_fields_are_not_accepted(self):
        for field in ('sudo_all', 'password', 'authorized_keys'):
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate(dict(profile(), **{field: 'sensitive'}))

    def test_cli_error_is_sanitized(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'spec.json'; path.write_text(json.dumps(dict(profile(), password='SENSITIVE')))
            with contextlib.redirect_stderr(io.StringIO()) as output:
                self.assertEqual(main(['--spec', str(path)]), 1)
            self.assertNotIn('SENSITIVE', output.getvalue())


if __name__ == '__main__':
    unittest.main()
