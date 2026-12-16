# Build guide — Cisco Packet Tracer

## 1. Assemble the topology

Install Packet Tracer from Cisco Networking Academy. Create a new simulation and drag in one 2911 router (R1), two 2960-24TT switches (S1 and S2), a Server-PT (DNS01), and 16 PC-PT endpoints. For a faster initial build, start with one PC per VLAN on each switch (8 total), then add the other eight before claiming 16. Name all endpoints using port-map.csv.

Use automatic cable selection or copper straight-through for endpoint-to-switch/router-to-switch and automatic/crossover for switch-to-switch. Connect:

- R1 GigabitEthernet0/0 ↔ S1 GigabitEthernet0/1
- S1 GigabitEthernet0/2 ↔ S2 GigabitEthernet0/1
- DNS01 FastEthernet0 ↔ S1 FastEthernet0/9
- PCs to both switches exactly as specified in port-map.csv.

## 2. Load Cisco configurations

On each device's CLI, press Enter; decline the initial configuration dialog if shown. When at the user EXEC prompt (Router> or Switch>), paste the entire corresponding file under configurations/ one device at a time: R1.txt, S1.txt, S2.txt. If already in privileged EXEC (#), skip the first enable line. If pasting drops commands, paste blocks of 10–20 lines. Check for any Invalid input markers. In Packet Tracer, you may need to use the CLI tab's Paste control. If an interface name differs, check `show ip interface brief` or `show interfaces status` and map it to your chosen device. Wait for orange link indicators to settle.

Expected: five routed subinterfaces, four DHCP pools, five VLANs, and the guest inbound ACL. Save configs (`write memory` or `copy running-config startup-config`). Review `show running-config` to confirm the intended configuration.

## 3. Configure DNS01 (Server-PT)

- Desktop > IP Configuration: static IPv4 192.168.50.10, mask 255.255.255.0, gateway 192.168.50.1, DNS 192.168.50.10.
- Services > DNS > On: add an A record for `intranet.example.test` → 192.168.50.10.
- Services > HTTP > On: replace index.html with the supplied configurations/intranet.html content if desired.
- Leave DHCP on Server-PT off; R1 is the sole DHCP server.
- No real credentials or external web service is required.

## 4. Configure clients

For each PC, Desktop > IP Configuration > DHCP. Wait for successful lease. Confirm each receives its own VLAN subnet, gateway .1 and DNS 192.168.50.10. If 169.254.x.x or no address appears, check cable, port VLAN, trunk allowed list and DHCP scope, then toggle static/DHCP or renew.

## 5. Test and save

Complete verification.md, including allowed interdepartment access and denied guest traffic. Use Realtime mode for basic ping/DNS/HTTP; switch to Simulation mode to inspect ARP/ICMP/DNS packets if useful. The first ping can fail while ARP resolves: try again before diagnosing a fault. Save the completed topology as `enterprise-network-lab.pkt` using File > Save As. Add sanitized screenshots and actual test records to the repo; don't claim the project is operational until you've tested it.

## Notes
- VLANs 10, 20 and 30 can access each other; the design intentionally restricts only guest routing.
- ACL blocks guest traffic other than DHCP, DNS to DNS01 and gateway ping, including some return traffic to other VLANs. Guest DNS succeeding does not imply HTTP is allowed.
- A router on a stick and direct console switch management are appropriate for this exercise, not a resilient production architecture.
