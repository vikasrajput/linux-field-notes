# Linux Memory Management: Field Notes

Notes on available RAM and swap, workload memory use, pressure, and limits. Examples target RHEL, Ubuntu, SUSE, and Azure Linux; tools and cgroup versions vary.

Linux gives processes virtual address spaces backed by RAM, files, or swap as needed. It also uses RAM to cache file data, reclaiming much of that cache when workloads need it.

**Quick distinction:** Low free RAM is not necessarily a problem. Available memory, sustained pressure, and application health give a more useful picture.

> **Applicability — RHEL, Ubuntu, SUSE, Azure Linux:** `/proc` interfaces and the basic memory model are shared. `free`, `vmstat`, `ps`, and `top` are commonly supplied by procps/procps-ng; `swapon` by util-linux. `systemctl` requires systemd. The cgroup files below use cgroup v2; v1 uses different interfaces. Kernel features, permissions, package availability, and container views vary.

## Key Linux memory commands and files

| # | Command or file | What it shows |
|---|---|---|
| 1 | `free -h` | RAM and swap totals and use; `available` estimates RAM available for new work without swapping. |
| 2 | `/proc/meminfo` | Detailed system memory counters, including `MemAvailable`, cache, and swap. |
| 3 | `vmstat 1 5` | Five samples of memory, swap, and system activity; swap-in and swap-out rates appear as `si` and `so`. |
| 4 | `ps -eo user,pid,rss,vsz,comm --sort=-rss` | Process owners and resident/virtual memory sizes, sorted by RSS; sizes are in KiB. |
| 5 | `top` | Live process and memory view; press `M` to sort by resident memory. |
| 6 | `/proc/PID/smaps_rollup` | Aggregated mapping details, including RSS and proportional set size (PSS), where supported. |
| 7 | `swapon --show` | Active swap devices and files, sizes, use, and priorities. |
| 8 | `/proc/pressure/memory` | Memory pressure stall information (PSI), where supported: time tasks stalled waiting for memory. |
| 9 | `systemctl show UNIT -p MainPID -p MemoryCurrent -p MemoryHigh -p MemoryMax -p ControlGroup` | A managed service's main PID, memory use, configured thresholds, and cgroup path. |
| 10 | `/proc/PID/cgroup` and cgroup v2 `memory.current`, `memory.max`, `memory.events` | Locate a workload's cgroup and inspect its memory usage, hard limit, and limit/OOM events. |

Replace `PID` with a current numeric process ID from **Key Linux memory #4**, and `UNIT` with an actual service name, such as `example.service`. Process and cgroup views may be restricted or scoped differently in containers.

## From memory capacity to pressure and limits

### 1. RAM and swap capacity

Usable RAM and swap tell more than the amount marked free. `MemAvailable` estimates how much RAM can be used without swapping, accounting for reclaimable memory; it is an estimate, not a reservation for any one workload.

**Three useful commands/files:**
- `free -h` — compare total, used, available, and swap; see **Key Linux memory #1**.
- `/proc/meminfo` — inspect `MemAvailable`, `Cached`, `SReclaimable`, and `Shmem` alongside other counters; see **Key Linux memory #2**. Do not add these fields blindly, because some overlap.
- `swapon --show` — identify active swap and usage; see **Key Linux memory #7**. An empty listing means no swap is active in the visible system.

Swap usage can persist after pressure has passed, so used swap alone does not establish a current problem. Virtual machines report guest-visible capacity, which can differ from host capacity.

### 2. Process and service memory

Process rankings identify candidates; shared mappings and service ownership add context. Virtual size includes address space that need not be resident; resident size includes shared pages and cannot simply be summed across processes.

**Three useful commands/files:**
- `ps -eo user,pid,rss,vsz,comm --sort=-rss` — rank process RSS and owners; see **Key Linux memory #4**.
- `/proc/PID/smaps_rollup` — compare RSS with PSS, which apportions shared pages among processes; see **Key Linux memory #6**. Reading mapping details can be expensive and may require privileges.
- `systemctl show UNIT -p MainPID -p MemoryCurrent -p ControlGroup` — attribute current cgroup memory to a managed service; see **Key Linux memory #9**.

