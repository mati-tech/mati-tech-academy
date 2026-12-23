---
title: Industrial IoT
module: 6
position: 2
minutes: 35
objectives:
  - Explain OT systems and the Purdue model
  - Read data from Modbus and OPC UA
  - Secure industrial connections
skills: [iot-architecture-connectivity, iot-security-operations]
sources:
  - title: "Modbus Organization: Modbus application protocol specification"
    url: https://www.modbus.org/specs.php
  - title: "OPC Foundation: OPC UA"
    url: https://opcfoundation.org/about/opc-technologies/opc-ua/
  - title: "ISA/IEC 62443 series of standards"
    url: https://www.isa.org/standards-and-publications/isa-standards/isa-iec-62443-series-of-standards
---

## Why this matters

Factories, power plants, water utilities and oil fields have been automated for decades with PLCs, SCADA and industrial networks: **operational technology** (OT). Industrial IoT (IIoT) connects this world to analytics and the cloud for predictive maintenance, energy optimisation and quality improvement. It also brings IT risks into systems where failures can injure people, damage equipment or stop production.

## The OT world

- **PLCs** (programmable logic controllers) run control logic in real time; **RTUs** collect data at remote sites.
- **HMI** and **SCADA** systems let operators monitor and control processes; **historians** (OSIsoft/AVEVA PI, others) store process data.
- **MES** (manufacturing execution systems) connect production to ERP.
- Priorities differ from IT: **safety and availability first**, then integrity, then confidentiality. Equipment lives 15–30 years; patching often needs planned shutdowns.

The **Purdue model** describes layers: Level 0 (sensors, actuators), Level 1 (controllers), Level 2 (supervisory: HMI, SCADA), Level 3 (site operations: MES, historians), an **industrial DMZ**, then Levels 4–5 (enterprise IT, cloud). IIoT data should flow **up through the DMZ**, not via direct connections from the internet to PLCs.

## Industrial protocols

- **Modbus** (RTU over serial, TCP over Ethernet): simple, old (1979), widespread; reads and writes numbered registers; **no authentication or encryption**.
- **OPC UA**: modern, platform-independent, with information models, subscriptions, and built-in security (certificates, signing, encryption); OPC UA PubSub over MQTT for cloud integration.
- Others: PROFINET, EtherNet/IP, EtherCAT (fieldbuses), DNP3 and IEC 61850 (utilities), MQTT with **Sparkplug B** for IIoT data.

Reading Modbus data means knowing the device's **register map**: which addresses hold which values, their data types, scaling and byte order. A gateway decoding raw holding registers from an energy meter:

```python
import struct

# Raw 16-bit holding registers as returned by "read holding registers" (function 3) from address 0
registers = [0x4365, 0x6666, 0x0000, 0x0BB8, 0x0000, 0x2A4E, 0x3F6B, 0x851F, 0x01F3, 0xFFF6]

register_map = [   # name, start address, type, scale, unit  (from the meter's manual)
    ("voltage_l1", 0, "float32", 1, "V"),
    ("power_active", 2, "uint32", 1, "W"),
    ("energy_total", 4, "uint32", 0.01, "kWh"),
    ("power_factor", 6, "float32", 1, ""),
    ("frequency", 8, "uint16", 0.1, "Hz"),
    ("temperature_offset", 9, "int16", 0.1, "°C"),
]

def decode(regs, addr, kind):
    if kind == "uint16": return regs[addr]
    if kind == "int16": return struct.unpack(">h", struct.pack(">H", regs[addr]))[0]
    raw = struct.pack(">HH", regs[addr], regs[addr + 1])          # big-endian words, high word first
    return struct.unpack(">f" if kind == "float32" else ">I", raw)[0]

for name, addr, kind, scale, unit in register_map:
    value = decode(registers, addr, kind) * scale
    print(f"{name:20} {value:12.3f} {unit}")

swapped = struct.unpack(">f", struct.pack(">HH", registers[1], registers[0]))[0]
print(f"\nvoltage with word order swapped by mistake: {swapped:.3e} V")
```

```text
voltage_l1                229.400 V
power_active             3000.000 W
energy_total              108.300 kWh
power_factor                0.920 
frequency                  49.900 Hz
temperature_offset         -1.000 °C

voltage with word order swapped by mistake: 2.718e+23 V
```

Word order (which register holds the high half of a 32-bit value) varies between vendors; reading it wrong gives nonsense values like the last line, a common integration bug. Validate decoded values against the device display during commissioning.

## Securing IIoT

- Follow **IEC 62443**: divide the plant into **zones and conduits** with security levels, restrict traffic between them.
- Never expose PLCs or Modbus to the internet (search engines like Shodan list thousands that are); use **one-way data flows** (data diodes or read-only gateways) where possible.
- Connect cloud services via the **industrial DMZ** with brokers and gateways that the OT team controls; outbound-only connections.
- Read-only by default: writing setpoints from the cloud needs strong justification, authorisation, safety review and local interlocks.
- Monitor OT networks with passive tools (Claroty, Nozomi, Dragos, Kaspersky Industrial CyberSecurity) that understand industrial protocols.
- Remember real attacks: Stuxnet (2010), Ukraine power grid attacks (2015, 2016), Triton targeting safety systems (2017).
- In Russia, many industrial facilities are **critical information infrastructure** under 187-FZ with FSTEC requirements.

## Common mistakes

- **Direct cloud connections into PLCs.**
- **Writing control commands** from analytics systems without safety review.
- **Wrong register maps and byte order.**
- **Patching OT like IT** (rebooting controllers during production).
- **IT security tools** that disrupt sensitive OT devices with active scanning.

## Try it

A plant wants predictive maintenance for 40 motors using data already in PLCs and adding vibration sensors. Propose an architecture.

Possible answer: vibration sensors (wireless or wired) feed an edge gateway on the OT network that computes features; PLC data (current, speed, temperature) is read via OPC UA from the SCADA/historian at Level 3 rather than polling PLCs directly; an edge broker in the industrial DMZ sends data outbound over MQTT/TLS to the cloud or on-premises analytics; models produce maintenance recommendations to the CMMS; no write path from cloud to PLCs; zones and conduits per IEC 62443, OT monitoring, and change management with the plant engineering team.

## Summary

- OT (PLCs, SCADA, historians, MES) prioritises safety and availability; the Purdue model and industrial DMZ structure connectivity.
- Modbus is simple and insecure (register maps, scaling, byte order); OPC UA adds information models and security; Sparkplug B standardises MQTT for IIoT.
- Secure IIoT with IEC 62443 zones and conduits, outbound-only data flows via the DMZ, read-only defaults and OT-aware monitoring.

## Key terms

- **OT:** Operational technology, systems controlling physical processes.
- **PLC:** Programmable logic controller.
- **SCADA:** Supervisory control and data acquisition.
- **Purdue model:** A layered reference architecture for industrial networks.
- **Modbus register map:** The documented meaning of a device's registers.
- **Zones and conduits:** IEC 62443 segmentation concepts.
