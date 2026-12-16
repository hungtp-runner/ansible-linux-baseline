# Security boundaries

Use a dedicated lab and trusted controller/repository. The planner has no process
or network executor. Live application requires root-capable bootstrap access;
machine IDs, ownership comments and confirmations are guardrails, not authorization
or cryptographic attestation. Untrusted variables, included playbooks and bypassed
guard tasks are outside the supported workflow.

No accounts, credentials, authorized_keys, sudo policy, identity enrollment,
firewall or SSH port changes are implemented. Keep secrets out of manifests/Git.
The profile schema rejects unknown privilege/secret fields. Private-key paths are
not private-key contents, but controller process/log access is still sensitive.
Use verified host keys; do not disable strict checking to make a probe pass.

SSH hardening is disabled by default. Key-only mode can block directory/GSSAPI
and root workflows. The guard requires non-root direct key access and a separate
acknowledgement; full syntax and one declared effective context are checked before
reload. This does not prove all clients/users remain reachable. Keep console
recovery. Only pre-reload validation failures restore the owned snippet; the
overall baseline is not atomic and post-reload rollback is not promised.

File ownership markers prevent accidental adoption, not malicious administrator
changes. There are no durable locks or race-free multi-step guarantees. Symlink
checks and Ansible atomic writes do not make this a sandbox for hostile root users.

Container integration runs only copied allow-listed code in a disposable local
filesystem with no mounts, no published ports, no network and no privileged flag.
It skips services/time/package role tasks and does not affect the host clock or
SSH configuration. The build downloads public packages/dependencies; its pinned
base digest does not pin every package or establish vulnerability-free contents.
The validation image contains generated lab host keys and must not be published
or used as a production VM/template image.

No CIS certification, complete patch management, firewall policy, all-context SSH
audit, live systemd/NTP verification or production suitability is claimed. Review
logs and configuration locally; do not upload real server identities or secrets.
