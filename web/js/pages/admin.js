// Admin: the people on the platform (hire teachers, change roles) and subjects.
import { api } from "../api.js";
import { confirmDelete, dialog, field, fmtDate, h, icon, iconButton, mount, toast } from "../ui.js";

const ROLES = { admin: "Admin", teacher: "Teacher", student: "Student" };

export async function team(root, _p, app, query) {
  const role = query.get("role") || "";
  const { users } = await api.get(`/api/users${role ? `?role=${role}` : ""}`);
  const reload = () => app.go(`#/admin/team${role ? `?role=${role}` : ""}`);

  const addPerson = async () => {
    const name = h("input", { type: "text", required: true });
    const email = h("input", { type: "email", required: true });
    const pw = h("input", { type: "text", value: Math.random().toString(36).slice(2, 8) + "-" + Math.random().toString(36).slice(2, 8) });
    const r = h("select", null, h("option", { value: "teacher" }, "Teacher"), h("option", { value: "student" }, "Student"), h("option", { value: "admin" }, "Admin"));
    const ok = await dialog({ title: "Add a person", confirm: "Create account", body: h("div", { class: "stack" },
      field("Name", name), field("Email", email), field("Role", r),
      field("Temporary password", pw, "Send it to them privately. They can change it on their Profile page.")) });
    if (!ok) return;
    try {
      await api.post("/api/users", { name: name.value, email: email.value, password: pw.value, role: r.value });
      toast(`Account created for ${name.value}.`);
      reload();
    } catch (e) { toast(e.message, "error"); }
  };

  const filter = (label, value) => h("a", { class: "chip", href: `#/admin/team${value ? `?role=${value}` : ""}`, "aria-current": role === value ? "true" : null }, label);

  mount(root, h("div", { class: "page" },
    h("div", { class: "page-head" },
      h("div", null, h("h1", null, "Team and people"), h("p", { class: "muted" }, "Hire teachers, give roles, and turn off accounts.")),
      h("button", { type: "button", class: "btn btn-primary", onclick: addPerson }, icon("plus", 16), "Add a person")),
    h("nav", { class: "chips", "aria-label": "Filter by role" }, filter("Everyone", ""), filter("Teachers", "teacher"), filter("Students", "student"), filter("Admins", "admin")),
    h("div", { class: "table-wrap" }, h("table", { class: "table" },
      h("thead", null, h("tr", null, h("th", null, "Person"), h("th", null, "Role"), h("th", null, "Courses"), h("th", null, "Joined"), h("th", null, "Account"))),
      h("tbody", null, users.map((u) => h("tr", { class: u.is_active ? "" : "is-off" },
        h("td", null, h("strong", null, u.name), h("small", { class: "muted block" }, u.email)),
        h("td", null, h("select", { class: "select-small", "aria-label": `Role for ${u.name}`, value: u.role, disabled: u.id === app.me.id,
          onchange: async (e) => {
            try { await api.patch(`/api/users/${u.id}`, { role: e.target.value }); toast(`${u.name} is now ${ROLES[e.target.value].toLowerCase()}.`); }
            catch (ex) { toast(ex.message, "error"); e.target.value = u.role; }
          } }, ...Object.entries(ROLES).map(([k, l]) => h("option", { value: k }, l)))),
        h("td", null, [u.courses_teaching ? `teaches ${u.courses_teaching}` : null, u.courses_learning ? `learns ${u.courses_learning}` : null].filter(Boolean).join(", ") || h("span", { class: "muted" }, "None")),
        h("td", null, fmtDate(u.created_at, false)),
        h("td", null, u.id === app.me.id ? h("span", { class: "muted" }, "You") : h("div", { class: "row" },
          h("button", { type: "button", class: "link-btn", onclick: async () => {
            await api.patch(`/api/users/${u.id}`, { is_active: !u.is_active });
            toast(u.is_active ? `${u.name} can no longer log in.` : `${u.name} can log in again.`);
            reload();
          } }, u.is_active ? "Turn off" : "Turn on"),
          h("button", { type: "button", class: "link-btn", onclick: async () => {
            const pw = h("input", { type: "text", minlength: 8, value: Math.random().toString(36).slice(2, 8) + "-" + Math.random().toString(36).slice(2, 8) });
            if (!(await dialog({ title: `New password for ${u.name}`, body: field("Password", pw, "Send it to them privately."), confirm: "Set password" }))) return;
            try { await api.patch(`/api/users/${u.id}`, { password: pw.value }); toast("Password changed."); }
            catch (ex) { toast(ex.message, "error"); }
          } }, "Set password"),
          h("button", { type: "button", class: "link-btn", onclick: async () => {
            try {
              const r = await api.post(`/api/users/${u.id}/reset-link`, {});
              const box = h("input", { type: "text", readonly: true, value: r.link, class: "copy-box", onfocus: (e) => e.target.select() });
              const copy = h("button", { type: "button", class: "btn btn-quiet btn-small", onclick: async () => {
                try { await navigator.clipboard.writeText(r.link); copy.textContent = "Copied"; } catch { box.select(); }
              } }, "Copy");
              await dialog({ title: `Reset link for ${u.name}`, confirm: "Done", cancel: null,
                body: h("div", { class: "stack" }, h("p", null, `Send this link to ${r.email} privately, for example in a direct message. They choose a new password themselves. It works once, for ${r.hours} hours.`),
                  h("div", { class: "row" }, box, copy)) });
            } catch (ex) { toast(ex.message, "error"); }
          } }, "Reset link"))))))))));
}

