# Source practices, boundaries and reuse

The author's original Ansible base workflows manage server packages, SSH users,
limits, time and application services. This is a new reduced implementation of
the reusable OS baseline idea, not a complete sanitized copy of those stacks.
Company files, accounts, domains, key distribution and history remain separate.

Deliberately omitted: fixed GIDs, shared deploy accounts, broad NOPASSWD sudo,
application/development package bundles, Ruby/Rails/MySQL/NGINX provisioning,
unbounded latest upgrades and blanket `sysctl --system` execution. No user deletion,
key replacement or sudo-provider switch is hidden in the baseline.

The independent `server_baseline` role is called by a guarded apply entry point.
The same templates run in the disposable integration test, with services/time
and package tasks explicitly skipped there. Defaults do not authorize a live
server; `playbooks/plan.yml` is the offline entry point. Use the validated profile
through the documented wrapper, not an unvalidated arbitrary role invocation.

This repository does not require the sibling Proxmox or FreeIPA projects.
Golden templates may include some baseline ideas, but this role neither resets
machine identity nor seals images. VM lifecycle owns API provisioning; FreeIPA
owns a separately guarded identity workflow. Directory/GSSAPI users need an
explicit review before enabling the baseline's optional key-only SSH policy.

Future work needing new evidence includes a systemd-capable VM test, real SSH
pre/post-reload probes, live NTP and login limits, application log reopen hooks,
image/package security scanning and broader OS profiles. Those are not counted
as implemented/verified production features merely because container tests pass.
