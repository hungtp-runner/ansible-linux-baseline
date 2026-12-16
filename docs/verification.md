# Verification evidence

## Local results — 2026-12-16

- 16 tests passed with Python 3.12.3 / Ansible Core 2.21.7 on the controller.
- The same 16 tests passed with Python 3.14.4 inside the Ubuntu 26.04 image.
- Offline plan in normal and check mode: `changed=0`, `failed=0` in both runs.
- Plan and apply playbooks passed Ansible syntax checks.
- Real-role container integration: `ok=124 changed=15 failed=0 rescued=4`.
  The four expected rescues exercise SSH conflict refusal and rollback; the
  second application explicitly asserts unchanged managed-file results.

These are local results, not a claim of a passing remote CI run or a live VM
deployment. Disposable test containers were automatically removed after exit.

## Reproduce

Run the README's Python, Ansible plan and disposable Docker commands. Optional
Ansible must be on PATH for the negative guard tests; otherwise they explicitly
skip. Python profile checks do not require Ansible.

The container test uses the real templates/role to create files, apply again and
assert unchanged template results. It uses native `sshd` syntax/effective-policy
and `logrotate --debug` checks. Journal fields are parsed as configuration only.
An earlier SSH drop-in is deliberately injected to override password policy;
the test checks refusal and exact restoration of a previous owned snippet, then
checks removal of a first-install candidate when no previous snippet existed.
Expected rescued failures are part of this rollback test, not hidden passes.

## Evidence boundaries

The container has Ubuntu 26.04/Python 3.14 with a pinned Core 2.21.7 controller.
Its base image digest is fixed; packages downloaded at build time are not locked
to immutable repository snapshots. This is a disposable validation image only.

Service management, NTP audit, timezone setting, role package installation, actual
SSH login/reload and effective session limits are not exercised by the container.
They require a dedicated VM and should not be inferred from file idempotence.
The container exposes no SSH port and runs no SSH daemon or systemd manager.
No company server or host OS configuration is modified for these checks.

GitHub Actions repeats the offline/container sequence. The presence of CI config
is not proof that a particular remote run has passed.
