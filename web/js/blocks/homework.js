// Homework block: students hand in work; teachers set it up inline.
import { api, fileUrl } from "../api.js";
import { renderMarkdown } from "../markdown.js";
import { debounce, field, fmtDate, fmtSize, h, icon, toast, toggle, mount } from "../ui.js";

const STATUS = {
  submitted: ["Handed in, waiting for review", "pill-info"],
  returned: ["Sent back for revision", "pill-warn"],
  graded: ["Graded", "pill-ok"],
};

function dueText(a) {
  if (!a.due_at) return "No due date";
  const late = new Date(a.due_at) < new Date();
  return `${late ? "Was due" : "Due"} ${fmtDate(a.due_at)}`;
}

export function homeworkBlock(block, ctx) {
  const box = h("section", { class: "hw-card", "aria-label": "Homework" });
  const a0 = block.assignment;
  if (!a0) return box;

  const head = (a) => h("div", { class: "hw-head" },
    h("span", { class: "hw-badge", "aria-hidden": "true" }, icon("upload", 18)),
    h("div", null, h("h3", null, a.title), h("p", { class: "muted" }, `${dueText(a)}, ${a.max_points} points`)));

  if (!ctx.app.me || !ctx.lesson.my_role) {
    box.append(head(a0), h("div", { class: "prose", html: renderMarkdown(a0.instructions) }),
      h("p", { class: "muted" }, "Enroll in the course to hand in this homework."));
    return box;
  }
  if (["admin", "owner", "teacher", "assistant"].includes(ctx.lesson.my_role)) {
    box.append(head(a0), h("div", { class: "prose", html: renderMarkdown(a0.instructions) }),
      h("a", { class: "btn btn-primary btn-small", href: `#/teach/homework/${a0.id}` },
        a0.waiting ? `Review ${a0.waiting} waiting` : "Open submissions"));
    return box;
  }

  const draw = (a) => {
    const sub = a.my_submission;
    const locked = sub && sub.status === "graded";
    const state = sub ? STATUS[sub.status] : null;
    const parts = [head(a), h("div", { class: "prose", html: renderMarkdown(a.instructions) })];

    if (sub) {
      parts.push(h("div", { class: "hw-status" },
        h("p", { class: `pill ${state[1]}` }, state[0], sub.late ? ", late" : ""),
        sub.status === "graded" ? h("p", { class: "hw-grade" }, h("strong", null, `${sub.grade}`), ` / ${a.max_points}`) : null,
        sub.feedback ? h("div", { class: "hw-feedback" }, h("span", { class: "muted" }, "Teacher's feedback"),
          h("div", { class: "prose", html: renderMarkdown(sub.feedback) })) : null));
    }
    if (locked) {
      mount(box, ...parts);
      return;
    }

    const files = sub ? [...sub.files] : [];
    const fileList = h("ul", { class: "hw-files" });
    const drawFiles = () => mount(fileList, ...files.map((f, i) => h("li", null,
      icon("file", 16), h("a", { href: fileUrl(f.id), target: "_blank" }, f.name), h("small", { class: "muted" }, fmtSize(f.size)),
      h("button", { type: "button", class: "icon-btn", "aria-label": `Remove ${f.name}`, onclick: () => { files.splice(i, 1); drawFiles(); } }, icon("x", 16)))));
    drawFiles();

    const text = h("textarea", { rows: 6, placeholder: "Write your answer or paste your code", value: sub ? sub.text : "" });
    const link = h("input", { type: "url", placeholder: "https://github.com/…", value: sub ? sub.link : "", inputmode: "url" });
    const fileInput = h("input", { type: "file", class: "sr-only", multiple: true });
    const fileBtn = h("label", { class: "btn btn-quiet btn-small upload-btn" }, icon("upload", 16), h("span", null, "Attach files"), fileInput);
    fileInput.addEventListener("change", async () => {
      for (const f of fileInput.files) {
        fileBtn.querySelector("span").textContent = `Uploading ${f.name}…`;
        try { files.push(await api.upload(f, "submission", a.course_id)); drawFiles(); }
        catch (e) { toast(e.message, "error"); }
      }
      fileBtn.querySelector("span").textContent = "Attach files";
      fileInput.value = "";
    });

    const send = h("button", { type: "submit", class: "btn btn-primary" }, sub ? "Hand in again" : "Hand in");
    const form = h("form", { class: "hw-form", onsubmit: async (e) => {
      e.preventDefault();
      send.disabled = true;
      try {
        const res = await api.put(`/api/assignments/${a.id}/submission`, {
          text: a.allow_text ? text.value : "", link: a.allow_link ? link.value.trim() : "", file_ids: files.map((f) => f.id) });
        toast("Homework handed in. Your teacher will review it.");
        draw(res);
        if (ctx.onSubmitted) ctx.onSubmitted();
      } catch (err) { toast(err.message, "error"); send.disabled = false; }
    } },
      a.allow_text ? field("Your answer", text) : null,
      a.allow_link ? field("Link (optional)", link, "A GitHub repository, Google Doc or deployed site.") : null,
      a.allow_files ? h("div", { class: "field" }, h("span", { class: "label" }, "Files"), fileList, fileBtn) : null,
      h("div", { class: "hw-actions" }, send));
    mount(box, ...parts, form);
  };

  box.append(head(a0), h("p", { class: "muted" }, "Loading homework…"));
  api.get(`/api/assignments/${a0.id}`).then(draw).catch((e) => mount(box, head(a0), h("p", { class: "error-text" }, e.message)));
  return box;
}

const toLocalInput = (iso) => {
  if (!iso) return "";
  const d = new Date(iso);
  const pad = (n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
};

export function homeworkEditor(block, ctx) {
  const a = block.assignment;
  if (!a) return h("p", { class: "error-text" }, "This homework was deleted.");
  const pending = {};
  const flush = debounce(async () => {
    const body = { ...pending };
    Object.keys(pending).forEach((k) => delete pending[k]);
    ctx.status.saving();
    try { await api.patch(`/api/assignments/${a.id}`, body); ctx.status.saved(); }
    catch (e) { ctx.status.failed(e.message); toast(e.message, "error"); }
  }, 700);
  const save = (k, v) => { pending[k] = v; flush(); };

  return h("div", { class: "stack" },
    field("Title", h("input", { type: "text", value: a.title, oninput: (e) => save("title", e.target.value) })),
    h("div", { class: "field" }, h("span", { class: "label" }, "Instructions"),
      mdLite(a.instructions, (v) => save("instructions", v))),
    h("div", { class: "row" },
      field("Due date (optional)", h("input", { type: "datetime-local", value: toLocalInput(a.due_at),
        onchange: (e) => save("due_at", e.target.value ? new Date(e.target.value).toISOString() : "") })),
      field("Points", h("input", { type: "number", min: 1, max: 1000, value: a.max_points,
        oninput: (e) => e.target.value && save("max_points", +e.target.value) }))),
    h("div", { class: "toggles" },
      toggle("Students can write an answer", a.allow_text, (v) => save("allow_text", v)),
      toggle("Students can attach files", a.allow_files, (v) => save("allow_files", v)),
      toggle("Students can add a link", a.allow_link, (v) => save("allow_link", v))),
    h("a", { class: "btn btn-quiet btn-small", href: `#/teach/homework/${a.id}` }, "Open submissions"));
}

// The markdown editor lives in registry.js; import lazily to avoid a cycle.
function mdLite(value, onInput) {
  const holder = h("div");
  import("./registry.js").then((m) => holder.replaceWith(m.mdEditor(value, onInput, { rows: 5 })));
  return holder;
}
