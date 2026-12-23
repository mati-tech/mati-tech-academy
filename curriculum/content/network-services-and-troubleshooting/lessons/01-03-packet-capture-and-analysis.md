---
title: Packet capture and analysis
module: 1
position: 3
minutes: 35
objectives:
  - Capture traffic with tcpdump and Wireshark
  - Read TCP handshakes, resets and retransmissions
  - Use filters to find the packets that matter
skills: [network-troubleshooting]
sources:
  - title: "tcpdump and libpcap: man pages and filter syntax (pcap-filter)"
    url: https://www.tcpdump.org/manpages/pcap-filter.7.html
  - title: "Wireshark User's Guide: display filters"
    url: https://www.wireshark.org/docs/wsug_html_chunked/ChWorkBuildDisplayFilterSection.html
  - title: "RFC 9293: Transmission Control Protocol"
    url: https://www.rfc-editor.org/rfc/rfc9293
---

## Why this matters

Logs and error messages tell you what a program thinks happened. A **packet capture** shows what actually crossed the wire: whether the SYN arrived, whether the server replied, who sent the reset, how long each round trip took and which packets were lost. When two teams blame each other ("the firewall drops it" / "the application never answers"), a capture on each side settles it.

## Capturing

```bash
# Capture to a file on the server's interface, only traffic to/from one client and port 443
sudo tcpdump -i eth0 -nn -s 0 -w /tmp/case123.pcap host 10.20.5.17 and tcp port 443

# Quick look in the terminal: SYN and RST packets only
sudo tcpdump -i any -nn 'tcp[tcpflags] & (tcp-syn|tcp-rst) != 0'

# DNS queries and answers
sudo tcpdump -i eth0 -nn udp port 53
```

- `-nn` shows numbers instead of names and ports (faster, avoids DNS lookups during capture).
- Capture **filters** (BPF syntax: `host`, `net`, `port`, `tcp`, `udp`, `and/or/not`) decide what is saved; Wireshark **display filters** (`tcp.flags.reset == 1`, `tcp.analysis.retransmission`, `dns.flags.rcode != 0`, `http.response.code >= 500`, `tls.handshake.type == 1`) decide what you look at.
- Capture **on both sides** when possible (client and server, or both sides of a firewall) and compare.
- Captures can contain passwords and personal data: get permission, capture only what you need, store and delete securely.
- On Windows use Wireshark or `pktmon`; on network devices use SPAN/mirror ports or built-in capture.

## Reading TCP

- **Handshake**: `SYN` → `SYN, ACK` → `ACK`. The time between SYN and SYN-ACK is roughly one network round trip (RTT).
- **SYN with no answer, repeated** (after about 1 s, then 2 s, 4 s...): packets are dropped on the way or the reply can't come back (firewall, routing, asymmetric path).
- **SYN answered by RST**: nothing listening, or a firewall rejecting.
- **RST in the middle of a session**: one side aborted (application crash, idle timeout on a firewall or load balancer, security device).
- **Retransmissions and duplicate ACKs**: packet loss; many of them make transfers slow.
- **Zero window**: the receiver is overwhelmed and asks the sender to wait (often a slow application).
- **FIN**: normal, orderly close.

## Analysing a capture

The program below builds a small capture file in the standard pcap format (so it runs without capture privileges), then reads it back and analyses it the way you would read tcpdump output: one failed connection attempt, one refused connection, and one HTTPS session with a lost packet.

