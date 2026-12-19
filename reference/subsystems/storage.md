# Linux Storage and I/O: Field Notes

Notes on block devices, filesystems, mounts, storage capacity, I/O performance, and workload limits. Examples target RHEL, Ubuntu, SUSE, and Azure Linux; tools, storage stacks, and virtualization layers vary.

Linux storage may involve multiple layers: a kernel block device, a partition or volume, a filesystem, one or more mounts, and the application consuming data. Virtual machines can add a hypervisor disk while containers can add separate namespaces and mounts.

**Quick distinction:** Space used at an application level is not always filesystem free space. Block-device, filesystem, thin-provisioned volume, snapshot, and cgroup views can describe different kinds of capacity.

> **Applicability — RHEL, Ubuntu, SUSE, Azure Linux:** Core `/proc`, `/sys`, `/dev`, mount, and filesystem concepts are shared. `lsblk`, `findmnt`, `df`, `mount`, `blkid`, `parted`, and `mkfs` come from different util-linux or package collections; tool names and package availability vary. Commands that change partitions, filesystems, mounts, or LVM state are omitted or clearly marked as state-changing. The examples assume root or appropriate privileges only where noted.

## Key Linux storage commands and files

| # | Command or file | What it shows |
|---|---|---|
| 1 | `lsblk -o NAME,PATH,TYPE,SIZE,FSTYPE,MOUNTPOINTS,ROTA,TRAN,SERIAL` | Block-device hierarchy, sizes, filesystem signatures, mount points, rotation hints, transport, and identifiers when reported. |
| 2 | `findmnt -o TARGET,SOURCE,FSTYPE,OPTIONS` | Current mount sources, targets, filesystem types, and effective options in a hierarchical view. |
| 3 | `df -hT -x tmpfs -x devtmpfs` | Human-readable filesystem capacity and type for persistent mounted filesystems, excluding temporary filesystems. |
| 4 | `du -xhd1 TARGET` | Directory usage below one target without crossing other mounted filesystems; replace `TARGET` with a verified path. |
| 5 | `/proc/mounts` or `findmnt --verify` | Kernel-visible mount data or mount configuration validation in supported environments. |
| 6 | `blkid DEVICE` | Filesystem or partition signatures and stable block-device attributes for a verified device. |
| 7 | `iostat -xz 1 5` | Interval disk, queue, latency, and utilization statistics; supplied by `sysstat` and useful for sustained trends. |
| 8 | `/proc/diskstats` | Cumulative per-device block I/O counters; compare samples to calculate interval rates. |
| 9 | `/proc/pressure/io` | I/O pressure stall information (PSI), where supported. |
| 10 | `systemctl show UNIT -p ControlGroup -p IOAccounting -p IOWeight -p IOReadBandwidthMax -p IOWriteBandwidthMax` | A service's cgroup path and configured I/O accounting or bandwidth settings. |

Replace `DEVICE` with a verified block path and `UNIT` with an actual service name such as `example.service`. Device names can change after reboot or discovery. Avoid using partition or filesystem labels before verifying that they identify the intended device.

## From storage discovery to I/O diagnosis

### 1. Storage inventory and device identity

Start by distinguishing the visible disks, partitions, volumes, filesystems, and mounts. The same storage can appear through direct paths, multipath devices, logical volumes, or virtual-machine disks.

**Three useful commands/files:**
- `lsblk -o NAME,PATH,TYPE,SIZE,FSTYPE,LABEL,UUID,MOUNTPOINTS,ROTA,TRAN,SERIAL` — map the block-device hierarchy; see **Key Linux storage #1**. Serial values can be sensitive and may be unavailable in virtual environments.
- `ls -l /dev/disk/by-id/ /dev/disk/by-uuid/` — inspect stable udev links where available; see [Devices and drivers](./devices.md). Names and links depend on udev and the device type.
- `blkid DEVICE` — verify an identified device's filesystem or partition signature and UUID; see **Key Linux storage #6**. `blkid` can require privileges and should not be used to infer identity from an unverified name.

Do not assume `/dev/sd*`, NVMe node names, labels, or cloud disk names remain stable. Map the device into service ownership before removing, formatting, or changing it. The [devices subsystem](./devices.md) helps distinguish a missing driver or device node from a storage capacity or filesystem problem.

### 2. Mounts and filesystem capacity

Mounted filesystems account for a namespace, and each mount can have different capacity or behavior. Container views and bind mounts can hide host capacity or expose only a subset of the host filesystem.

**Three useful commands/files:**
- `findmnt -o TARGET,SOURCE,FSTYPE,OPTIONS` — identify effective mounts and mount options; see **Key Linux storage #2**.
- `df -hT -x tmpfs -x devtmpfs` — compare filesystem type, capacity, and use; see **Key Linux storage #3**. Repeated use on many mounts can hide bind or network filesystems.
- `df -ih TARGET` — inspect inode usage and capacity for a selected path; inode exhaustion can occur even with free bytes.

For a mount target, compare `df`, `findmnt`, and `/proc/mounts`; mismatch can indicate stale mounts, namespace differences, bind mounts, or overlay/container storage. Filesystems can reserve blocks for privileged processes or metadata, so available bytes are not always the same as capacity visible to every application. `df -a` and network filesystem behavior vary.

