import { api } from "../api.js";
import { renderMarkdown } from "../markdown.js";
import { strip } from "../metro.js";
import { emptyState, fmtDate, h, icon, mount, plural, timeAgo } from "../ui.js";
import { pathColor, shorten, skillItem } from "./paths.js";

export async function dashboard(root, _p, app) {
  const d = await api.get("/api/dashboard");
  const first = (app.me.name || "").split(" ")[0];

  const courses = d.courses.length
    ? h("ul", { class: "journeys" }, d.courses.map((c) => {
        const color = (c.subject && c.subject.color) || "var(--line-default)";
        const finished = c.progress.total && c.progress.done >= c.progress.total;
        return h("li", { class: "journey", style: { "--line": color } },
          h("div", { class: "journey-top" },
            h("div", null,
              h("p", { class: "journey-subject" }, c.subject ? c.subject.name : "Course"),
              h("h3", null, h("a", { href: `#/course/${c.id}` }, c.title))),
            h("p", { class: "journey-pct" }, `${c.progress.percent}%`)),
          strip(c.progress.total, c.progress.done, color),
          h("div", { class: "journey-bottom" },
            h("span", { class: "muted" }, finished ? "Course finished" : `${c.progress.done} of ${plural(c.progress.total, "lesson")} done`),
            h("span", { class: "journey-links" },
              h("a", { href: `#/grades/${c.id}` }, "Grades"),
              c.next_lesson
                ? h("a", { class: "btn btn-primary btn-small", href: `#/learn/${c.id}/${c.next_lesson.id}` }, "Continue: ", c.next_lesson.title)
                : h("a", { class: "btn btn-quiet btn-small", href: `#/course/${c.id}` }, "Review the course"))));
      }))
    : emptyState("You haven't joined a course yet", "Pick one from the catalog. Every course starts from zero.",
        h("a", { class: "btn btn-primary", href: "#/catalog" }, "Browse courses"));

  const paths = d.paths.length
    ? h("ul", { class: "journeys path-journeys" }, d.paths.map((p) => h("li", { class: "journey", style: { "--line": pathColor(p) } },
        h("div", { class: "journey-top" },
          h("div", null,
            h("p", { class: "journey-subject" }, "Learning path"),
            h("h3", null, h("a", { href: `#/path/${p.slug}` }, p.title))),
          h("p", { class: "journey-pct" }, `${p.percent}%`)),
        h("span", { class: "pl-bar" }, h("span", { style: { width: `${p.percent}%` } })),
        h("div", { class: "journey-bottom" },
          h("span", { class: "muted" }, `${p.steps_done} of ${plural(p.steps_total, "course")} finished`),
          h("span", { class: "journey-links" },
            h("a", { href: `#/path/${p.slug}` }, "See the route"),
            p.next ? h("a", { class: "btn btn-quiet btn-small", href: `#/course/${p.next.course_id}` },
              `${p.next.state === "in_progress" ? "Continue" : "Next"}: ${shorten(p.next.title)}`) : null)))))
    : h("a", { class: "path-prompt", href: "#/paths" }, icon("book", 18),
        h("span", null, h("strong", null, "Choose a learning path"), h("small", { class: "muted" }, "Courses in the right order for a goal, like backend developer or data analyst.")),
        icon("right", 16));

  const skills = (d.skills.earned.length || d.skills.in_progress.length) ? h("section", { class: "side-card" },
    h("h2", null, "Your skills"),
    h("p", { class: "muted small" }, d.skills.earned_count ? `${plural(d.skills.earned_count, "skill")} earned` : "Finish the lessons for a skill to earn it."),
    h("ul", { class: "skill-list" }, [...d.skills.earned.slice(0, 8), ...d.skills.in_progress.slice(0, 4)].map((s) => skillItem(s)))) : null;

  const deadlines = h("section", { class: "side-card" }, h("h2", null, "Homework to do"),
    d.deadlines.length
      ? h("ul", { class: "mini-list" }, d.deadlines.map((a) => h("li", null,
          h("a", { href: `#/learn/${a.course_id}/${a.lesson_id}` }, a.title),
          h("small", { class: a.due_at && new Date(a.due_at) < new Date() ? "error-text" : "muted" },
            `${a.course}, `, a.returned ? "sent back for revision" : a.due_at ? `due ${fmtDate(a.due_at)}` : "no due date"))))
      : h("p", { class: "muted" }, "Nothing due. Nice work."));

  const feedback = h("section", { class: "side-card" }, h("h2", null, "Latest feedback"),
    d.feedback.length
      ? h("ul", { class: "mini-list" }, d.feedback.map((f) => h("li", null,
          h("strong", null, f.title),
          h("small", { class: "muted" }, f.status === "graded" ? `${f.grade}/${f.max_points} points, ${timeAgo(f.graded_at)}` : `Sent back, ${timeAgo(f.graded_at)}`),
          f.feedback ? h("p", { class: "mini-quote" }, f.feedback.length > 140 ? f.feedback.slice(0, 139) + "…" : f.feedback) : null)))
      : h("p", { class: "muted" }, "Grades and comments from your teachers will show here."));

  const news = d.announcements.length ? h("section", { class: "side-card" }, h("h2", null, "Announcements"),
    h("ul", { class: "mini-list" }, d.announcements.map((n) => h("li", null,
      h("strong", null, n.title), h("small", { class: "muted" }, `${n.course}, ${timeAgo(n.created_at)}`),
      n.body ? h("div", { class: "prose small", html: renderMarkdown(n.body) }) : null)))) : null;

  mount(root, h("div", { class: "page" },
    h("div", { class: "dash-head" },
      h("h1", null, first ? `Hi, ${first}` : "My learning"),
      h("p", { class: "muted" }, `${plural(d.stats.lessons_done, "lesson")} done, ${plural(d.stats.quizzes_passed, "quiz", "quizzes")} passed`,
        d.stats.skills_earned ? `, ${plural(d.stats.skills_earned, "skill")} earned` : "")),
    app.isTeacher() ? h("a", { class: "teach-banner", href: "#/teach" }, icon("edit", 18), "Go to your teaching space", icon("right", 16)) : null,
    h("div", { class: "dash" },
      h("div", { class: "dash-main" },
        h("section", null, h("h2", { class: d.paths.length ? "dash-h2" : "sr-only" }, "Your paths"), paths),
        h("section", null, h("h2", { class: d.paths.length ? "dash-h2" : "sr-only" }, "Your courses"), courses)),
      h("div", { class: "dash-side" }, skills, deadlines, feedback, news))));
}