PSS is useful for comparing processes but is not a complete service charge. Cgroup memory includes more than process RSS, such as charged page cache and some kernel memory; do not expect the figures to match.

### 3. Memory pressure and reclaim

When memory becomes scarce, the kernel reclaims pages and may swap them out. Reclaim and swap activity can slow work, but a single high value or a brief spike is not enough to establish the cause of latency.

**Three useful commands/files:**
- `vmstat 1 5` — observe `si` and `so` over successive samples; see **Key Linux memory #3**. The first row contains averages since boot for rate fields, so use later rows for interval activity.
- `/proc/pressure/memory` — compare PSI `some` and `full` averages or changes in cumulative `total` microseconds; see **Key Linux memory #8**. `some` means at least one task was stalled; `full` means all non-idle tasks in the measured scope were stalled simultaneously.
- `journalctl -k -b` — inspect current-boot kernel messages for out-of-memory (OOM) events where journal access is permitted and the journal retains them; a container may not see host logs.

Correlate sustained PSI or swap activity with latency and application errors. An OOM message is evidence of an event, not by itself proof that the whole host ran out of RAM: a cgroup limit can also trigger an OOM.

### 4. Workload memory limits

A service or container can hit its own limit while the host still has available memory. Check both the workload and its ancestors before changing a limit.

**Three useful commands/files:**
- `systemctl show UNIT -p MainPID -p MemoryCurrent -p MemoryHigh -p MemoryMax -p ControlGroup` — inspect service configuration and accounting; see **Key Linux memory #9**. A configured value is not necessarily the effective ancestor limit.
- `/proc/PID/cgroup` — find the process's cgroup path; see **Key Linux memory #10**. Resolve it against the cgroup v2 mount visible in your environment, typically `/sys/fs/cgroup` on a host.
- The corresponding `memory.current`, `memory.high`, `memory.max`, and `memory.events` — compare usage with thresholds and event counters; see **Key Linux memory #10**. `memory.events` is hierarchical; use `memory.events.local` for local events when available.

`memory.high` throttles and drives reclaim when exceeded; `memory.max` is the hard limit and can lead to cgroup OOM handling if usage cannot be reduced. Parent cgroups may be tighter. Compare event counters over time, and consider swap limits separately via `memory.swap.max`. Use [Processes and IPC](./processes.md) to identify the workload and its service.

## Clarity for Business and Leadership

- **Is there enough memory for growth?** Review [RAM and swap capacity](#1-ram-and-swap-capacity) and [memory pressure](#3-memory-pressure-and-reclaim) across peak periods. Add demand forecasts and service objectives; available memory at one moment is not a forecast.
- **Which services use the memory?** Combine [process and service memory](#2-process-and-service-memory) with service ownership and usage trends. RSS and cgroup totals measure different things and should not be added together.
- **Is memory affecting availability or response time?** Correlate sustained [pressure and OOM events](#3-memory-pressure-and-reclaim) with application latency and errors; check [workload limits](#4-workload-memory-limits) even when host RAM is available. Additional capacity or limit changes need a separate cost and risk assessment.

## Automation and references

- **History:** available memory, swap activity, PSI, and cgroup usage and events in a metrics agent. A snapshot cannot show whether pressure is sustained.
- **Attribution and alerts:** service or container memory alongside application latency and OOM events; sustained pressure or impact is more useful than low free RAM alone. Trends and forecast demand help assess headroom and the case for additional capacity.
- **Persistent limits:** systemd resource controls or container/orchestrator settings, sized against observed workload behavior. Review parent limits before changing them.

**Key references:** `man free`, `man vmstat`, `man proc_meminfo`, `man proc_pid_smaps`, `man swapon`, `man systemd.resource-control`; kernel documentation for [PSI](https://docs.kernel.org/accounting/psi.html) and [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html).

Related topics: [Linux System Map](../Linux%20System%20Map.md).
