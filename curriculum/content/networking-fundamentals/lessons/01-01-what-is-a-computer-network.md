---
title: What is a computer network?
module: 1
position: 1
minutes: 20
preview: true
objectives:
  - Define a computer network and name its basic parts
  - Describe common uses of networks
  - Explain what a protocol is and why networks need them
skills: [network-models]
sources:
  - title: "MDN: How does the Internet work?"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Howto/Web_mechanics/How_does_the_Internet_work
  - title: "RFC 1122: Requirements for Internet Hosts, Communication Layers"
    url: https://www.rfc-editor.org/rfc/rfc1122
---

## Why this matters

Almost nothing in tech works alone anymore. Websites, apps, online games, bank transfers, smart TVs and cloud storage all depend on computers talking to each other. Network skills are needed by system administrators, cloud and DevOps engineers, security specialists and software developers, and they're the first thing to check when "the internet doesn't work".

## What a network is

A **computer network** is two or more devices connected so they can exchange data. The devices on a network are called **nodes**; a device that sends or receives data for its own use (a laptop, a phone, a server, a printer) is a **host**.

Every network has the same basic parts:

| Part | What it is | Examples |
| --- | --- | --- |
| **Hosts** | Devices that send and receive data | Laptops, phones, servers, printers, cameras |
| **Network devices** | Devices that move data between hosts | Switches, routers, Wi-Fi access points |
| **Media** | What the signal travels over | Copper cable, fibre optic cable, radio (Wi-Fi, mobile) |
| **Protocols** | The rules for communicating | Ethernet, Wi-Fi, IP, TCP, HTTP, DNS |

## What networks are used for

- **Sharing resources:** one printer, one file server or one internet connection for a whole office.
- **Communication:** email, messengers, video calls.
- **Accessing services:** websites, online banking, streaming, cloud storage.
- **Connecting things:** sensors, cameras and machines in homes and factories (the **Internet of Things**).

## Protocols: the rules of the conversation

Two people can only talk if they share a language and some manners: who speaks first, how to say "I didn't hear that". Computers need the same, but written down exactly. A **protocol** is an agreed set of rules for how devices format, send, receive and confirm data.

Protocols are published as open standards so that devices from any manufacturer can work together: a Samsung phone can load a page from a server running Linux through a router made by any company. The internet's protocols are published by the **IETF** (Internet Engineering Task Force) as documents called **RFCs**; Ethernet and Wi-Fi are standardised by the **IEEE**.

No single protocol does everything. Each solves one part of the problem (carrying signals, finding the right device, delivering data reliably, presenting a web page), and they're stacked on top of each other. Module 2 shows how.

## Clients, servers and peers

- In the **client–server** model, clients request services and servers provide them: your browser and a web server, your mail app and a mail server.
- In a **peer-to-peer** model, devices share directly with each other as equals, as in some file-sharing and video-call systems.

## Example: printing in a small office

Five laptops and a printer are connected to a Wi-Fi router.

1. A laptop (host) sends a print job over Wi-Fi (radio media) to the router.
2. The router passes it on to the printer (another host).
3. Protocols decide how the data is packaged, addressed to the printer, checked for errors and confirmed.

The same router also connects the office to the internet, so it's the boundary between their **local network** and the rest of the world.

## Try it

List the networks you used today (home Wi-Fi, mobile data, a university network…). For one of them, name the hosts you saw, the network device that connected them, and the media.

## Summary

- A network is two or more connected devices exchanging data.
- It's made of hosts, network devices, media and protocols.
- Networks share resources, carry communication and provide access to services.
- Protocols are agreed rules; open standards (IETF RFCs, IEEE) let any vendor's devices work together.
- Protocols are layered, each solving one part of the problem.

## Key terms

- **Computer network:** Two or more connected devices that exchange data.
- **Host:** A device such as a laptop or server that sends and receives data.
- **Media:** The physical path a signal travels over: cable, fibre or radio.
- **Protocol:** An agreed set of rules for communicating.
- **RFC:** A document that defines an internet standard, published by the IETF.
