// Teaching space: dashboard and course editor (outline, details, team, students, grades, announcements).
import { api } from "../api.js";
import { renderMarkdown } from "../markdown.js";
import { lineColor, strip } from "../metro.js";
import { mdEditor } from "../blocks/registry.js";
import {
  confirmDelete, debounce, dialog, emptyState, field, fmtDate, h, icon, iconButton, mount, plural, saveIndicator, timeAgo, toast,
} from "../ui.js";

const STATUS_LABEL = { planned: "Planned", outline: "In preparation", draft: "Draft", review: "In review", published: "Open", retired: "Retired" };
const ROLE = { admin: "Admin", owner: "Owner", teacher: "Teacher", assistant: "Assistant" };

export async function dashboard(root, _p, app) {
  const [{ courses }, { queue }] = await Promise.all([api.get("/api/courses?mode=teaching"), api.get("/api/teach/queue")]);

  const newCourse = async () => {
    const { subjects } = await api.get("/api/subjects");
    const title = h("input", { type: "text", required: true, maxlength: 150, placeholder: "e.g. JavaScript for beginners" });
    const subject = h("select", null, h("option", { value: "" }, "No subject yet"), ...subjects.map((s) => h("option", { value: s.id }, s.name)));
    const ok = await dialog({ title: "New course", confirm: "Create course",
      body: h("div", { class: "stack" }, field("Course title", title), field("Subject", subject)) });
    if (!ok || !title.value.trim()) return;
    try {
      const res = await api.post("/api/courses", { title: title.value, subject_id: subject.value ? +subject.value : null });
      toast("Course created. Add your first lessons.");
      app.go(`#/teach/course/${res.id}`);
    } catch (e) { toast(e.message, "error"); }
  };

  const cards = courses.map((c) => h("a", { class: "course-card teach-card", href: `#/teach/course/${c.id}`, style: { "--line": lineColor(c) } },
    h("span", { class: "cc-subject" }, c.subject ? c.subject.name : "No subject"),
    h("h3", { class: "cc-title" }, c.title),
    strip(c.lessons, 0, lineColor(c), plural(c.lessons, "published lesson")),
    h("p", { class: "cc-meta" },
      h("span", { class: `pill ${c.status === "published" ? "pill-ok" : "pill-warn"}` }, STATUS_LABEL[c.status] || c.status),
      `${plural(c.students, "student")}, ${plural(c.lessons, "lesson")}`,
      c.to_grade ? h("span", { class: "pill pill-info" }, `${c.to_grade} to grade`) : null),
    h("p", { class: "cc-teachers" }, `Your role: ${ROLE[c.my_role] || c.my_role}`)));

  mount(root, h("div", { class: "page" },
    h("div", { class: "page-head" },
      h("div", null, h("h1", null, "Teaching"), h("p", { class: "muted" }, "Build courses from blocks, then review what students hand in.")),
      h("button", { type: "button", class: "btn btn-primary", onclick: newCourse }, icon("plus", 16), "New course")),
    h("div", { class: "dash" },
      h("section", null, h("h2", null, "Your courses"),
        cards.length ? h("div", { class: "card-grid card-grid-2" }, cards)
          : emptyState("No courses yet", "Create your first course. You can keep it as a draft until it's ready.",
              h("button", { type: "button", class: "btn btn-primary", onclick: newCourse }, "Create a course"))),
      h("aside", { class: "dash-side" },
        h("section", { class: "side-card" }, h("h2", null, `Homework to grade${queue.length ? ` (${queue.length})` : ""}`),
          queue.length
            ? h("ul", { class: "mini-list" }, queue.slice(0, 12).map((q) => h("li", null,
                h("a", { href: `#/teach/homework/${q.assignment_id}?open=${q.id}` }, `${q.student}: ${q.title}`),
                h("small", { class: "muted" }, `${q.course}, handed in ${timeAgo(q.submitted_at)}`))))
            : h("p", { class: "muted" }, "You're all caught up."))))));
}

