// Homework review: pick a student on the left, read their work and grade it on the right.
import { api, fileUrl } from "../api.js";
import { renderMarkdown } from "../markdown.js";
import { emptyState, field, fmtDate, fmtSize, h, icon, mount, timeAgo, toast } from "../ui.js";

const STATUS = { submitted: ["To grade", "pill-info"], returned: ["Revising", "pill-warn"], graded: ["Graded", "pill-ok"] };

export async function page(root, [assignmentId], app, query) {
  const data = await api.get(`/api/assignments/${assignmentId}/submissions`);
  const a = data.assignment;
  let rows = data.rows;
  let selected = +(query.get("open") || 0) || (rows.find((r) => r.submission && r.submission.status === "submitted") || {}).submission?.id;
  const listEl = h("ul", { class: "grade-list" });
  const detail = h("section", { class: "grade-detail", "aria-live": "polite" });

  const drawList = () => mount(listEl, ...rows.map((r) => {
    const s = r.submission;
    const st = s ? STATUS[s.status] : null;
    return h("li", null, h("button", { type: "button", class: `grade-item ${s && s.id === selected ? "is-active" : ""}`, disabled: !s,
      onclick: () => { selected = s.id; drawList(); drawDetail(); } },
      h("span", { class: "avatar avatar-sm", "aria-hidden": "true" }, r.student.name.charAt(0).toUpperCase()),
      h("span", { class: "gi-main" }, h("strong", null, r.student.name),
        h("small", { class: "muted" }, s ? `${timeAgo(s.submitted_at)}${s.late ? ", late" : ""}` : "Not handed in")),
      s ? h("span", { class: `pill ${st[1]}` }, s.status === "graded" ? `${s.grade}/${a.max_points}` : st[0]) : null));
  }));

  const drawDetail = () => {
    const r = rows.find((x) => x.submission && x.submission.id === selected);
    if (!r) {
      mount(detail, emptyState(rows.some((x) => x.submission) ? "Pick a student" : "Nothing handed in yet",
        rows.some((x) => x.submission) ? "Choose someone on the left to read their work." : "Submissions appear here as students hand them in."));
      return;
    }
    const s = r.submission;
    const grade = h("input", { type: "number", min: 0, max: a.max_points, value: s.grade ?? "", class: "input-small", "aria-label": "Grade" });
    const fb = h("textarea", { rows: 5, value: s.feedback || "", placeholder: "What went well, and what to improve. Markdown works." });
    const send = async (statusValue) => {
      try {
        const res = await api.post(`/api/submissions/${s.id}/grade`, {
          status: statusValue, grade: grade.value === "" ? null : +grade.value, feedback: fb.value });
        r.submission = res;
        toast(statusValue === "graded" ? `Graded ${r.student.name}.` : `Sent back to ${r.student.name} for revision.`);
        const next = rows.find((x) => x.submission && x.submission.status === "submitted");
        if (next) selected = next.submission.id;
        drawList(); drawDetail();
      } catch (e) { toast(e.message, "error"); }
    };
    mount(detail, 
      h("div", { class: "row-between" },
        h("div", null, h("h2", null, r.student.name), h("p", { class: "muted" }, r.student.email)),
        h("p", { class: `pill ${STATUS[s.status][1]}` }, STATUS[s.status][0])),
      h("p", { class: "muted small" }, `Handed in ${fmtDate(s.submitted_at)}`, s.late ? h("span", { class: "pill pill-warn" }, "Late") : null),
      s.text ? h("div", { class: "work" }, h("h3", null, "Answer"), h("pre", { class: "work-text" }, s.text)) : null,
      s.link ? h("div", { class: "work" }, h("h3", null, "Link"), h("a", { href: s.link, target: "_blank", rel: "noopener noreferrer" }, icon("link", 15), s.link)) : null,
      s.files.length ? h("div", { class: "work" }, h("h3", null, "Files"), h("ul", { class: "hw-files" }, s.files.map((f) => h("li", null,
        icon("file", 16), h("a", { href: fileUrl(f.id), target: "_blank" }, f.name), h("small", { class: "muted" }, fmtSize(f.size)))))) : null,
      h("form", { class: "grade-form stack", onsubmit: (e) => { e.preventDefault(); send("graded"); } },
        h("label", { class: "inline-field grade-input" }, grade, ` / ${a.max_points} points`),
        field("Feedback", fb),
        h("div", { class: "row" },
          h("button", { type: "submit", class: "btn btn-primary" }, "Save grade"),
          h("button", { type: "button", class: "btn btn-quiet", onclick: () => send("returned") }, "Ask to revise"))));
  };

  const counts = rows.reduce((acc, r) => { if (r.submission) acc[r.submission.status] = (acc[r.submission.status] || 0) + 1; return acc; }, {});
  mount(root, h("div", { class: "page" },
    h("a", { class: "back", href: "#/teach" }, icon("left", 16), "Teaching"),
    h("div", { class: "page-head" },
      h("div", null, h("h1", null, a.title),
        h("p", { class: "muted" }, `${counts.submitted || 0} to grade, ${counts.graded || 0} graded, ${rows.filter((r) => !r.submission).length} not handed in.`,
          a.due_at ? ` Due ${fmtDate(a.due_at)}.` : ""))),
    h("details", { class: "card" }, h("summary", null, "Instructions"), h("div", { class: "prose", html: renderMarkdown(a.instructions) })),
    rows.length ? h("div", { class: "grading" }, h("nav", { "aria-label": "Students" }, listEl), detail)
      : emptyState("No students enrolled", "Students' work will appear here.")));
  drawList();
  drawDetail();
}
