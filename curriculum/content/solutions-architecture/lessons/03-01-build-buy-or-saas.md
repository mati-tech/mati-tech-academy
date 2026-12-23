---
title: Build, buy or SaaS
module: 3
position: 1
minutes: 35
objectives:
  - Evaluate build-versus-buy decisions
  - Assess vendor and lock-in risk
  - Plan customisation and integration of packages
skills: [solution-requirements-design, solution-quality-tradeoffs]
sources:
  - title: "Wikipedia: Make-or-buy decision"
    url: https://en.wikipedia.org/wiki/Make-or-buy_decision
  - title: "Martin Fowler: Utility vs strategic dichotomy"
    url: https://martinfowler.com/bliki/UtilityVsStrategicDichotomy.html
  - title: "Wardley maps (Simon Wardley)"
    url: https://learnwardleymapping.com/
---

## Why this matters

For most business needs, someone already sells software that does 80% of it: CRM, HR, accounting, ticketing, e-commerce, document management. Building your own is slower and needs a team forever; buying brings licence costs, dependency on a vendor and the struggle of fitting your processes to someone else's product. The decision affects cost, speed and flexibility for many years, and architects are expected to make it on evidence, not habit.

## Where the capability sits

A useful first question (from Martin Fowler's utility vs strategic distinction and Wardley mapping): is this capability a **differentiator** or a **commodity**?

- **Commodity / utility** (payroll, email, accounting, HR, ticketing): everyone needs it, nobody wins customers with it. **Buy or SaaS**, and adapt your process to the product.
- **Differentiating** (a bank's credit scoring, a logistics company's routing optimisation, the core of your product): this is where you compete. **Build** (or heavily extend), and keep control.
- In between: buy a platform and build differentiating parts on top (a commerce platform with your own pricing engine).

## Comparing options

| Factor | Build | Buy (licensed, self-hosted) | SaaS |
|---|---|---|---|
| Time to value | Slow | Medium (installation, configuration) | Fast |
| Fit to needs | Exact | Configurable within limits | Within product limits |
| Up-front cost | Development team | Licences + implementation | Low |
| Ongoing cost | Team to maintain and run | Support fees, infrastructure, upgrades | Subscription per user/usage (grows with you) |
| Control (roadmap, data, hosting) | Full | Medium | Low |
| Operations | Yours | Yours | Vendor's |
| Risk | Delivery risk, key people | Vendor viability, upgrade pain | Vendor viability, price rises, data location, lock-in |

## Lock-in and vendor risk

Lock-in isn't always bad (it's the price of using a product's strengths), but it should be a conscious choice. Assess:

- **Data portability**: can you export all data in usable formats? Through an API or only via the vendor?
- **Integration standards**: open APIs, standard protocols (SAML/OIDC, SCIM, webhooks).
- **Contract terms**: price increase caps, term length, exit assistance, data deletion, service levels, liability.
- **Vendor viability**: financial health, customer base, roadmap; and in some markets, **sanctions and availability risk**: since 2022, many Russian organisations lost access to Western SaaS and had to migrate quickly, and Russian regulations favour domestic software for state bodies and critical infrastructure (the register of Russian software, import substitution requirements).
- **Data residency**: where data is stored and processed (152-FZ localisation, GDPR transfers).

## Customising packages

The biggest hidden cost of bought software is **customisation**: heavy modifications make every upgrade a project and can lock you into an old version. Prefer configuration over code; keep custom logic outside the package (in your own services calling its APIs); follow the vendor's extension points; and challenge process requirements ("do we really need our own approval workflow, or can we adopt the product's?").

## Common mistakes

- **Building commodities** because "our process is special".
- **Buying for a differentiator** and losing the ability to compete.
- **Comparing licence price with nothing**, ignoring implementation, integration and internal effort.
- **Heavy customisation** of packages.
- **No exit plan** for critical SaaS.

## Try it

A regional bank needs a new customer onboarding system with identity verification, document checks and a credit decision. Which parts would you buy, and which would you build?

Possible answer: buy or use as a service the commodity and specialised-but-standard parts: identity verification through national systems (in Russia, ESIA/Gosuslugi and the Unified Biometric System where applicable), document recognition (OCR), a workflow/BPM platform for onboarding steps, e-signature; build the differentiating parts: credit decision logic and risk models (the bank's competitive advantage and regulator-scrutinised), and the customer experience layer if it's a strategic channel. Integrate through APIs with clear contracts; check vendors against regulatory requirements (data localisation, certified cryptography, domestic software preferences) and plan exit options.

## Summary

- Decide by whether a capability differentiates you (build or extend) or is a commodity (buy or SaaS).
- Compare time to value, fit, up-front and ongoing cost, control, operations and risk, including vendor viability, sanctions, data residency and lock-in.
- Keep packages close to standard; put custom logic outside them and plan exits for critical SaaS.

## Key terms

- **Build vs buy:** Developing in-house versus acquiring software.
- **SaaS:** Software as a service, run by the vendor.
- **Commodity capability:** A function that doesn't differentiate the business.
- **Lock-in:** Dependence that makes switching costly.
- **Customisation:** Changes to a package beyond configuration.
- **Exit plan:** How to move away from a vendor if needed.
