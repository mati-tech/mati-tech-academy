---
title: Web servers and reverse proxies
module: 3
position: 1
minutes: 40
objectives:
  - Configure nginx as a web server and reverse proxy
  - Set up TLS certificates
  - Troubleshoot HTTP errors
skills: [core-network-services, network-troubleshooting]
sources:
  - title: "nginx documentation: ngx_http_proxy_module"
    url: https://nginx.org/en/docs/http/ngx_http_proxy_module.html
  - title: "Mozilla SSL Configuration Generator"
    url: https://ssl-config.mozilla.org/
  - title: "MDN: HTTP response status codes"
    url: https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status
---

## Why this matters

Most business applications are web applications, and in front of almost all of them sits a web server or **reverse proxy** (nginx, Apache, HAProxy, Caddy, IIS, cloud load balancers). It terminates TLS, routes requests to back ends, serves static files, adds security headers and logs every request. When it's misconfigured, users see certificate warnings, 502 errors or endless redirects, and the cause is often in a few lines of configuration.

## Reverse proxy configuration

A typical nginx site that redirects HTTP to HTTPS, terminates TLS and proxies to two application servers:

```nginx
upstream crm_app {
    server 10.20.10.11:8080 max_fails=3 fail_timeout=10s;
    server 10.20.10.12:8080 max_fails=3 fail_timeout=10s;
    keepalive 32;
}

server {
    listen 80;
    server_name crm.example.ru;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl;
    http2 on;
    server_name crm.example.ru;

    ssl_certificate     /etc/nginx/tls/crm.example.ru/fullchain.pem;   # server cert + intermediates
    ssl_certificate_key /etc/nginx/tls/crm.example.ru/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    add_header Strict-Transport-Security "max-age=31536000" always;

    client_max_body_size 25m;                      # uploads larger than this get 413

    location /static/ { root /srv/crm; expires 7d; }

    location / {
        proxy_pass http://crm_app;
        proxy_http_version 1.1;
        proxy_set_header Connection "";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;   # so the app knows the user used HTTPS (avoids redirect loops)
        proxy_connect_timeout 5s;
        proxy_read_timeout 60s;                       # slow back-end responses beyond this become 504
    }
}
```

Always test before reloading: `nginx -t && systemctl reload nginx` (reload keeps existing connections; a failed test leaves the running config untouched).

## Certificates

- Use certificates from a public CA for public sites (Let's Encrypt with automatic renewal via ACME/certbot, or commercial CAs; Russian organisations may also use certificates from the national Russian Trusted Root CA, which Yandex Browser and Atom trust but Chrome, Firefox and Safari don't by default) and from an **internal CA** for internal services.
- Serve the **full chain** (server certificate plus intermediates); a missing intermediate works in some browsers and fails in others and in tools like curl.
- Names must match: the certificate's **Subject Alternative Names** must include the hostname users type.
- **Monitor expiry** (lesson 5.1); expired certificates are among the most common outages.

You can see what clients check by running a TLS server and client locally: one valid certificate, one for the wrong name, one expired:

```python
import datetime as dt, socket, ssl, tempfile, threading, os
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec

now = dt.datetime.now(dt.timezone.utc)
tmp = tempfile.mkdtemp()
def pem(obj, name, key=False):
    p = os.path.join(tmp, name)
    data = obj.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()) if key else obj.public_bytes(serialization.Encoding.PEM)
    open(p, "wb").write(data); return p

ca_key = ec.generate_private_key(ec.SECP256R1())
ca_name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "Example Internal CA")])
ca = (x509.CertificateBuilder().subject_name(ca_name).issuer_name(ca_name).public_key(ca_key.public_key())
      .serial_number(1).not_valid_before(now - dt.timedelta(days=1)).not_valid_after(now + dt.timedelta(days=365))
      .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
      .add_extension(x509.KeyUsage(digital_signature=True, key_cert_sign=True, crl_sign=True, content_commitment=False, key_encipherment=False,
                                   data_encipherment=False, key_agreement=False, encipher_only=False, decipher_only=False), critical=True)
      .add_extension(x509.SubjectKeyIdentifier.from_public_key(ca_key.public_key()), critical=False)
      .sign(ca_key, hashes.SHA256()))
ca_file = pem(ca, "ca.pem")

def server_cert(name, not_after):
    key = ec.generate_private_key(ec.SECP256R1())
    cert = (x509.CertificateBuilder().subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, name)])).issuer_name(ca_name)
            .public_key(key.public_key()).serial_number(x509.random_serial_number())
            .not_valid_before(now - dt.timedelta(days=30)).not_valid_after(not_after)
            .add_extension(x509.SubjectAlternativeName([x509.DNSName(name)]), critical=False)
            .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(ca_key.public_key()), critical=False)
            .sign(ca_key, hashes.SHA256()))
    return pem(cert, name + ".pem"), pem(key, name + ".key", key=True)

def run_server(port, certfile, keyfile):
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); ctx.load_cert_chain(certfile, keyfile)
    srv = socket.create_server(("127.0.0.1", port))
    def loop():
        while True:
            conn, _ = srv.accept()
            try:
                with ctx.wrap_socket(conn, server_side=True) as s:
                    s.recv(1024); s.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\nok")
            except (ssl.SSLError, OSError):
                pass
    threading.Thread(target=loop, daemon=True).start()

run_server(18443, *server_cert("localhost", now + dt.timedelta(days=90)))
run_server(18444, *server_cert("crm.example.ru", now + dt.timedelta(days=90)))
run_server(18445, *server_cert("localhost", now - dt.timedelta(days=2)))

client = ssl.create_default_context(cafile=ca_file)
for port, label in [(18443, "valid certificate"), (18444, "certificate for another name"), (18445, "expired certificate")]:
    try:
        with socket.create_connection(("127.0.0.1", port)) as raw, client.wrap_socket(raw, server_hostname="localhost") as s:
            s.sendall(b"GET / HTTP/1.1\r\nHost: localhost\r\n\r\n")
            status = s.recv(100).split(b"\r\n")[0].decode()
            print(f"{label:30} -> {s.version()}, {status}")
    except ssl.SSLCertVerificationError as e:
        print(f"{label:30} -> FAILED: {e.verify_message}")
```

