---
title: Clients, servers and HTTP
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Describe what happens when a browser loads a page
  - Read an HTTP request and an HTTP response
  - Explain common methods (GET, POST) and status codes (200, 301, 404, 500)
skills: [web-how-it-works]
sources:
  - title: "MDN: Overview of HTTP"
    url: https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Overview
  - title: "MDN: What are browser developer tools? (status codes in the Network panel)"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Howto/Tools_and_setup/What_are_browser_developer_tools
  - title: "MDN: HTTP response status codes"
    url: https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status
---

## Why this matters

Every website you'll build is a conversation between two programs: a **browser** asking for things and a **server** answering. When a page is slow, broken or shows "404", the reason is somewhere in that conversation. Understanding it is the foundation for everything else in this course, from HTML to fetching data with JavaScript.

## Clients and servers

In Computer Fundamentals you met the **client–server model**. On the web:

- The **client** is usually your **browser** (Chrome, Firefox, Safari, Edge). It asks for resources and displays them.
- The **server** is a computer running a **web server** program. It waits for requests and sends back files or data.

A web page isn't one file. A typical page is an **HTML** file (the content and structure), one or more **CSS** files (the look), **JavaScript** files (the behaviour), plus images and fonts. The browser requests each of them separately.

## HTTP: the language of the web

Browsers and servers talk using **HTTP** (HyperText Transfer Protocol). Today almost every site uses **HTTPS**, the same conversation encrypted so nobody in between can read or change it.

HTTP is a simple **request → response** exchange. Each request gets exactly one response.

### A request

When you open `https://example.com/about`, your browser sends something like this:

```text
GET /about HTTP/1.1
Host: example.com
Accept: text/html
Accept-Language: en
```

- **Method:** `GET`, "please give me".
- **Path:** `/about`, which resource on the server.
- **Headers:** extra information as `Name: value` lines, such as which site (`Host`) and which formats and languages the browser accepts.

### A response

The server answers:

```text
HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
Content-Length: 5320

<!doctype html>
<html lang="en">
  ...
```

- **Status line:** `200 OK`, the result.
- **Headers:** information about the response, such as the type of content (`text/html`) and its size.
- **Body:** the actual content, here the HTML of the page.

> [!NOTE]
> Modern HTTP/2 and HTTP/3 send these messages in a compact binary form, but the meaning (methods, paths, headers, status codes, body) is exactly the same. The text form above is how developer tools display it.

## Methods

The method says what the client wants to do:

| Method | Meaning | Example |
| --- | --- | --- |
| `GET` | Get a resource | Load a page, an image, a list of products |
| `POST` | Send data to the server | Submit a sign-up form, post a comment |
| `PUT` / `PATCH` | Replace / update something | Edit your profile |
| `DELETE` | Delete something | Remove a photo |

Typing an address and clicking links always sends `GET`. Forms usually send `POST`.

## Status codes

The three-digit status code tells you what happened. The first digit gives the category:

| Range | Meaning | Common codes |
| --- | --- | --- |
| **2xx** | Success | `200 OK` |
| **3xx** | Go somewhere else | `301 Moved Permanently`, `304 Not Modified` (use your cached copy) |
| **4xx** | The **client** asked for something wrong | `400 Bad Request`, `403 Forbidden`, `404 Not Found` |
| **5xx** | The **server** failed | `500 Internal Server Error`, `503 Service Unavailable` |

A useful rule: **4xx means check your request** (a typo in the address, a missing file); **5xx means the server has a problem**.

## Example: loading a simple page

You open `https://example.com/`. The page uses one stylesheet and one image:

| # | Request | Response |
| --- | --- | --- |
| 1 | `GET /` | `200 OK`, HTML. The browser reads it and finds a stylesheet and an image |
| 2 | `GET /style.css` | `200 OK`, CSS |
| 3 | `GET /logo.png` | `200 OK`, image |
| 4 | `GET /favicon.ico` | `404 Not Found`, no tab icon, but the page still works |

The browser starts drawing as soon as it has the HTML and CSS. One missing file doesn't stop the whole page.

## Try it

Open any website, then open the developer tools (**F12**, or **Ctrl + Shift + I**; on a Mac **Cmd + Option + I**) and choose the **Network** tab. Reload the page. Find the first request: what is its method and status code? How many requests did the page make in total? (You'll explore the tools properly in lesson 3.)

## Summary

- The browser (client) requests resources; the web server responds.
- HTTP is a request → response exchange; HTTPS is the encrypted version.
- A request has a method, a path and headers; a response has a status code, headers and a body.
- `GET` fetches, `POST` sends data.
- 2xx success, 3xx redirect, 4xx client error, 5xx server error.

## Key terms

- **HTTP:** The protocol browsers and servers use to exchange requests and responses.
- **Request:** A message from the client asking for a resource or action.
- **Response:** The server's answer, with a status code, headers and usually a body.
- **Method:** The action a request asks for, such as GET or POST.
- **Status code:** A three-digit number saying how the request went, such as 200 or 404.
- **Header:** A `Name: value` line with extra information about a request or response.
