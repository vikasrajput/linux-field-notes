---
title: "Linux System Map: Subsystems and Knowledge Domains"
---

# Linux System Map: Subsystems and Knowledge Domains

Explore core Linux subsystems and related operating-system domains, from CPU and memory to identity, software management, and reliability. This overview shows how they fit together and links to focused, command-led guides.

> **Applicability:** Core subsystem concepts apply across RHEL, Ubuntu, SUSE, and Azure Linux. Individual pages call out command, package, service-manager, or provider-specific differences where they matter.

## Suggested learning path

Unlike kernel, this topics can be relevant and pursued on their own. I suggest following this order for a broad foundation, then going deeper where your work requires it. Note that this is not a dependency order. Each area can also be referenced on its own.

1. **Start with resources and work:** [CPU and scheduling](./subsystems/cpu.md) → [Processes and IPC](./subsystems/processes.md) → [Memory management](./subsystems/memory.md).
2. **Follow data and communication:** [Devices and drivers](./subsystems/devices.md) → [Storage and I/O](./subsystems/storage.md) → [Networking](./subsystems/networking.md).
3. **Understand access and system setup:** [Identity and access management](./domains/identity.md) → [Security and isolation](./subsystems/security.md) → [Software and package management](./domains/software.md) → [System configuration and automation](./domains/configuration.md) → [Boot and services](./domains/boot.md).
4. **Finish with production operations:** [Virtualization and containers](./domains/virtualization.md) → [Observability and operations](./domains/observability.md) → [Reliability and data protection](./domains/reliability.md).

## Understanding Foundational Blocks

Start by understanding what each subsystem or domain is responsible for. Go from surface to depath topics, commands and interfaces that reveal capacity and constraints. At advanced levels, connect measurements to workloads, limits, and service health; automate collection and safe operations.

| Subsystem guide | What it covers |
|---|---|
| [CPU and scheduling](./subsystems/cpu.md) | Processor capacity, runnable work, scheduling, and CPU limits |
| [Processes and IPC](./subsystems/processes.md) | Process/thread lifecycle and communication between programs |
| [Memory management](./subsystems/memory.md) | RAM, virtual memory, page cache, swap, and memory limits |
| [Devices and drivers](./subsystems/devices.md) | Hardware discovery, device models, and kernel drivers |
| [Storage and I/O](./subsystems/storage.md) | Filesystems, mounts, block devices, volumes, and storage activity |
| [Networking](./subsystems/networking.md) | Interfaces, addressing, routing, sockets, and network traffic |
| [Security and isolation](./subsystems/security.md) | Identity, permissions, capabilities, namespaces, and policy |

### How these connect

> These are connected, not isolated. Resource controls, logs, metrics, and tracing are cross-cutting tools for understanding and managing those interactions. While a database's latency issue can involve CPU scheduling, memory pressure, storage, and networking at once.

## Administration domains

Not every important Linux topic is a kernel subsystem. These domains cover how a system is configured, secured, operated, and maintained.

| Domain guide | What it covers |
|---|---|
| [Identity and access management](./domains/identity.md) | Users, groups, authentication, `sudo`, and account policy |
| [Software and package management](./domains/software.md) | Installed applications, repositories, dependencies, and updates |
| [System configuration and automation](./domains/configuration.md) | Host configuration, provisioning, configuration management, and repeatable operations |
| [Boot and services](./domains/boot.md) | System startup, service supervision, dependencies, and scheduled work |
| [Virtualization and containers](./domains/virtualization.md) | Virtual machines, container runtimes, images, and orchestration |
| [Observability and operations](./domains/observability.md) | Logs, metrics, tracing, auditing, alerting, and incident response |
| [Reliability and data protection](./domains/reliability.md) | Backups, restore testing, high availability, and disaster recovery |