```python
import struct, socket

def packet(t, src, dst, sport, dport, flags, seq=0, ack=0, payload=b""):
    tcp = struct.pack("!HHIIBBHHH", sport, dport, seq, ack, 5 << 4, flags, 64240, 0, 0) + payload
    ip = struct.pack("!BBHHHBBH4s4s", 0x45, 0, 20 + len(tcp), 0, 0, 64, 6, 0, socket.inet_aton(src), socket.inet_aton(dst))
    frame = b"\x00" * 12 + b"\x08\x00" + ip + tcp
    return struct.pack("<IIII", int(t), int((t % 1) * 1e6), len(frame), len(frame)) + frame

SYN, ACK, RST, PSH, FIN = 0x02, 0x10, 0x04, 0x08, 0x01
C, S1, S2 = "10.20.5.17", "10.20.0.15", "10.20.0.30"
pkts = [
    packet(0.000, C, S1, 51000, 443, SYN), packet(1.003, C, S1, 51000, 443, SYN), packet(3.010, C, S1, 51000, 443, SYN),   # no reply
    packet(4.000, C, S2, 51001, 8080, SYN), packet(4.001, S2, C, 8080, 51001, RST | ACK, ack=1),                          # refused
    packet(5.000, C, S2, 51002, 443, SYN, seq=100), packet(5.012, S2, C, 443, 51002, SYN | ACK, seq=900, ack=101),
    packet(5.013, C, S2, 51002, 443, ACK, seq=101, ack=901),
    packet(5.020, C, S2, 51002, 443, PSH | ACK, seq=101, ack=901, payload=b"x" * 300),
    packet(5.033, S2, C, 443, 51002, ACK, seq=901, ack=401),
    packet(5.040, S2, C, 443, 51002, PSH | ACK, seq=901, ack=401, payload=b"y" * 1400),
    packet(5.041, S2, C, 443, 51002, PSH | ACK, seq=2301, ack=401, payload=b"y" * 1400),            # seen leaving the server (capture is on the server side) but lost before the client
    packet(5.042, S2, C, 443, 51002, PSH | ACK, seq=3701, ack=401, payload=b"y" * 1400),
    packet(5.055, C, S2, 51002, 443, ACK, seq=401, ack=2301), packet(5.056, C, S2, 51002, 443, ACK, seq=401, ack=2301),
    packet(5.270, S2, C, 443, 51002, PSH | ACK, seq=2301, ack=401, payload=b"y" * 1400),            # retransmission
    packet(5.283, C, S2, 51002, 443, ACK, seq=401, ack=5101),
    packet(5.300, C, S2, 51002, 443, FIN | ACK, seq=401, ack=5101),
]
open("case123.pcap", "wb").write(struct.pack("<IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 1) + b"".join(pkts))

# ---- read it back (as a capture tool would) ----
data = open("case123.pcap", "rb").read()
off, seen, rows, syn_time = 24, set(), [], {}
names = [(FIN, "F"), (SYN, "S"), (RST, "R"), (PSH, "P"), (ACK, ".")]
while off < len(data):
    ts_s, ts_us, incl, _ = struct.unpack("<IIII", data[off:off + 16]); frame = data[off + 16: off + 16 + incl]; off += 16 + incl
    ip = frame[14:]; ihl = (ip[0] & 15) * 4; src, dst = socket.inet_ntoa(ip[12:16]), socket.inet_ntoa(ip[16:20])
    sport, dport, seq, ack, _, flags = struct.unpack("!HHIIBB", ip[ihl:ihl + 14]); plen = len(ip) - ihl - 20
    t = ts_s + ts_us / 1e6
    note = ""
    key = (src, sport, dst, dport, seq, plen)
    if flags & SYN and not flags & ACK:
        conn = (src, sport, dst, dport)
        note = "SYN retry after %.1fs, no answer" % (t - syn_time[conn]) if conn in syn_time else ""
        syn_time.setdefault(conn, t)
    elif flags & SYN and flags & ACK:
        note = "RTT ≈ %.0f ms" % ((t - syn_time[(dst, dport, src, sport)]) * 1000)
    elif flags & RST:
        note = "reset: nothing listening / rejected"
    elif plen and key in seen:
        note = "RETRANSMISSION"
    elif not plen and rows and rows[-1][1] == f"{src}.{sport} > {dst}.{dport}" and rows[-1][3] == ack and not flags & FIN:
        note = "duplicate ACK (data missing)"
    seen.add(key)
    fl = "".join(c for b, c in names if flags & b)
    rows.append((t, f"{src}.{sport} > {dst}.{dport}", fl, ack, plen, note))
for t, conv, fl, ack, plen, note in rows:
    print(f"{t:7.3f} {conv:34} [{fl:3}] len {plen:<5} {note}")
```

