# Connectivity and security verification

**Not yet executed.** Run the tests and fill in the actual result and screenshot path. Example addresses below assume DHCP assigned .50 to the first client; check the real address using ipconfig before testing.

| ID | Test | Expected | Actual | Evidence |
|---|---|---|---|---|
| N01 | R1: show ip interface brief | G0/0 + five subinterfaces up/up | Pending | |
| N02 | S1/S2: show vlan brief | Correct access ports in VLANs 10–50 | Pending | |
| N03 | S1/S2: show interfaces trunk | Active trunk links carry all five VLANs | Pending | |
| N04 | R1: show ip dhcp binding; PC: ipconfig /all | Leases match all four VLANs, gateway/DNS correct | Pending | |
| N05 | IT-01 → IT-03 (actual DHCP IP) | Same VLAN across two switches succeeds | Pending | |
| N06 | IT-01 → HR-01 (actual DHCP IP) | Inter-VLAN ping succeeds | Pending | |
| N07 | FINANCE-01 → 192.168.50.10 | Server VLAN ping succeeds | Pending | |
| N08 | IT-01 browser → http://intranet.example.test | DNS resolves; page loads | Pending | |
| N09 | GUEST-01 → 192.168.40.1 | Guest gateway ping succeeds | Pending | |
| N10 | GUEST-01: nslookup intranet.example.test | DNS resolves to 192.168.50.10 | Pending | |
| N11 | GUEST-01 → HR-01 (actual DHCP IP) | Ping blocked | Pending | |
| N12 | GUEST-01 browser → http://intranet.example.test | HTTP blocked despite DNS resolution | Pending | |
| N13 | R1: show access-lists | GUEST_IN present; matching counters where supported | Pending | |

If the Packet Tracer PC CLI does not support nslookup in your version, inspect a DNS query/response in Simulation mode. Use screenshots of actual results, not the expected column.

## Troubleshooting exercises

Save a working .pkt copy before inducing faults; test one fault at a time and restore the baseline.

### NET-001: Wrong VLAN
- On S2, deliberately assign IT-03's Fa0/1 to VLAN 20. Switch IT-03 to static then DHCP or renew lease.
- Symptoms: wrong subnet / failed intended department connectivity.
- Inspect: `show vlan brief`, `show interfaces fa0/1 switchport`, PC ipconfig.
- Fix: interface Fa0/1, switchport access vlan 10; renew DHCP, test correct subnet and IT-01.

### NET-002: Trunk VLAN missing
- On S1 Gi0/2 temporarily use `switchport trunk allowed vlan 10,20,40,50`.
- Symptoms: Finance endpoints on S2 cannot obtain/renew a lease from R1 or reach S1.
- Inspect: `show interfaces trunk`, PC config, ping gateway.
- Fix: restore `switchport trunk allowed vlan 10,20,30,40,50`; retest finance connectivity.

### NET-003: Incorrect DNS
- On a single IT PC choose static and retain its own lease address, mask and gateway, but use DNS 192.168.50.99 (unused address).
- Symptoms: server ping works; intranet name fails.
- Diagnose with ipconfig, ping and nslookup/Simulation mode.
- Fix: return client to DHCP; verify DNS is 192.168.50.10 and page loads.

### NET-004: Guest security policy
- Attempt internal ping and HTTP from a guest endpoint. This is an expected denial, not a network outage.
- Compare against a department PC with the same destination and inspect GUEST_IN.
- Confirm guest DNS and gateway reachability. No change is required if policy behaves as designed.

## Record actual results

Date / Packet Tracer version:
Actual endpoint count:
Tests passed:
Tests failed:
Observed root causes and fixes:
Configuration changes:
Evidence filenames:
