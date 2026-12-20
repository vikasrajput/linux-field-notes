---
title: "Linux Security and Isolation: Field Notes"
---

# Linux Security and Isolation: Field Notes

An orientation to the layers that shape Linux access: identities and groups, process credentials, file permissions, privilege, security policy, and isolation. Examples target RHEL, Ubuntu, SUSE, and Azure Linux; identity providers and enabled frameworks vary.

**Core model:** A process makes the request. Linux evaluates its credentials against the resource and the active policy layers. An account name or file mode is only one part of that picture.

> **Scope:** This page introduces the security model and useful inspection points. Account provisioning and authentication methods belong in [Identity and Access Management](../domains/identity.md); network controls are covered in [Networking](./networking.md).

## Security layers at a glance

| Layer | What it answers | Useful starting point |
|---|---|---|
| Identity and groups | Which user and group IDs identify an account? | `getent passwd`, `getent group`, `id USER` |
| Authentication and delegation | How can an identity log in or receive elevated access? | Identity-provider/PAM and SSH policy; `sudo -l` for the current user's sudo rules |
| Process credentials | What IDs, groups, and capabilities does a running process actually have? | `/proc/PID/status` |
| Discretionary access control (DAC) | How do ownership and mode bits apply to a filesystem object? | `namei -l PATH`, `stat`, `getfacl -p PATH` |
| Capabilities | Which privileged kernel operations are available without full UID-0 privilege? | `/proc/PID/status`, `getcap FILE` |
| Mandatory access control (MAC) | Does SELinux or AppArmor impose additional policy? | `getenforce`, `ls -Z PATH`, `aa-status` |
| Isolation | Which namespaces, syscall filters, and service/container restrictions shape the process view? | `lsns -p PID`, `/proc/PID/uid_map`, service/runtime configuration |

Tools are optional and visibility depends on permissions, packages, namespaces, and the active distribution configuration. `getfacl` may require the `acl` package, `getcap` libcap, and SELinux/AppArmor commands are relevant only where those frameworks are present.

## 1. Identity: users and groups

An account name is resolved to numeric IDs. The kernel uses UIDs and GIDs for ownership and process credentials; names are labels supplied by local files or configured directory services.

| Identity | Security significance |
|---|---|
| **Root (UID 0)** | UID 0 in the host's initial user namespace is the root identity, regardless of account name. Capabilities and security policy can still constrain it. Review root access and whether services or automation run as UID 0. |
| **Human / operator** | Check authentication source, login intent, supplementary groups, delegated administration, and lifecycle owner. A human account is not necessarily interactive or privileged. |
| **Service / system** | Identify which workload uses it, what files and groups it can access, whether it is shared, and whether it can log in. A `nologin` shell alone is not a complete control. |
| **Directory-managed** | Review the authoritative source and consistency of numeric IDs and group membership across hosts. NSS enumeration may not list every remote identity. |
| **Fallback / container-mapped** | Determine the actual UID/GID and any mapping to host IDs. A container's UID 0 is not automatically host UID 0. |

These categories can overlap. A service identity may be directory-managed; a container identity may map to a host service account.

**Groups are authorization sets.** An account has a primary GID and can have supplementary groups. Those groups may grant access to files, devices, or administrative tools. Local `/etc/group` membership is not necessarily the complete view when NSS or directory services provide identities. A process receives its group list when credentials are established; changing membership does not automatically update already-running processes or sessions, so revoked access can persist in existing processes until they exit or restart.

Useful checks:

- `getent passwd` and `getent group` — enumerate records exposed by NSS where the provider supports enumeration.
- `getent passwd USER` and `getent group GROUP` — resolve a known account or group.
- `id USER` — show a user's UID, primary GID, and resolved supplementary groups.

UID allocation ranges for system accounts vary. Do not infer an account's purpose from a UID threshold, name, shell, or home directory alone.

## 2. Authentication and delegated access

Authentication establishes or verifies an identity; authorization decides what that identity may do. A passwd record does not establish whether login is permitted: PAM, SSH policy, local account state, keys, and directory-provider rules can all matter.

`sudo -l` reports the current user's permitted sudo commands where sudo is installed and policy allows the query. Sudo rules are only one delegation mechanism; services can also gain privilege through UID 0, set-user-ID programs, or capabilities. See [Identity and Access Management](../domains/identity.md) for account and authentication administration.

## 3. Runtime credentials: what the process presents

A process can have real, effective, saved, and filesystem UIDs/GIDs, plus supplementary groups. These may differ from the account that started it because of service configuration, privilege transitions, or namespaces.

In `/proc/PID/status`:

- `Uid` and `Gid` list real, effective, saved, and filesystem IDs, in that order.
- `Groups` lists supplementary group IDs.
- `CapInh`, `CapPrm`, `CapEff`, `CapBnd`, and `CapAmb` describe capability sets.
- `NoNewPrivs` and `Seccomp` indicate selected restrictions on gaining privilege and system calls.