// ============================ course editor ===================================

const TABS = [["outline", "Lessons"], ["details", "Details"], ["team", "Teachers"], ["students", "Students"], ["grades", "Gradebook"], ["news", "Announcements"]];

export async function courseEditor(root, [id, tab = "outline"], app) {
  const c = await api.get(`/api/courses/${id}`);
  if (!["admin", "owner", "teacher", "assistant"].includes(c.my_role)) {
    mount(root, h("div", { class: "page narrow" }, h("h1", null, "No access"), h("p", null, "Only this course's teaching team can edit it.")));
    return;
  }
  const canEdit = ["admin", "owner", "teacher"].includes(c.my_role);
  const color = lineColor(c);

  const drafts = (c.sections || []).flatMap((s) => s.lessons || []).filter((l) => l.status !== "published").length;
  const setStatus = async (status) => {
    const body = { status };
    if (status === "published" && drafts) {
      body.publish_lessons = window.confirm(`${plural(drafts, "lesson")} ${drafts === 1 ? "is" : "are"} still a draft. Publish ${drafts === 1 ? "it" : "them"} with the course?\n\nOK: publish everything. Cancel: publish only the course; you can publish lessons one by one.`);
    }
    try {
      await api.patch(`/api/courses/${id}`, body);
      toast(status === "published" ? "Course published. Students can find it in the catalog." : "Course moved back to draft.");
      app.go(`#/teach/course/${id}/${tab}`);
    } catch (e) { toast(e.message, "error"); }
  };

  const publishDrafts = async () => {
    try {
      await api.patch(`/api/courses/${id}`, { status: "published", publish_lessons: true });
      toast(`${plural(drafts, "lesson")} published. Students can open ${drafts === 1 ? "it" : "them"} now.`);
      app.go(`#/teach/course/${id}/${tab}`);
    } catch (e) { toast(e.message, "error"); }
  };
  const body = h("div", { class: "tab-body" });
  mount(root, h("div", { class: "page", style: { "--line": color } },
    h("a", { class: "back", href: "#/teach" }, icon("left", 16), "Teaching"),
    h("div", { class: "page-head editor-head" },
      h("div", null,
        h("h1", null, c.title),
        h("p", { class: "muted" },
          h("span", { class: `pill ${c.status === "published" ? "pill-ok" : "pill-warn"}` }, STATUS_LABEL[c.status] || c.status),
          ` ${plural(c.students, "student")}, ${plural(c.lessons, "published lesson")}`)),
      h("div", { class: "head-actions" },
        h("a", { class: "btn btn-quiet", href: `#/course/${id}` }, icon("eye", 16), "View as student"),
        canEdit && c.status === "published" && drafts
          ? h("button", { type: "button", class: "btn btn-primary", onclick: publishDrafts }, `Publish ${plural(drafts, "draft lesson")}`) : null,
        canEdit ? (c.status === "published"
          ? h("button", { type: "button", class: "btn btn-quiet", onclick: () => setStatus("draft") }, "Unpublish")
          : h("button", { type: "button", class: "btn btn-primary", onclick: () => setStatus("published") }, "Publish course")) : null)),
    h("nav", { class: "tabs", "aria-label": "Course sections" }, TABS.map(([key, label]) =>
      h("a", { class: "tab", href: `#/teach/course/${id}/${key}`, "aria-current": key === tab ? "page" : null }, label))),
    body));

  const views = { outline, details, team, students, grades, news };
  await (views[tab] || outline)(body, c, { app, canEdit, reload: () => app.go(`#/teach/course/${id}/${tab}`) });
}

