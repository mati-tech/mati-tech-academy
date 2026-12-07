import { api } from "../api.js";
import { renderMarkdown } from "../markdown.js";
import { lineColor, strip } from "../metro.js";
import { emptyState, h, icon, mount, plural, toast } from "../ui.js";
import { pathCard, skillItem } from "./paths.js";

export const LEVEL = { orientation: "Orientation", beginner: "Beginner", intermediate: "Intermediate", advanced: "Advanced", professional: "Professional", expert: "Expert / research" };
export const STATUS = { planned: "Planned", outline: "In preparation", draft: "Draft", review: "In review", published: "Open", retired: "Retired" };

export const hoursText = (c) => (c.duration_min_hours != null && c.duration_max_hours != null
  ? (c.duration_min_hours === c.duration_max_hours ? `about ${c.duration_max_hours} h` : `${c.duration_min_hours}–${c.duration_max_hours} h`)
  : c.minutes ? `about ${Math.max(1, Math.round(c.minutes / 60))} h` : "");

export function courseCard(c, opts = {}) {
  const color = lineColor(c);
  const teachers = (c.teachers || []).filter((t) => t.role !== "assistant").map((t) => t.name).join(", ");
  const notOpen = c.status && c.status !== "published";
  return h("a", { class: `course-card ${notOpen ? "is-coming" : ""}`, href: opts.href || `#/course/${c.id}`, style: { "--line": color } },
    h("span", { class: "cc-top" },
      h("span", { class: "cc-subject" }, c.division ? c.division.name : c.subject ? c.subject.name : "General"),
      notOpen ? h("span", { class: `status-badge status-${c.status}` }, STATUS[c.status] || c.status) : null),
    h("h3", { class: "cc-title" }, c.title),
    c.summary ? h("p", { class: "cc-summary" }, c.summary) : null,
    strip(c.lessons || 0, opts.done || 0, color, `${plural(c.lessons || 0, "lesson")}`),
    h("p", { class: "cc-meta" },
      `${LEVEL[c.level] || c.level}, ${plural(c.lessons || 0, notOpen ? "planned lesson" : "lesson")}`,
      hoursText(c) ? `, ${hoursText(c)}` : "",
      teachers ? h("span", { class: "cc-teachers" }, `with ${teachers}`) : null));
}

// The landing hero: subjects drawn as metro lines, courses as stations.
function metroMap(subjects, courses) {
  const NS = "http://www.w3.org/2000/svg";
  const el = (tag, attrs, text) => {
    const n = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (String(v).startsWith("var(")) n.style.setProperty(k, v); else n.setAttribute(k, v);
    }
    if (text) n.textContent = text;
    return n;
  };
  const lines = subjects.slice(0, 6);
  const W = 560, rowH = 62, top = 34;
  const H = top + rowH * Math.max(lines.length, 1) + 10;
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, class: "metro-map", role: "img",
    "aria-label": `Map of subjects: ${lines.map((s) => s.name).join(", ")}` });
  lines.forEach((s, i) => {
    const y = top + i * rowH;
    const startY = top + ((lines.length - 1) * rowH) / 2;
    const xBend = 120;
    const d = `M24 ${startY} L${xBend - 40} ${startY} L${xBend} ${y} L${W - 24} ${y}`;
    svg.appendChild(el("path", { d, fill: "none", stroke: s.color, "stroke-width": 7, "stroke-linecap": "round", "stroke-linejoin": "round" }));
    const mine = courses.filter((c) => c.subject && c.subject.id === s.id).slice(0, 3);
    svg.appendChild(el("text", { x: xBend + 12, y: y - 14, class: "mm-line" }, s.name));
    const slots = mine.length ? mine : [null];
    const x0 = xBend + 110, x1 = W - 70;
    slots.forEach((c, j) => {
      const cx = slots.length === 1 ? x1 : x0 + (j * (x1 - x0)) / (slots.length - 1);
      const g = el("g", { class: c ? "mm-stop" : "mm-stop mm-soon" });
      g.appendChild(el("circle", { cx, cy: y, r: 9, fill: "var(--surface)", stroke: s.color, "stroke-width": 4 }));
      const last = j === slots.length - 1;
      g.appendChild(el("text", { x: last ? cx + 10 : cx, y: y + 26, "text-anchor": last ? "end" : "middle", class: "mm-label" },
        c ? (c.title.length > 22 ? c.title.slice(0, 21) + "…" : c.title) : "Coming soon"));
      svg.appendChild(g);
    });
  });
  svg.appendChild(el("circle", { cx: 24, cy: top + ((lines.length - 1) * rowH) / 2, r: 12, fill: "var(--ink)" }));
  svg.appendChild(el("circle", { cx: 24, cy: top + ((lines.length - 1) * rowH) / 2, r: 5, fill: "var(--bg)" }));
  return svg;
}

