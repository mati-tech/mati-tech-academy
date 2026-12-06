import { api } from "../api.js";
import { dialog, field, fmtDate, h, mount, timeAgo, toast } from "../ui.js";
import * as theme from "../theme.js";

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
  } }, field("Email", email), field("Password", pw),
    h("p", { class: "auth-forgot" }, h("a", { href: "#/forgot" }, "Forgot your password?")), err, btn);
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
      toast("Password changed. Other devices were logged out.");
      cur.value = nw.value = "";
    } catch (ex) { toast(ex.message, "error"); }
  } }, h("h2", null, "Change password"), field("Current password", cur), field("New password", nw, "At least 8 characters."),
    h("div", null, h("button", { type: "submit", class: "btn btn-quiet" }, "Change password")));

  const devices = h("section", { class: "stack card" }, h("h2", null, "Where you're logged in"), h("p", { class: "muted" }, "Loading…"));
  const showDevices = (list) => {
    const others = list.filter((s) => !s.current).length;
    mount(devices, h("h2", null, "Where you're logged in"),
      h("ul", { class: "device-list" }, list.map((s) => h("li", null,
        h("div", null, h("strong", null, s.device), s.current ? h("span", { class: "pill pill-ok" }, "This device") : null,
          h("small", { class: "muted block" }, `Logged in ${fmtDate(s.created_at)}, last active ${timeAgo(s.last_seen_at)}${s.ip ? `, from ${s.ip}` : ""}`)),
        s.current ? null : h("button", { type: "button", class: "link-btn", onclick: async () => {
          try { showDevices((await api.del(`/api/auth/sessions/${s.id}`)).sessions); toast("That device is logged out."); }
          catch (ex) { toast(ex.message, "error"); }
        } }, "Log out")))),
      others ? h("div", null, h("button", { type: "button", class: "btn btn-quiet", onclick: async () => {
        if (!(await dialog({ title: "Log out everywhere else?", body: `${others} other ${others === 1 ? "device" : "devices"} will need to log in again.`, confirm: "Log out others" }))) return;
        try { showDevices((await api.post("/api/auth/sessions/others", {})).sessions); toast("Other devices are logged out."); }
        catch (ex) { toast(ex.message, "error"); }
      } }, "Log out of all other devices")) : h("p", { class: "muted" }, "You're not logged in anywhere else."));
  };
  api.get("/api/auth/sessions").then((r) => showDevices(r.sessions)).catch(() => mount(devices, h("h2", null, "Where you're logged in"),
    h("p", { class: "muted" }, "Couldn't load your devices. Reload the page to try again.")));

  const current = theme.getChoice();
  const appearance = h("section", { class: "stack card" }, h("h2", null, "Appearance"),
    h("div", { class: "seg", role: "radiogroup", "aria-label": "Theme" },
      Object.entries(theme.CHOICES).map(([value, label]) => h("label", { class: "seg-opt" },
        h("input", { type: "radio", name: "theme", value, checked: value === current,
          onchange: () => { theme.setChoice(value); toast(value === "system" ? "The theme now follows your device." : `${label} theme on.`); } }),
        h("span", null, label)))),
    h("p", { class: "muted" }, "Saved in this browser. \"Same as device\" follows your phone or computer's light or dark setting."));

  mount(root, h("div", { class: "page narrow" }, h("h1", null, "Profile"), save, pwForm, appearance, devices));
}

export async function forgot(root, _p, app) {
  const err = formError();
  const email = h("input", { type: "email", autocomplete: "email", required: true });
  const btn = h("button", { type: "submit", class: "btn btn-primary btn-block" }, "Send reset link");
  const noEmail = app.meta.reset_email ? null
    : h("p", { class: "callout-note" }, "This Academy can't send emails yet. Ask the Academy admin for a password reset link instead.");
  const form = h("form", { class: "stack", onsubmit: async (e) => {
    e.preventDefault();
    btn.disabled = true;
    err.hidden = true;
    try {
      const res = await api.post("/api/auth/forgot", { email: email.value });
      mount(root, res.email_enabled
        ? authShell("Check your email", res.message, null, h("a", { href: "#/login" }, "Back to log in"))
        : authShell("Ask the admin for a link", "This Academy can't send emails yet, so no email was sent. Ask the Academy admin to make you a password reset link.",
          null, h("a", { href: "#/login" }, "Back to log in")));
    } catch (ex) {
      err.textContent = ex.message;
      err.hidden = false;
      btn.disabled = false;
    }
  } }, noEmail, field("Email", email), err, btn);
  mount(root, authShell("Reset your password", "Enter your account's email and we'll send you a link to choose a new password.", form,
    h("a", { href: "#/login" }, "Back to log in")));
  email.focus();
}

export async function resetPassword(root, _p, app, query) {
  const token = query.get("token") || "";
  if (!token) {
    mount(root, authShell("Reset link missing", "Open the full link from your email, or ask for a new one.", null,
      h("a", { href: "#/forgot" }, "Ask for a new link")));
    return;
  }
  const err = formError();
  const pw = h("input", { type: "password", autocomplete: "new-password", required: true, minlength: 8, maxlength: 200 });
  const pw2 = h("input", { type: "password", autocomplete: "new-password", required: true, minlength: 8, maxlength: 200 });
  const btn = h("button", { type: "submit", class: "btn btn-primary btn-block" }, "Save new password");
  const form = h("form", { class: "stack", onsubmit: async (e) => {
    e.preventDefault();
    err.hidden = true;
    if (pw.value !== pw2.value) {
      err.textContent = "The two passwords are different. Type the same password twice.";
      err.hidden = false;
      return;
    }
    btn.disabled = true;
    try {
      const res = await api.post("/api/auth/reset", { token, password: pw.value });
      app.me = res.user;
      history.replaceState(null, "", location.pathname + "#/");   // drop the used token from the address bar
      toast("Password saved. You're logged in, and other devices were logged out.");
      app.go("#/");
    } catch (ex) {
      err.textContent = ex.message;
      err.hidden = false;
      btn.disabled = false;
    }
  } }, field("New password", pw, "At least 8 characters. A few random words make a strong, memorable password."),
    field("Type it again", pw2), err, btn);
  mount(root, authShell("Choose a new password", null, form, h("a", { href: "#/login" }, "Back to log in")));
  pw.focus();
}
