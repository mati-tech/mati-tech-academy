---
title: How the internet reaches you
module: 4
position: 1
minutes: 25
objectives:
  - Explain what the internet is and how data travels across it
  - Explain IP addresses, routers and internet service providers in plain words
  - Describe what DNS does when you type a web address
  - Explain what HTTPS protects and what it doesn't
skills: [internet-basics]
sources:
  - title: "MDN: How does the Internet work?"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Howto/Web_mechanics/How_does_the_Internet_work
  - title: "Cloudflare Learning Center: What is DNS?"
    url: https://www.cloudflare.com/learning/dns/what-is-dns/
---

## Why this matters

You type an address, press Enter, and a page from the other side of the world appears in under a second. Understanding the steps in between helps you fix "no internet" problems, understand security warnings, and later build websites and apps of your own.

## The internet is a network of networks

A **network** is two or more computers connected so they can exchange data. Your home Wi-Fi is a small network. The **internet** is millions of networks connected to each other.

Three pieces get your data out of your home and across the world:

- **Router:** the box that connects your home network to the outside world and forwards data to the right place. Routers all over the internet pass data along, network to network.
- **Modem:** turns the signal on your phone line, cable or fibre into data your router understands. It is often built into the same box as the router.
- **ISP (internet service provider):** the company you pay for internet access. Its routers connect to other ISPs' routers, and together they form the internet.

### IP addresses

Every device on the internet needs an address so data can find it, like a postal address. This is its **IP address**, for example `203.0.113.10`. A newer format, IPv6, uses longer addresses like `2001:db8::1` because the world ran out of the shorter ones.

### Packets

Data doesn't travel as one big piece. It's split into small **packets**, each labelled with the destination IP address. Routers pass each packet along towards its destination, and the receiving computer puts them back together in order.

## DNS: the internet's phone book

People remember names like `wikipedia.org`; computers need IP addresses. **DNS** (the Domain Name System) translates one into the other.

When you type an address, your computer looks up its IP address:

1. **The browser and the operating system check their memory (cache).** If you visited the site recently, they already know the address.
2. **If not, they ask a DNS resolver**, usually run by your ISP or a public DNS service.
3. **The resolver finds the answer** by asking a chain of DNS servers: one that knows where `.org` names are kept, then the server responsible for `wikipedia.org` itself.
4. **The answer comes back**, and everyone along the way remembers it for a while so the next lookup is faster.

## Browsers, websites and servers

Once your computer knows the IP address:

1. Your **browser** (the client) connects to the **web server** at that address.
2. It sends a request: "please send me the home page". The rules for this conversation are called **HTTP**.
3. The server sends back the page: text, images, styles and scripts.
4. Your browser assembles and displays it.

### HTTPS and the padlock

**HTTPS** is HTTP with **encryption**: nobody between you and the server (on public Wi-Fi, at the ISP) can read or change what you send and receive. Browsers show this with a padlock or a similar icon.

> [!WARNING]
> HTTPS means the **connection** is private. It does **not** mean the website is honest. Scam sites use HTTPS too. Always check the address itself, for example `bank-security-check.example` is not your bank.

## Example: opening wikipedia.org

1. You type `wikipedia.org` and press Enter.
2. DNS translates the name into an IP address.
3. Your request travels in packets: laptop → home router → your ISP → other networks → Wikipedia's servers.
4. The server sends the page back over HTTPS, in packets, by a similar route.
5. Your browser puts it together and shows it, usually within a second.

## Try it

Open any website and click the padlock (or the icon left of the address). Find out who the site's certificate was issued to. Does the name match the site you meant to visit?

## Summary

- The internet is a network of networks, joined by routers and run by ISPs.
- Every device has an IP address; data travels in packets addressed to it.
- DNS turns names like `wikipedia.org` into IP addresses.
- The browser asks a web server for a page using HTTP; HTTPS encrypts that conversation.
- The padlock means the connection is private, not that the site is trustworthy.

## Key terms

- **Internet:** The worldwide network of connected networks.
- **Router:** A device that forwards data between networks.
- **ISP:** The company that provides your internet access.
- **IP address:** The numeric address of a device on a network.
- **Packet:** A small piece of data sent across a network.
- **DNS:** The system that translates domain names into IP addresses.
- **HTTPS:** The encrypted version of the protocol browsers use to talk to web servers.