// ---- Lessons (outline) ----------------------------------------------------------
async function outline(body, c, { app, canEdit, reload }) {
  const sections = c.sections;
  const saveOrder = async () => {
    try {
      await api.put(`/api/courses/${c.id}/outline`, { sections: sections.map((s) => ({ id: s.id, lessons: s.lessons.map((l) => l.id) })) });
      reload();
    } catch (e) { toast(e.message, "error"); }
  };

  const lessonRow = (l, si, li) => {
    const sec = sections[si];
    const move = (d) => {
      const j = li + d;
      if (j < 0 || j >= sec.lessons.length) return;
      [sec.lessons[li], sec.lessons[j]] = [sec.lessons[j], sec.lessons[li]];
      saveOrder();
    };
    const moveTo = h("select", { class: "select-small", "aria-label": "Move to section",
      onchange: (e) => {
        const target = sections.find((s) => s.id === +e.target.value);
        sec.lessons.splice(li, 1);
        target.lessons.push(l);
        saveOrder();
      } }, ...sections.map((s) => h("option", { value: s.id, selected: s.id === sec.id }, s.title)));
    const publish = async () => {
      await api.patch(`/api/lessons/${l.id}`, { status: l.status === "published" ? "draft" : "published" });
      reload();
    };
    return h("li", { class: `ol-lesson ${l.status === "draft" ? "is-draft" : ""}` },
      h("span", { class: "stop-dot", "aria-hidden": "true" }),
      h("div", { class: "ol-main" },
        h("a", { class: "ol-title", href: canEdit ? `#/teach/lesson/${l.id}` : `#/learn/${c.id}/${l.id}` }, l.title),
        h("span", { class: "ol-meta" },
          l.has_quiz ? h("span", { class: "tag" }, "Quiz") : null,
          l.has_assignment ? h("span", { class: "tag" }, "Homework") : null,
          l.is_preview ? h("span", { class: "tag" }, "Free preview") : null,
          `${l.minutes} min`)),
      canEdit ? h("div", { class: "ol-actions" },
        h("button", { type: "button", class: `pill-btn ${l.status === "published" ? "is-on" : ""}`, onclick: publish,
          title: l.status === "published" ? "Students can see this lesson. Click to hide it." : "Hidden from students. Click to publish." },
          l.status === "published" ? "Published" : "Draft"),
        sections.length > 1 ? moveTo : null,
        iconButton("up", "Move up", () => move(-1)),
        iconButton("down", "Move down", () => move(1)),
        iconButton("copy", "Duplicate lesson", async () => {
          const res = await api.post(`/api/lessons/${l.id}/duplicate`);
          toast("Lesson duplicated as a draft.");
          app.go(`#/teach/lesson/${res.id}`);
        }),
        iconButton("trash", "Delete lesson", async () => {
          if (!(await confirmDelete(`“${l.title}”`, "The lesson, its blocks, quiz attempts and homework submissions will be deleted."))) return;
          await api.del(`/api/lessons/${l.id}`);
          toast("Lesson deleted.");
          reload();
        }, "danger")) : null);
  };

  const sectionBox = (s, si) => {
    const title = h("input", { type: "text", class: "sec-title-input", value: s.title, "aria-label": "Section title", disabled: !canEdit,
      onchange: async (e) => {
        if (!e.target.value.trim()) { e.target.value = s.title; return; }
        await api.patch(`/api/sections/${s.id}`, { title: e.target.value });
        s.title = e.target.value;
        toast("Section renamed.");
      } });
    const moveSec = (d) => {
      const j = si + d;
      if (j < 0 || j >= sections.length) return;
      [sections[si], sections[j]] = [sections[j], sections[si]];
      saveOrder();
    };
    return h("section", { class: "ol-section" },
      h("div", { class: "ol-section-head" },
        title,
        canEdit ? h("div", { class: "ol-actions" },
          iconButton("up", "Move section up", () => moveSec(-1)),
          iconButton("down", "Move section down", () => moveSec(1)),
          iconButton("trash", "Delete section", async () => {
            if (!(await confirmDelete(`the section “${s.title}”`, `Its ${plural(s.lessons.length, "lesson")} will be deleted too.`))) return;
            await api.del(`/api/sections/${s.id}`);
            reload();
          }, "danger")) : null),
      h("ol", { class: "ol-lessons" }, s.lessons.map((l, li) => lessonRow(l, si, li))),
      canEdit ? h("button", { type: "button", class: "add-row", onclick: async () => {
        const res = await api.post(`/api/sections/${s.id}/lessons`, { title: "New lesson" });
        app.go(`#/teach/lesson/${res.id}`);
      } }, icon("plus", 16), "Add a lesson") : null);
  };

  mount(body,
    sections.length ? h("div", { class: "outline" }, sections.map(sectionBox))
      : emptyState("No sections yet", "Sections group lessons, like chapters in a book."),
    canEdit ? h("button", { type: "button", class: "btn btn-quiet", onclick: async () => {
      const name = h("input", { type: "text", maxlength: 150, placeholder: "e.g. Loops and functions" });
      const ok = await dialog({ title: "New section", body: field("Section title", name), confirm: "Add section" });
      if (!ok || !name.value.trim()) return;
      await api.post(`/api/courses/${c.id}/sections`, { title: name.value });
      reload();
    } }, icon("plus", 16), "Add a section") : null);
}