export async function grades(root, [courseId]) {
  const [course, g] = await Promise.all([api.get(`/api/courses/${courseId}`), api.get(`/api/courses/${courseId}/my-grades`)]);
  const quizRows = g.quizzes.map((q, i) => {
    const cell = g.row.quizzes[i];
    return h("tr", null,
      h("td", null, h("a", { href: `#/learn/${courseId}/${q.lesson_id}` }, q.title), h("small", { class: "muted block" }, q.lesson)),
      h("td", null, cell ? `${cell.percent}%` : "Not taken"),
      h("td", null, cell ? (cell.passed ? h("span", { class: "pill pill-ok" }, "Passed") : h("span", { class: "pill pill-warn" }, "Not yet")) : h("span", { class: "muted" }, "Pass mark " + q.pass_percent + "%")));
  });
  const label = { submitted: "Waiting for review", returned: "Revise and resubmit", graded: "Graded" };
  const hwRows = g.assignments.map((a, i) => {
    const s = g.row.assignments[i];
    return h("tr", null,
      h("td", null, h("a", { href: `#/learn/${courseId}/${a.lesson_id}` }, a.title), h("small", { class: "muted block" }, a.lesson)),
      h("td", null, s && s.status === "graded" ? `${s.grade} / ${a.max_points}` : `— / ${a.max_points}`),
      h("td", null, s ? label[s.status] : a.due_at ? `Due ${fmtDate(a.due_at)}` : "Not handed in"));
  });
  mount(root, h("div", { class: "page narrow" },
    h("a", { class: "back", href: `#/course/${courseId}` }, icon("left", 16), course.title),
    h("h1", null, "My grades"),
    h("div", { class: "progress-line", style: { "--line": (course.subject && course.subject.color) || "var(--line-default)" } },
      strip(g.progress.total, g.progress.done, (course.subject && course.subject.color) || "var(--line-default)"),
      h("span", null, `${g.progress.done} of ${g.progress.total} lessons done`)),
    h("h2", null, "Quizzes"),
    quizRows.length ? h("div", { class: "table-wrap" }, h("table", { class: "table" },
      h("thead", null, h("tr", null, h("th", null, "Quiz"), h("th", null, "Best score"), h("th", null, "Result"))), h("tbody", null, quizRows)))
      : h("p", { class: "muted" }, "This course has no quizzes."),
    h("h2", null, "Homework"),
    hwRows.length ? h("div", { class: "table-wrap" }, h("table", { class: "table" },
      h("thead", null, h("tr", null, h("th", null, "Homework"), h("th", null, "Grade"), h("th", null, "Status"))), h("tbody", null, hwRows)))
      : h("p", { class: "muted" }, "This course has no homework.")));
}
