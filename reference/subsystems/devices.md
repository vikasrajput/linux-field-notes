---
title: "Linux Devices and Drivers: Field Notes"
---

# Linux Devices and Drivers: Field Notes

An orientation to how devices are discovered, represented by the kernel, connected to drivers, and exposed to applications. Examples target RHEL, Ubuntu, SUSE, and Azure Linux; hardware, virtual devices, and optional tools vary.

**Core model:** A device can be present on a bus without a bound driver, and a bound driver does not guarantee that an application can use it. The kernel device model, sysfs, device nodes, and permissions each describe a different layer.

> **Scope:** `lspci` comes from pciutils, `lsusb` from usbutils, and `lsblk` from util-linux. `udevadm` and `journalctl` assume systemd/udev and journal access. A VM or container may expose only virtual or explicitly passed-through devices.

## Device layers at a glance

| Layer | What it describes | Useful starting point |
|---|---|---|
| Bus discovery | Devices visible on PCI, USB, and other buses | `lspci -nnk`, `lsusb -t` |
| Kernel device model | Device classes and relationships in sysfs | `/sys/class/`, `/sys/devices/` |
| Driver binding | Kernel code associated with a device | `lspci -nnk`, `lsmod`, `modinfo MODULE` |
| User-space interface | Device nodes and udev properties | `/dev/`, `udevadm info` |
| Events and device state | Kernel and udev events; device-specific counters | `journalctl -k -b`, `udevadm monitor` |

## 1. Bus and device discovery

`lspci -nnk` lists PCI devices using numeric IDs and reports driver information where available. `lsusb -t` shows USB topology, interfaces, and bound drivers. `lsblk -o NAME,TYPE,SIZE,MODEL,TRAN` shows visible block devices; filesystem and mount relationships are covered in [Storage and I/O](./storage.md).

The bus determines how a device is discovered. A virtual machine usually sees virtual devices; a container often sees a selected subset of host devices. Empty output for a bus is not evidence that the whole host lacks hardware.

## 2. Kernel model and user-space names

Sysfs exposes the kernel's device relationships, commonly through `/sys/devices/` and class links under `/sys/class/`. `/dev/` contains device nodes that applications can open. A device's major/minor numbers identify its kernel interface; permissions and namespace/device passthrough policy affect who can use it.

`udevadm info --query=property --name=DEVICE` displays udev properties for a verified node. `/dev/disk/by-id/` and `/dev/disk/by-uuid/` may provide persistent-style links, but availability depends on device metadata and udev. Names such as `/dev/sda` are not stable identifiers; configuration tied to discovery-order names can refer to a different or unavailable device after hardware changes.

## 3. Driver binding and modules

A driver may be built into the kernel or supplied as a loadable module. For PCI devices, `lspci -nnk` distinguishes `Kernel driver in use` from candidate `Kernel modules`. `lsmod` lists loaded modules but does not show built-in drivers; `modinfo MODULE` displays metadata for an available module.

The device model exposes the bound driver through sysfs links where applicable. A candidate module is not proof of binding or device health; driver status and application usability are separate layers.

## 4. Events and device-specific state

Kernel and udev events describe discovery and changes; driver-specific interfaces expose additional state. `journalctl -k -b` shows retained kernel messages from the current boot. `udevadm monitor --kernel --udev --property` observes live device events while it runs.

Event streams and logs may include serial numbers or other identifying details. Device-specific attributes vary by driver and hardware; there is no universal health command for all device classes.

## References and related topics

For deeper detail: `man lspci`, `man lsusb`, `man lsblk`, `man udevadm`, `man modinfo`, `man 5 sysfs`, `man 7 udev`; the [kernel device model documentation](https://docs.kernel.org/driver-api/driver-model/index.html).

Related topics: [Storage and I/O](./storage.md), [Networking](./networking.md), [Security and Isolation](./security.md), [Linux System Map](../Linux-System-Map.md).