// ---- Details --------------------------------------------------------------------
const STATUS_HELP = {
  planned: "Planned: listed in the catalogue with its summary; no lessons visible.",
  outline: "In preparation: listed with the lesson plan; students can't enrol yet.",
  draft: "Draft: hidden from students while you write.",
  review: "In review: hidden from students; ready for a second pair of eyes.",
  published: "Open: students can find it and enrol.",
  retired: "Retired: hidden from the catalogue; enrolled students keep access.",
};
const LEVELS = { orientation: "Orientation", beginner: "Beginner", intermediate: "Intermediate", advanced: "Advanced", professional: "Professional", expert: "Expert / research" };
const splitList = (v, sep) => v.split(sep).map((x) => x.trim()).filter(Boolean);

async function details(body, c, { app, canEdit }) {
  const [{ subjects }, { divisions }, catalog] = await Promise.all([api.get("/api/subjects"), api.get("/api/divisions"),
    api.get("/api/catalog?per_page=48")]);
  const status = saveIndicator();
  const pending = {};
  const flush = debounce(async () => {
    const payload = { ...pending };
    Object.keys(pending).forEach((k) => delete pending[k]);
    status.saving();
    try { await api.patch(`/api/courses/${c.id}`, payload); status.saved(); }
    catch (e) { status.failed(e.message); toast(e.message, "error"); }
  }, 700);
  const save = (k, v) => { pending[k] = v; flush(); };
  const dis = !canEdit;
  const statusHelp = h("p", { class: "hint status-help" }, STATUS_HELP[c.status] || "");

  mount(body, h("div", { class: "form-cols" },
    h("div", { class: "stack" },
      h("div", { class: "row-between" }, h("h2", null, "Course details"), status.el),
      field("Title", h("input", { type: "text", value: c.title, maxlength: 150, disabled: dis, oninput: (e) => e.target.value.trim() && save("title", e.target.value) })),
      field("One-line summary", h("input", { type: "text", value: c.summary, maxlength: 300, disabled: dis, oninput: (e) => save("summary", e.target.value) }),
        "Shown on the course card in the catalog."),
      h("div", { class: "field" }, h("span", { class: "label" }, "Full description"),
        dis ? h("div", { class: "prose", html: renderMarkdown(c.description) }) : mdEditor(c.description, (v) => save("description", v), { rows: 8 })),
      field("Status", h("select", { disabled: dis, value: c.status, onchange: (e) => { save("status", e.target.value); statusHelp.textContent = STATUS_HELP[e.target.value]; } },
        ...Object.keys(STATUS_HELP).map((k) => h("option", { value: k }, { planned: "Planned", outline: "In preparation", draft: "Draft", review: "In review", published: "Open", retired: "Retired" }[k]))),
        null),
      statusHelp,
      h("div", { class: "row" },
        field("School", h("select", { disabled: dis, value: c.division_id ? String(c.division_id) : "", onchange: (e) => save("division_id", e.target.value ? +e.target.value : null) },
          h("option", { value: "" }, "No school"), ...divisions.map((d) => h("option", { value: String(d.id) }, `${String(d.number).padStart(2, "0")}  ${d.name}`)))),
        field("Subject (colour line)", h("select", { disabled: dis, value: c.subject_id ? String(c.subject_id) : "", onchange: (e) => save("subject_id", e.target.value ? +e.target.value : null) },
          h("option", { value: "" }, "No subject"), ...subjects.map((s) => h("option", { value: String(s.id) }, s.name))))),
      h("div", { class: "row row-4" },
        field("Level", h("select", { disabled: dis, value: c.level, onchange: (e) => save("level", e.target.value) },
          ...Object.entries(LEVELS).map(([k, v]) => h("option", { value: k }, v)))),
        field("Language", h("input", { type: "text", value: c.language || "en", maxlength: 10, disabled: dis, oninput: (e) => e.target.value.trim().length >= 2 && save("language", e.target.value.trim()) })),
        field("Hours, from", h("input", { type: "number", min: 0, max: 2000, value: c.duration_min_hours ?? "", disabled: dis, oninput: (e) => save("duration_min_hours", e.target.value === "" ? null : +e.target.value) })),
        field("Hours, to", h("input", { type: "number", min: 0, max: 2000, value: c.duration_max_hours ?? "", disabled: dis, oninput: (e) => save("duration_max_hours", e.target.value === "" ? null : +e.target.value) }))),
      field("What students will be able to do (one per line)", h("textarea", { rows: 5, disabled: dis, value: (c.outcomes || []).join("\n"),
        placeholder: "Explain the OSI model\nCalculate IPv4 subnets", oninput: (e) => save("outcomes", splitList(e.target.value, "\n")) }),
        "Start each line with a verb you could test: explain, build, calculate, compare."),
      field("Who it's for", h("input", { type: "text", value: c.audience || "", maxlength: 500, disabled: dis, oninput: (e) => save("audience", e.target.value) })),
      h("div", { class: "row" },
        field("Tools (comma-separated)", h("input", { type: "text", value: (c.tools || []).join(", "), disabled: dis, oninput: (e) => save("tools", splitList(e.target.value, ",")) })),
        field("Topics for search (comma-separated)", h("input", { type: "text", value: (c.tags || []).join(", "), disabled: dis, oninput: (e) => save("tags", splitList(e.target.value, ",")) }))),
      prerequisitePicker(c, catalog.items, dis),
      field("Web address (slug)", h("input", { type: "text", value: c.slug || "", maxlength: 80, pattern: "[a-z0-9]+(-[a-z0-9]+)*", disabled: dis,
        onchange: (e) => /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(e.target.value) ? save("slug", e.target.value) : toast("Use lowercase letters, numbers and hyphens.", "error") }),
        "Lowercase words joined by hyphens, like networking-fundamentals."),
      c.managed ? h("p", { class: "notice" }, icon("book", 16), "This course came from the curriculum catalogue. Your first edit takes it over, and later catalogue updates won't overwrite your changes.") : null),
    ["admin", "owner"].includes(c.my_role) ? h("div", { class: "danger-zone" },
      h("h2", null, "Delete course"),
      h("p", { class: "muted" }, "Deletes every lesson, quiz attempt, submission and enrollment in this course."),
      h("button", { type: "button", class: "btn btn-danger", onclick: async () => {
        if (!(await confirmDelete(`“${c.title}”`, `All ${plural(c.students, "student")} lose access and their work is deleted.`))) return;
        await api.del(`/api/courses/${c.id}`);
        toast("Course deleted.");
        app.go("#/teach");
      } }, "Delete this course")) : null));
}