### 3. Data growth and filesystem composition

Capacity issues often originate in application data, logs, caches, snapshots, or deleted files still held open. Directory usage can be misleading across mount boundaries and subvolumes.

**Three useful commands/files:**
- `du -xhd1 TARGET` — find large immediate directories while staying on the starting filesystem; see **Key Linux storage #4**.
- `lsof +L1` — find open deleted files with held link counts; use a package-supported `lsof` and a verified scope.
- `find TARGET -xdev -type f -printf '%s %p\n' | sort -nr | head -n 20` — identify large files on one filesystem; this combines tools and can expose file names or process data.

Use a bounded path and avoid following filesystems unless multiple targets are intentional. Sparse files may have low physical use, while snapshots or thin volumes can consume capacity outside the visible filesystem. Before deleting data, verify retention, backup, application, and service requirements.

### 4. Block, volume, and filesystem layers

Storage can pass through partitions, software RAID, encryption, LVM, thin pools, or filesystems layered on virtual disks. A filesystem appearing healthy does not establish that every underlying layer has capacity or redundancy.

**Three useful commands/files:**
- `lsblk -f` — inspect filesystem, UUID, and volume hierarchy; see **Key Linux storage #1**.
- `pvs`, `vgs`, `lvs` — inspect LVM physical volumes, volume groups, and logical volumes where LVM is installed and permitted.
- `cat /proc/mdstat` or `mdadm --detail /dev/mdDEVICE` — inspect software RAID state where supported; replace `DEVICE` with a verified RAID device.

Do not run destructive resize, repair, activation, or resync commands on a live system without a validated procedure and recovery plan. Thin provisioning can report allocation or metadata pressure separately from filesystem use. Check encryption mappings and underlying disks if a volume is missing or degraded. Storage changes can affect boot, recovery, and application availability.

### 5. I/O latency and pressure

Compare throughput, queueing, latency, utilization, and application symptoms over the same interval. High utilization does not prove which workload is waiting, and low utilization does not prove that latency is acceptable.

**Three useful commands/files:**
- `iostat -xz 1 5` — observe interval queue, await, service-time, and utilization fields; see **Key Linux storage #7**. Interpret `await` and `svctm` with knowledge of the driver and device, and prefer trends over one row.
- `/proc/diskstats` — use matching device lines over two samples to calculate read/write operations and sectors; see **Key Linux storage #8**.
- `/proc/pressure/io` — compare `some` and `full` stall trends for visible I/O scopes; see **Key Linux storage #9**.

Add process and service I/O attribution with tools such as `pidstat -d -t 1 5` or `iotop` where permitted. Samples can miss short bursts or be affected by buffering and the kernel page cache. Correlate with application latency, queue lengths, logs, and storage-service metrics rather than treating a single device percentage as a cause.

## Clarity for Business and Leadership

- **Is there enough storage for growth?** Combine [filesystem capacity](#2-mounts-and-filesystem-capacity), [growth attribution](#3-data-growth-and-filesystem-composition), and [underlying volume](#4-block-volume-and-filesystem-layers) trends. Add retention, backup, snapshot, and forecast data; a current percentage is not a growth plan.
- **Which service owns the storage and I/O?** Trace mounts and block devices into applications and owners, then use [I/O pressure and attribution](#5-io-latency-and-pressure). A busy disk does not identify the customer impact or responsible workload.
- **What is the cost and resilience impact of a storage change?** Compare performance tiers, provisioned and used capacity, redundancy, replica/snapshot copies, and recovery procedures. Azure disk or managed-storage options add cloud billing and availability characteristics; test assumptions against the platform and workload.

## Automation and references

- **Inventory:** block-device identities, mount targets, filesystem UUIDs or labels, volume-layer relationships, capacity, and service ownership. Protect serial numbers and other device identifiers.
- **History and alerts:** filesystem and inode capacity, volume/thin-pool allocation, RAID or replication health, I/O pressure, latency, and application impact. Alert on sustained risk and actual service effect, not merely one busy interval.
- **Persistent configuration:** reviewed `/etc/fstab` or systemd mount units, udev rules, storage provisioner settings, LVM or RAID configuration, and cloud disk attachments. Use stable identifiers and test boot and recovery.
- **Change control:** snapshot or backup state, maintenance windows, validation steps, and rollback plans before resizing or repairing storage. Automation should avoid formatting, mounting, resizing, or deleting devices unless explicitly authorized and verified.
- **Sensitive collections:** process commands, file paths, disk identifiers, and I/O traces may expose customer or system data. Define collection scope, retention, access, and deletion behavior.

**Key references:** `man lsblk`, `man findmnt`, `man df`, `man du`, `man mount`, `man blkid`, `man iostat`, `man proc_mounts`, `man proc_diskstats`, `man systemd.mount`, `man systemd.resource-control`; kernel documentation for [I/O statistics](https://docs.kernel.org/admin-guide/iostats.html) and [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html).

Related topics: [Linux Devices and Drivers](./devices.md), [Linux Memory Management](./memory.md), [Reliability and Data Protection](../domains/reliability.md), [Linux System Map](../Linux%20System%20Map.md).