export async function home(root, _p, app) {
  const [{ subjects }, { courses }, { paths }] = await Promise.all([api.get("/api/subjects"), api.get("/api/courses"), api.get("/api/paths")]);
  mount(root,
    h("section", { class: "hero-a" },
      h("div", { class: "page hero-a-in" },
        h("div", { class: "hero-a-copy" },
          h("h1", null, "Learn tech from zero, one station at a time."),
          h("p", { class: "lead" }, "Short lessons, quizzes that check you got it, and homework your teacher reviews. Pick a line and start today."),
          h("div", { class: "hero-a-actions" },
            app.meta.allow_signup ? h("a", { href: "#/register", class: "btn btn-primary btn-lg" }, "Start learning for free") : null,
            h("a", { href: "#/divisions", class: "btn btn-quiet btn-lg" }, "Explore 50 schools"))),
        h("div", { class: "hero-a-map" }, subjects.length ? metroMap(subjects, courses) : null))),
    h("section", { class: "page section-a" },
      h("h2", null, "How a course works"),
      h("ol", { class: "steps-a" },
        h("li", null, h("h3", null, "Read and watch"), h("p", null, "Each lesson is short: text, code, video and cards to memorise.")),
        h("li", null, h("h3", null, "Check yourself"), h("p", null, "Quizzes grade you instantly and explain every answer.")),
        h("li", null, h("h3", null, "Build something"), h("p", null, "Homework is real work. Hand in code, files or a GitHub link.")),
        h("li", null, h("h3", null, "Get feedback"), h("p", null, "Your teacher grades it and tells you what to improve.")))),
    paths.length ? h("section", { class: "page section-a" },
      h("div", { class: "section-a-head" }, h("h2", null, "Choose a path"), h("a", { href: "#/paths" }, `All ${paths.length} paths`)),
      h("div", { class: "card-grid" }, (paths.filter((p) => p.featured).length ? paths.filter((p) => p.featured) : paths).slice(0, 6).map(pathCard))) : null,
    h("section", { class: "page section-a" },
      h("div", { class: "section-a-head" }, h("h2", null, "Open courses"), h("a", { href: "#/catalog" }, "All courses")),
      courses.length
        ? h("div", { class: "card-grid" }, courses.slice(0, 6).map((c) => courseCard(c)))
        : emptyState("Courses are on the way", "The first courses open soon.")));
}