// Courses a student should finish first. Saved straight away so a loop can be refused and undone.
function prerequisitePicker(c, courses, dis) {
  const chosen = new Set(c.prerequisite_slugs || []);
  const others = courses.filter((x) => x.id !== c.id && x.slug).sort((a, b) => a.title.localeCompare(b.title));
  const msg = h("p", { class: "hint", role: "status" });
  const box = (x) => {
    const input = h("input", { type: "checkbox", disabled: dis, checked: chosen.has(x.slug) });
    input.onchange = async () => {
      const next = new Set(chosen);
      if (input.checked) next.add(x.slug); else next.delete(x.slug);
      try {
        await api.patch(`/api/courses/${c.id}`, { prerequisites: [...next] });
        chosen.clear(); next.forEach((s) => chosen.add(s));
        msg.textContent = chosen.size ? `Saved. Students see ${chosen.size === 1 ? "this course" : "these courses"} under “Take these first”.` : "Saved. No prerequisites.";
        msg.className = "hint";
      } catch (e) {
        input.checked = !input.checked;
        msg.textContent = e.message;
        msg.className = "hint error-text";
      }
    };
    return h("label", { class: "check-row" }, input, h("span", null, x.title));
  };
  msg.textContent = "Students are told about these before they enroll. They can still start.";
  return h("fieldset", { class: "field prereq-picker" },
    h("legend", { class: "label" }, "Courses to take first"),
    others.length ? h("div", { class: "check-grid" }, others.map(box)) : h("p", { class: "muted" }, "There are no other courses yet."),
    msg);
}

