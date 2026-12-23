---
title: Ethics in engineering leadership
module: 6
position: 1
minutes: 30
objectives:
  - Recognise ethical risks in technology work
  - Raise concerns effectively
  - Build ethics into team decisions
skills: [engineering-delivery-leadership, technical-direction]
sources:
  - title: "ACM Code of Ethics and Professional Conduct"
    url: https://www.acm.org/code-of-ethics
  - title: "IEEE Code of Ethics"
    url: https://www.ieee.org/about/corporate/governance/p7-8.html
  - title: "Wikipedia: Volkswagen emissions scandal"
    url: https://en.wikipedia.org/wiki/Volkswagen_emissions_scandal
---

## Why this matters

Software now decides who gets a loan, which news people see, how patients are triaged, and whether a car's emissions test is honest. Engineers wrote the "defeat device" code in the Volkswagen emissions scandal; engineers build the dark patterns that trick users into subscriptions and the systems that leak millions of records through ignored warnings. Technical leaders shape what their teams build and how, so they carry particular responsibility to notice ethical risks and act on them.

## Where ethical risks appear

- **Privacy**: collecting more data than needed, tracking without meaningful consent, weak protection of personal data.
- **Fairness and bias**: algorithms or rules that disadvantage groups (credit scoring, hiring filters, facial recognition accuracy differences).
- **Safety**: shipping known defects in systems that affect health, vehicles or infrastructure; skipping tests under deadline pressure.
- **Honesty**: misleading users (dark patterns, hidden fees), misleading regulators or customers (fake metrics, false security claims).
- **Security negligence**: knowingly leaving serious vulnerabilities unfixed.
- **Wider harms**: addictive design, misinformation amplification, environmental cost of computing, dual-use technology.
- **Workplace**: pressure to work unsustainable hours, unfair treatment, retaliation against people who raise concerns.

Professional codes (ACM, IEEE) put the public good first: avoid harm, be honest, respect privacy, be fair, and take responsibility for your work.

## Raising concerns

1. **Clarify the facts**: what exactly is the risk, who could be harmed, how likely and how badly?
2. **Raise it early and in writing** with the people who can act (your manager, product owner), framed around risk and the organisation's values and obligations: "This feature stores precise location continuously; we don't need it for the use case, it creates privacy and legal risk under 152-FZ and GDPR, and a leak would be serious. I propose storing only the city."
3. **Offer alternatives** that meet the business goal with less harm.
4. **Escalate** through internal channels (security, legal, compliance, ethics or whistleblowing lines) if the concern is serious and not addressed.
5. **Know your limits**: you may refuse to build something clearly illegal or dangerous; many jurisdictions protect whistleblowers, though protections vary, so seek advice.

## Building ethics into the team

- Include **"who could be harmed and how?"** in design reviews and RFC templates, next to security and privacy.
- **Consequence scanning** or pre-mortems: imagine the headline if this goes wrong.
- **Diverse perspectives** in reviews to spot impacts on groups unlike the team.
- **Test for bias** in data-driven systems; monitor outcomes after launch.
- **Make it safe** to raise concerns (lesson 3.3) and thank people who do.
- **Model it**: leaders who cut corners teach the team that corners can be cut.

## Common mistakes

- **"I just write the code"**: treating ethics as someone else's job.
- **Raising concerns only verbally**, with no record.
- **Objecting without alternatives.**
- **Ignoring small compromises** that accumulate.
- **Punishing people** who raise uncomfortable issues.

## Try it

Marketing asks your team to make the "cancel subscription" option hard to find and require a phone call, to reduce churn. What do you do?

Possible answer: point out the risks: it's a dark pattern that damages trust and reputation, generates complaints and support costs, and may breach consumer protection law in several jurisdictions (regulators increasingly require cancellation to be as easy as signing up). Propose alternatives that address churn honestly: an easy cancellation flow with a short exit survey, a pause option, a retention offer shown once, and analysis of why people leave. Put the concern and alternatives in writing to the product owner and, if needed, involve legal before building it.

## Summary

- Ethical risks appear in privacy, fairness, safety, honesty, security, wider social harms and the workplace; professional codes put the public good first.
- Raise concerns early, in writing, with facts, risk framing and alternatives; escalate through internal channels when needed.
- Build ethics into design reviews, consequence scanning, diverse perspectives, bias testing and a culture where raising concerns is safe and modelled by leaders.

## Key terms

- **Dark pattern:** A design that tricks users into actions against their interests.
- **Algorithmic bias:** Systematic unfair outcomes from data or algorithms.
- **Consequence scanning:** A structured look at possible harms of a product.
- **Whistleblowing:** Reporting wrongdoing through protected channels.
- **Professional code of ethics:** Principles guiding responsible professional conduct.