export async function course(root, [id], app) {
  const c = await api.get(`/api/courses/${id}`);
  const color = lineColor(c);
  const enrolled = c.my_role === "student";
  const staff = ["admin", "owner", "teacher", "assistant"].includes(c.my_role);
  const allLessons = c.sections.flatMap((s) => s.lessons);
  const firstOpen = allLessons.find((l) => !l.done) || allLessons[0];

  const enroll = async () => {
    if (!app.me) { app.go(`#/register?next=${encodeURIComponent(`/course/${id}`)}`); return; }
    try {
      await api.post(`/api/courses/${id}/enroll`);
      toast("You're enrolled. Enjoy the course!");
      if (firstOpen) app.go(`#/learn/${id}/${firstOpen.id}`); else app.go(`#/course/${id}`);
    } catch (e) { toast(e.message, "error"); }
  };

  const outlineOnly = c.outline_only;
  const action = staff
    ? h("a", { class: "btn btn-primary btn-lg", href: `#/teach/course/${id}` }, "Edit this course")
    : !c.enrollable && !enrolled
      ? h("p", { class: "notice" }, icon("clock", 18),
          c.status === "retired" ? "This course is no longer open for new students." : "This course is being prepared. The plan is below; enrolment opens when the lessons are published.")
    : enrolled
      ? (firstOpen ? h("a", { class: "btn btn-primary btn-lg", href: `#/learn/${id}/${firstOpen.id}` }, c.progress && c.progress.done ? "Continue learning" : "Start the course") : null)
      : h("button", { type: "button", class: "btn btn-primary btn-lg", onclick: enroll }, app.me ? "Enroll for free" : "Sign up to enroll");
  const missing = (c.prerequisites || []).filter((p) => !p.done);
  const prereqNote = app.me && !staff && !enrolled && c.enrollable && missing.length
    ? h("p", { class: "notice prereq-note" }, icon("info", 18),
        h("span", null, "This course builds on ", ...missing.flatMap((p, i) => [
          i ? (i === missing.length - 1 ? " and " : ", ") : "",
          p.id ? h("a", { href: `#/course/${p.id}` }, p.title) : p.title]),
        ". We recommend finishing ", missing.length > 1 ? "them" : "it", " first, but you can start now."))
    : null;

  const syllabus = h("ol", { class: "syllabus", style: { "--line": color } },
    c.sections.filter((s) => s.lessons.length).map((s) => h("li", { class: "syl-section" },
      h("h3", null, s.title),
      h("ol", null, s.lessons.map((l) => {
        const open = !outlineOnly && (enrolled || staff || l.is_preview) || (staff && outlineOnly);
        const label = h("span", { class: "syl-title" }, l.title);
        return h("li", { class: `syl-stop ${l.done ? "is-done" : ""}` },
          h("span", { class: "stop-dot", "aria-hidden": "true" }),
          open ? h("a", { href: `#/learn/${id}/${l.id}` }, label) : label,
          h("span", { class: "syl-meta" },
            l.is_preview && !enrolled && !staff ? h("span", { class: "pill pill-info" }, "Free preview") : null,
            l.has_quiz ? h("span", { class: "tag" }, "Quiz") : null,
            l.has_assignment ? h("span", { class: "tag" }, "Homework") : null,
            `${l.minutes} min`));
      })))));

  mount(root,
    h("section", { class: "course-hero", style: { "--line": color } },
      h("div", { class: "page" },
        h("a", { class: "back", href: "#/catalog" }, icon("left", 16), "Explore"),
        h("p", { class: "course-subject" },
          c.division ? h("a", { href: `#/division/${c.division.slug}` }, c.division.name) : c.subject ? c.subject.name : "General",
          c.status !== "published" ? h("span", { class: `status-badge status-${c.status}` }, STATUS[c.status] || c.status) : null),
        h("h1", null, c.title),
        c.summary ? h("p", { class: "lead" }, c.summary) : null,
        h("ul", { class: "fact-list" },
          h("li", null, h("span", null, "Level"), h("strong", null, LEVEL[c.level] || c.level)),
          h("li", null, h("span", null, outlineOnly ? "Planned lessons" : "Lessons"), h("strong", null, String(c.lessons))),
          hoursText(c) ? h("li", null, h("span", null, "Estimated time"), h("strong", null, hoursText(c))) : null,
          h("li", null, h("span", null, "Language"), h("strong", null, (c.language || "en").toUpperCase())),
          c.enrollable ? h("li", null, h("span", null, "Students"), h("strong", null, String(c.students))) : null),
        staff && ["draft", "review"].includes(c.status) ? h("p", { class: "pill pill-warn" }, "Only the teaching team can see this course") : null,
        enrolled && c.progress ? h("div", { class: "course-progress" }, strip(c.progress.total, c.progress.done, color),
          h("span", null, `${c.progress.done} of ${c.progress.total} lessons done`),
          h("a", { href: `#/grades/${id}` }, "My grades")) : null,
        prereqNote,
        h("div", { class: "course-actions" }, action))),
    h("div", { class: "page course-body" },
      h("div", null,
        c.outcomes && c.outcomes.length ? h("section", { class: "course-about" }, h("h2", null, "What you'll be able to do"),
          h("ul", { class: "outcomes" }, c.outcomes.map((o) => h("li", null, icon("check", 16), h("span", null, o))))) : null,
        c.description ? h("section", { class: "course-about" }, h("h2", null, "About this course"),
          h("div", { class: "prose", html: renderMarkdown(c.description) })) : null,
        h("section", null, h("h2", null, outlineOnly ? "Course plan" : "What's inside"),
          outlineOnly ? h("p", { class: "muted outline-note" }, "Lesson titles from the course plan. They open once the course is published.") : null,
          allLessons.length ? syllabus : h("p", { class: "muted" }, "Lessons are coming soon."))),
      h("aside", { class: "course-side" },
        c.audience ? h("section", { class: "side-block" }, h("h2", null, "Who it's for"), h("p", null, c.audience)) : null,
        c.prerequisites && c.prerequisites.length ? h("section", { class: "side-block" }, h("h2", null, "Take these first"),
          h("ul", { class: "prereq-list" }, c.prerequisites.map((p) => h("li", { class: p.done ? "is-done" : "" },
            h("span", { class: "skill-mark", "aria-hidden": "true" }, p.done ? icon("check", 14) : null),
            h("span", null, p.id ? h("a", { href: `#/course/${p.id}` }, p.title) : p.title,
              p.done ? h("small", { class: "muted" }, " Finished")
                : p.status && p.status !== "published" ? h("small", { class: "muted" }, ` ${(STATUS[p.status] || p.status).toLowerCase()}`) : null))))) : null,
        c.skills && c.skills.length ? h("section", { class: "side-block" }, h("h2", null, "Skills you'll build"),
          h("ul", { class: "skill-list" }, c.skills.map((s) => skillItem(s)))) : null,
        c.paths && c.paths.length ? h("section", { class: "side-block" }, h("h2", null, "Part of these paths"),
          h("ul", { class: "plain-list" }, c.paths.map((p) => h("li", null, h("a", { href: `#/path/${p.slug}` }, p.title))))) : null,
        c.tools && c.tools.length ? h("section", { class: "side-block" }, h("h2", null, "Tools"),
          h("ul", { class: "plain-list" }, c.tools.map((t) => h("li", null, t)))) : null,
        c.tags && c.tags.length ? h("section", { class: "side-block" }, h("h2", null, "Topics"),
          h("ul", { class: "topic-chips" }, c.tags.map((t) => h("li", null, h("a", { class: "topic-chip", href: `#/catalog?q=${encodeURIComponent(t)}` }, t))))) : null,
        c.sources && c.sources.length ? h("section", { class: "side-block" }, h("h2", null, "References"),
          h("ul", { class: "plain-list" }, c.sources.map((r) => h("li", null, h("a", { href: r.url, target: "_blank", rel: "noopener" }, r.title))))) : null,
        c.teachers.length ? h("h2", null, "Teachers") : null,
        h("ul", { class: "people" }, c.teachers.map((t) => h("li", null,
          h("span", { class: "avatar", "aria-hidden": "true" }, t.name.charAt(0).toUpperCase()),
          h("span", null, h("strong", null, t.name), h("small", null, t.role === "assistant" ? "Assistant" : "Teacher"))))),
        enrolled ? h("button", { type: "button", class: "btn btn-quiet btn-small", onclick: async () => {
          await api.del(`/api/courses/${id}/enroll`);
          toast("You left the course. Your progress is kept if you come back.");
          app.go("#/");
        } }, "Leave the course") : null)));
}