// ---- Teachers -------------------------------------------------------------------
async function team(body, c, { reload }) {
  const manage = ["admin", "owner"].includes(c.my_role);
  const email = h("input", { type: "email", placeholder: "teacher@example.com", required: true });
  const role = h("select", null, h("option", { value: "teacher" }, "Teacher: edits lessons and grades"), h("option", { value: "assistant" }, "Assistant: grades and answers questions"));
  mount(body, h("div", { class: "narrow-left stack" },
    h("h2", null, "Teaching team"),
    h("ul", { class: "people people-rows" }, c.teachers.map((t) => h("li", null,
      h("span", { class: "avatar", "aria-hidden": "true" }, t.name.charAt(0).toUpperCase()),
      h("span", null, h("strong", null, t.name), h("small", null, ROLE[t.role])),
      manage && t.role !== "owner" ? h("button", { type: "button", class: "link-btn danger", onclick: async () => {
        if (!(await dialog({ title: `Remove ${t.name} from this course?`, body: "Their account stays; they just stop teaching this course.", confirm: "Remove", danger: true }))) return;
        await api.del(`/api/courses/${c.id}/staff/${t.id}`);
        reload();
      } }, "Remove") : null))),
    manage ? h("form", { class: "card stack", onsubmit: async (e) => {
      e.preventDefault();
      try {
        await api.post(`/api/courses/${c.id}/staff`, { email: email.value, role: role.value });
        toast("Added to the teaching team.");
        reload();
      } catch (ex) { toast(ex.message, "error"); }
    } },
      h("h3", null, "Add a teacher"),
      h("p", { class: "muted" }, "They need an Academy account first. The admin can create one on the Team page."),
      h("div", { class: "row" }, field("Their email", email), field("Role", role)),
      h("div", null, h("button", { type: "submit", class: "btn btn-primary" }, "Add to course"))) : null));
}

// ---- Students ------------------------------------------------------------------
async function students(body, c) {
  const { students: list } = await api.get(`/api/courses/${c.id}/students`);
  mount(body, list.length
    ? h("div", { class: "table-wrap" }, h("table", { class: "table" },
        h("thead", null, h("tr", null, h("th", null, "Student"), h("th", null, "Progress"), h("th", null, "Last lesson done"), h("th", null, "Joined"))),
        h("tbody", null, list.map((s) => h("tr", null,
          h("td", null, h("strong", null, s.name), h("small", { class: "muted block" }, s.email)),
          h("td", null, h("div", { class: "cell-progress" }, h("span", { class: "bar", style: { "--p": `${s.progress.percent}%` } }), `${s.progress.percent}%`)),
          h("td", null, s.last_active ? timeAgo(s.last_active) : h("span", { class: "muted" }, "Not started")),
          h("td", null, fmtDate(s.enrolled_at, false)))))))
    : emptyState("No students yet", c.status === "published" ? "Share the course link so students can enroll." : "Publish the course so students can find it."));
}

