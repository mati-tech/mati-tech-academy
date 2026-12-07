// mati-tech Academy — app shell and router.
import { api } from "./api.js";
import { h, icon, mount, toast } from "./ui.js";
import * as theme from "./theme.js";
import * as auth from "./pages/auth.js";
import * as catalog from "./pages/catalog.js";
import * as explore from "./pages/explore.js";
import * as learn from "./pages/learn.js";
import * as paths from "./pages/paths.js";
import * as student from "./pages/student.js";
import * as teach from "./pages/teach.js";
import * as lessonEditor from "./pages/lesson-editor.js";
import * as quizEditor from "./pages/quiz-editor.js";
import * as grading from "./pages/grading.js";
import * as admin from "./pages/admin.js";

export const app = {
  me: null,
  meta: { app_name: "mati-tech Academy", allow_signup: true, block_types: [] },
  go(hash) { if (location.hash === hash) render(); else location.hash = hash; },
  isTeacher() { return !!this.me && (this.me.role === "teacher" || this.me.role === "admin"); },
  isAdmin() { return !!this.me && this.me.role === "admin"; },
  async refreshMe() { this.me = (await api.get("/api/auth/me")).user; },
};

// [pattern, page function, access]   access: null | "user" | "teacher" | "admin"
const ROUTES = [
  [/^\/?$/, (r, p) => (app.me ? student.dashboard(r, p, app) : catalog.home(r, p, app)), null],
  [/^\/catalog$/, explore.catalog, null],
  [/^\/divisions$/, explore.divisions, null],
  [/^\/division\/([a-z0-9-]+)$/, explore.division, null],
  [/^\/course\/(\d+)$/, catalog.course, null],
  [/^\/paths$/, paths.list, null],
  [/^\/path\/([a-z0-9-]+)$/, paths.detail, null],
  [/^\/learn\/(\d+)\/(\d+)$/, learn.player, null],
  [/^\/grades\/(\d+)$/, student.grades, "user"],
  [/^\/login$/, auth.login, null],
  [/^\/register$/, auth.register, null],
  [/^\/forgot$/, auth.forgot, null],
  [/^\/reset$/, auth.resetPassword, null],
  [/^\/profile$/, auth.profile, "user"],
  [/^\/teach$/, teach.dashboard, "teacher"],
  [/^\/teach\/course\/(\d+)(?:\/(\w+))?$/, teach.courseEditor, "user"],
  [/^\/teach\/lesson\/(\d+)$/, lessonEditor.page, "user"],
  [/^\/teach\/quiz\/(\d+)$/, quizEditor.page, "user"],
  [/^\/teach\/homework\/(\d+)$/, grading.page, "user"],
  [/^\/admin\/team$/, admin.team, "admin"],
  [/^\/admin\/subjects$/, admin.subjects, "admin"],
];