```text
valid certificate              -> TLSv1.3, HTTP/1.1 200 OK
certificate for another name   -> FAILED: Hostname mismatch, certificate is not valid for 'localhost'.
expired certificate            -> FAILED: certificate has expired
```

Browsers show the same three outcomes as a padlock, "your connection is not private: NET::ERR_CERT_COMMON_NAME_INVALID" and "NET::ERR_CERT_DATE_INVALID". From the command line, `openssl s_client -connect host:443 -servername host` shows the chain and `openssl x509 -noout -dates -ext subjectAltName` shows validity and names.

## HTTP errors at the proxy

| Code | Meaning | Usual cause |
|---|---|---|
| 301/302 loops | Too many redirects | App redirects to HTTPS because it doesn't see `X-Forwarded-Proto`; mismatched redirect rules |
| 400 | Bad request | Headers too large (huge cookies), malformed requests |
| 401/403 | Unauthorised / forbidden | Authentication or permissions, IP allow-lists, file permissions |
| 404 | Not found | Wrong `root`/`location`, wrong virtual host (check `server_name` and the Host header) |
| 413 | Payload too large | `client_max_body_size` |
| 499 (nginx) | Client closed connection | Users or upstream proxies gave up waiting |
| **502** Bad Gateway | Proxy couldn't get a valid response | Back end down, wrong port, connection refused, back end crashed mid-response |
| **503** | Service unavailable | No healthy back ends, maintenance, rate limits |
| **504** Gateway Timeout | Back end too slow | `proxy_read_timeout` exceeded; slow database or app |

The proxy's **error log** (`/var/log/nginx/error.log`) usually says exactly what happened ("connect() failed (111: Connection refused) while connecting to upstream", "upstream timed out (110)"), and the **access log** records status, bytes, upstream address and timings if you add `$upstream_addr $upstream_response_time $request_time` to the log format.

## Common mistakes

- **Missing intermediate certificates.**
- **Not passing X-Forwarded-Proto**, causing redirect loops.
- **Reloading without `nginx -t`.**
- **Manual certificate renewal** that someone forgets.
- **Treating 502/504 as network problems** when the back end is down or slow.

## Try it

After a deployment, users get 502 errors on `crm.example.ru` for some requests but not others. The nginx error log shows "connect() failed (111: Connection refused) while connecting to upstream, upstream: http://10.20.10.12:8080". What do you do?

Possible answer: one of the two back ends (10.20.10.12) isn't accepting connections on 8080: the new version failed to start there or listens on a different port. Check on that server (`ss -tlnp | grep 8080`, `systemctl status crm`, application logs), fix or roll back; meanwhile nginx marks it failed after `max_fails`, but proper active health checks (or removing it from the upstream) would stop users hitting it. Afterwards, add a deployment check that verifies each back end responds before it receives traffic.

## Summary

- Reverse proxies terminate TLS, route to upstreams, serve static content and add headers; test configs before reloading.
- Serve full certificate chains with matching SANs, automate renewal and monitor expiry; clients reject wrong names and expired certificates.
- Map HTTP errors to causes (redirect loops, 413, 502, 503, 504) and read the proxy's error and access logs.

## Key terms

- **Reverse proxy:** A server that receives client requests and forwards them to back ends.
- **Upstream:** A back-end server group behind a proxy.
- **TLS termination:** Decrypting TLS at the proxy.
- **Certificate chain:** Server certificate plus intermediates up to a trusted root.
- **SAN:** Subject Alternative Name, the hostnames a certificate is valid for.
- **502 / 504:** Bad gateway / gateway timeout.
