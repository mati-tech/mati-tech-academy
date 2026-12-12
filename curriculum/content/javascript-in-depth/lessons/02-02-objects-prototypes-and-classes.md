---
title: Objects, prototypes and classes
module: 2
position: 2
minutes: 30
objectives:
  - Explain the prototype chain
  - Write classes with private fields, getters and static members
  - Choose between inheritance and composition
skills: [js-language-core]
sources:
  - title: "MDN: Inheritance and the prototype chain"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Inheritance_and_the_prototype_chain
  - title: "MDN: Classes"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Classes
  - title: "MDN: Private properties"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Classes/Private_properties
---

## Why this matters

JavaScript's object system is different from Java or C#: objects inherit directly from other objects through **prototypes**. Classes are a clearer syntax on top of that. Knowing what happens underneath explains why methods are shared, how `instanceof` works and how to design objects well.

## Objects

```text
const user = {
  name: "Ada",
  "favourite colour": "green",      // keys with spaces need quotes
  [`id_${42}`]: true,               // computed key
  greet() { return `Hi, ${this.name}`; },
};
user.age = 36;                       // add
delete user.age;                     // remove
"name" in user;                      // true
Object.keys(user); Object.entries(user);
```

Property descriptors control behaviour (`writable`, `enumerable`, `configurable`); `Object.freeze(obj)` makes an object shallowly immutable.

## The prototype chain

Every object has a hidden link, `[[Prototype]]`, to another object (or null). When you read a property that's not on the object, JavaScript looks at its prototype, then the prototype's prototype, and so on.

```javascript
const animal = { eats: true, describe() { return `${this.name} eats: ${this.eats}`; } };
const rabbit = Object.create(animal);    // rabbit's prototype is animal
rabbit.name = "Rabbit";
console.log(rabbit.describe(), Object.hasOwn(rabbit, "eats"));
console.log(Object.getPrototypeOf(rabbit) === animal);
console.log(Object.getPrototypeOf(Object.getPrototypeOf(rabbit)) === Object.prototype);
```

```text
Rabbit eats: true false
true
true
```

Arrays get `map` from `Array.prototype`; all ordinary objects end at `Object.prototype` (with `toString`, `hasOwnProperty`), then `null`.

## Classes

`class` syntax creates a constructor function whose `prototype` holds the methods: one shared copy for all instances.

```javascript
class Account {
  static #nextId = 1;           // private static field
  #balance = 0;                 // private instance field: not accessible outside
  constructor(owner) {
    this.owner = owner;
    this.id = Account.#nextId++;
  }
  deposit(amount) {
    if (!(amount > 0)) throw new RangeError("amount must be positive");
    this.#balance += amount;
    return this;                // allows chaining
  }
  get balance() { return this.#balance; }
  toString() { return `#${this.id} ${this.owner}: ${this.#balance}`; }
}

class SavingsAccount extends Account {
  constructor(owner, rate) {
    super(owner);               // must call before using this
    this.rate = rate;
  }
  addInterest() { return this.deposit(Math.round(this.balance * this.rate)); }
  toString() { return `${super.toString()} (savings ${this.rate * 100}%)`; }
}

const s = new SavingsAccount("Ada", 0.05).deposit(1000).addInterest();
console.log(String(s), s.balance, s instanceof Account);
console.log(typeof Account, Object.getPrototypeOf(s) === SavingsAccount.prototype);
console.log(s.deposit === new Account("Bob").deposit);   // shared method
```

```text
#1 Ada: 1050 (savings 5%) 1050 true
function true
true
```

Features: `constructor`, methods, getters/setters, `static` members, **private `#fields`** (truly private, checked by the engine), public class fields, `extends` and `super`.

## Inheritance vs composition

Deep class hierarchies become rigid ("a `FlyingSwimmingDog`?"). Prefer **composition**: build objects from small pieces, or pass collaborators in.

```text
const canLog = (prefix) => ({ log: (msg) => console.log(`[${prefix}] ${msg}`) });
const canSave = (store) => ({ save: (item) => store.push(item) });
const repo = { ...canLog("repo"), ...canSave([]) };
```

Use inheritance for genuine "is a" relationships with shared behaviour (custom errors, UI components in some frameworks); use composition elsewhere.

## Common mistakes

- **Methods defined inside the constructor** (`this.fn = function...`), creating a copy per instance.
- **Modifying built-in prototypes** (`Array.prototype.last = ...`): conflicts with future standards and libraries.
- **Forgetting `super()`** in a subclass constructor.
- **Using `_private` naming** when `#private` is available.

## Try it

Write a class `Temperature` storing Celsius in a private field, with a `fahrenheit` getter and setter, and a static `fromFahrenheit(f)` factory.

Possible answer:

```javascript
class Temperature {
  #c;
  constructor(c) { this.#c = c; }
  get fahrenheit() { return this.#c * 9 / 5 + 32; }
  set fahrenheit(f) { this.#c = (f - 32) * 5 / 9; }
  get celsius() { return this.#c; }
  static fromFahrenheit(f) { return new Temperature((f - 32) * 5 / 9); }
}
const t = Temperature.fromFahrenheit(212);
console.log(t.celsius, t.fahrenheit);
```

```text
100 212
```

## Summary

- Objects inherit through the prototype chain; property lookup walks the chain.
- Classes are syntax over prototypes: shared methods, getters, static members, private `#fields`, `extends`/`super`.
- Prefer composition to deep inheritance; never modify built-in prototypes.

## Key terms

- **Prototype:** The object another object inherits from.
- **Prototype chain:** The sequence of prototypes searched for properties.
- **Class:** Syntax for constructor functions and prototypes.
- **Private field (#):** A property accessible only inside the class.
- **Composition:** Building behaviour by combining objects rather than inheriting.
