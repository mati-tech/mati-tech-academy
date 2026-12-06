// The metro-line motif: every course is a line, every lesson a station.
import { h } from "./ui.js";

const NS = "http://www.w3.org/2000/svg";
const s = (tag, attrs) => {
  const el = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (String(v).startsWith("var(")) el.style.setProperty(k, v); else el.setAttribute(k, v);
  }
  return el;
};

export const lineColor = (course) => (course && course.subject && course.subject.color) || "var(--line-default)";

// A horizontal strip of stations; `done` of `total` filled. Used on cards and the dashboard.
export function strip(total, done = 0, color = "var(--line-default)", label = "") {
  // Percent coordinates: the line stretches to any width while stations stay round.
  const n = Math.max(total, 1);
  const shown = Math.min(n, 16);
  const pad = 1.5;
  const pos = (i) => (shown > 1 ? pad + (i * (100 - 2 * pad)) / (shown - 1) : 50);
  const doneShown = total ? Math.round((done / n) * shown) : 0;
  const svg = s("svg", { width: "100%", height: 22, class: "strip", role: "img",
    "aria-label": label || `${done} of ${total} lessons done` });
  svg.appendChild(s("line", { x1: `${pad}%`, y1: 11, x2: `${100 - pad}%`, y2: 11, stroke: color, "stroke-width": 4, "stroke-linecap": "round", opacity: 0.25 }));
  if (doneShown > 1) {
    svg.appendChild(s("line", { x1: `${pad}%`, y1: 11, x2: `${pos(doneShown - 1)}%`, y2: 11, stroke: color, "stroke-width": 4, "stroke-linecap": "round" }));
  }
  for (let i = 0; i < shown; i++) {
    svg.appendChild(s("circle", { cx: `${pos(i)}%`, cy: 11, r: 5.5, fill: i < doneShown ? color : "var(--surface)", stroke: color, "stroke-width": 2.5 }));
  }
  return svg;
}

// The vertical course outline used in the lesson player.
export function rail(course, currentLessonId, hrefFor) {
  const color = lineColor(course);
  const list = h("ol", { class: "rail", style: { "--line": color } });
  for (const sec of course.sections) {
    if (!sec.lessons.length) continue;
    list.appendChild(h("li", { class: "rail-section" }, sec.title));
    for (const l of sec.lessons) {
      const current = l.id === currentLessonId;
      const kind = l.has_quiz ? "quiz" : l.has_assignment ? "homework" : "lesson";
      list.appendChild(h("li", { class: `rail-stop ${l.done ? "is-done" : ""} ${current ? "is-current" : ""} kind-${kind}` },
        h("a", { href: hrefFor(l), "aria-current": current ? "page" : null },
          h("span", { class: "stop-dot", "aria-hidden": "true" }),
          h("span", { class: "stop-title" }, l.title),
          h("span", { class: "stop-meta" },
            l.done ? "Done" : kind === "quiz" ? "Has a quiz" : kind === "homework" ? "Homework" : `${l.minutes} min`,
            l.status === "draft" ? " (draft)" : ""))));
    }
  }
  return list;
}
