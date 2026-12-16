"""Offline IPv4/VLAN policy model derived from the checked-in IOS configuration.

This is an educational model, not Cisco IOS or a native Packet Tracer simulation.
It does not model timing, ARP, STP, device implementations, or real DHCP packets.
"""
from dataclasses import dataclass
from ipaddress import IPv4Address as IP, IPv4Network as Net
from pathlib import Path
import csv
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


def blocks(text, header):
    merged = {}
    for m in re.finditer(rf"^{header} ([^\n]+)\n(.*?)^exit$", text, re.M | re.S):
        merged.setdefault(m[1], []).extend(m[2].splitlines())
    return list(merged.items())


@dataclass(frozen=True)
class Packet:
    protocol: str
    source: str
    destination: str
    source_port: int | None = None
    destination_port: int | None = None
    icmp: str | None = None


def address_match(tokens, address):
    first = tokens.pop(0)
    if first == "any":
        return True
    if first == "host":
        return IP(address) == IP(tokens.pop(0))
    wildcard = int(IP(tokens.pop(0)))
    mask = 0xffffffff ^ wildcard
    return int(IP(address)) & mask == int(IP(first)) & mask


def port_match(tokens, port):
    if tokens and tokens[0] == "eq":
        tokens.pop(0)
        return port == int(tokens.pop(0))
    return True


def acl_decision(rules, packet):
    for rule in rules:
        t = rule.split()
        if not t or t[0] not in ("permit", "deny"):
            continue
        action, protocol = t.pop(0), t.pop(0)
        if protocol not in ("ip", packet.protocol):
            continue
        source = address_match(t, packet.source)
        sport = port_match(t, packet.source_port)
        dest = address_match(t, packet.destination)
        dport = port_match(t, packet.destination_port)
        icmp = not t or t == [packet.icmp]
        if source and sport and dest and dport and icmp:
            return action == "permit"
    return False


class Network:
    def __init__(self, router=None, switches=None):
        self.router = router or (ROOT / "configurations/R1.txt").read_text()
        self.switches = switches or {s: (ROOT / f"configurations/{s}.txt").read_text() for s in ("S1", "S2")}
        self.vlans = {}
        self.gateway = {}
        self.acls = {}
        self.inbound = {}
        self.pools = {}
        for name, lines in blocks(self.router, "interface"):
            if "." in name:
                v = int(name.split(".")[-1])
                assert f"encapsulation dot1Q {v}" in lines
                addr, mask = next(x.split()[2:] for x in lines if x.startswith("ip address "))
                self.vlans[v] = Net(f"{addr}/{mask}", strict=False)
                self.gateway[v] = addr
                for line in lines:
                    if line.startswith("ip access-group ") and line.endswith(" in"):
                        self.inbound[v] = line.split()[2]
        self.acls = dict(blocks(self.router, "ip access-list extended"))
        self.excluded = [(IP(a), IP(b)) for a, b in re.findall(r"^ip dhcp excluded-address (\S+) (\S+)$", self.router, re.M)]
        for _, lines in blocks(self.router, "ip dhcp pool"):
            n, m = next(x.split()[1:] for x in lines if x.startswith("network "))
            net = Net(f"{n}/{m}")
            v = next(v for v, subnet in self.vlans.items() if subnet == net)
            self.pools[v] = (net, next(x.split()[1] for x in lines if x.startswith("default-router ")), next(x.split()[1] for x in lines if x.startswith("dns-server ")))
        self.ports = {s: dict(blocks(text, "interface")) for s, text in self.switches.items()}
        with (ROOT / "docs/port-map.csv").open(newline="") as f:
            self.endpoints = {r["Endpoint"]: r for r in csv.DictReader(f)}
        self.leases = {}

    def trunk(self, switch, port, vlan):
        lines = self.ports[switch][port]
        allowed = next((x.split()[-1] for x in lines if x.startswith("switchport trunk allowed vlan ")), "")
        return ("switchport mode trunk" in lines and "shutdown" not in lines and str(vlan) in allowed.split(","))

    def access_vlan(self, name):
        e = self.endpoints[name]
        lines = self.ports[e["Switch"]][e["Switch port"]]
        if "shutdown" in lines or "switchport mode access" not in lines:
            return None
        return int(next(x.split()[-1] for x in lines if x.startswith("switchport access vlan ")))

    def router_path(self, name, vlan):
        if vlan is None or not self.trunk("S1", "GigabitEthernet0/1", vlan):
            return False
        if self.endpoints[name]["Switch"] == "S2":
            return self.inter_switch(vlan)
        return True

    def inter_switch(self, v):
        return self.trunk("S1", "GigabitEthernet0/2", v) and self.trunk("S2", "GigabitEthernet0/1", v)

    def permit(self, v, p):
        return v not in self.inbound or acl_decision(self.acls[self.inbound[v]], p)

    def lease(self, name):
        v = self.access_vlan(name)
        if v not in self.pools or not self.router_path(name, v):
            return None
        if not self.permit(v, Packet("udp", "0.0.0.0", "255.255.255.255", 68, 67)):
            return None
        net, gateway, dns = self.pools[v]
        for candidate in net.hosts():
            if any(a <= candidate <= b for a, b in self.excluded):
                continue
            if any(str(candidate) == le[0] for le in self.leases.values()):
                continue
            self.leases[name] = (str(candidate), gateway, dns)
            return self.leases[name]
        return None

    def address(self, name):
        if name == "DNS01":
            return self.endpoints[name]["IPv4 assignment"].split("/")[0]
        return self.leases[name][0]

    def exchange(self, source, target, proto, port=None):
        sv, dv = self.access_vlan(source), self.access_vlan(target)
        if sv is None or dv is None:
            return False
        if sv == dv:
            return self.endpoints[source]["Switch"] == self.endpoints[target]["Switch"] or self.inter_switch(sv)
        if not self.router_path(source, sv) or not self.router_path(target, dv):
            return False
        src, dst = self.address(source), self.address(target)
        if proto == "icmp":
            forward = Packet(proto, src, dst, icmp="echo")
            reverse = Packet(proto, dst, src, icmp="echo-reply")
        else:
            forward = Packet(proto, src, dst, 49152, port)
            reverse = Packet(proto, dst, src, port, 49152)
        return self.permit(sv, forward) and self.permit(dv, reverse)

    def baseline(self):
        for name, endpoint in self.endpoints.items():
            if endpoint["IPv4 assignment"] == "DHCP":
                self.lease(name)


