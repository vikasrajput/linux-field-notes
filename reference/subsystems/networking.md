---
title: "Linux Networking: Field Notes"
---

# Linux Networking: Field Notes

An orientation to the network layers visible from Linux: interfaces, addresses, routing, name resolution, sockets, and traffic policy. Examples target RHEL, Ubuntu, SUSE, and Azure Linux; tools and platform layers vary.

**Core model:** Applications use sockets; the kernel selects interfaces and routes; name services map names to addresses. Host firewalling, cloud controls, gateways, proxies, and on-premises networks can add layers outside the guest.

> **Scope:** `ip` and `ss` come from iproute2/iproute. `resolvectl` requires systemd-resolved; `nft` requires nftables; `ethtool` and `tc` may be optional. Cloud or perimeter policy is not fully visible from inside a VM.

## Network layers at a glance

| Layer | What it describes | Useful starting point |
|---|---|---|
| Link and addressing | Interfaces and assigned addresses | `ip -brief address`, `ip -s link` |
| Route selection | Local route tables and policy rules | `ip route show table all`, `ip rule show` |
| Name resolution | System name-service path and resolver configuration | `getent ahosts HOST`, `resolvectl status` |
| Transport endpoints | Listening and established sockets | `ss -lntup` |
| Traffic policy and queues | Guest firewall and interface queueing | `nft list ruleset`, `tc -s qdisc show dev IFACE` |

## 1. Link and addressing

An interface represents a network attachment visible to the kernel. `ip -brief address` shows interface state and assigned addresses; `ip -s link` shows cumulative packet, byte, error, and drop counters. `ethtool IFACE` reports link properties where supported by the driver.

A VM sees its guest-facing virtual NIC, not the complete physical path. The current network namespace also affects which interfaces and addresses are visible.

## 2. Route selection

Routes determine the next hop and output interface for an IP destination. `ip route show table all` lists visible IPv4 routing tables; use `ip -6 route show table all` for IPv6. `ip rule show` exposes policy rules that select tables, and `ip route get DEST` asks the kernel which IPv4 route it would use (`ip -6 route get DEST` for IPv6).

Route selection is a kernel-local view. It does not include every upstream route, cloud security rule, network appliance, or remote firewall.

## 3. Name resolution

Applications commonly resolve names through the system's configured name-service path, which may combine DNS and local or directory sources. `getent ahosts HOST` queries that path; `resolvectl status` shows per-link resolver state when systemd-resolved is active. `/etc/resolv.conf` may be a symlink managed by a resolver or network manager.

An application may use its own resolver or DNS configuration, so the system resolver view is not always the application's full view.

## 4. Sockets and protocols

Sockets connect applications to local or remote endpoints. `ss -lntup` lists listening TCP and UDP sockets with numeric addresses; process details may require elevated privileges. `/proc/net/snmp` contains protocol counters, while `/proc/net/dev` contains interface counters. These counters are cumulative and namespace-dependent.

A listening socket is a transport-layer fact, not proof that the application is healthy or that remote clients can reach it. Sockets are scoped to a network namespace, so a listener visible in one namespace may not exist in another. See [Processes and IPC](./processes.md) for Unix-domain sockets and inter-process communication.

## 5. Firewall and traffic policy

Traffic may be filtered or shaped at multiple layers. `nft list ruleset` displays the current nftables ruleset where nftables is used; other firewall managers or legacy backends may require their own view. `tc -s qdisc show dev IFACE` exposes queueing disciplines and counters for an interface.

Cloud security rules, routes, gateways, proxies, and on-premises firewalls sit outside the guest's complete view. In Azure and hybrid environments, correlate the Linux view with the platform and network-owner configuration. Avoid treating a guest firewall listing as an end-to-end policy inventory.

## References and related topics

For deeper detail: `man ip`, `man ip-route`, `man ip-rule`, `man ss`, `man getent`, `man resolvectl`, `man nft`, `man ethtool`, `man tc`; kernel documentation for [networking](https://docs.kernel.org/networking/).

Related topics: [Devices and Drivers](./devices.md), [Processes and IPC](./processes.md), [Security and Isolation](./security.md), [Observability and Operations](../domains/observability.md), [Linux System Map](../Linux-System-Map.md).