```text
  0.000 10.20.5.17.51000 > 10.20.0.15.443  [S  ] len 0     
  1.003 10.20.5.17.51000 > 10.20.0.15.443  [S  ] len 0     SYN retry after 1.0s, no answer
  3.010 10.20.5.17.51000 > 10.20.0.15.443  [S  ] len 0     SYN retry after 3.0s, no answer
  4.000 10.20.5.17.51001 > 10.20.0.30.8080 [S  ] len 0     
  4.001 10.20.0.30.8080 > 10.20.5.17.51001 [R. ] len 0     reset: nothing listening / rejected
  5.000 10.20.5.17.51002 > 10.20.0.30.443  [S  ] len 0     
  5.012 10.20.0.30.443 > 10.20.5.17.51002  [S. ] len 0     RTT ≈ 12 ms
  5.013 10.20.5.17.51002 > 10.20.0.30.443  [.  ] len 0     
  5.020 10.20.5.17.51002 > 10.20.0.30.443  [P. ] len 300   
  5.033 10.20.0.30.443 > 10.20.5.17.51002  [.  ] len 0     
  5.040 10.20.0.30.443 > 10.20.5.17.51002  [P. ] len 1400  
  5.041 10.20.0.30.443 > 10.20.5.17.51002  [P. ] len 1400  
  5.042 10.20.0.30.443 > 10.20.5.17.51002  [P. ] len 1400  
  5.055 10.20.5.17.51002 > 10.20.0.30.443  [.  ] len 0     
  5.056 10.20.5.17.51002 > 10.20.0.30.443  [.  ] len 0     duplicate ACK (data missing)
  5.270 10.20.0.30.443 > 10.20.5.17.51002  [P. ] len 1400  RETRANSMISSION
  5.283 10.20.5.17.51002 > 10.20.0.30.443  [.  ] len 0     
  5.300 10.20.5.17.51002 > 10.20.0.30.443  [F. ] len 0
```

Three stories in 18 packets: the first server never answered (the SYN was retried after 1 s and again 2 s later, so look for a firewall drop or routing problem); the second refused port 8080 immediately (service not running there); the third session worked but lost one segment, which the client signalled with duplicate ACKs and the server resent about 230 ms later. A few retransmissions are normal; many of them, or long gaps, explain "slow" transfers.

## Wireshark tips

- **Statistics → Conversations** and **Endpoints** show who talks to whom and how much.
- **Follow → TCP Stream** reassembles a session (for unencrypted protocols).
- **Expert Information** lists retransmissions, resets, zero windows and malformed packets.
- **Time display**: "seconds since previous displayed packet" reveals gaps.
- For TLS, you see the handshake (SNI, certificate, version) but not the content unless you have session keys (`SSLKEYLOGFILE` for browsers you control).

## Common mistakes

- **Capturing everything** on a busy server and drowning in data (use capture filters).
- **Capturing on only one side** and guessing about the other.
- **Name resolution during capture**, which is slow and adds DNS traffic.
- **Leaving captures with sensitive data** lying around.
- **Treating any retransmission as the problem**; look at rates and timing.

## Try it

Users say file downloads from a server stall for several seconds at random. A capture on the client shows the server's packets arriving, then gaps of 1–3 seconds followed by retransmitted segments. What does this suggest, and what's next?

Possible answer: packet loss between server and client, with recovery by retransmission timeout (gaps of a second or more) rather than fast retransmit; next, capture on the server side at the same time to see whether packets leave the server and are lost on the path, check interface error counters and duplex/speed on switch ports along the way, look for a congested link or a faulty Wi-Fi segment, and check for MTU problems if large packets in particular go missing (lesson 5.3).

## Summary

- Capture with tcpdump or Wireshark using capture filters, on both sides when possible, respecting privacy.
- Read TCP: handshakes and RTT, unanswered SYNs (drops), RSTs (refused or aborted), retransmissions and duplicate ACKs (loss), zero windows (slow receiver), FINs (normal close).
- Use display filters, conversations, stream following and expert info to find the packets that matter.

## Key terms

- **pcap:** The standard packet capture file format.
- **Capture filter / display filter:** Filters applied while capturing / while viewing.
- **RTT:** Round-trip time.
- **Retransmission:** Resending a segment that wasn't acknowledged.
- **Duplicate ACK:** Repeated acknowledgement signalling missing data.
- **RST:** A TCP reset that aborts a connection.
