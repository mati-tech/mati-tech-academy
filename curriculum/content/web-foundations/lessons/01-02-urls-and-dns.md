---
title: URLs and DNS
module: 1
position: 2
minutes: 25
objectives:
  - Name the parts of a URL
  - Tell absolute URLs from relative ones
  - Explain how DNS turns a domain name into an IP address
skills: [web-how-it-works]
sources:
  - title: "MDN: What is a URL?"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Howto/Web_mechanics/What_is_a_URL
  - title: "MDN: What is a domain name?"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Howto/Web_mechanics/What_is_a_domain_name
  - title: "Cloudflare Learning Center: What is DNS?"
    url: https://www.cloudflare.com/learning/dns/what-is-dns/
---

## Why this matters

Every link, image and script on a web page is found by its **URL**. Write one wrong and the image is missing or the page shows 404. And before the browser can request anything, **DNS** must find which server a name like `example.com` belongs to. Both come up constantly when you build and publish sites.

## The parts of a URL

A **URL** (Uniform Resource Locator) is the address of a resource on the web:

```text
https://www.example.com:443/blog/first-post.html?lang=en&page=2#comments
```

| Part | In the example | What it means |
| --- | --- | --- |
| **Scheme** | `https` | How to fetch it: `https`, `http`, or others like `mailto` |
| **Domain** | `www.example.com` | Which server |
| **Port** | `443` | Which "door" on the server; usually left out (443 is the default for HTTPS, 80 for HTTP) |
| **Path** | `/blog/first-post.html` | Which resource on the server |
| **Query (parameters)** | `?lang=en&page=2` | Extra `key=value` information, separated by `&` |
| **Fragment (anchor)** | `#comments` | A place inside the page; it isn't sent to the server |

### Domain names

Domain names are read from right to left:

- `.com`, `.org`, `.ru`, `.io` are **top-level domains** (TLDs).
- `example.com` is the domain someone registered.
- `www.example.com` or `shop.example.com` are **subdomains** the owner can create freely.

## Absolute and relative URLs

Inside your own site you rarely write full addresses:

| Kind | Example | Means |
| --- | --- | --- |
| **Absolute** | `https://example.com/images/logo.png` | The complete address |
| **Root-relative** | `/images/logo.png` | From the top of the current site |
| **Relative** | `images/logo.png` | From the folder of the current page |
| **Up one folder** | `../images/logo.png` | From the parent folder of the current page |

If the page `https://example.com/blog/post.html` contains `<img src="images/cat.jpg">`, the browser requests `https://example.com/blog/images/cat.jpg`. With `src="/images/cat.jpg"` it requests `https://example.com/images/cat.jpg`. Getting this wrong is the most common cause of missing images.

> [!WARNING]
> Paths on web servers are usually **case-sensitive** (many run Linux). `Logo.PNG` and `logo.png` are different files. Use lowercase file names without spaces, like `about-me.html`.

## DNS: from name to address

Computers find each other by **IP address** (like `203.0.113.10`), not by name. **DNS** (the Domain Name System) is the internet's directory that turns names into addresses. When you visit a site for the first time:

1. The browser and operating system check whether they remember the address from a recent visit (their **cache**).
2. If not, they ask a **DNS resolver**, usually run by your ISP or a public DNS service.
3. The resolver asks a chain of servers: the root servers say who handles `.com`, the `.com` servers say who handles `example.com`, and that domain's own **authoritative** server gives the answer.
4. The address comes back and is cached for a while, so the next visit skips all this.

This usually takes a fraction of a second.

### What you'll do with DNS

When you buy a domain for your own site, you add **DNS records** at your domain registrar:

| Record | Points a name to… | Example |
| --- | --- | --- |
| **A** | an IPv4 address | `example.com → 203.0.113.10` |
| **AAAA** | an IPv6 address | `example.com → 2001:db8::10` |
| **CNAME** | another name | `www.example.com → example.com` |

Hosting services such as GitHub Pages tell you exactly which records to add.

## localhost

`localhost` (or the IP address `127.0.0.1`) always means "this computer". When a development tool says your site is running at `http://localhost:5500`, the server is on your own machine, on port 5500, and nobody else can see it.

## Example: reading a URL

`https://shop.example.ru/products/shoes?size=42&color=black#reviews`

- Scheme `https`; subdomain `shop` of the domain `example.ru` (TLD `.ru`); default port 443.
- Path `/products/shoes`; parameters `size=42` and `color=black`.
- Fragment `#reviews`: the browser scrolls to the reviews section; the server never sees this part.

## Try it

1. Search for something on any website and look at the address bar. Which part of the URL holds your search words?
2. On the page `https://site.example/docs/guide/intro.html`, what full URL does each of these point to: `setup.html`, `../faq.html`, `/index.html`?

Answers for 2: `https://site.example/docs/guide/setup.html`, `https://site.example/docs/faq.html`, `https://site.example/index.html`.

## Summary

- A URL has a scheme, domain, optional port, path, optional query and optional fragment.
- Relative URLs are resolved from the current page's folder; `/` starts at the site's root; `..` goes up one folder.
- DNS turns domain names into IP addresses using caches, resolvers and a chain of DNS servers.
- A, AAAA and CNAME records connect your domain to your hosting.
- `localhost` means your own computer.

## Key terms

- **URL:** The address of a resource on the web.
- **Domain name:** A human-readable name for a server, such as example.com.
- **Query string:** The part of a URL after `?`, with key=value pairs.
- **Relative URL:** An address written relative to the current page.
- **DNS:** The system that translates domain names into IP addresses.
- **localhost:** The name for your own computer.
