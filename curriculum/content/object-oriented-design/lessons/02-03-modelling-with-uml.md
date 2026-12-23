---
title: Modelling with UML
module: 2
position: 3
minutes: 30
objectives:
  - Draw class diagrams with associations and multiplicities
  - Draw sequence diagrams
  - Use diagrams to communicate, not to over-specify
skills: [oo-modelling]
sources:
  - title: "PlantUML: class diagrams"
    url: https://plantuml.com/class-diagram
  - title: "PlantUML: sequence diagrams"
    url: https://plantuml.com/sequence-diagram
  - title: "Martin Fowler: UML as sketch"
    url: https://martinfowler.com/bliki/UmlAsSketch.html
---

## Why this matters

Design discussions go faster with a picture. A whiteboard sketch of five classes and their relationships, or of the messages exchanged when a user checks out, exposes misunderstandings in minutes. UML (Unified Modeling Language) gives a shared notation; most teams use a small part of it, as **sketches**.

## Class diagrams

A class box shows name, attributes and operations. Visibility: `+` public, `-` private, `#` protected. Relationships:

| Relationship | Notation | Meaning |
|---|---|---|
| Association | line (arrow for navigability) | One object knows another (Customer — Order) |
| Multiplicity | `1`, `0..1`, `*`, `1..*` on line ends | How many (one customer has many orders) |
| Aggregation | hollow diamond | Whole–part where parts can exist alone (Team ◇— Player) |
| Composition | filled diamond | Parts live and die with the whole (Order ◆— OrderLine) |
| Generalisation | hollow triangle arrow | Inheritance (Card ▷ PaymentMethod) |
| Realisation | dashed line, hollow triangle | Implements an interface |
| Dependency | dashed arrow | Uses temporarily (Checkout ⇢ Clock) |

A PlantUML text model (diagrams as code, kept in the repository and rendered by tools and IDE plug-ins):

```text
@startuml
class Customer {
  -id: CustomerId
  -email: Email
  +placeOrder(cart): Order
}
class Order {
  -status: OrderStatus
  +addLine(product, qty)
  +total(): Money
  +pay(gateway: PaymentGateway)
}
class OrderLine {
  -quantity: int
  -unitPrice: Money
}
interface PaymentGateway {
  +charge(amount: Money, token): PaymentResult
}
class CardGateway
Customer "1" -- "*" Order : places >
Order "1" *-- "1..*" OrderLine
Order ..> PaymentGateway
PaymentGateway <|.. CardGateway
@enduml
```

## Sequence diagrams

Sequence diagrams show **interactions over time**: participants across the top, messages as arrows downward. They're excellent for explaining a use case and for spotting chatty or tangled collaborations.

```text
@startuml
actor User
User -> CheckoutController : POST /checkout
CheckoutController -> PlaceOrder : execute(cart, card)
PlaceOrder -> Order : create(lines)
PlaceOrder -> PaymentGateway : charge(total, card)
PaymentGateway --> PlaceOrder : PaymentResult(ok)
PlaceOrder -> OrderRepository : save(order)
PlaceOrder -> Notifier : send(confirmation)
PlaceOrder --> CheckoutController : order id
CheckoutController --> User : 201 Created
@enduml
```

Other UML diagrams worth knowing: **state machine** diagrams (an order's lifecycle), **activity** diagrams (workflows), **use case** diagrams (actors and goals), **component** and **deployment** diagrams (lesson material in Software Architecture).

## Diagrams as sketches

- Draw to **think and communicate**; show only what matters for the discussion.
- Prefer a few small diagrams over one diagram of the whole system.
- Keep diagrams that last (in docs) **few and current**: diagrams as code help.
- Code is the source of truth for details; diagrams explain structure and intent.

## Common mistakes

- **Every attribute and method** on the diagram, so nobody reads it.
- **Confusing aggregation and composition** (when unsure, a plain association is fine).
- **Diagrams that drift** from the code and mislead.
- **Big up-front design** in UML before any code is written.

## Try it

Sketch (in PlantUML or on paper) the classes for a library: members borrow copies of books; a book can have many copies; a loan has a due date; members can reserve books.

Possible answer: `Book` 1 — * `Copy`; `Member` 1 — * `Loan`; `Loan` * — 1 `Copy` with `dueDate` and `returnedAt`; `Reservation` linking `Member` * — 1 `Book` (a reservation is for the title, not a specific copy) with `createdAt` and `status`. `Library` service operations: `borrow(member, copy)`, `return(copy)`, `reserve(member, book)`.

## Summary

- UML class diagrams show classes and relationships: association, multiplicity, aggregation, composition, generalisation, realisation and dependency.
- Sequence diagrams show messages over time for a scenario.
- Use diagrams as focused sketches and keep lasting ones few, current and ideally as code.

## Key terms

- **UML:** Unified Modeling Language, a standard diagram notation.
- **Multiplicity:** How many objects take part in an association.
- **Composition (UML):** A whole–part relationship where parts share the whole's lifetime.
- **Sequence diagram:** Interactions between participants over time.
- **Diagrams as code:** Text-based diagram definitions (PlantUML, Mermaid).
