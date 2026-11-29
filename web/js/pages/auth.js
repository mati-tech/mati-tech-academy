import { api } from "../api.js";
import { field, h, mount, toast } from "../ui.js";

function authShell(title, lead, form, foot) {
  return h("div", { class: "auth" },
    h("div", { class: "auth-card" },
      h("h1", null, title),
      lead ? h("p", { class: "muted" }, lead) : null,
      form,
      foot ? h("p", { class: "auth-foot" }, foot) : null),
    h("div", { class: "auth-art", "aria-hidden": "true" }, h("i"), h("i"), h("i"), h("i")));
}

function formError() {
  return h("p", { class: "form-error", role: "alert", hidden: true });
}

export async function login(root, _p, app, query) {
  const err = formError();
  const email = h("input", { type: "email", autocomplete: "email", required: true });
  const pw = h("input", { type: "password", autocomplete: "current-password", required: true });
  const btn = h("button", { type: "submit", class: "btn btn-primary btn-block" }, "Log in");
  const form = h("form", { class: "stack", onsubmit: async (e) => {
    e.preventDefault();
    btn.disabled = true;
    err.hidden = true;
    try {
      const res = await api.post("/api/auth/login", { email: email.value, password: pw.value });
      app.me = res.user;
      toast(`Welcome back, ${res.user.name}.`);
      app.go("#" + (query.get("next") || (app.isTeacher() ? "/teach" : "/")));
    } catch (ex) {
      err.textContent = ex.message;
      err.hidden = false;
      btn.disabled = false;
    }
  } }, field("Email", email), field("Password", pw), err, btn);
  mount(root, authShell("Log in", "Continue where you stopped.", form,
    app.meta.allow_signup ? ["New here? ", h("a", { href: "#/register" }, "Create an account")] : "Ask the Academy for an invitation."));
  email.focus();
}

export async function register(root, _p, app, query) {
  if (!app.meta.allow_signup) {
    mount(root, authShell("Sign-up is closed", "Ask the Academy team for an invitation.", null, h("a", { href: "#/login" }, "Log in")));
    return;
  }
  const err = formError();
  const name = h("input", { type: "text", autocomplete: "name", required: true, maxlength: 100 });
  const email = h("input", { type: "email", autocomplete: "email", required: true });
  const pw = h("input", { type: "password", autocomplete: "new-password", required: true, minlength: 8 });
  const btn = h("button", { type: "submit", class: "btn btn-primary btn-block" }, "Create account");
  const form = h("form", { class: "stack", onsubmit: async (e) => {
    e.preventDefault();
    btn.disabled = true;
    err.hidden = true;
    try {
      const res = await api.post("/api/auth/register", { name: name.value, email: email.value, password: pw.value });
      app.me = res.user;
      toast("Your account is ready. Pick a course to start.");
      app.go("#" + (query.get("next") || "/catalog"));
    } catch (ex) {
      err.textContent = ex.message;
      err.hidden = false;
      btn.disabled = false;
    }
  } }, field("Your name", name), field("Email", email), field("Password", pw, "At least 8 characters."), err, btn);
  mount(root, authShell("Create your account", "Free to join. Start with any open course.", form,
    ["Already have an account? ", h("a", { href: "#/login" }, "Log in")]));
  name.focus();
}

export async function profile(root, _p, app) {
  const me = app.me;
  const name = h("input", { type: "text", value: me.name, maxlength: 100 });
  const bio = h("textarea", { rows: 3, value: me.bio || "", placeholder: "A line about you. Teachers' bios show on their courses." });
  const save = h("form", { class: "stack card", onsubmit: async (e) => {
    e.preventDefault();
    try {
      app.me = (await api.patch("/api/auth/me", { name: name.value, bio: bio.value })).user;
      toast("Profile saved.");
      app.go("#/profile");
    } catch (ex) { toast(ex.message, "error"); }
  } }, h("h2", null, "Your details"), field("Name", name), field("About you", bio),
    h("p", { class: "muted" }, `Email: ${me.email}. Role: ${me.role}.`),
    h("div", null, h("button", { type: "submit", class: "btn btn-primary" }, "Save profile")));

  const cur = h("input", { type: "password", autocomplete: "current-password", required: true });
  const nw = h("input", { type: "password", autocomplete: "new-password", required: true, minlength: 8 });
  const pwForm = h("form", { class: "stack card", onsubmit: async (e) => {
    e.preventDefault();
    try {
      await api.patch("/api/auth/me", { current_password: cur.value, new_password: nw.value });
      toast("Password changed.");
      cur.value = nw.value = "";
    } catch (ex) { toast(ex.message, "error"); }
  } }, h("h2", null, "Change password"), field("Current password", cur), field("New password", nw, "At least 8 characters."),
    h("div", null, h("button", { type: "submit", class: "btn btn-quiet" }, "Change password")));

  mount(root, h("div", { class: "page narrow" }, h("h1", null, "Profile"), save, pwForm));
}
