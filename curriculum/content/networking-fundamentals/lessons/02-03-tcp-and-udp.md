---
title: TCP and UDP
module: 2
position: 3
minutes: 25
objectives:
  - Explain what ports are and name common well-known ports
  - Describe how TCP gives reliable, ordered delivery, including the three-way handshake
  - Explain when connectionless UDP is the better choice
skills: [network-models]
sources:
  - title: "RFC 9293: Transmission Control Protocol (TCP)"
    url: https://www.rfc-editor.org/rfc/rfc9293
  - title: "RFC 768: User Datagram Protocol"
    url: https://www.rfc-editor.org/rfc/rfc768
  - title: "IANA: Service Name and Transport Protocol Port Number Registry"
    url: https://www.iana.org/assignments/service-names-port-numbers/service-names-port-numbers.xhtml
---

## Why this matters

IP gets packets to the right **computer**, but a computer runs many programs at once: a browser, a messenger, an email app. The **transport layer** delivers data to the right **program**, and decides how careful to be about it. Choosing between TCP and UDP, and knowing which ports services use, matters for configuring firewalls, debugging connections and building networked software.

## Ports

A **port** is a number from 0 to 65535 that identifies a program or service on a host. A connection is identified by the **IP address plus the port** at each end, for example `203.0.113.10:443`.

- **Servers** listen on agreed **well-known ports**, so clients know where to connect.
- **Clients** use a temporary port picked by the operating system (often a high number, such as 52344) for each connection.

Common well-known ports (registered with IANA):

| Port | Protocol | Service |
| --- | --- | --- |
| 22 | TCP | SSH (secure remote login) |
| 25 | TCP | SMTP (sending email between servers) |
| 53 | UDP and TCP | DNS |
| 67, 68 | UDP | DHCP |
| 80 | TCP | HTTP |
| 443 | TCP (and UDP for HTTP/3) | HTTPS |
| 3389 | TCP | Remote Desktop |

## TCP: reliable and ordered

**TCP** (Transmission Control Protocol) makes an unreliable network look like a reliable stream of bytes:

- **Connection:** before sending data, the two sides set up a connection with a **three-way handshake**.
- **Sequence numbers:** every byte is numbered, so the receiver can put segments back in order.
- **Acknowledgements:** the receiver confirms what it got; anything not confirmed in time is **sent again**.
- **Flow and congestion control:** the sender slows down if the receiver or the network can't keep up.

### The three-way handshake

```text
Client                                   Server (port 443)
  | ---- SYN (let's talk, my number is x) ---->  |
  | <--- SYN-ACK (OK, mine is y; got x) ------   |
  | ---- ACK (got y) ------------------------->  |
  |        connection established; data flows     |
```

When they're done, each side closes its half of the connection (with FIN segments).

All this makes TCP reliable but adds some delay: a round trip for the handshake, and waiting for lost data to be resent. That's the right trade-off for web pages, file downloads, email and SSH, where every byte must arrive correctly.

## UDP: fast and simple

**UDP** (User Datagram Protocol) just sends **datagrams**: no connection, no acknowledgements, no ordering, no resending. Its header is only 8 bytes (TCP's is at least 20).

That's better when:

- **Speed matters more than perfection:** in a video call or online game, a late packet is useless; it's better to skip it than to wait for it to be resent.
- **The exchange is tiny:** a DNS question and answer usually fit in one datagram each, so setting up a connection would double the time.
- **The application handles reliability itself:** for example **QUIC**, the protocol under HTTP/3, runs over UDP and adds its own reliability and encryption.

| | TCP | UDP |
| --- | --- | --- |
| Connection | Yes (handshake) | No |
| Delivery guaranteed | Yes, lost data is resent | No |
| Order guaranteed | Yes | No |
| Overhead | Higher | Lower |
| Used for | Web, email, file transfer, SSH | DNS, video calls, games, streaming, DHCP, QUIC |

## Example: what's on the wire when you open a website

1. Your browser asks DNS for the server's address: a **UDP** datagram to port **53**.
2. It opens a **TCP** connection to port **443**: SYN, SYN-ACK, ACK.
3. TLS encryption is set up and the HTTPS request and response travel over that connection.
4. If a segment is lost on the way, TCP resends it, and the page still arrives complete.

## Try it

On Windows, open a terminal and run `netstat -an`; on macOS or Linux run `netstat -an` or `ss -tan`. Find lines in the state `ESTABLISHED`. What remote ports do you see most often, and which services do they belong to?

## Summary

- Ports (0–65535) identify programs; servers listen on well-known ports, clients use temporary ones.
- TCP sets up a connection (SYN, SYN-ACK, ACK) and guarantees complete, ordered delivery by numbering, acknowledging and resending.
- UDP sends independent datagrams with no guarantees, but with less delay and overhead.
- TCP for web, email and file transfer; UDP for DNS, real-time media, games and QUIC.

## Key terms

- **Port:** A number that identifies a program or service on a host.
- **TCP:** A connection-oriented transport protocol with reliable, ordered delivery.
- **UDP:** A connectionless transport protocol without delivery guarantees.
- **Three-way handshake:** The SYN, SYN-ACK, ACK exchange that opens a TCP connection.
- **Acknowledgement:** A message confirming that data was received.
- **Datagram:** A self-contained message sent with UDP.
