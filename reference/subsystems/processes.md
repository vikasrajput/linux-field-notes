# Linux Processes and IPC: Field Notes

Notes on running processes and threads, their lifecycle, communication, and resource limits. Examples target RHEL, Ubuntu, SUSE, and Azure Linux; tools and visibility vary.

A process is a running program with its own address space and resources. Its threads share many of those resources and are scheduled individually. Processes use signals and inter-process communication (IPC), such as pipes, sockets, and shared memory, to coordinate work.

**Quick distinction:** A process can exist without doing useful work. Sleeping is often normal; a zombie has already exited and is waiting for its parent to collect its exit status.

> **Applicability — RHEL, Ubuntu, SUSE, Azure Linux:** Process concepts and `/proc` interfaces are shared. `ps`, `pgrep`, and `top` are commonly supplied by procps/procps-ng; `ss` by iproute2/iproute; and `ipcs` by util-linux. `pidstat` needs `sysstat`; `strace` is optional. Package names and availability vary. `systemctl` examples require systemd-managed services; cgroup files below assume cgroup v2. Permissions, `/proc` mount options, PID/IPC/network namespaces, and tracing policy can restrict what you see.

## Key Linux process commands and files

| # | Command or file | What it shows |
|---|---|---|
| 1 | `ps -eo user,pid,ppid,nlwp,stat,etime,comm --forest` | Process owners, IDs, parents, thread counts, states, and elapsed time in a process tree. |
| 2 | `pgrep -a -u "$(id -u)"` | Processes owned by your effective user, including command lines; arguments may contain secrets. |
| 3 | `top` | Live process activity. Press `H` to show individual threads; CPU use alone does not show progress. |
| 4 | `/proc/PID/status` | Identity, state, thread count, memory summary, and signal masks for one process. |
| 5 | `/proc/PID/fd/` | Open file descriptors, including files, pipes, and sockets; access may require additional privileges. |
| 6 | `kill -l` | Available signal names and numbers; listing them does not send a signal. |
| 7 | `ss -xap` | Unix-domain sockets and, where permitted, the processes using them. |
| 8 | `ipcs -a` | System V shared-memory segments, message queues, and semaphore sets in the current IPC namespace. |
| 9 | `/proc/PID/limits` | A process's soft and hard resource limits, including open files and process-count limits. |
| 10 | `systemctl show UNIT -p MainPID -p TasksCurrent -p TasksMax -p ControlGroup` | A service's main PID, task count, configured task limit, and cgroup path. |

Replace `PID` with a current numeric process ID and `UNIT` with the actual service name, such as `example.service`. Use the tree in **Key Linux process #1** or the service's `MainPID` to identify a target. PIDs can disappear or be reused: verify the owner, command, and start time before acting.

## From running programs to lifecycle and communication

### 1. Processes, threads, and parentage

Ownership and parentage help distinguish an application's workers from unrelated programs. A process can create children with `fork()` or related interfaces, replace its program with `execve()`, and collect child exit status with `wait()` or related calls. Threads share a process but have individual thread IDs.

**Three useful commands/files:**
- `ps -eo user,pid,ppid,nlwp,stat,etime,comm --forest` — map users, parents, and workers; see **Key Linux process #1**.
- `ps -L -p PID -o pid,tid,psr,stat,pcpu,comm` — show a process's threads and their last CPU; `%CPU` is a lifetime average, not an interval sample.
- `/proc/PID/exe` and `/proc/PID/cmdline` — identify the executable and its NUL-separated arguments; arguments are not trustworthy proof of identity and can expose secrets.

The tree is a snapshot, not a lifecycle history. A parent-child relationship also does not necessarily define a service boundary; a service's cgroup is usually the better scope for its workers.

### 2. Process state and activity

State shows whether a task can run, is waiting, is stopped, or has exited. Common `ps` states include `R` (running or runnable), `S` (interruptible sleep), `D` (uninterruptible sleep, often I/O), `T` (stopped), and `Z` (zombie). Repeated observations and application progress help distinguish a normal wait from a fault.

**Three useful commands/files:**
- `ps -p PID -o pid,ppid,stat,etime,wchan:32,comm` — inspect state and, when exposed, the kernel wait location.
- `pidstat -w -t -p PID 1 5` — sample thread context switches over five one-second intervals; high counts alone do not prove a problem.
- `timeout 10s strace -f -tt -T -e trace=process,signal -p PID` — briefly observe lifecycle and signal system calls for a process and newly created children/threads; this filter does not diagnose every kind of wait.

Tracing requires permission, can perturb timing, and may expose sensitive data. This example detaches after the timeout; `timeout` normally reports status 124 when its deadline expires. A zombie cannot be fixed by sending it another signal: investigate why its parent is not reaping it. For runnable work and CPU contention, continue with [CPU and scheduling](./cpu.md).

### 3. Signals and shutdown

