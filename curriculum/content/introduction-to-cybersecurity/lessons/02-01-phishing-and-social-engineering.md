---
title: Phishing and social engineering
module: 2
position: 1
minutes: 30
objectives:
  - Explain how social engineering exploits trust, urgency and authority
  - Recognise the warning signs of phishing emails, messages, calls and QR codes
  - Read a link's real domain before clicking
  - Respond correctly to a suspected phishing message, including after clicking
skills: [identity-authentication]
sources:
  - title: "CISA: Recognize and Report Phishing"
    url: https://www.cisa.gov/secure-our-world/recognize-and-report-phishing
  - title: "UK NCSC: Phishing attacks, defending your organisation"
    url: https://www.ncsc.gov.uk/guidance/phishing
  - title: "FTC: How to Recognize and Avoid Phishing Scams"
    url: https://consumer.ftc.gov/articles/how-recognize-and-avoid-phishing-scams
---

## Why this matters

Why break through a firewall when you can simply ask someone for their password? **Social engineering** attacks people rather than computers, and **phishing** is its most common form. A large share of breaches start with a person who clicked, typed a password into a fake page or followed a convincing instruction. The good news is that the warning signs are learnable, and a quick report can protect a whole organisation.

## How social engineering works

Attackers use the same levers that make people helpful and efficient:

| Lever | What it sounds like |
| --- | --- |
| **Urgency** | "Your account will be closed in 24 hours." |
| **Authority** | "This is the director. I need this payment made before my meeting." |
| **Fear** | "Suspicious login detected. Verify now or lose access." |
| **Curiosity or greed** | "You've received a refund", "See who viewed your profile" |
| **Helpfulness** | "Hi, I'm from IT, I just need your code to fix your mailbox." |
| **Familiarity** | A message that seems to come from a friend or a service you use |

The goal is to make you act **before you think**.

## The many forms of phishing

| Form | Channel | Example |
| --- | --- | --- |
| Phishing | Email, sent to many | A fake "delivery failed" email with a link to a fake login page |
| Spear phishing | Email, targeted at one person, researched | An email mentioning your real manager and project |
| Business email compromise | Email to finance staff | "Our bank details have changed; please pay the invoice to this new account" |
| Smishing | SMS and messengers | "Your parcel is held, pay the customs fee here" |
| Vishing | Phone calls | A fake bank employee asks you to read out a code you've just received |
| Quishing | QR codes | A sticker over a parking meter's QR code leads to a fake payment page |

Attackers increasingly use AI to write fluent messages without spelling mistakes, and even to imitate voices. So don't rely on poor grammar as a sign; look at **what the message asks you to do**.

## Warning signs

- An unexpected message asks you to **log in, pay, open an attachment, or share a code**.
- Pressure to act **immediately**, or to **keep it secret**.
- The **sender address** doesn't match the organisation (the display name says "Bank Support", the address is something else).
- A **link** whose real address doesn't belong to the organisation.
- A **request to change payment details**, or to pay with gift cards or cryptocurrency.
- A greeting like "Dear customer" from a service that knows your name, or details that are slightly off.
- **Any** request for a one-time code. A real service never asks you to read out the code it sent you.

## Reading a link's real domain

Before clicking, hover over the link (on a computer) or press and hold it (on a phone) to see the real address. Then find the **registered domain**: the part just before the first single `/`, read **from the right**.

| Link | Real domain | Safe? |
| --- | --- | --- |
| `https://www.paypal.com/signin` | paypal.com | Yes |
| `https://paypal.com.account-check.example/login` | account-check.example | No: "paypal.com" is just a subdomain of the attacker's domain |
| `https://login.microsoftonline.com/` | microsoftonline.com | Yes (a real Microsoft domain) |
| `https://micros0ft-support.example/` | micros0ft-support.example | No: zero instead of "o", and an unrelated domain |
| `https://secure-bank.example@evil.example/` | evil.example | No: everything before `@` is ignored as a "user name" |

Attackers also register look-alike domains using similar letters from other alphabets (for example, a Cyrillic "а" that looks like a Latin "a"). The safest habit: **don't log in through links in messages at all**. Type the address yourself or use your bookmark or the official app. A password manager helps too: it won't fill in your password on a fake domain, which is a useful warning.

## What to do

**If you suspect a message:**

1. Don't click, reply, scan or open attachments.
2. Check through a **separate channel**: call the person on a number you already know, or log in by typing the site's address yourself.
3. **Report it**: use your organisation's "report phishing" button or tell IT. At home, use your email provider's report function, and your country's reporting service if there is one.

**If you already clicked or typed a password:**

1. Don't hide it. Report it **immediately**; minutes matter, and nobody good at security blames people for reporting.
2. Change the password on the real site (and anywhere you reused it), and check that MFA is on.
3. If you entered card details, call your bank. If you ran an attachment, disconnect the device from the network and tell IT.

> [!NOTE]
> Organisations reduce phishing damage with layers: email filtering, MFA that resists phishing (next lesson), training with realistic practice exercises, and a culture where reporting is quick and blame-free. People are the last layer, not the only one.

## Try it

1. Find the real domain: `https://accounts.google.com.security-alert.example/verify`, `https://github.com/login`, `https://support.apple.com@verify-id.example/`.
2. Look through your spam folder (don't click anything). Find two phishing attempts and list their warning signs.
3. Your "director" emails: "I'm in a meeting, buy five gift cards and send me the codes, it's urgent." List the levers used and what you'd do.
4. Write a three-step "if you clicked" guide for your family.

## Summary

- Social engineering uses urgency, authority, fear, curiosity and helpfulness to make people act before they think.
- Phishing comes by email, SMS, phone and QR code; AI makes messages more convincing.
- Judge a message by what it asks: log in, pay, open, or share a code. Never share one-time codes.
- Read links from the right to find the real domain; better, go to the site yourself.
- Report quickly, especially if you clicked.

## Key terms

- **Social engineering:** Manipulating people into revealing information or taking harmful actions.
- **Phishing:** Fraudulent messages that try to steal credentials, money or access.
- **Spear phishing:** Phishing targeted at a specific person using researched details.
- **Business email compromise:** Fraud that impersonates executives or suppliers to redirect payments.
- **Registered domain:** The domain an organisation actually owns, such as example.com.
