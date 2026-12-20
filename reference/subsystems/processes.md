---
title: "Linux Processes and IPC: Field Notes"
---

# Linux Processes and IPC: Field Notes

An orientation to how programs run as processes and threads, carry credentials, communicate, and are grouped under resource controls. Examples target RHEL, Ubuntu, SUSE, and Azure Linux; tools and namespace visibility vary.

**Core model:** A process is a running program with an address space and resources. Threads are independently scheduled execution paths that share many process resources. Services and containers commonly group related processes into a cgroup and namespaces.

> **Scope:** `ps`, `pgrep`, and `top` are commonly supplied by procps/procps-ng; `ss` by iproute2/iproute; `ipcs` by util-linux. `pidstat` needs `sysstat`; `systemctl` and cgroup examples assume systemd and cgroup v2 where noted.

## Process layers at a glance

| Layer | What it describes | Useful starting point |
|---|---|---|
| Process tree | Ownership, parentage, state, elapsed time | `ps -eo user,pid,ppid,nlwp,stat,etime,comm --forest` |
| Threads and execution | Per-thread IDs and state within a process | `ps -L -p PID -o pid,tid,stat,pcpu,comm` |
| Credentials and limits | IDs, groups, signals, and per-process limits | `/proc/PID/status`, `/proc/PID/limits` |
| IPC | Pipes, sockets, shared memory, and queues | `/proc/PID/fd/`, `ss -xap`, `ipcs -a` |
| Service and workload scope | Service ownership and cgroup resource boundaries | `systemctl show UNIT -p MainPID -p ControlGroup -p TasksCurrent -p TasksMax` |

## 1. Process, thread, and lifecycle

`ps -eo user,pid,ppid,nlwp,stat,etime,comm --forest` gives a process-tree snapshot. A process can create children, replace its program, and exit; its parent normally collects its exit status. A thread is scheduled independently but shares many resources with other threads in its process.

Common task states include runnable/running (`R`), interruptible sleep (`S`), uninterruptible sleep (`D`), stopped (`T`), and zombie (`Z`). A zombie has exited; its process entry remains until the parent collects the exit status. State is a point-in-time property, not a measure of application progress.

## 2. Runtime identity and limits

`/proc/PID/status` includes UID/GID values, supplementary groups, thread count, signal masks, capabilities, and other process fields. These runtime credentials can differ from the account name or shell that launched the process. See [Security and Isolation](./security.md) for how identity and policy affect access.

`/proc/PID/limits` reports per-process soft and hard limits such as open files. Services may also have cgroup limits. `systemctl show UNIT -p MainPID -p ControlGroup -p TasksCurrent -p TasksMax` connects a systemd unit to its main process and task scope. On cgroup v2, `pids.current`, `pids.max`, and `pids.events` describe task counts and limit events; the pids controller counts threads as tasks. A service can therefore hit its task limit with relatively few processes but many threads, preventing it from creating new workers even when the host has capacity.

## 3. Inter-process communication

Processes exchange data through several mechanisms; no single listing covers them all.

- `/proc/PID/fd/` shows open descriptors, including pipes and sockets.
- `ss -xap` shows Unix-domain sockets and process information where permitted.
- `ipcs -a` lists System V shared-memory segments, message queues, and semaphores in the visible IPC namespace.

`ipcs` does not list POSIX IPC objects. Named POSIX shared memory is commonly exposed under `/dev/shm`; POSIX message queues under `/dev/mqueue` when that filesystem is mounted. IPC visibility depends on namespaces and permissions.

## 4. Service boundaries

A process tree does not necessarily match a service boundary. systemd units, container runtimes, and orchestrators group and supervise workloads; cgroups account and limit resources, while namespaces provide separate views of selected resources. A service may have worker processes and threads beyond its main PID.

For scheduling, continue to [CPU and scheduling](./cpu.md); for resident memory and cgroup memory, see [Memory management](./memory.md). Process and service views are complementary, not interchangeable.

## References and related topics

For deeper detail: `man ps`, `man pgrep`, `man proc_pid_status`, `man proc_pid_limits`, `man 7 signal`, `man 2 wait`, `man 7 pipe`, `man 7 unix`, `man ipcs`, `man systemd.resource-control`; kernel documentation for [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html).

Related topics: [CPU and scheduling](./cpu.md), [Memory management](./memory.md), [Security and Isolation](./security.md), [Networking](./networking.md), [Boot and Services](../domains/boot.md), [Linux System Map](../Linux-System-Map.md).