Signals request an action; they do not all terminate a process, and successful delivery does not prove that shutdown completed. Prefer the application's shutdown interface or the service manager for managed services so supervision and dependent work are handled consistently.

**Three useful commands/files:**
- `kill -l` — list signal names; see **Key Linux process #6**. Prefer names over numeric signal values.
- `/proc/PID/status` — inspect `SigPnd`, `ShdPnd`, `SigBlk`, `SigIgn`, and `SigCgt` for pending, blocked, ignored, or caught signals; see **Key Linux process #4**.
- `kill -TERM -- PID` — **state-changing:** request termination of one verified process you own or are authorized to manage; allow cleanup time and confirm the application has stopped.

Recheck the target's owner, command, and start time immediately before signaling; lookup and signaling still have a PID-reuse race. Avoid broad name-based termination. `SIGKILL` cannot be caught and prevents application cleanup; it is a last resort, not a normal shutdown method. Tasks in uninterruptible sleep may not exit until the wait completes. See [Boot and services](../domains/boot.md) for service supervision.

### 4. Inter-process communication

Identify the communication mechanism before choosing a tool. Pipes connect byte streams, sockets connect endpoints, and shared memory lets processes access the same memory region with separate synchronization. No single IPC listing covers all three.

**Three useful commands/files:**
- `ls -l /proc/PID/fd/` — find file descriptors such as `pipe:[inode]` and `socket:[inode]`; see **Key Linux process #5**. Matching pipe inode numbers can help identify peers.
- `ss -xap` — inspect Unix-domain socket endpoints and permitted process details; see **Key Linux process #7**. Use `ss -tunap` for TCP/UDP endpoints.
- `ipcs -a` — list System V IPC objects and owners; see **Key Linux process #8**. An allocated object is not proof of active communication or a leak.

`ipcs` does not list POSIX IPC objects. Named POSIX shared memory is normally exposed under `/dev/shm`; POSIX message queues are visible under `/dev/mqueue` when the mqueue filesystem is mounted. These views are namespace-dependent. For network sockets and routing, continue with [Networking](./networking.md).

### 5. Task and file limits

Available host resources do not guarantee that one workload can grow. Per-process limits and service/container controls can prevent new threads, processes, or descriptors even while the machine appears lightly loaded.

**Three useful commands/files:**
- `/proc/PID/limits` — inspect `Max processes` and `Max open files`; see **Key Linux process #9**. The Linux process-count limit is accounted per real user ID and counts threads, with privilege exceptions.
- `systemctl show UNIT -p MainPID -p TasksCurrent -p TasksMax -p ControlGroup` — inspect a managed service's task scope and configured limit; see **Key Linux process #10**.
- `/proc/PID/cgroup` and its cgroup v2 `pids.current`, `pids.max`, and `pids.events` — locate the workload's cgroup, compare task count with its ceiling, and check whether limit hits accumulate.

Resolve the cgroup path against the cgroup mount visible in your environment; a typical host mount is `/sys/fs/cgroup`. Ancestor cgroups can impose tighter task limits. `pids.max` counts tasks, including threads, rather than only process leaders. A failed creation attempt can also involve memory or system-wide limits, so correlate the application's error with [Memory management](./memory.md) and relevant logs.

## Clarity for Business and Leadership

- **Which service owns the work?** Use [process ownership and parentage](#1-processes-threads-and-parentage), then check the service's cgroup and map it to an owner. A process tree alone does not define the whole service.
- **Is the service making progress?** Review [process state and activity](#2-process-state-and-activity) over time alongside service health, errors, and application-level progress. A running or sleeping process alone does not answer this.
- **What is the risk of a restart?** Identify the service's dependencies and shutdown behavior, then review [signals and shutdown](#3-signals-and-shutdown). Application state, recovery time, and affected users require service-specific evidence before acting.

## Automation and references

- **History and attribution:** bounded `pidstat` samples and ongoing per-user or per-service metrics for task counts, restarts, descriptor usage, and activity. A `ps` snapshot cannot account for every short-lived process.
- **Alerts:** sustained zombie growth, task-limit events, or unexpected exits are most useful in context with service health, application errors, and affected services. Sleeping processes and large thread counts are not inherently faults.
- **Lifecycle configuration:** systemd or container/orchestrator settings for restart policy, graceful stop timeouts, `TasksMax`, and `LimitNOFILE` where applicable. Avoid periodic kill scripts or raising limits without understanding growth.
- **Sensitive captures:** accounting, audit, and tracing need defined retention and access controls. Process arguments and trace output can contain credentials or customer data.

**Key references:** `man ps`, `man pgrep`, `man proc_pid_status`, `man proc_pid_limits`, `man 7 signal`, `man 2 wait`, `man 7 pipe`, `man 7 unix`, `man ipcs`, `man systemd.resource-control`; the [kernel cgroup v2 documentation](https://docs.kernel.org/admin-guide/cgroup-v2.html).

Related topics: [Linux System Map](../Linux%20System%20Map.md).
