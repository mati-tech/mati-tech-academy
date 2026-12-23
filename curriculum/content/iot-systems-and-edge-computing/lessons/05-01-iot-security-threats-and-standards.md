---
title: IoT security threats and standards
module: 5
position: 1
minutes: 35
objectives:
  - Describe common IoT attacks
  - Apply baseline security standards
  - Know the regulations for connected products
skills: [iot-security-operations]
sources:
  - title: "ETSI EN 303 645: Cyber Security for Consumer IoT"
    url: https://www.etsi.org/technologies/consumer-iot-security
  - title: "OWASP IoT Top 10"
    url: https://owasp.org/www-project-internet-of-things/
  - title: "NIST IR 8259: IoT device cybersecurity capability core baseline"
    url: https://csrc.nist.gov/pubs/ir/8259/a/final
  - title: "Wikipedia: Mirai (malware)"
    url: https://en.wikipedia.org/wiki/Mirai_(malware)
---

## Why this matters

IoT devices are physical, long-lived, often unattended, and frequently built by teams focused on hardware rather than security. Attackers exploit them for botnets, to reach internal networks, to spy through cameras and microphones, or to cause physical harm in industrial and medical settings. Laws now require baseline security for connected products sold in major markets.

## How IoT gets attacked

- **Default and weak credentials**: the **Mirai** botnet (2016) scanned for devices using about 60 default username/password pairs and recruited hundreds of thousands of cameras and routers for DDoS attacks reaching over 1 Tbit/s.
- **Unpatched vulnerabilities** in firmware and third-party components (old Linux kernels, BusyBox, OpenSSL), with no update mechanism.
- **Exposed services**: Telnet, debug web interfaces, open MQTT brokers and UPnP opening ports automatically.
- **Insecure communication**: plaintext MQTT or HTTP, hard-coded keys shared across devices.
- **Physical attacks**: UART/JTAG debug ports, reading flash chips to extract keys and firmware, glitching.
- **Cloud and app weaknesses**: APIs allowing access to other users' devices (broken object-level authorisation), weak account security.
- **Supply chain**: compromised components, SDKs or update servers.
- **Lateral movement**: an insecure device on a flat network becomes a foothold (a famous case involved a casino breached through an internet-connected aquarium thermometer).

## Baseline standards

**ETSI EN 303 645** (consumer IoT, the basis of many laws) lists 13 provisions, starting with the most important:

1. No universal default passwords.
2. Implement a means to manage reports of vulnerabilities (a disclosure policy).
3. Keep software updated (and state the support period).
4. Securely store sensitive security parameters.
5. Communicate securely.
6. Minimise exposed attack surfaces.
7. Ensure software integrity (secure boot, signed updates).
8. Ensure personal data is secure.
9. Make systems resilient to outages.
10. Examine system telemetry data.
11. Make it easy for users to delete personal data.
12. Make installation and maintenance easy.
13. Validate input data.

Others: **NIST IR 8259** and **SP 800-213** (US manufacturers and federal buyers), **IEC 62443** (industrial automation, lesson 6.2), the **OWASP IoT Top 10**, and **PSA Certified** / **SESIP** for chips and platforms.

## Regulations

- **UK PSTI Act** (in force April 2024): bans universal default passwords, requires a vulnerability disclosure contact and published minimum support periods for consumer connectable products.
- **EU Cyber Resilience Act** (in force December 2024; vulnerability reporting obligations from September 2026, full application from December 2027): security requirements across the lifecycle of products with digital elements, SBOMs, vulnerability handling and support periods; CE marking depends on it.
- **EU Radio Equipment Directive delegated act** (applies from August 2025): cybersecurity requirements for internet-connected radio equipment.
- **US Cyber Trust Mark**: a voluntary labelling programme for consumer IoT.
- In **Russia**, IoT systems in critical information infrastructure fall under **187-FZ** and FSTEC requirements; personal data from devices falls under **152-FZ**.

## Threat modelling a device

Use STRIDE (spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege) across the device, local interfaces, network, cloud, apps and the update path. Ask: what happens if someone has the device in their hands? If someone controls the Wi-Fi? If the cloud account is compromised?

## Common mistakes

- **Default passwords** and open debug ports in production.
- **No update mechanism** or no stated support period.
- **Shared keys** across a whole product line.
- **Ignoring the cloud and mobile app**, where many IoT breaches happen.
- **Flat networks** where cameras can reach finance servers.

## Try it

Review a smart camera design: it ships with admin/admin, uses Telnet for support, sends video to the cloud over TLS, and receives updates by downloading unsigned firmware over HTTP. List the problems and fixes.

Possible answer: universal default password (unique per-device credentials or forced setup); Telnet (remove; use authenticated, opt-in remote support); unsigned HTTP updates (sign firmware, verify signatures with secure boot, use HTTPS); also add a vulnerability disclosure policy, a published support period, secure storage of keys, minimal open ports, and consider local video processing for privacy. Several of these are legal requirements in the UK and EU.

## Summary

- IoT attacks exploit default credentials, unpatched firmware, exposed services, insecure communication, physical access, cloud APIs and supply chains.
- ETSI EN 303 645, NIST IR 8259 and IEC 62443 define baselines: no default passwords, vulnerability handling, updates, secure storage and communication.
- Laws (UK PSTI, EU CRA and RED, national rules) now require these; threat-model devices, cloud, apps and updates together.

## Key terms

- **Botnet:** A network of compromised devices controlled by attackers.
- **Universal default password:** The same password on every unit of a product.
- **Vulnerability disclosure policy:** How a vendor receives and handles security reports.
- **Support period:** How long a product will receive security updates.
- **SBOM:** Software bill of materials.
