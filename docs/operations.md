# Application and SSH safety

## Before apply

Use a disposable Ubuntu 26.04 VM with Python, trusted non-root bootstrap SSH and
working sudo. Obtain machine ID/FQDN from a trusted console and verify inventory
mapping. Keep console access and a known-good OS/config backup. The apply guard
checks the selected host, explicit confirmation, machine ID, FQDN and OS before
configuration changes; these are operator safeguards, not identity attestation.

NTP must already be synchronized when `verify_time_sync=true`. Failure stops the
role before package/config changes. Fix DNS/time/provider issues independently;
this project does not replace timesyncd/chrony or change time sources. A timezone
change affects display/scheduling expectations, not the UTC clock itself.

The role uses fixed portfolio-owned filenames and refuses nonregular/symlink
targets or existing files without its ownership marker. Review collisions
manually. This is not a signed ownership mechanism or a distributed lock; use one
operator and do not edit configuration concurrently.

Packages use `state=present`, cached repository metadata and a bounded apt lock
wait. Repository contents and dependency resolution are not bit-for-bit locked.
Package presence does not establish security patch currency; OS updates need a
separately reviewed maintenance policy.

## SSH is opt-in and limited to direct-key access

Start with `ssh_key_only=false`. To enable it in a reviewed local profile:

- Verify the existing bootstrap account has working key and sudo access.
- Populate `controller_address` and `controller_host` with the source address
  and client DNS context the server actually sees, including NAT effects.
- Confirm all other affected users/authentication methods and inspect Match blocks.
- Supply `baseline_ssh_confirmation=KEYONLY-FQDN` and
  `ansible_ssh_private_key_file=/absolute/path/to/private/key` through trusted
  inventory/variables; never store a private key in Git.

Before changing files, a new controller-side SSH connection explicitly uses
BatchMode, IdentitiesOnly, no password/keyboard-interactive fallback, strict host
key checking and no shared control connection. It must return the expected user.
The helper ignores SSH config via `-F /dev/null`; it supports direct SSH only,
not jump hosts, custom config-based known_hosts paths or agent-only credentials.
Verify the target key in the controller user's default known_hosts out of band.

The snippet disables password, keyboard-interactive, GSSAPI, hostbased and root
login and requires publickey authentication. This can break a directory/GSSAPI
workflow; do not opt it in without explicit integration review. It does not
create an account, distribute keys, change ports or grant sudo.

Validation sequence:

1. Preserve the previous owned SSH snippet, if any.
2. Validate candidate syntax before atomic placement.
3. Run `sshd -t` against the full include hierarchy.
4. Run `sshd -T -C` for the declared bootstrap/controller context and assert the
   effective key-only settings, rather than trusting filename ordering alone.
5. On validation failure, restore the exact predecessor or remove only the newly
   created snippet, and fail without reloading SSH.
6. Only after successful checks, reload the SSH service if the snippet changed.
7. Run another independent strict key-only login probe.

The context check is not an audit of every Match/user/source/listen-address
combination. A wrong declared client context can miss other policy. Inspect and
test affected contexts on a VM before production adoption. Existing sessions,
socket activation, custom unit names and service overrides need separate checks.

If reload or the post-reload connection fails, use the console to inspect state
and restore the reviewed config. The role does not attempt speculative recovery
over a failed connection. Earlier package/log/time changes are not rolled back.
Do not bypass guard tasks using tags or task-start options.

## Logging and limits

Journald settings are bounded retention intentions, not proof of persistence or
disk quotas. Verify actual journal storage/service health/disk behavior on a VM.
Existing drop-ins may influence effective settings. Restarting journald after a
changed drop-in is an explicit side effect of apply.

The logrotate policy covers only `/var/log/portfolio-baseline/*.log`. No producer
is installed. Application services must support reopening rotated files or have a
separately reviewed integration. There is no copytruncate workaround, scheduled
rotation proof or production app log migration here. `rotate` counts archives;
it does not guarantee an exact elapsed-day retention window.

PAM nofile entries affect qualifying new login sessions for the named bootstrap
user. They do not configure systemd service limits, prove kernel compatibility
or update already open sessions. Check effective limits after a fresh VM login.

## References

- [Ubuntu OpenSSH server guide](https://ubuntu.com/server/docs/service-openssh/): include precedence and configuration practices.
- [Ansible template validation](https://docs.ansible.com/projects/ansible/latest/collections/ansible/builtin/template_module.html): candidate validation and atomic file placement.
