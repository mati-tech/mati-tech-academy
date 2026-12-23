---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Design a solution from a brief
  - Show the course outcomes in a final quiz
skills: [solution-requirements-design, solution-quality-tradeoffs, solution-communication-governance]
sources:
  - title: "AWS Well-Architected Framework"
    url: https://aws.amazon.com/architecture/well-architected/
  - title: "The C4 model"
    url: https://c4model.com/
---

## You've reached the end

You can now work as a solutions architect: understand the problem before the technology; write measurable quality scenarios and record constraints and assumptions; compare options with weighted criteria and record decisions as ADRs, separating one-way from two-way doors; choose architecture styles, integration patterns and data stores that fit the team and domain; decide build, buy or SaaS with lock-in in mind; estimate load, latency, availability and cost with quick arithmetic; design security, compliance and data residency in; plan migrations incrementally; document with C4 and design documents; communicate with stakeholders and write honest proposals; run lightweight governance; and keep architectures evolving with fitness functions and managed debt. The final quiz checks the ideas; the capstone asks you to design and defend a real solution.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Role and requirements | Frame problems, write quality scenarios, make and record decisions |
| 2. Building blocks | Choose styles, integration patterns and data stores |
| 3. Designing for qualities | Decide build/buy/SaaS, design for scale and reliability with numbers |
| 4. Security, cost and change | Threat-model, estimate TCO, plan migrations |
| 5. Communicating and governing | Document with C4, write proposals and estimates, run reviews |
| 6. Putting it together | Design end to end, protect qualities with fitness functions |

## A design checklist

Before presenting any solution, check that you can answer:

- What business outcome does it serve, and how will success be measured?
- Which quality scenarios drive the design, and how does the design meet each (with numbers)?
- What are the main decisions, alternatives and reasons (ADRs), and which are one-way doors?
- Where does each kind of data live, who owns it, and does placement meet residency and compliance rules?
- How does it integrate, and what happens when each dependency fails?
- What does it cost over three to five years, and what drives that cost?
- How will it be deployed, monitored, supported and recovered?
- How do we get from today to the target (migration, cut-over, pilots)?
- What are the top risks and the plan for each?

## Where to go next

- **Courses here:** System Design, Software Architecture, Cloud Architecture and Design, Web APIs with Python and FastAPI, Advanced Database Design and Performance, IT Project Management.
- **Certifications:** AWS Certified Solutions Architect (Associate/Professional), Microsoft Azure Solutions Architect Expert, Google Professional Cloud Architect, TOGAF Enterprise Architecture.
- **Practice:** take a system you know (at work or a public service) and write its context and container diagrams, top five quality scenarios and three ADRs; then propose one improvement with a cost estimate.

## Key terms

- **Quality attribute scenario:** A measurable statement of a quality requirement.
- **ADR:** Architecture decision record.
- **TCO:** Total cost of ownership.
- **Strangler fig:** Incremental replacement behind a façade.
- **Fitness function:** An automated check of an architectural characteristic.
