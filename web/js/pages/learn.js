// The lesson player: course line on the left, lesson on the right.
import { api } from "../api.js";
import { renderBlock } from "../blocks/registry.js";
import { lineColor, rail } from "../metro.js";
import { confirmDelete, h, icon, mount, plural, timeAgo, toast } from "../ui.js";

export async function player(root, [courseId, lessonId], app) {
  const course = await api.get(`/api/courses/${courseId}`);
  let lesson;
  try {
    lesson = await api.get(`/api/lessons/${lessonId}`);
  } catch (e) {
    if (e.status !== 403) throw e;
    mount(root, h("div", { class: "page narrow locked" },
      h("h1", null, "This lesson is for enrolled students"),
      h("p", null, `Enroll in “${course.title}” to open every lesson, take quizzes and hand in homework.`),
      h("a", { class: "btn btn-primary", href: `#/course/${courseId}` }, "See the course")));
    return;
  }
  const color = lineColor(course);
  const staff = ["admin", "owner", "teacher", "assistant"].includes(lesson.my_role);
  const ctx = { app, lesson, lessonId: lesson.id, courseId: course.id,
    onSubmitted: () => markDone(true), onPassed: () => markDone(true) };

  const doneBtn = h("button", { type: "button", class: "btn btn-quiet" });
  const drawDone = () => {
    mount(doneBtn, icon("check", 16), lesson.done ? "Done" : "Mark as done");
    doneBtn.classList.toggle("is-done", lesson.done);
    doneBtn.setAttribute("aria-pressed", String(lesson.done));
  };
  async function markDone(value = !lesson.done, quiet = true) {
    if (!lesson.my_role || staff || value === lesson.done) return;
    try {
      await (value ? api.post(`/api/lessons/${lesson.id}/complete`) : api.del(`/api/lessons/${lesson.id}/complete`));
      lesson.done = value;
      drawDone();
      const stop = root.querySelector(".rail-stop.is-current");
      if (stop) stop.classList.toggle("is-done", value);
      if (!quiet) toast(value ? "Lesson marked as done." : "Marked as not done.");
    } catch (e) { toast(e.message, "error"); }
  }
  doneBtn.addEventListener("click", () => markDone(!lesson.done, false));
  drawDone();

  const next = lesson.next
    ? h("a", { class: "btn btn-primary", href: `#/learn/${courseId}/${lesson.next.id}`,
        onclick: () => { if (!lesson.done) markDone(true); } }, lesson.my_role && !staff && !lesson.done ? "Done, next lesson" : "Next lesson", icon("right", 16))
    : h("a", { class: "btn btn-primary", href: `#/course/${courseId}`, onclick: () => { if (!lesson.done) markDone(true); } },
        lesson.my_role && !staff ? "Finish and see the course" : "Back to the course");

  const outline = rail(course, lesson.id, (l) => `#/learn/${courseId}/${l.id}`);
  const outlineToggle = h("button", { type: "button", class: "btn btn-quiet btn-small outline-toggle", "aria-expanded": "false",
    onclick: (e) => {
      const open = root.querySelector(".player").classList.toggle("outline-open");
      e.currentTarget.setAttribute("aria-expanded", String(open));
    } }, icon("menu", 16), "Course outline");

  const blocks = lesson.blocks.map((b) => renderBlock(b, ctx)).filter(Boolean);

  mount(root, h("div", { class: "player", style: { "--line": color } },
    h("aside", { class: "player-side", "aria-label": "Course outline" },
      h("a", { class: "player-course", href: `#/course/${courseId}` }, icon("left", 16), course.title),
      course.progress ? h("p", { class: "muted small" }, `${course.progress.done} of ${course.progress.total} lessons done`) : null,
      outline),
    h("article", { class: "player-main" },
      outlineToggle,
      h("header", { class: "lesson-head" },
        h("p", { class: "lesson-section" }, lesson.section ? lesson.section.title : ""),
        h("h1", null, lesson.title),
        h("p", { class: "muted" }, `${lesson.minutes} min`,
          lesson.status === "draft" ? h("span", { class: "pill pill-warn" }, "Draft, students can't see it") : null,
          lesson.can_edit ? h("a", { class: "edit-link", href: `#/teach/lesson/${lesson.id}` }, icon("edit", 15), "Edit lesson") : null)),
      blocks.length ? h("div", { class: "lesson-body" }, blocks) : h("p", { class: "muted" }, "This lesson is empty for now."),
      h("nav", { class: "lesson-nav", "aria-label": "Lesson navigation" },
        lesson.prev ? h("a", { class: "btn btn-quiet", href: `#/learn/${courseId}/${lesson.prev.id}` }, icon("left", 16), "Previous") : h("span"),
        h("div", { class: "lesson-nav-right" }, lesson.my_role && !staff ? doneBtn : null, next)),
      lesson.my_role ? comments(lesson, app) : null)));
}

function comments(lesson, app) {
  const box = h("section", { class: "qa", "aria-labelledby": "qa-title" });
  const list = h("div", { class: "qa-list" });
  let replyTo = null;
  const body = h("textarea", { rows: 3, placeholder: "Ask a question about this lesson. Teachers and classmates can answer.", maxlength: 5000 });
  const replying = h("p", { class: "qa-replying", hidden: true });
  const form = h("form", { class: "qa-form", onsubmit: async (e) => {
    e.preventDefault();
    if (!body.value.trim()) return;
    try {
      const res = await api.post(`/api/lessons/${lesson.id}/comments`, { body: body.value, parent_id: replyTo });
      body.value = "";
      replyTo = null;
      replying.hidden = true;
      draw(res.comments);
    } catch (ex) { toast(ex.message, "error"); }
  } }, replying, body, h("div", null, h("button", { type: "submit", class: "btn btn-primary btn-small" }, "Post")));

  const item = (c, all) => h("div", { class: `qa-item ${c.parent_id ? "is-reply" : ""}` },
    h("div", { class: "qa-meta" },
      h("span", { class: "avatar avatar-sm", "aria-hidden": "true" }, (c.author || "?").charAt(0).toUpperCase()),
      h("strong", null, c.author || "Former member"),
      c.is_teacher ? h("span", { class: "pill pill-info" }, "Teacher") : null,
      h("span", { class: "muted" }, timeAgo(c.created_at))),
    h("p", { class: "qa-body" }, c.body),
    h("div", { class: "qa-actions" },
      !c.parent_id ? h("button", { type: "button", class: "link-btn", onclick: () => {
        replyTo = c.id;
        replying.hidden = false;
        mount(replying, `Replying to ${c.author}. `, h("button", { type: "button", class: "link-btn",
          onclick: () => { replyTo = null; replying.hidden = true; } }, "Cancel"));
        body.focus();
      } }, "Reply") : null,
      c.can_delete ? h("button", { type: "button", class: "link-btn danger", onclick: async () => {
        if (!(await confirmDelete("this comment"))) return;
        await api.del(`/api/comments/${c.id}`);
        load();
      } }, "Delete") : null),
    ...all.filter((r) => r.parent_id === c.id).map((r) => item(r, all)));

  const title = h("h2", { id: "qa-title" }, "Questions");
  const draw = (all) => {
    title.textContent = all.length ? `Questions (${all.length})` : "Questions";
    mount(list, ...(all.length ? all.filter((c) => !c.parent_id).map((c) => item(c, all))
      : [h("p", { class: "muted" }, "No questions yet. Stuck on something? Ask here.")]));
  };
  const load = () => api.get(`/api/lessons/${lesson.id}/comments`).then((r) => draw(r.comments)).catch(() => {});
  load();
  box.append(title, list, form);
  return box;
}
