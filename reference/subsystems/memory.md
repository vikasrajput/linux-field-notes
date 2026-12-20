---
title: "Linux Memory Management: Field Notes"
---

# Linux Memory Management: Field Notes

An orientation to physical memory, process mappings, reclaim, swap, pressure, and workload limits. Examples target RHEL, Ubuntu, SUSE, and Azure Linux; kernel and cgroup versions vary.

**Core model:** Linux memory is used by processes and for caches. Low free memory alone is not a measure of shortage: available memory, active reclaim, workload pressure, and configured limits describe different layers.

> **Scope:** `/proc` interfaces are shared across distributions. `free`, `vmstat`, and `ps` are commonly supplied by procps/procps-ng; `swapon` by util-linux. Cgroup examples use v2 unless noted; container views may be scoped.

## Memory layers at a glance

| Layer | What it describes | Useful starting point |
|---|---|---|
| Host capacity | RAM and swap visible to the kernel | `free -h`, `/proc/meminfo`, `swapon --show` |
| Process mappings | Virtual address space and resident/shared pages | `ps`, `/proc/PID/smaps_rollup` |
| Reclaim and swap | Page reclamation and swap activity over time | `vmstat 1 5` |
| Pressure | Time tasks are stalled because of memory contention | `/proc/pressure/memory` |
| Workload limits | Cgroup usage, thresholds, and events | `memory.current`, `memory.high`, `memory.max`, `memory.events` |

## 1. Host capacity and cache

`free -h` gives a compact RAM and swap view; `MemAvailable` estimates memory available for new work without swapping. `/proc/meminfo` exposes the underlying counters, including cache and reclaimable memory. Some fields overlap, so they should not be added as independent pools.

`swapon --show` lists active swap devices and files. Swap use can remain after a past pressure period; the amount in use alone does not establish current performance impact. A VM reports guest-visible memory, not necessarily the host's physical capacity.

## 2. Process memory

`ps -eo user,pid,rss,vsz,comm --sort=-rss` ranks processes by resident set size. RSS is resident memory mapped by a process and may include shared pages; VSZ is virtual address space and does not imply equivalent RAM use.

`/proc/PID/smaps_rollup` provides aggregated mapping data, including proportional set size (PSS), which apportions shared pages. Process RSS and cgroup memory are different accounting views; cgroup memory can also include charged page cache and some kernel memory.

## 3. Reclaim, swap, and pressure

When workloads need memory, Linux can reclaim file-backed cache and swap eligible pages. `vmstat 1 5` samples swap-in (`si`) and swap-out (`so`) activity; the first line includes averages since boot, so later lines represent the requested intervals.

`/proc/pressure/memory` reports PSI stall information where supported. `some` means at least one task was stalled; `full` means all non-idle tasks in the measured scope were stalled simultaneously. Pressure and latency are distinct measures and are best read over time.

## 4. Workload limits

A service or container can reach its own memory ceiling while the host still has available RAM. For a systemd service, `systemctl show UNIT -p MemoryCurrent -p MemoryHigh -p MemoryMax -p ControlGroup` shows selected accounting and configuration.

In cgroup v2, `memory.current` is current usage, `memory.high` is a reclaim/throttling threshold, `memory.max` is the hard limit, and `memory.events` records limit-related events. Hitting a cgroup's memory limit can trigger OOM handling for that workload even when the host still has available RAM; `memory.events` helps show whether a cgroup limit is involved. Parent cgroups can impose tighter limits. Cgroup v1 uses different controller files.

## References and related topics

For deeper detail: `man free`, `man vmstat`, `man proc_meminfo`, `man proc_pid_smaps`, `man swapon`, `man systemd.resource-control`; kernel documentation for [PSI](https://docs.kernel.org/accounting/psi.html) and [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html).

Related topics: [CPU and scheduling](./cpu.md), [Processes and IPC](./processes.md), [Storage and I/O](./storage.md), [Linux System Map](../Linux-System-Map.md).
