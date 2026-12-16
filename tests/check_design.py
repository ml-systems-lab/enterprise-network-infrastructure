"""Static consistency checks; these do not emulate IOS or validate runtime behavior."""
from pathlib import Path
import csv
import ipaddress
import re
root = Path(__file__).resolve().parents[1]
router = (root / "configurations/R1.txt").read_text()
switches = {s: (root / f"configurations/{s}.txt").read_text() for s in ("S1", "S2")}
rows = list(csv.DictReader((root / "docs/port-map.csv").open()))
seen = set()
for row in rows:
    v = int(row["VLAN"])
    s, port = row["Switch"], row["Switch port"]
    assert (s, port) not in seen, f"Duplicate port {s} {port}"
    seen.add((s, port))
    block = re.search(rf"^interface {re.escape(port)}\n(.*?)^exit$", switches[s], re.M | re.S)
    assert block and f"switchport access vlan {v}" in block[1], row
    assert f"vlan {v}\n" in switches[s], row
    assert f"encapsulation dot1Q {v}" in router
    gateway = ipaddress.ip_address(f"192.168.{v}.1")
    assert gateway in ipaddress.ip_network(f"192.168.{v}.0/24")
    assert f"ip address {gateway} 255.255.255.0" in router
    if row["IPv4 assignment"] == "DHCP":
        assert f"network 192.168.{v}.0 255.255.255.0" in router
        assert f"ip dhcp excluded-address 192.168.{v}.1 192.168.{v}.49" in router
assert len(rows) == 17 and len(seen) == 17
for v in (10, 20, 30, 40):
    assert sum(int(r["VLAN"]) == v for r in rows) == 4
assert sum(int(r["VLAN"]) == 50 for r in rows) == 1
for s, tr in (("S1", "GigabitEthernet0/1"), ("S1", "GigabitEthernet0/2"), ("S2", "GigabitEthernet0/1")):
    assert f"interface {tr}\nswitchport mode trunk\nswitchport trunk allowed vlan 10,20,30,40,50" in switches[s]
assert "interface GigabitEthernet0/0.40\nip access-group GUEST_IN in" in router
assert "permit udp any eq 68 any eq 67" in router
assert "permit udp 192.168.40.0 0.0.0.255 host 192.168.50.10 eq 53" in router
assert "deny ip any any" in router
print("PASS: 17 endpoint port assignments, VLANs, trunks, addressing and guest ACL text are consistent.")
print("Runtime Packet Tracer verification is still required.")