class TestNetwork(unittest.TestCase):
    def setUp(self):
        self.n = Network()
        self.n.baseline()

    def test_16_distinct_leases_correct_subnets(self):
        self.assertEqual(len(self.n.leases), 16)
        self.assertEqual(len({row[0] for row in self.n.leases.values()}), 16)
        for name, (ip, gw, dns) in self.n.leases.items():
            vlan = int(self.n.endpoints[name]["VLAN"])
            self.assertIn(IP(ip), self.n.vlans[vlan])
            self.assertGreaterEqual(int(ip.split(".")[-1]), 50)
            self.assertEqual(gw, self.n.gateway[vlan])
            self.assertEqual(dns, self.n.address("DNS01"))

    def test_same_vlan_across_trunk(self):
        self.assertTrue(self.n.exchange("IT-01", "IT-03", "icmp"))

    def test_department_to_department(self):
        self.assertTrue(self.n.exchange("IT-01", "HR-01", "icmp"))

    def test_department_dns_and_intranet_http_route(self):
        self.assertTrue(self.n.exchange("FINANCE-01", "DNS01", "udp", 53))
        self.assertTrue(self.n.exchange("IT-01", "DNS01", "tcp", 80))

    def test_guest_dns_allowed_over_udp_and_tcp(self):
        for protocol in ("udp", "tcp"):
            self.assertTrue(self.n.exchange("GUEST-01", "DNS01", protocol, 53))

    def test_guest_own_gateway_ping_allowed(self):
        self.assertTrue(self.n.permit(40, Packet("icmp", self.n.address("GUEST-01"), self.n.gateway[40], icmp="echo")))

    def test_guest_other_dns_and_department_access_denied(self):
        self.assertFalse(self.n.exchange("GUEST-01", "HR-01", "icmp"))
        self.assertFalse(self.n.exchange("GUEST-01", "HR-01", "udp", 53))
        self.assertFalse(self.n.exchange("GUEST-01", "DNS01", "tcp", 80))

    def test_guest_same_vlan_still_allowed(self):
        self.assertTrue(self.n.exchange("GUEST-01", "GUEST-03", "icmp"))

    def test_fault_incorrect_access_vlan(self):
        switches = self.n.switches.copy()
        switches["S2"] = switches["S2"].replace("description IT endpoint\nswitchport mode access\nswitchport access vlan 10", "description IT endpoint\nswitchport mode access\nswitchport access vlan 20", 1)
        altered = Network(switches=switches)
        lease = altered.lease("IT-03")
        self.assertIsNotNone(lease)
        self.assertIn(IP(lease[0]), Net("192.168.20.0/24"))
        self.assertEqual(self.n.access_vlan("IT-03"), 10)

    def test_fault_missing_trunk_vlan(self):
        switches = self.n.switches.copy()
        switches["S2"] = switches["S2"].replace("10,20,30,40,50", "10,20,40,50", 1)
        altered = Network(switches=switches)
        self.assertIsNone(altered.lease("FINANCE-03"))
        self.assertIsNotNone(altered.lease("FINANCE-01"))
        self.assertIn("FINANCE-03", self.n.leases)


if __name__ == "__main__":
    unittest.main(verbosity=2)
