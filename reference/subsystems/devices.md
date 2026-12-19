# Linux Devices and Drivers: Field Notes

Notes on device discovery, driver bindings, kernel interfaces, and device health. Examples target RHEL, Ubuntu, SUSE, and Azure Linux; available tools and hardware vary.

The kernel represents devices and connects them to drivers that know how to operate them. User-space tools inspect these relationships through interfaces such as sysfs and device nodes; a virtual machine usually sees virtual devices rather than the host's physical hardware.

**Quick distinction:** Detecting a device is not the same as having a working driver, a usable device node, or a functioning application.

> **Applicability — RHEL, Ubuntu, SUSE, Azure Linux:** The kernel device model, sysfs, and `/dev` are shared concepts. `lspci` comes from pciutils, `lsusb` from usbutils, and `lsblk` from util-linux; packages and availability vary. `udevadm` and `journalctl` examples assume systemd/udev and journal access. Containers may expose only selected devices and sysfs information. Some details require elevated privileges, and PCI or USB tools are useful only when the corresponding bus is present.

## Key Linux device commands and files

| # | Command or file | What it shows |
|---|---|---|
| 1 | `lspci -nnk` | Guest-visible PCI devices, numeric vendor/device IDs, and associated kernel drivers or modules. |
| 2 | `lsusb -t` | USB topology, interfaces, drivers, and connection speeds. |
| 3 | `lsblk -o NAME,PATH,TYPE,SIZE,MODEL,TRAN` | Visible block devices, their relationships, sizes, models, and transport where reported. |
| 4 | `/sys/class/` | Kernel device classes and links into the sysfs device tree. |
| 5 | `/dev/` | Device nodes exposed to user space, including block and character devices. |
| 6 | `udevadm info --query=property --name=DEVICE` | Udev properties known for a device node. |
| 7 | `lsmod` | Kernel modules currently loaded; a driver built into the kernel will not appear here. |
| 8 | `modinfo MODULE` | Metadata, parameters, and dependencies for an available kernel module or built-in module where supported. |
| 9 | `journalctl -k -b` | Kernel messages from the current boot, subject to journal retention and permissions. |
| 10 | `udevadm monitor --kernel --udev --property` | Live kernel and udev device events and properties until interrupted. |

Replace `DEVICE` with a verified device node such as `/dev/sda` and `MODULE` with a driver module name from the device's driver information. Names and device paths differ by system. These commands are read-only, but logs and udev properties can expose serial numbers and other identifying details.

## From device discovery to driver diagnosis

### 1. Device discovery

The device's bus and function determine where it appears. PCI and USB listings describe different discovery paths, while block-device names show the storage devices the kernel has exposed.

**Three useful commands/files:**
- `lspci -nnk` — inventory PCI devices and their drivers; see **Key Linux device #1**. Numeric IDs help distinguish models even when names are missing.
- `lsusb -t` — inspect USB device/interface topology and bound drivers; see **Key Linux device #2**.
- `lsblk -o NAME,PATH,TYPE,SIZE,MODEL,TRAN` — inspect visible disks and other block devices; see **Key Linux device #3**. Virtual or layered devices may not report a model or transport.

An empty bus listing is not necessarily a fault: the system, VM, or container may not expose that bus. For filesystems and mount capacity, continue with [Storage and I/O](./storage.md).

### 2. Sysfs, device nodes, and udev

Sysfs describes kernel devices and their relationships; `/dev` contains device nodes that applications can open. Udev normally processes kernel events and maintains device properties and stable links, but not every sysfs device has a corresponding node.

**Three useful commands/files:**
- `ls -l /sys/class/block/` — follow class links to block devices in the kernel device tree; see **Key Linux device #4**. Other classes include `net` and `tty`.
- `ls -l /dev/disk/by-id/` — inspect persistent-style disk links when provided by udev; see **Key Linux device #5**. Availability depends on device properties and environment.
- `udevadm info --query=property --name=DEVICE` — inspect properties for the identified node; see **Key Linux device #6**.

Major and minor numbers on a device node identify its kernel device interface; permissions and isolation also determine whether an application can open it. Names such as `/dev/sda` can change after discovery or reboot; check stable identifiers before configuring persistent references.

### 3. Driver bindings and modules

A kernel driver binds to a device or interface it supports. It may be built into the kernel or provided as a loadable module. A listed candidate module is not proof that it is currently bound or operating correctly.

**Three useful commands/files:**
- `lspci -nnk` — for PCI devices, compare `Kernel driver in use` with any `Kernel modules` candidates; see **Key Linux device #1**.
- `lsmod` — check loaded modules; see **Key Linux device #7**. Absence does not rule out a built-in driver.
- `modinfo MODULE` — inspect available module metadata and parameters; see **Key Linux device #8**. A missing result may mean the module or its metadata is unavailable for the running kernel.

For another device class, follow the device's sysfs `device/driver` link where present. Avoid loading, unloading, binding, or unbinding drivers on a production system without understanding the impact and recovery path.

### 4. Device events and failures

Compare inventory, device events, and kernel messages around the time of the issue. A missing node can result from absent hardware, driver binding, udev processing, permissions, or container/device passthrough configuration.

**Three useful commands/files:**
- `journalctl -k -b` — look for device, driver, firmware, or I/O messages; see **Key Linux device #9**. Messages may be absent due to permissions or retention.
- `udevadm monitor --kernel --udev --property` — observe kernel and udev events during an authorized device change; see **Key Linux device #10**. Stop with Ctrl+C; it only observes events while running.
- `udevadm info --query=property --name=DEVICE` — compare the node's identity and properties with the expected device; see **Key Linux device #6**.

Correlate timestamps, identifiers, and application errors before attributing a fault to a driver. Do not unplug, rescan, reset, or alter a device merely to produce an event; those actions can interrupt workloads.

## Clarity for Business and Leadership

- **Which services depend on a device?** Start with [device discovery](#1-device-discovery) and [device identifiers](#2-sysfs-device-nodes-and-udev), then map the device to workloads and service owners. Inventory alone does not establish dependencies.
- **Is a hardware or driver change introducing risk?** Compare [driver bindings](#3-driver-bindings-and-modules) and [device events](#4-device-events-and-failures) before and after the change, alongside service health. Correlation is a starting point, not proof of cause.
- **What happens if a device disappears?** Combine the dependency map with recovery procedures, redundancy, and tested restoration times. The kernel's device view does not by itself reveal customer impact or recovery capability.

## Automation and references

- **Inventory:** device IDs, driver versions where exposed, and firmware information. Protect serial numbers and other identifying data.
- **Health and changes:** kernel logs and device events provide history for repeated errors or unexpected disappearance. Mapping devices to dependent services and tracking service health help assess impact; a device listing alone does not measure health.
- **Persistent configuration:** stable device identifiers and reviewed udev rules or platform configuration where appropriate. Test changes and recovery procedures before applying them to production.

**Key references:** `man lspci`, `man lsusb`, `man lsblk`, `man udevadm`, `man modinfo`, `man 5 sysfs`, `man 7 udev`; the [kernel device model documentation](https://docs.kernel.org/driver-api/driver-model/index.html).

Related topics: [Linux System Map](../Linux%20System%20Map.md).
