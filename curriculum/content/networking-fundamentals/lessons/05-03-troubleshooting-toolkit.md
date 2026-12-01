---
title: Troubleshooting toolkit
module: 5
position: 3
minutes: 45
objectives:
  - Check a host's network settings with ipconfig or ip
  - Test reachability with ping and find where a path breaks with traceroute
  - Check names with nslookup and ports with Test-NetConnection or nc
  - Capture and filter traffic with Wireshark
  - Troubleshoot step by step, from the bottom layer up
skills: [network-troubleshooting]
sources:
  - title: "Wireshark User's Guide"
    url: https://www.wireshark.org/docs/wsug_html_chunked/
  - title: "Wireshark wiki: Display filters"
    url: https://wiki.wireshark.org/DisplayFilters
  - title: "Microsoft Learn: ping command"
    url: https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/ping
  - title: "Microsoft Learn: tracert command"
    url: https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/tracert
  - title: "Microsoft Learn: Test-NetConnection"
    url: https://learn.microsoft.com/en-us/powershell/module/nettcpip/test-netconnection
---

## Why this matters

"The internet doesn't work" can mean a loose cable, a Wi-Fi problem, a wrong gateway, a DNS failure, a firewall rule or a broken website. Guessing wastes hours. A handful of standard tools, used in the right order, finds the cause in minutes. They're the same tools used in help desks, network operations centres and cloud support.

## The tools

| Task | Windows | macOS | Linux |
| --- | --- | --- | --- |
| Show addresses, mask, gateway, DNS | `ipconfig /all` | `ifconfig`, `netstat -rn`, `scutil --dns` | `ip addr`, `ip route`, `resolvectl status` |
| Test reachability | `ping` | `ping` | `ping` |
| Show the path | `tracert` | `traceroute` | `traceroute` or `tracepath` |
| Test DNS | `nslookup` | `nslookup`, `dig` | `nslookup`, `dig` |
| Test a TCP port | `Test-NetConnection host -Port 443` (PowerShell) | `nc -vz host 443` | `nc -vz host 443` |
| Show connections | `netstat -an` | `netstat -an` | `ss -tan` |
| Capture traffic | Wireshark | Wireshark | Wireshark, `tcpdump` |

### ping

`ping` sends ICMP echo requests and measures the replies:

```text
ping 192.168.1.1         (Windows sends 4 by default)
ping -c 4 192.168.1.1    (macOS and Linux keep going until Ctrl + C, unless you give -c)
```

Each reply shows the **time** in milliseconds (the round-trip time). At the end you get a summary with **packet loss**. Read the result as:

- **Replies:** the path to that address and back works (layers 1–3).
- **"Request timed out" / no reply:** the device is off, unreachable, or **a firewall blocks ping**. Many servers and Windows PCs block it by default, so no reply doesn't always mean the device is down.
- **"Destination host unreachable":** usually there's no route, or no device answers ARP on the local network.
- **High or varying times, or loss:** congestion or a weak Wi-Fi signal.

### traceroute / tracert

`traceroute` shows each router on the path. It sends packets with TTL 1, then 2, then 3…; each router where the TTL runs out sends back a "time exceeded" message, revealing itself (lesson 2).

```text
tracert example.com          (Windows)
traceroute example.com       (macOS, Linux)
```

Each line is one hop, with three round-trip times. Lines with `* * *` mean that router didn't answer (often normal: many routers don't reply to traceroute). If every line after a certain hop is `* * *` and the destination never appears, the path may break there.

### nslookup and port tests

- `nslookup example.com` checks that the name resolves (the DNS lesson).
- A website can be reachable by ping but its service blocked: test the actual **port**. In PowerShell, `Test-NetConnection example.com -Port 443` shows `TcpTestSucceeded : True` when the connection opens; on macOS and Linux, `nc -vz example.com 443` reports success or failure.

## A step-by-step method

Work from the bottom up (the layer model from module 2), and stop where the first test fails:

| Step | Test | If it fails, suspect… |
| --- | --- | --- |
| 1. Physical / link | Cable plugged in, link light on, Wi-Fi connected | Cable, port, Wi-Fi signal or password |
| 2. Own settings | `ipconfig /all`: a sensible address, mask, gateway, DNS? `169.254.x.x`? | DHCP |
| 3. Local network | `ping` the default gateway | Wi-Fi/switch, wrong subnet, gateway down |
| 4. Beyond the router | `ping 8.8.8.8` or `ping 1.1.1.1` (public IP addresses) | Router's internet connection, provider |
| 5. Names | `nslookup example.com`, `ping example.com` | DNS server settings |
| 6. Service | Test the port; open the website | Firewall, the service itself |

Change **one thing at a time** and write down what you did (the troubleshooting method from Computer Fundamentals).

## Wireshark: seeing the packets

**Wireshark** is a free packet analyser. It captures the frames passing through a network interface and shows every layer, decoded. (On Windows, the installer also installs **Npcap**, which it needs to capture.)

1. Start Wireshark, double-click your active interface (the one with a moving activity line), and do something on the network.
2. Stop the capture with the red square.
3. Type a **display filter** in the bar at the top and press Enter:

| Filter | Shows |
| --- | --- |
| `dns` | DNS questions and answers |
| `icmp` | ping traffic |
| `arp` | ARP requests and replies |
| `tcp.port == 443` | HTTPS traffic |
| `ip.addr == 192.168.1.1` | Traffic to or from that address |
| `tcp.flags.syn == 1` | TCP connection attempts |

4. Click a packet: the middle pane shows each layer (frame, Ethernet, IP, TCP or UDP, application), exactly the encapsulation from module 2. Expand a layer to see its fields: MAC addresses, IP addresses, ports, TTL.

> [!WARNING]
> Capture only on networks you own or have permission to analyse. Capturing other people's traffic without permission can be illegal, and captures may contain private data, so don't share them carelessly.

## Example: "the website won't open"

1. Wi-Fi is connected; `ipconfig` shows `192.168.1.20/24`, gateway `192.168.1.1`, DNS `192.168.1.1`. Settings look fine.
2. `ping 192.168.1.1`: replies. The local network works.
3. `ping 1.1.1.1`: replies. The internet connection works.
4. `nslookup example.com`: "DNS request timed out". **Found it.**
5. `nslookup example.com 1.1.1.1`: works. So the router's DNS service is failing; as a workaround, set the computer's DNS server to a public resolver, then fix (restart, update) the router.

## Try it

Run steps 1–5 of the method on your own computer and note each result. Then run `tracert` or `traceroute` to a website in another country: how many hops are there, and where does the round-trip time jump?

## Summary

- `ipconfig /all` or `ip addr` / `ip route` show a host's settings; `169.254.x.x` means no DHCP.
- `ping` tests reachability (a firewall may block it); `traceroute` shows the path hop by hop.
- `nslookup` tests names; `Test-NetConnection` or `nc` tests a port.
- Troubleshoot bottom-up: link, settings, gateway, public IP, names, service.
- Wireshark captures and decodes packets; display filters like `dns`, `arp`, `tcp.port == 443` find what you need.

## Key terms

- **ping:** A tool that tests reachability with ICMP echo messages.
- **Round-trip time:** The time for a packet to reach a destination and the reply to come back.
- **traceroute:** A tool that lists the routers on the path to a destination.
- **Packet capture:** Recording the frames passing through a network interface.
- **Display filter:** A Wireshark expression that shows only matching packets.
