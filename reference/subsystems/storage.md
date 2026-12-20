---
title: "Linux Storage and I/O: Field Notes"
---

# Linux Storage and I/O: Field Notes

An orientation to how Linux storage is discovered, layered into filesystems, mounted into namespaces, and measured. Examples target RHEL, Ubuntu, SUSE, and Azure Linux; storage stacks and tools vary.

**Core model:** Application data sits above filesystems, which use block devices and possibly partitions, logical volumes, RAID, encryption, or virtual disks. Capacity and performance observed at one layer do not describe every layer below it.

> **Scope:** `lsblk`, `findmnt`, `df`, and `blkid` are commonly supplied by util-linux or coreutils; `iostat` is provided by `sysstat`. LVM and software RAID commands require their respective tools. VM and container views may not include host storage details.

## Storage layers at a glance

| Layer | What it describes | Useful starting point |
|---|---|---|
| Block devices | Disks, partitions, and visible device relationships | `lsblk -o NAME,TYPE,SIZE,FSTYPE,MOUNTPOINTS` |
| Volume composition | LVM, RAID, encryption, and virtual-device layers | `lsblk -f`, `pvs`, `vgs`, `lvs`, `/proc/mdstat` |
| Mount namespace | Which filesystem is mounted at each path and with what options | `findmnt -o TARGET,SOURCE,FSTYPE,OPTIONS` |
| Filesystem capacity | Bytes and inodes available at a mount | `df -hT`, `df -ih` |
| Directory use | Space accounted to files under a path | `du -xhd1 TARGET` |
| I/O activity | Device counters, sampled latency, and I/O pressure | `/proc/diskstats`, `iostat -xz 1 5`, `/proc/pressure/io` |
| Write durability | When application data is expected to survive a crash or power loss | `fsync(2)`, filesystem and device flush semantics |

## 1. Devices and volume composition

`lsblk -o NAME,TYPE,SIZE,FSTYPE,MOUNTPOINTS` gives a block-device hierarchy, including filesystem signatures and mount points where reported. `lsblk -f` adds filesystem labels and UUIDs. Device names such as `/dev/sda` can change; stable udev links may appear under `/dev/disk/by-id/` or `/dev/disk/by-uuid/`.

The visible block device may sit above or below other layers. `pvs`, `vgs`, and `lvs` expose LVM physical volumes, groups, and logical volumes; `/proc/mdstat` shows software RAID state where present. For LVM thin provisioning, `lvs -o lv_name,vg_name,lv_size,data_percent,metadata_percent` shows data and metadata pool use. Thin provisioning, snapshots, encryption, multipath, and cloud disks can each add capacity or resiliency characteristics not visible in a filesystem summary. See [Devices and Drivers](./devices.md) for kernel device discovery.

## 2. Mounts and filesystem capacity

`findmnt -o TARGET,SOURCE,FSTYPE,OPTIONS` describes the current mount tree. A bind mount, container mount namespace, overlay filesystem, or network filesystem can make the same host appear different from an application’s view.

`df -hT` reports filesystem byte capacity and type; `df -ih` reports inode capacity. A filesystem can run out of inodes while bytes remain. Reserved blocks and metadata affect the space available to ordinary users. These values describe mounted filesystems, not necessarily thin-pool, snapshot, or cloud-provider consumption; a filesystem can report free space while its backing thin pool is full, causing writes to fail.

## 3. Directory use and application data

`du -xhd1 TARGET` summarizes immediate directory use without crossing onto other filesystems. It counts allocated blocks reachable by walking the directory tree; sparse files can therefore use much less space than their apparent file size. `df` accounts for the filesystem as a whole, including metadata and reserved space.

An unlinked file that a process still has open continues to occupy blocks: `df` includes it, while `du` cannot find it by walking paths. Files beneath a mount point are similarly hidden while another filesystem is mounted there, though they still consume space on the underlying filesystem. If a service writes there before the intended mount is available, the data can fill the underlying filesystem and then disappear from view after mounting. Snapshots and shared extents also make per-file usage differ from physical allocation, depending on the filesystem.

Filesystem totals alone do not identify which application owns data. Relate paths and mount points to service configuration and data lifecycle. Use [Reliability and Data Protection](../domains/reliability.md) for backup and recovery practices.

## 4. I/O activity and pressure

`/proc/diskstats` contains cumulative block-device counters; its sector counts use 512-byte units, regardless of the device's logical sector size. Compare counter deltas rather than treating cumulative values as rates. A stacked device such as an LVM or encryption mapping and its backing device can both report the same workload at different layers, so summing arbitrary device rows can double-count I/O.

`iostat -xz 1 5` samples device activity, queues, and latency-related measures at intervals; it is provided by `sysstat`. Its `await` includes time queued and serviced. `%util` is not a universal saturation measure: near 100% can indicate saturation for serial devices, but does not describe the performance limit of devices serving requests in parallel, such as modern SSDs or RAID arrays. `/proc/pressure/io` reports I/O stall information where PSI is supported.

Buffered I/O, device-mapper layers, virtualization, and cloud storage can make guest device statistics differ from provider-side measures. Read interval trends alongside application latency; utilization alone is not a complete performance measure.

## 5. Write durability

An ordinary buffered `write(2)` can return after data reaches the kernel's page cache, not persistent media. Applications that require durability use `fsync(2)` or `fdatasync(2)`; durable file creation or rename patterns may also require syncing the containing directory. The filesystem and block stack propagate flush or FUA requests to storage, so durability depends on the behavior of the complete stack, including virtual and cloud storage guarantees.

## References and related topics

For deeper detail: `man lsblk`, `man findmnt`, `man df`, `man du`, `man blkid`, `man iostat`, `man 2 fsync`, `man 2 fdatasync`, `man proc_mounts`, `man proc_diskstats`; kernel documentation for [I/O statistics](https://docs.kernel.org/admin-guide/iostats.html), [writeback cache control](https://docs.kernel.org/block/writeback_cache_control.html), and [PSI](https://docs.kernel.org/accounting/psi.html).

Related topics: [Devices and Drivers](./devices.md), [Memory management](./memory.md), [Processes and IPC](./processes.md), [Reliability and Data Protection](../domains/reliability.md), [Linux System Map](../Linux-System-Map.md).
