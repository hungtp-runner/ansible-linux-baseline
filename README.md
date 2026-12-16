# Ansible Linux Baseline

A standalone Ubuntu 26.04 configuration-management portfolio: minimal packages,
bounded journal/log retention, scoped PAM file limits, timezone management and
an explicitly opted-in SSH key-only policy. It does not require Proxmox, FreeIPA
or another portfolio repository. No company inventory, keys or policy history
is copied into this project.

## Scope

| Area | Behavior | Boundary |
| --- | --- | --- |
| Packages | Ensure ca-certificates, curl and logrotate are present | No blanket upgrade or application stack |
| Time | Audit existing NTP sync and set requested timezone | No NTP-provider/source switch or clock adjustment |
| Logging | Owned journald and dedicated logrotate drop-ins | Not application reopen integration or measured disk usage |
| Limits | Named bootstrap user's PAM nofile limits | Not systemd service limits or a new-login measurement |
| SSH | Optional key-only snippet, syntax/effective checks and guarded reload | Off by default; fresh direct-key probes required |

No user/group creation, password changes, key distribution, NOPASSWD sudo,
hostname changes, firewall, DNS, application runtime or directory enrollment is
implemented. This is a reviewed lab baseline, **not CIS compliance**.

## Offline quick start

Python 3.10+ and the system timezone database run the dependency-free planner:

```bash
python3 -m baseline --spec examples/baseline.json
python3 -m unittest discover -s tests -v
```

The planner reports `changes_applied=false`. Example identities/IPs are synthetic.
SSH remains unchanged unless `ssh_key_only` is explicitly enabled in the profile.

For the optional controller, use Python 3.12+ and pinned Ansible Core 2.21.7:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-ansible.txt
.venv/bin/ansible-playbook playbooks/plan.yml
.venv/bin/ansible-playbook playbooks/plan.yml --check
PATH="$PWD/.venv/bin:$PATH" .venv/bin/python -m unittest discover -s tests -v
```

## Disposable container verification

The local test copies only allow-listed code/fixtures into an Ubuntu 26.04 image.
It does not mount host configuration, repository secrets or the Docker socket.
Build needs public Ubuntu/Python repositories; runtime has no network or ports.

```bash
docker --host unix:///var/run/docker.sock build --label portfolio.project=ansible-linux-baseline \
  -t portfolio-linux-baseline:ubuntu2604 -f tests/Dockerfile .
docker --host unix:///var/run/docker.sock run --rm --network none --cap-drop ALL \
  --security-opt no-new-privileges --env BASELINE_CONTAINER_TEST=1 \
  --label portfolio.project=ansible-linux-baseline portfolio-linux-baseline:ubuntu2604
```

This runs the real role against the disposable container filesystem, validates
SSH/logrotate with native parsers, checks second-run managed-file idempotence and
tests effective-SSH-policy conflict rollback. It does **not** run systemd, time
management, real SSH login or package-management role tasks; packages are supplied
by the test image. Container tests are not proof of live VM baseline behavior.
The container is removed on exit; the test image/build cache remains local.

## Explicit server application

Read [application and SSH safety](docs/operations.md) first. Copy the profile and
inventory into ignored local/, verify the host identity/key and keep console
recovery available. Apply is disabled by default and requires one selected host,
non-root bootstrap access, machine ID and exact confirmation:

```bash
.venv/bin/ansible-playbook -i local/hosts.ini playbooks/apply.yml \
  --limit baseline-01.lab.example.com \
  -e baseline_spec_file=/absolute/path/to/local/baseline.json \
  -e baseline_allow_apply=true \
  -e baseline_confirmation=APPLY-baseline-01.lab.example.com \
  -e baseline_expected_machine_id=REPLACE_WITH_TRUSTED_32_HEX_ID
```

Apply refuses check mode; use the offline plan and disposable tests to review
intent, then a dedicated VM for runtime verification. When SSH key-only is opted
in, also supply `KEYONLY-FQDN` confirmation and an absolute bootstrap private-key
path. Fresh strict SSH probes run before policy changes and after reload.

The reusable role does not form a transaction across the OS. On SSH candidate
validation failure, only its own snippet is restored/removed before any SSH
reload. Other baseline changes may already have happened. Failures after a
reload require console/operator recovery, not a promised automatic rollback.

See [verification evidence](docs/verification.md), [security boundaries](SECURITY.md)
and [source/scope decisions](docs/design.md). No real server or company system
was modified during portfolio verification.

## Author

Tran Phu Hung · [hungtp-runner](https://github.com/hungtp-runner)