// ---- Gradebook -------------------------------------------------------------------
async function grades(body, c) {
  const g = await api.get(`/api/courses/${c.id}/gradebook`);
  if (!g.rows.length) { mount(body, emptyState("No students yet", "Grades appear here once students enroll.")); return; }
  if (!g.quizzes.length && !g.assignments.length) { mount(body, emptyState("Nothing to grade yet", "Add a quiz or homework block to a lesson.")); return; }
  const label = { submitted: "To grade", returned: "Revising" };
  mount(body, h("div", { class: "table-wrap" }, h("table", { class: "table gradebook" },
    h("thead", null, h("tr", null, h("th", null, "Student"), h("th", null, "Progress"),
      ...g.quizzes.map((q) => h("th", { title: q.lesson }, h("span", { class: "th-kind" }, "Quiz"), q.title)),
      ...g.assignments.map((a) => h("th", { title: a.lesson }, h("span", { class: "th-kind" }, "Homework"), h("a", { href: `#/teach/homework/${a.id}` }, a.title))))),
    h("tbody", null, g.rows.map((r) => h("tr", null,
      h("td", null, h("strong", null, r.student.name)),
      h("td", null, `${r.progress.percent}%`),
      ...r.quizzes.map((q) => h("td", { class: q ? (q.passed ? "cell-ok" : "cell-warn") : "" }, q ? `${q.percent}%` : "—")),
      ...r.assignments.map((s, i) => h("td", { class: s ? (s.status === "graded" ? "cell-ok" : "cell-info") : "" },
        s ? (s.status === "graded" ? `${s.grade}/${g.assignments[i].max_points}` : h("a", { href: `#/teach/homework/${g.assignments[i].id}?open=${s.id}` }, label[s.status])) : "—"))))))));
}

// ---- Announcements ---------------------------------------------------------------
async function news(body, c, { reload }) {
  const { announcements } = await api.get(`/api/courses/${c.id}/announcements`);
  const title = h("input", { type: "text", maxlength: 200, required: true, placeholder: "e.g. Live session moved to Thursday" });
  let text = "";
  mount(body, h("div", { class: "narrow-left stack" },
    h("form", { class: "card stack", onsubmit: async (e) => {
      e.preventDefault();
      try {
        await api.post(`/api/courses/${c.id}/announcements`, { title: title.value, body: text });
        toast("Announcement posted. Students see it on their dashboard.");
        reload();
      } catch (ex) { toast(ex.message, "error"); }
    } }, h("h2", null, "Post an announcement"), field("Title", title),
      h("div", { class: "field" }, h("span", { class: "label" }, "Message"), mdEditor("", (v) => { text = v; }, { rows: 4 })),
      h("div", null, h("button", { type: "submit", class: "btn btn-primary" }, "Post"))),
    announcements.length ? h("ul", { class: "news-list" }, announcements.map((n) => h("li", { class: "card" },
      h("div", { class: "row-between" }, h("h3", null, n.title),
        iconButton("trash", "Delete announcement", async () => {
          if (!(await confirmDelete("this announcement"))) return;
          await api.del(`/api/announcements/${n.id}`);
          reload();
        }, "danger")),
      h("p", { class: "muted small" }, `${n.author || "Teacher"}, ${timeAgo(n.created_at)}`),
      n.body ? h("div", { class: "prose", html: renderMarkdown(n.body) }) : null)))
      : h("p", { class: "muted" }, "No announcements yet.")));
}
