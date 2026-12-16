# Enterprise Network Infrastructure Lab

A small-business network design using Cisco Packet Tracer. The planned topology uses router-on-a-stick, 802.1Q trunks, departmental VLANs, IPv4 DHCP, DNS/HTTP, and a guest access control list.

**Implementation status:** Topology and configuration files prepared; static consistency checks included. Native Packet Tracer deployment and end-to-end validation are pending. Update this status only after performing the tests.

![Planned topology](docs/topology.png)

## Addressing plan

| VLAN | Department | Network / mask | Gateway | Host addressing |
|---:|---|---|---|---|
| 10 | IT | 192.168.10.0/24 | 192.168.10.1 | DHCP .50–.254 |
| 20 | HR | 192.168.20.0/24 | 192.168.20.1 | DHCP .50–.254 |
| 30 | Finance | 192.168.30.0/24 | 192.168.30.1 | DHCP .50–.254 |
| 40 | Guest | 192.168.40.0/24 | 192.168.40.1 | DHCP .50–.254 |
| 50 | Servers | 192.168.50.0/24 | 192.168.50.1 | DNS01 static .10 |

- 1 Cisco 2911 router, 2 Catalyst 2960-24TT switches, 16 simulated PCs, 1 server.
- Each department has 4 endpoints, 2 on each switch.
- Router provides DHCP and inter-VLAN routing; DNS01 provides DNS and an intranet HTTP page.
- Guests may obtain DHCP, resolve names through DNS01 and ping their own gateway. Other routed guest traffic is blocked. Same-VLAN guest traffic remains possible; this is a simple lab ACL, not a stateful firewall or full guest isolation.
- No external WAN or Internet; switch administration is through the simulation console.

## Start here

1. [Build guide](docs/setup.md)
2. [Exact port map](docs/port-map.csv)
3. Paste the device configs from `configurations/`.
4. [Verify and troubleshoot](docs/verification.md).
5. Save your actual .pkt file and sanitized screenshots in the repository.
6. Run the optional local static config checker: `python tests/check_design.py`.

## References
- [Cisco Packet Tracer resources](https://www.netacad.com/resources/lab-downloads)
- [Cisco: Inter-VLAN routing with an external router](https://www.cisco.com/c/en/us/support/docs/lan-switching/inter-vlan-routing/14976-50.html)

This is an educational simulated network, not a production network design. The configs target the devices named above; simulator versions may support different commands.
