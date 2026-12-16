import argparse
import ipaddress
import json
from pathlib import Path
import re
import sys
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


class BaselineError(ValueError):
    pass


PACKAGES = ['ca-certificates', 'curl', 'logrotate']


def validate(spec):
    keys = {'host', 'bootstrap_user', 'controller_host', 'controller_address', 'timezone', 'ssh_key_only',
            'verify_time_sync', 'nofile_soft', 'nofile_hard', 'journal_max_mib', 'retention_days'}
    if not isinstance(spec, dict) or set(spec) != keys:
        raise BaselineError('Missing or unsupported baseline fields')
    host = spec['host']
    if (not isinstance(host, str) or len(host) > 253 or '.' not in host or
            any(not re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?', label) for label in host.split('.'))):
        raise BaselineError('Require a lowercase FQDN')
    user = spec['bootstrap_user']
    if not isinstance(user, str) or not re.fullmatch(r'[a-z][a-z0-9-]{0,31}', user) or user == 'root':
        raise BaselineError('Use a non-root bootstrap identity')
    controller = spec['controller_host']
    if (not isinstance(controller, str) or len(controller) > 253 or '.' not in controller or
            any(not re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?', label) for label in controller.split('.'))):
        raise BaselineError('Require a known controller DNS context')
    if not isinstance(spec['controller_address'], str):
        raise BaselineError('Invalid client context address')
    address = ipaddress.IPv4Address(spec['controller_address'])
    if address.is_unspecified or address.is_multicast:
        raise BaselineError('Unusable client context address')
    for field in ('ssh_key_only', 'verify_time_sync'):
        if type(spec[field]) is not bool:
            raise BaselineError('Options must be actual booleans')
    for field, lower, upper in [('nofile_soft', 1024, 1048576), ('nofile_hard', 1024, 1048576),
                                ('journal_max_mib', 32, 1024), ('retention_days', 1, 90)]:
        if type(spec[field]) is not int or not lower <= spec[field] <= upper:
            raise BaselineError('Resource policy outside supported bounds')
    if spec['nofile_soft'] > spec['nofile_hard']:
        raise BaselineError('Soft limit exceeds hard limit')
    timezone = spec['timezone']
    if (not isinstance(timezone, str) or not re.fullmatch(r'[A-Za-z0-9_+/-]+', timezone)
            or '..' in timezone or timezone.startswith('/')):
        raise BaselineError('Invalid timezone')
    ZoneInfo(timezone)
    return spec


def plan(spec):
    validate(spec)
    return {'mode': 'offline', 'changes_applied': False, 'profile': 'ubuntu-26.04',
            'host': spec['host'], 'packages': PACKAGES,
            'managed_files': ['/etc/systemd/journald.conf.d/90-portfolio.conf',
                              '/etc/security/limits.d/90-portfolio.conf',
                              '/etc/logrotate.d/portfolio-baseline'] +
                             (['/etc/ssh/sshd_config.d/00-portfolio-baseline.conf'] if spec['ssh_key_only'] else []),
            'timezone': spec['timezone'], 'time_sync': 'audit-existing-provider' if spec['verify_time_sync'] else 'not-checked',
            'ssh': 'Separate confirmation and fresh key-only probe required' if spec['ssh_key_only'] else 'unchanged',
            'boundaries': ['No users, sudo rules, hostname, firewall, DNS or directory enrollment changes',
                           'Packages are present, not a blanket OS/security upgrade',
                           'Containers verify files only; systemd/time/real SSH still need a VM lab']}


def main(argv=None):
    parser = argparse.ArgumentParser(description='Offline Ubuntu baseline plan, not a live executor')
    parser.add_argument('--spec', required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        print(json.dumps(plan(json.loads(args.spec.read_text())), indent=2))
        return 0
    except (BaselineError, OSError, ValueError, TypeError, KeyError, ZoneInfoNotFoundError):
        print('Baseline plan failed: validate the profile; no changes applied.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