Field availability depends on the running kernel; older kernels may not expose newer fields such as `CapAmb` or `NoNewPrivs`.

This is the process-level view used to understand how an operation is evaluated. For process and service ownership, see [Processes and IPC](./processes.md).

## 4. Filesystem access: DAC and ACLs

Traditional discretionary access control compares the process's filesystem IDs and groups with an object's owner, group, and read/write/execute bits. Directory execute permission means search/traverse. POSIX ACLs add named-user and named-group entries; the ACL mask can limit their effective permissions.

- `namei -l PATH` — display permissions and ownership along a path.
- `stat -c '%A %a %U:%G %n' PATH` — show mode and ownership for the final object.
- `getfacl -p PATH` — inspect ACL entries and masks where supported.

Set-user-ID, set-group-ID, and sticky bits change how some operations behave; `umask` and default ACLs affect newly created objects. DAC also applies to device nodes and filesystem-backed Unix sockets, with operation-specific behavior. See [Storage and I/O](./storage.md) for filesystem and mount context, [Devices and Drivers](./devices.md) for device nodes, and [Processes and IPC](./processes.md) for sockets and IPC.

## 5. Privilege: root, sudo, and capabilities

UID 0 and Linux capabilities are related but distinct. Capabilities divide certain privileged operations into smaller grants; a process can receive capabilities at runtime, while a file can carry capability metadata. The effective set—not merely a username or configured intention—is relevant to a running process.

- `getcap FILE` — inspect capabilities attached to a selected file.
- `/proc/PID/status` — inspect the running process's capability sets.
- `systemctl show UNIT -p User -p Group -p NoNewPrivileges -p CapabilityBoundingSet` — inspect selected identity and privilege settings for a systemd unit.

An unset `User=` on a system service commonly means it runs as root; verify the unit type and effective configuration. An empty or limited capability set may be intentional.

## 6. Mandatory policy: SELinux and AppArmor

MAC systems apply policy beyond owner/group/mode. SELinux commonly evaluates process domains and resource labels; AppArmor applies profiles to programs and their permitted resources. They use different policy models and are not enabled identically across distributions.

- `getenforce` — report SELinux mode where available.
- `ls -Z PATH` — show SELinux labels where labeling is active.
- `aa-status` — show AppArmor profile status where AppArmor is active.

These tools identify the framework and visible policy context; detailed policy administration belongs to distribution-specific guidance.

## 7. Isolation: namespaces, seccomp, and service boundaries

Namespaces provide separate views of resources such as user IDs, process IDs, mounts, and networking. Seccomp restricts system calls. systemd and container runtimes can combine these controls with capabilities, MAC policy, and filesystem restrictions. No one setting establishes the complete isolation boundary.

- `lsns -p PID` — show namespaces associated with a process.
- `/proc/PID/uid_map` and `/proc/PID/gid_map` — show user/group ID mappings for a process in a user namespace.
- `systemctl show UNIT -p PrivateTmp -p ProtectSystem -p ProtectHome -p NoNewPrivileges -p SystemCallFilter` — inspect selected systemd restrictions.
- `systemd-analyze security UNIT` — summarize selected systemd sandbox settings using a heuristic, not a complete security assessment.

For containers, consider both the identity and restrictions visible inside the container and the host-side process/runtime configuration.

## How the layers combine

For a process to access a file, its runtime identity and groups are evaluated against file ownership, mode bits, and ACLs. Capabilities may affect particular privileged operations; SELinux or AppArmor may impose additional policy; namespaces and mounts determine which process and filesystem views exist. Network access has its own path through network namespaces and firewall/platform controls.

These are **host-level** controls. Applications may make separate authorization decisions based on application accounts, roles, or tokens; passing Linux access checks does not grant application-level permission, and application permission does not override an operating-system denial. For audit trails and attribution, see [Observability and Operations](../domains/observability.md).

## References and related topics

For deeper detail: `man passwd`, `man group`, `man nsswitch.conf`, `man id`, `man getent`, `man proc_pid_status`, `man getfacl`, `man capabilities`, `man getcap`, `man lsns`, `man systemd.exec`; kernel documentation for [namespaces](https://docs.kernel.org/admin-guide/namespaces/index.html), [seccomp](https://docs.kernel.org/userspace-api/seccomp_filter.html), and [Linux Security Modules](https://docs.kernel.org/admin-guide/LSM/index.html).

Related topics: [Identity and Access Management](../domains/identity.md), [Processes and IPC](./processes.md), [Devices and Drivers](./devices.md), [Networking](./networking.md), [Storage and I/O](./storage.md), [Observability and Operations](../domains/observability.md), [Linux System Map](../Linux-System-Map.md).
