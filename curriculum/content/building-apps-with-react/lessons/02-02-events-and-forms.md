---
title: Events and forms
module: 2
position: 2
minutes: 35
objectives:
  - Handle events
  - Build controlled forms
  - Validate input
skills: [react-components-state]
sources:
  - title: "React docs: Responding to Events"
    url: https://react.dev/learn/responding-to-events
  - title: "React docs: input (controlled components)"
    url: https://react.dev/reference/react-dom/components/input
  - title: "React docs: form and Actions"
    url: https://react.dev/reference/react-dom/components/form
---

## Why this matters

Forms are where users give your app data: sign-up, checkout, search, settings. They need instant feedback, clear errors, accessible labels and no lost input. React's controlled inputs make form state explicit and validation straightforward.

## Event handlers

Pass a **function** to `onClick`, `onChange`, `onSubmit` and so on:

```text
<button onClick={handleDelete}>Delete</button>          // pass the function
<button onClick={() => handleDelete(course.id)}>Delete</button>   // wrap to pass arguments
<button onClick={handleDelete()}>Delete</button>        // WRONG: calls it during render
```

Handlers receive a synthetic event (`e.target`, `e.preventDefault()`, `e.stopPropagation()`). Side effects belong in handlers: this is where you call APIs, change state or navigate. By convention, components accept handler props named `onSomething` and define functions named `handleSomething`.

## Controlled inputs

A **controlled** input takes its value from state and reports changes through `onChange`, so state is always the source of truth:

```text
function SignUpForm({ onSubmit }) {
  const [form, setForm] = useState({ email: "", password: "", terms: false });
  const [touched, setTouched] = useState({});
  const errors = validate(form);                                   // derived from state, not stored
  const update = e => {
    const { name, type, value, checked } = e.target;
    setForm(f => ({ ...f, [name]: type === "checkbox" ? checked : value }));
  };
  function handleSubmit(e) {
    e.preventDefault();                                            // no full page reload
    setTouched({ email: true, password: true, terms: true });
    if (Object.keys(errors).length === 0) onSubmit(form);
  }
  return (
    <form onSubmit={handleSubmit} noValidate>
      <label htmlFor="email">Email</label>
      <input id="email" name="email" type="email" value={form.email} onChange={update}
             onBlur={() => setTouched(t => ({ ...t, email: true }))}
             aria-invalid={!!(touched.email && errors.email)} aria-describedby="email-error" />
      {touched.email && errors.email && <p id="email-error" role="alert">{errors.email}</p>}
      ...
      <button type="submit">Create account</button>
    </form>
  );
}
```

The validation itself is a pure function, which makes it easy to test:

```javascript
function validate({ email, password, terms }) {
  const errors = {};
  if (!email.trim()) errors.email = "Enter your email address.";
  else if (!/^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(email)) errors.email = "Enter an email like name@example.com.";
  if (password.length < 12) errors.password = "Use at least 12 characters.";
  if (!terms) errors.terms = "Accept the terms to continue.";
  return errors;
}

for (const f of [
  { email: "", password: "", terms: false },
  { email: "anna@example", password: "short", terms: true },
  { email: "anna@example.com", password: "correct horse battery", terms: true },
]) console.log(JSON.stringify(f.email), "->", JSON.stringify(validate(f)));
```

```text
"" -> {"email":"Enter your email address.","password":"Use at least 12 characters.","terms":"Accept the terms to continue."}
"anna@example" -> {"email":"Enter an email like name@example.com.","password":"Use at least 12 characters."}
"anna@example.com" -> {}
```

## Good form behaviour

- Show errors **after** a field is touched or on submit, not while the user is still typing the first character.
- Associate labels (`htmlFor`/`id`) and errors (`aria-describedby`, `aria-invalid`); don't rely on colour alone.
- Disable the submit button only while submitting (and show progress), not to hide errors.
- **Validate on the server too**: client validation is for usability, not security.
- For large forms, libraries such as React Hook Form or TanStack Form (with schema validation via Zod) reduce boilerplate.

## Uncontrolled inputs and form actions

**Uncontrolled** inputs keep their value in the DOM, read on submit with `new FormData(e.currentTarget)`; simpler for forms that don't need live validation. React 19 also supports passing a function as `<form action={...}>` together with `useActionState` and `useFormStatus` for pending states, especially in frameworks with server actions.

## Common mistakes

- **Calling the handler during render** (`onClick={handle()}`).
- **Forgetting `e.preventDefault()`**, causing a page reload.
- **`value` without `onChange`**, making the input read-only (React warns).
- **Errors shown too early or only in red text.**
- **Trusting client-side validation.**

## Try it

Add a "show password" toggle to the sign-up form.

Possible answer: `const [show, setShow] = useState(false);` then `<input type={show ? "text" : "password"} .../>` and `<button type="button" onClick={() => setShow(s => !s)} aria-pressed={show}>{show ? "Hide" : "Show"} password</button>`. `type="button"` prevents the toggle from submitting the form.

## Summary

- Pass functions to event props; handlers are where side effects happen.
- Controlled inputs keep form values in state; validation is a pure function of that state.
- Make forms accessible and forgiving, validate on the server too, and use libraries or form actions for larger forms.

## Key terms

- **Event handler:** A function run in response to a user action.
- **Controlled input:** An input whose value comes from React state.
- **Uncontrolled input:** An input whose value lives in the DOM.
- **preventDefault:** Stops the browser's default action (such as submitting a form).
- **aria-describedby / aria-invalid:** Attributes linking errors to inputs for assistive technology.
