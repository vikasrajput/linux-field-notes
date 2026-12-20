---
title: "Linux CPU and Scheduling: Field Notes"
---

# Linux CPU and Scheduling: Field Notes

An orientation to CPU capacity, scheduling, workload use, and limits. Examples target RHEL, Ubuntu, SUSE, and Azure Linux; tools and cgroup versions vary.

**Core model:** CPUs provide execution time to runnable threads. The scheduler places threads on available CPUs; affinity and workload limits constrain where or how long they can run. Utilization, runnable demand, and waiting are related but distinct views.

> **Scope:** A VM reports guest-visible virtual CPUs, not the physical host's complete topology. `mpstat` and `pidstat` are provided by `sysstat`; `perf` availability and permissions vary. Cgroup v1 and v2 expose different controller files.

## CPU layers at a glance

| Layer | What it describes | Useful starting point |
|---|---|---|
| Capacity and topology | CPUs visible to the host or workload | `lscpu`, `nproc` |
| Scheduling and activity | Per-CPU time, runnable work, and load | `mpstat -P ALL 1`, `vmstat 1 5` |
| Workload attribution | CPU use by process and thread | `pidstat -u -t 1` |
| Placement and limits | Affinity, quota, and cgroup throttling | `taskset -pc PID`, `cpu.max`, `cpu.stat` |
| Code-level measurement | Counters and sampled call paths | `perf stat`, `perf record`, `perf report` |

## 1. Capacity and topology

`lscpu -e=CPU,CORE,SOCKET,NODE,ONLINE` shows guest-visible CPU topology and online state. `nproc` reports processing units available to the calling process; affinity or container limits can affect that view. In a virtual machine, neither command reveals the hypervisor's full physical CPU placement.

Capacity has several meanings: online logical CPUs, physical cores as presented to the guest, and CPU time permitted to a workload. A quota can restrict CPU time without taking CPUs offline.

## 2. Scheduling and activity

The scheduler runs runnable threads on eligible CPUs. Load average summarizes runnable and uninterruptible tasks over time; it is not CPU utilization. CPU-time modes also need context: `iowait` is idle time while I/O is outstanding, while `steal` represents time not provided to a virtual CPU by the hypervisor.

`mpstat -P ALL 1` samples per-CPU time by mode. `vmstat 1 5` shows runnable and blocked tasks alongside CPU activity; its first row includes averages since boot, so later rows are the interval samples. `/proc/stat` provides cumulative CPU counters for systems that collect their own intervals.

## 3. Workload attribution

Host utilization does not show which application or thread is consuming execution time. `pidstat -u -t 1` samples process and thread CPU use. `ps -eo pid,psr,stat,ni,pcpu,comm --sort=-pcpu` provides a process snapshot; `%CPU` in this view is a lifetime average, not an interval measurement.

Thread-level data matters because a multithreaded process may have one saturated thread while the rest are idle. Map process IDs to services or containers before assigning workload ownership.

## 4. Placement and workload limits

Affinity restricts the CPUs on which a process may run; it does not reserve those CPUs. `taskset -pc PID` displays a process's current affinity. For a systemd service, `systemctl show UNIT -p CPUQuotaPerSecUSec -p AllowedCPUs` shows selected configured limits.

For cgroup v2, `cpu.max` expresses quota and period, while `cpu.stat` includes throttling counters. The quota is an aggregate CPU-time budget, not a reservation: a multithreaded workload can exhaust it and be throttled even while some host CPUs are idle. Cgroup v1 uses controller files such as `cpu.cfs_quota_us` and `cpu.cfs_period_us`. Parent cgroups may apply tighter limits than the service itself.

## 5. Code-level measurement

Hardware and software counters describe work performed; sampling profiles show where CPU time is spent in code. `perf stat -p PID -- sleep 10` gathers counters for a bounded interval; `perf record -g -p PID -- sleep 10` records a sample profile, and `perf report` reads it.

Profiling may require privileges, kernel support, and symbols, and it adds overhead. It is a deeper measurement layer, not a substitute for application-level performance objectives.

## References and related topics

For deeper detail: `man lscpu`, `man nproc`, `man mpstat`, `man pidstat`, `man proc_stat`, `man sched`, `man perf`, `man systemd.resource-control`; kernel documentation for the [scheduler](https://docs.kernel.org/scheduler/index.html) and [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html).

Related topics: [Processes and IPC](./processes.md), [Memory management](./memory.md), [Observability and Operations](../domains/observability.md), [Linux System Map](../Linux-System-Map.md).
