// Lesson editor: a lesson is a stack of blocks. Add, edit, reorder, delete — everything saves by itself.
import { api } from "../api.js";
import { BLOCKS } from "../blocks/registry.js";
import { confirmDelete, debounce, h, icon, iconButton, mount, saveIndicator, toast, toggle } from "../ui.js";

export async function page(root, [lessonId], app) {
  const lesson = await api.get(`/api/lessons/${lessonId}`);
  if (!lesson.can_edit) {
    mount(root, h("div", { class: "page narrow" }, h("h1", null, "No access"), h("p", null, "Only this course's teachers can edit lessons.")));
    return;
  }
  const course = await api.get(`/api/courses/${lesson.course_id}`);
  const types = app.meta.block_types;
  const status = saveIndicator();
  let blocks = lesson.blocks;
  const list = h("div", { class: "blocks-edit" });

  // ---- lesson settings ----------------------------------------------------------
  const saveLesson = debounce(async (changes) => {
    status.saving();
    try { await api.patch(`/api/lessons/${lesson.id}`, changes); status.saved(); }
    catch (e) { status.failed(e.message); toast(e.message, "error"); }
  }, 600);
  const title = h("input", { type: "text", class: "title-input", value: lesson.title, maxlength: 150, "aria-label": "Lesson title",
    oninput: (e) => e.target.value.trim() && saveLesson({ title: e.target.value.trim() }) });
  const minutes = h("input", { type: "number", class: "input-small", min: 1, max: 600, value: lesson.minutes, "aria-label": "Minutes",
    oninput: (e) => +e.target.value > 0 && saveLesson({ minutes: +e.target.value }) });

  // ---- palette -----------------------------------------------------------------
  function inserter(afterId) {
    const wrap = h("div", { class: "inserter" });
    const btn = h("button", { type: "button", class: "inserter-btn", "aria-expanded": "false",
      onclick: () => {
        const open = !wrap.classList.contains("is-open");
        document.querySelectorAll(".inserter.is-open").forEach((x) => { x.classList.remove("is-open"); x.querySelector(".inserter-btn").setAttribute("aria-expanded", "false"); });
        wrap.classList.toggle("is-open", open);
        btn.setAttribute("aria-expanded", String(open));
        if (open) wrap.querySelector(".palette button").focus();
      } }, icon("plus", 16), h("span", null, "Add a block"));
    const palette = h("div", { class: "palette", role: "menu" }, types.map((t) => h("button", { type: "button", role: "menuitem",
      onclick: async () => {
        wrap.classList.remove("is-open");
        try {
          status.saving();
          const b = await api.post(`/api/lessons/${lesson.id}/blocks`, { type: t.type, after_id: afterId });
          const idx = afterId ? blocks.findIndex((x) => x.id === afterId) + 1 : blocks.length;
          blocks.splice(idx, 0, b);
          status.saved();
          draw(b.id);
        } catch (e) { status.failed(); toast(e.message, "error"); }
      } },
      h("span", { class: "pal-icon", "aria-hidden": "true" }, icon((BLOCKS[t.type] || {}).icon || "plus", 18)),
      h("span", null, h("strong", null, t.label), h("small", null, t.description)))));
    wrap.append(btn, palette);
    return wrap;
  }

  // ---- one block card ------------------------------------------------------------
  function card(b, i) {
    const def = BLOCKS[b.type];
    const label = (types.find((t) => t.type === b.type) || { label: b.type }).label;
    const pending = { ...b.data };
    const push = async () => {
      status.saving();
      try {
        const res = await api.patch(`/api/blocks/${b.id}`, { data: pending });
        Object.assign(b, { file: res.file });
        b.data = res.data;
        status.saved();
      } catch (e) { status.failed(e.message); toast(e.message, "error"); }
    };
    const later = debounce(push, 700);
    const ctx = {
      app, lessonId: lesson.id, courseId: lesson.course_id, status,
      save(changes, now = false) { Object.assign(pending, changes); now ? later.flush() : later(); },
    };
    const move = async (d) => {
      const j = i + d;
      if (j < 0 || j >= blocks.length) return;
      [blocks[i], blocks[j]] = [blocks[j], blocks[i]];
      draw(b.id);
      status.saving();
      try { await api.put(`/api/lessons/${lesson.id}/blocks/order`, { ids: blocks.map((x) => x.id) }); status.saved(); }
      catch (e) { status.failed(e.message); toast(e.message, "error"); }
    };
    const remove = async () => {
      const owns = b.type === "quiz" ? "The quiz and all students' attempts will be deleted." :
        b.type === "assignment" ? "The homework and all students' submissions will be deleted." : "";
      if (!(await confirmDelete(`this ${label.toLowerCase()} block`, owns))) return;
      try {
        await api.del(`/api/blocks/${b.id}`);
        blocks = blocks.filter((x) => x.id !== b.id);
        draw();
        toast("Block deleted.");
      } catch (e) { toast(e.message, "error"); }
    };
    return h("section", { class: `block-card type-${b.type}`, dataset: { id: b.id }, "aria-label": `${label} block` },
      h("header", { class: "block-card-head" },
        h("span", { class: "block-type" }, icon(def ? def.icon : "plus", 16), label),
        h("div", { class: "block-tools" },
          iconButton("up", "Move up", () => move(-1)),
          iconButton("down", "Move down", () => move(1)),
          iconButton("trash", "Delete block", remove, "danger"))),
      h("div", { class: "block-card-body" }, def ? def.edit(b, ctx) : h("p", { class: "error-text" }, `Unknown block type “${b.type}”.`)));
  }

  function draw(focusId) {
    const kids = [];
    blocks.forEach((b, i) => {
      kids.push(card(b, i));
      kids.push(inserter(b.id));
    });
    mount(list, ...(blocks.length ? [inserter(null), ...kids] : [h("div", { class: "empty" },
      h("h3", null, "This lesson is empty"), h("p", null, "Add text, code, a video, a quiz or homework."), inserter(null))]));
    if (focusId) {
      const el = list.querySelector(`[data-id="${focusId}"]`);
      if (el) {
        el.scrollIntoView({ block: "nearest", behavior: "smooth" });
        const f = el.querySelector("textarea, input:not([type=radio]):not([type=checkbox]), select");
        if (f && focusId && document.activeElement && !el.contains(document.activeElement)) f.focus({ preventScroll: true });
      }
    }
  }

  root.addEventListener("click", (e) => {
    if (!e.target.closest(".inserter")) document.querySelectorAll(".inserter.is-open").forEach((x) => x.classList.remove("is-open"));
  });

  mount(root, h("div", { class: "page editor-page", style: { "--line": (course.subject && course.subject.color) || "var(--line-default)" } },
    h("div", { class: "editor-bar" },
      h("a", { class: "back", href: `#/teach/course/${course.id}` }, icon("left", 16), course.title),
      h("div", { class: "editor-bar-right" }, status.el,
        h("a", { class: "btn btn-quiet btn-small", href: `#/learn/${course.id}/${lesson.id}` }, icon("eye", 16), "Preview"))),
    h("p", { class: "lesson-section" }, lesson.section ? lesson.section.title : ""),
    h("h1", { class: "sr-only" }, `Edit: ${lesson.title}`),
    title,
    h("div", { class: "lesson-settings" },
      toggle("Published", lesson.status === "published", (v) => saveLesson.flush({ status: v ? "published" : "draft" })),
      toggle("Free preview", !!lesson.is_preview, (v) => saveLesson.flush({ is_preview: v })),
      h("label", { class: "inline-field" }, minutes, " minutes")),
    list,
    h("div", { class: "editor-foot" },
      lesson.next ? h("a", { class: "btn btn-quiet", href: `#/teach/lesson/${lesson.next.id}` }, "Next lesson", icon("right", 16)) : null,
      h("button", { type: "button", class: "btn btn-danger-quiet", onclick: async () => {
        if (!(await confirmDelete(`the lesson “${lesson.title}”`))) return;
        await api.del(`/api/lessons/${lesson.id}`);
        toast("Lesson deleted.");
        app.go(`#/teach/course/${course.id}`);
      } }, icon("trash", 16), "Delete lesson"))));
  draw();
}