export async function subjects(root, _p, app) {
  const { subjects: list } = await api.get("/api/subjects");
  const reload = () => app.go("#/admin/subjects");
  const PALETTE = ["#D6232F", "#2DA44E", "#1C64D9", "#F08A24", "#8E44AD", "#1AA3A3", "#8B5A2B", "#E0457B", "#5B6172"];

  const row = (s) => {
    const save = async (changes) => {
      try { await api.patch(`/api/subjects/${s.id}`, changes); toast("Subject saved."); }
      catch (e) { toast(e.message, "error"); }
    };
    return h("li", { class: "subject-row", style: { "--line": s.color } },
      h("span", { class: "subject-line", "aria-hidden": "true" }),
      h("div", { class: "stack-tight" },
        h("input", { type: "text", value: s.name, "aria-label": "Subject name", class: "sec-title-input", onchange: (e) => e.target.value.trim() && save({ name: e.target.value }) }),
        h("input", { type: "text", value: s.description, "aria-label": "Description", placeholder: "Short description", onchange: (e) => save({ description: e.target.value }) })),
      h("div", { class: "swatches", role: "radiogroup", "aria-label": "Line color" }, PALETTE.map((c) => h("button", {
        type: "button", class: `swatch ${c === s.color ? "is-on" : ""}`, style: { background: c }, "aria-label": `Color ${c}`, role: "radio",
        "aria-checked": String(c === s.color), onclick: async () => { await save({ color: c }); reload(); } }))),
      h("span", { class: "muted small" }, `${s.courses} published`),
      iconButton("trash", `Delete ${s.name}`, async () => {
        if (!(await confirmDelete(`the subject “${s.name}”`, "Its courses stay, without a subject."))) return;
        await api.del(`/api/subjects/${s.id}`);
        reload();
      }, "danger"));
  };

  const name = h("input", { type: "text", required: true, placeholder: "e.g. Robotics" });
  mount(root, h("div", { class: "page narrow" },
    h("h1", null, "Subjects"),
    h("p", { class: "muted" }, "Subjects group courses in the catalog. Each one is a metro line with its own color."),
    h("ul", { class: "subject-list" }, list.map(row)),
    h("form", { class: "row card", onsubmit: async (e) => {
      e.preventDefault();
      try {
        await api.post("/api/subjects", { name: name.value, color: PALETTE[list.length % PALETTE.length] });
        reload();
      } catch (ex) { toast(ex.message, "error"); }
    } }, field("New subject", name), h("button", { type: "submit", class: "btn btn-primary" }, "Add subject"))));
}
