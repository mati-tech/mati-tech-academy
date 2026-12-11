---
title: Packet capture with tcpdump and Wireshark
module: 4
position: 2
minutes: 30
objectives:
  - Capture traffic with tcpdump using capture filters
  - Filter and follow conversations in Wireshark with display filters
  - Use Wireshark statistics to get an overview of a capture
  - Handle captures legally and safely
skills: [network-traffic-analysis]
sources:
  - title: "tcpdump manual page"
    url: https://www.tcpdump.org/manpages/tcpdump.1.html
  - title: "Wireshark User's Guide: Display filters"
    url: https://www.wireshark.org/docs/wsug_html_chunked/ChWorkBuildDisplayFilterSection.html
  - title: "Wireshark wiki: Sample captures"
    url: https://wiki.wireshark.org/SampleCaptures
---

## Why this matters

Logs tell you what systems **say** happened; packets show what **actually** crossed the wire. Packet capture is how you prove a firewall rule works, find why an application can't connect, and investigate suspicious traffic. Wireshark is the most widely used tool for it, and reading captures is a core skill for network and SOC analysts.

## Rules first

Packet captures can contain passwords, personal data and private messages. Capture only on networks and systems you're authorised to monitor, keep captures only as long as needed, store them securely, and don't share them casually. Sample captures for practice are available from the Wireshark wiki. Captures of real malware traffic (for example from malware-traffic-analysis.net) can contain live malware: open them only in an isolated lab VM.

## Capturing with tcpdump

On servers there's usually no graphical interface, so you capture with `tcpdump` and analyse the file later:

```bash
sudo tcpdump -D                                   # list interfaces
sudo tcpdump -i eth0 -nn port 53                  # show DNS traffic live, no name lookups
sudo tcpdump -i eth0 -nn -c 100 host 10.10.70.10  # 100 packets to or from one host
sudo tcpdump -i eth0 -nn -w web.pcap 'tcp port 443 and not net 10.10.99.0/24'
tcpdump -nn -r web.pcap | head                    # read a saved file
```

The expression at the end is a **capture filter** (BPF syntax): `host`, `net`, `port`, `tcp`, `udp`, combined with `and`, `or`, `not`. It decides what gets **recorded**, which keeps files small on busy links. Add `-C 100 -W 10` to rotate files (ten files of about 100 MB) for longer captures.

## Analysing in Wireshark

Open the `.pcap` in Wireshark (or capture directly). **Display filters** decide what's **shown** and use a different syntax from capture filters:

| Display filter | Shows |
| --- | --- |
| `ip.addr == 10.10.10.21` | Traffic to or from that address |
| `tcp.port == 443` | TCP traffic on port 443 |
| `dns` | DNS queries and answers |
| `dns.qry.name contains "example"` | DNS lookups for names containing "example" |
| `http.request` | HTTP requests (unencrypted) |
| `tls.handshake.extensions_server_name` | TLS handshakes showing the server name (SNI) |
| `tcp.flags.syn == 1 && tcp.flags.ack == 0` | Connection attempts (useful to spot scans) |
| `tcp.analysis.flags` | Retransmissions and other TCP problems |
| `!(arp or dns)` | Everything except ARP and DNS |

Useful features:

- **Follow → TCP Stream** (right-click a packet): reconstructs a whole conversation, such as an HTTP request and response.
- **Statistics → Conversations / Endpoints:** who talked to whom, and how much. Sort by bytes to find big transfers.
- **Statistics → Protocol Hierarchy:** which protocols are in the capture; unexpected ones stand out.
- **File → Export Objects → HTTP:** extract files transferred over unencrypted HTTP.
- **Time display format:** set to "Seconds since previous displayed packet" to see regular intervals.

## A way to investigate a capture

1. **Overview:** protocol hierarchy, conversations, endpoints. What's normal for this network?
2. **Focus:** filter to the suspicious host or time.
3. **DNS first:** which names did the host look up just before the suspicious connections?
4. **Follow streams** for clear-text protocols; for TLS, note the server name, certificate and amount of data.
5. **Write down** times, addresses, ports, names and packet numbers as evidence.

Most traffic today is encrypted, so you'll often analyse **metadata** (who, when, how much, which server name) rather than content. That is still very revealing.

## Common mistakes

- **Mixing up capture and display filter syntax** (`port 53` vs `udp.port == 53`).
- **Capturing everything** on a busy link and filling the disk.
- **Capturing in the wrong place**: on a switch, you only see your own traffic unless you use a mirror (SPAN) port or a network tap.
- **Opening untrusted captures** on your everyday computer.

## Try it

1. Capture your own DNS traffic while visiting two websites: `sudo tcpdump -i any -nn -w dns.pcap port 53`. Open it in Wireshark with the filter `dns.flags.response == 0`. Which names were looked up?
2. Which display filter shows only connection attempts to port 22?

Possible answers: 1. You'll see the sites' names plus many others (content networks, analytics, update checks): a single page triggers many lookups. 2. `tcp.dstport == 22 && tcp.flags.syn == 1 && tcp.flags.ack == 0`.

## Summary

- Capture only where authorised; protect and limit captures; analyse malware captures in isolation.
- tcpdump with BPF capture filters records traffic on servers (`-w` to save, `-r` to read).
- Wireshark display filters, Follow Stream and Statistics turn a capture into answers.
- Investigate from overview to focus, starting with DNS, and record evidence.

## Key terms

- **Packet capture (pcap):** A recording of network packets.
- **Capture filter:** A BPF expression choosing which packets are recorded.
- **Display filter:** A Wireshark expression choosing which recorded packets are shown.
- **SPAN port / network tap:** Ways to copy switch traffic to a monitoring device.
- **SNI:** The server name a client sends at the start of a TLS connection.