function header() {
  const here = location.hash.replace(/^#/, "") || "/";
  const link = (href, label, match) =>
    h("a", { href, class: "nav-link", "aria-current": match.test(here) ? "page" : null }, label);
  const nav = h("nav", { class: "nav", "aria-label": "Main" },
    link("#/catalog", "Explore", /^\/(catalog|course|division)/),
    link("#/paths", "Paths", /^\/paths?(\/|$)/),
    app.me ? link("#/", "My learning", /^\/(learn|grades)?\/?$|^\/learn/) : null,
    app.isTeacher() ? link("#/teach", "Teach", /^\/teach/) : null,
    app.isAdmin() ? link("#/admin/team", "Team", /^\/admin\/team/) : null,
    app.isAdmin() ? link("#/admin/subjects", "Subjects", /^\/admin\/subjects/) : null,
    themeMenuItem());

  const right = app.me
    ? h("div", { class: "top-user" },
        h("a", { href: "#/profile", class: "avatar-link", title: "Your profile" },
          h("span", { class: "avatar", "aria-hidden": "true" }, (app.me.name || "?").trim().charAt(0).toUpperCase()),
          h("span", { class: "top-name" }, app.me.name)),
        themeButton(),
        h("button", { type: "button", class: "icon-btn", title: "Log out", "aria-label": "Log out", onclick: logout }, icon("logout")))
    : h("div", { class: "top-user" },
        themeButton(),
        h("a", { href: "#/login", class: "btn btn-quiet btn-small" }, "Log in"),
        app.meta.allow_signup ? h("a", { href: "#/register", class: "btn btn-primary btn-small" }, "Sign up") : null);

  const menuBtn = h("button", {
    type: "button", class: "icon-btn menu-btn", "aria-label": "Menu", "aria-expanded": "false",
    onclick: (e) => {
      const open = document.body.classList.toggle("nav-open");
      e.currentTarget.setAttribute("aria-expanded", String(open));
    },
  }, icon("menu"));

  return h("header", { class: "topbar" },
    h("div", { class: "topbar-in" },
      h("a", { href: "#/", class: "brand", "aria-label": `${app.meta.app_name} home` },
        h("span", { class: "brand-mark", "aria-hidden": "true" }, h("i"), h("i"), h("i")),
        h("span", { class: "brand-name" }, "mati-tech", h("b", null, " Academy"))),
      menuBtn, nav, right));
}

// Quick switch between light and dark; the Profile page also offers "Same as device".
function themeButton() {
  const btn = h("button", { type: "button", class: "icon-btn theme-btn" });
  const show = () => {
    const dark = theme.effective() === "dark";
    const label = dark ? "Switch to light theme" : "Switch to dark theme";
    btn.title = label;
    btn.setAttribute("aria-label", label);
    mount(btn, icon(dark ? "sun" : "moon"));
  };
  btn.onclick = () => theme.setChoice(theme.effective() === "dark" ? "light" : "dark");
  window.addEventListener("themechange", show);
  show();
  return btn;
}

// Phones: a labelled item inside the menu, so the theme switch is easy to find.
function themeMenuItem() {
  const btn = h("button", { type: "button", class: "nav-link nav-theme" });
  const show = () => {
    const dark = theme.effective() === "dark";
    mount(btn, icon(dark ? "sun" : "moon"), h("span", null, dark ? "Light theme" : "Dark theme"));
  };
  btn.onclick = () => theme.setChoice(theme.effective() === "dark" ? "light" : "dark");
  window.addEventListener("themechange", show);
  show();
  return btn;
}

async function logout() {
  await api.post("/api/auth/logout");
  app.me = null;
  toast("You're logged out.");
  app.go("#/");
}

let renderSeq = 0;
async function render() {
  const seq = ++renderSeq;
  document.body.classList.remove("nav-open");
  const path = (location.hash.replace(/^#/, "").split("?")[0]) || "/";
  const query = new URLSearchParams(location.hash.split("?")[1] || "");
  const route = ROUTES.find(([re]) => re.test(path));
  const root = h("main", { id: "main", class: "main", tabindex: "-1" });
  mount(document.getElementById("app"), header(), root);

  if (!route) {
    mount(root, h("div", { class: "page narrow" }, h("h1", null, "Page not found"),
      h("p", null, "The address may be mistyped, or the page was moved."), h("a", { href: "#/", class: "btn btn-primary" }, "Go to the start")));
    return;
  }
  const [re, page, access] = route;
  if (access && !app.me) {
    app.go(`#/login?next=${encodeURIComponent(path)}`);
    return;
  }
  if ((access === "teacher" && !app.isTeacher()) || (access === "admin" && !app.isAdmin())) {
    mount(root, h("div", { class: "page narrow" }, h("h1", null, "No access"),
      h("p", null, "This page is for the teaching team. Ask the Academy admin if you need access.")));
    return;
  }
  const params = path.match(re).slice(1);
  root.appendChild(h("div", { class: "loading", role: "status" }, "Loading…"));
  try {
    await page(root, params, app, query);
    if (seq === renderSeq) {
      window.scrollTo(0, 0);
      const h1 = root.querySelector("h1");
      document.title = h1 ? `${h1.textContent} · ${app.meta.app_name}` : app.meta.app_name;
    }
  } catch (e) {
    if (seq !== renderSeq) return;
    console.error(e);
    if (e.status === 401) { app.me = null; app.go(`#/login?next=${encodeURIComponent(path)}`); return; }
    mount(root, h("div", { class: "page narrow" },
      h("h1", null, e.status === 404 ? "Not found" : e.status === 403 ? "No access" : "Something went wrong"),
      h("p", null, e.message || String(e)),
      h("a", { href: "#/", class: "btn btn-primary" }, "Go to the start")));
  }
}

window.addEventListener("hashchange", render);

(async function boot() {
  try {
    const [meta, me] = await Promise.all([api.get("/api/meta"), api.get("/api/auth/me")]);
    app.meta = meta;
    app.me = me.user;
  } catch (e) {
    toast(e.message, "error");
  }
  render();
})();
