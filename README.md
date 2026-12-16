# Enterprise Network Infrastructure Lab

A segmented small-business network designed to demonstrate routing and switching, IP address management, service reachability and network access control. The repository contains Cisco IOS configurations, a complete device and port map, and a runnable offline configuration-policy model.

**Status:** Network design, IOS configuration files and offline model validation complete. Native Cisco Packet Tracer deployment (.pkt) and packet-level testing pending.

![Network topology](docs/topology.png)

## Network architecture

| VLAN | Purpose | Subnet | Default gateway |
|---:|---|---|---|
| 10 | IT | 192.168.10.0/24 | 192.168.10.1 |
| 20 | HR | 192.168.20.0/24 | 192.168.20.1 |
| 30 | Finance | 192.168.30.0/24 | 192.168.30.1 |
| 40 | Guest | 192.168.40.0/24 | 192.168.40.1 |
| 50 | Servers | 192.168.50.0/24 | 192.168.50.1 |

The topology specifies a Cisco 2911 router, two Catalyst 2960 switches, 16 department endpoints and a DNS/HTTP server.

## Configuration design

- **Switching:** The switches carry the five VLANs on 802.1Q trunk links. Access ports are assigned by department. Unused ports are shut down.
- **Routing:** Router-on-a-stick subinterfaces provide the default gateways and inter-VLAN routing.
- **DHCP:** R1 contains four address pools with gateway and DNS options. Addresses .1–.49 are excluded in each client subnet.
- **DNS and HTTP:** A dedicated server at 192.168.50.10 is designated for an internal DNS record and test web page.
- **Network access control:** An extended inbound ACL on the guest subinterface permits DHCP, DNS to the server and ICMP echo to the guest gateway. Other routed guest traffic is denied.
- **Scope:** There is no external WAN. The stateless ACL is not a full firewall and does not isolate guests within the same VLAN.

## Results — offline configuration-policy model

The Python model reads the included IOS configuration text and endpoint map. It evaluates planned VLAN membership, trunk reachability, DHCP allocation and ACL decisions for representative flows. It is not Cisco IOS and does not exchange real packets or implement a DNS resolver.

| Model case | Observed result |
|---|---|
| Distinct lease addresses in four client subnets | Pass |
| Same-VLAN connectivity across both switches | Pass |
| IT-to-HR routing | Pass |
| Department DNS/HTTP route allowed | Pass |
| Guest DNS route allowed using UDP and TCP | Pass |
| Guest gateway ICMP policy allowed | Pass |
| Guest access to HR, arbitrary DNS and internal HTTP denied | Pass |
| Same-VLAN guest communication remains allowed | Pass |
| Incorrect access VLAN produces wrong subnet; baseline correct | Pass |
| Missing trunk VLAN prevents modeled lease; baseline correct | Pass |

**10/10 automated model tests passed**, in addition to the static endpoint/trunk/configuration consistency check.

The model intentionally does not emulate real protocol timing, ARP, STP or router software. The Packet Tracer [verification matrix](docs/verification.md) remains separate.

- [Actual offline test output](evidence/offline-test-results.txt)
- [Port assignments](docs/port-map.csv)
- [Cisco device configurations](configurations/)

## Reproduction

The [build guide](docs/setup.md) documents the physical/simulated port assignments, applying the Cisco configs and configuring DNS01. Save the resulting native .pkt file when deployed.

Run the offline checks without Packet Tracer using Python 3.10+:
```bash
python tests/check_design.py
python tests/simulate_network.py
```

## References

- [Cisco Packet Tracer](https://www.netacad.com/resources/lab-downloads)
- [Cisco — Configure inter-VLAN routing using an external router](https://www.cisco.com/c/en/us/support/docs/lan-switching/inter-vlan-routing/14976-50.html)
