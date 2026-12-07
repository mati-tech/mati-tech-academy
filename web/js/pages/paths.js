// Learning paths: each path is one metro line; every course on it is a station.
import { api } from "../api.js";
import { emptyState, h, icon, mount, plural, toast } from "../ui.js";
import { LEVEL, hoursText } from "./catalog.js";

const PALETTE = ["#D6232F", "#2DA44E", "#1C64D9", "#E07B12", "#8E44AD", "#0E8F9B", "#C2185B", "#5D6B2F"];
export const pathColor = (p) => PALETTE[(p.id - 1) % PALETTE.length];

const STATE = {
  done: "Finished",
  in_progress: "In progress",
  open: "Open now",
  outline: "In preparation",
  coming: "Coming soon",
};

const hoursRange = ([lo, hi]) => (lo ? (lo === hi ? `about ${hi} h` : `${lo}–${hi} h`) : "");

// A horizontal mini-map of the path: filled = finished, ring = available, dashed = not built yet.
function pathStrip(p, color) {
  const NS = "http://www.w3.org/2000/svg";
  const el = (tag, attrs) => {
    const n = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (String(v).startsWith("var(")) n.style.setProperty(k, v); else n.setAttribute(k, v);
    }
    return n;
  };
  const n = Math.max(p.steps_total, 1);
  const pad = 2;
  const x = (i) => (n > 1 ? pad + (i * (100 - 2 * pad)) / (n - 1) : 50);
  const svg = el("svg", { width: "100%", height: 24, class: "strip", role: "img",
    "aria-label": `${p.steps_done} of ${plural(p.steps_total, "course")} finished, ${p.steps_open} open now` });
  svg.appendChild(el("line", { x1: `${pad}%`, y1: 12, x2: `${100 - pad}%`, y2: 12, stroke: color, "stroke-width": 4, "stroke-linecap": "round", opacity: 0.3 }));
  for (let i = 0; i < n; i++) {
    const done = i < p.steps_done;
    const built = i < p.steps_open || done;
    svg.appendChild(el("circle", { cx: `${x(i)}%`, cy: 12, r: 6, fill: done ? color : "var(--surface)", stroke: color,
      "stroke-width": 2.5, "stroke-dasharray": built ? "none" : "3 2.4" }));
  }
  return svg;
}

export function pathCard(p, opts = {}) {
  const color = pathColor(p);
  const kicker = opts.byLevel ? `Starts at ${(LEVEL[p.level] || p.level).toLowerCase()}` : p.area || p.roles.join(", ") || LEVEL[p.level];
  return h("a", { class: "path-card", href: `#/path/${p.slug}`, style: { "--line": color } },
    h("span", { class: "pc-top" },
      h("span", { class: "pc-roles" }, kicker),
      p.following ? h("span", { class: "pill pill-ok" }, "Following") : null),
    h("h3", { class: "pc-title" }, p.title),
    h("p", { class: "pc-summary" }, p.summary),
    pathStrip(p, color),
    h("p", { class: "pc-meta" },
      p.percent ? `${p.percent}% done, ` : "",
      `${plural(p.steps_total, "course")}, ${p.steps_open} open now`,
      hoursRange(p.hours_known) && p.steps_open === p.steps_total ? `, ${hoursRange(p.hours_known)}` : ""));
}

export async function list(root, _p, app) {
  const { paths } = await api.get("/api/paths");
  const areas = [...new Set(paths.map((p) => p.area || "Other"))];
  let area = "", query = "";
  try { area = sessionStorage.getItem("mt-path-area") || ""; } catch (e) { /* storage blocked */ }
  if (area && !areas.includes(area)) area = "";

  const results = h("div", { class: "path-results" });
  const count = h("p", { class: "muted small", role: "status" });
  const chips = h("div", { class: "chip-row", role: "group", "aria-label": "Filter by area" });

  const matches = (p) => {
    if (area && (p.area || "Other") !== area) return false;
    if (!query) return true;
    const hay = [p.title, p.summary, p.area, ...p.step_titles].join(" ").toLowerCase();
    return query.split(/\s+/).every((w) => hay.includes(w));
  };

  const drawChips = () => mount(chips, ["", ...areas].map((a) => h("button", {
    type: "button", class: "chip", "aria-current": a === area ? "true" : "false",
    onclick: () => { area = a; try { sessionStorage.setItem("mt-path-area", a); } catch (e) { /* ignore */ } drawChips(); draw(); },
  }, a || "All areas", h("span", { class: "chip-n" }, String(a ? paths.filter((p) => (p.area || "Other") === a).length : paths.length)))));

  const draw = () => {
    const shown = paths.filter(matches);
    count.textContent = shown.length === paths.length ? `${paths.length} paths` : `${shown.length} of ${paths.length} paths`;
    const mine = !query && !area ? paths.filter((p) => p.following) : [];
    const groups = areas.map((a) => [a, shown.filter((p) => (p.area || "Other") === a)]).filter(([, list]) => list.length);
    mount(results,
      mine.length ? h("section", { class: "path-group" }, h("h2", null, "Paths you follow"), h("div", { class: "card-grid" }, mine.map(pathCard))) : null,
      groups.length ? groups.map(([a, list]) => h("section", { class: "path-group" },
        h("h2", null, a, h("span", { class: "muted group-n" }, ` ${list.length}`)), h("div", { class: "card-grid" }, list.map((x) => pathCard(x, { byLevel: true })))))
        : emptyState("No path matches", "Try a shorter word, or choose All areas.",
            h("button", { type: "button", class: "btn btn-quiet", onclick: () => { query = ""; area = ""; search.value = ""; drawChips(); draw(); } }, "Show all paths")));
  };

  const search = h("input", { type: "search", class: "path-search", placeholder: "Search paths: cloud, data, security, Android…",
    "aria-label": "Search paths", oninput: (e) => { query = e.target.value.trim().toLowerCase(); draw(); } });

  mount(root, h("div", { class: "page" },
    h("div", { class: "page-head paths-head" },
      h("div", null,
        h("h1", null, "Learning paths"),
        h("p", { class: "lead" }, "A path puts courses in the right order for a goal, from your first lesson towards a role. New to tech? Start with ",
          h("a", { href: "#/path/start-in-tech" }, "Start in tech"), "."))),
    h("div", { class: "path-tools" }, search, chips, count),
    results,
    !app.me ? h("p", { class: "muted paths-note" }, "Sign up to follow a path and see your progress on it.") : null));
  drawChips();
  draw();
}

export async function detail(root, [slug], app) {
  let p = await api.get(`/api/paths/${slug}`);
  const color = pathColor(p);

  const follow = async () => {
    if (!app.me) { app.go(`#/register?next=${encodeURIComponent(`/path/${slug}`)}`); return; }
    try {
      p = p.following ? await api.del(`/api/paths/${slug}/follow`) : await api.post(`/api/paths/${slug}/follow`);
      toast(p.following ? "Path added to My learning." : "You stopped following this path.");
      draw();
    } catch (e) { toast(e.message, "error"); }
  };

  const stepAction = (s) => {
    const c = s.course;
    if (!c) return null;
    if (s.state === "done") return h("a", { class: "btn btn-quiet btn-small", href: `#/course/${c.id}` }, "Review");
    if (s.state === "in_progress") return h("a", { class: "btn btn-primary btn-small", href: `#/course/${c.id}` }, `Continue, ${s.progress.percent}%`);
    if (s.state === "open") return h("a", { class: `btn ${s.position === p.next_step ? "btn-primary" : "btn-quiet"} btn-small`, href: `#/course/${c.id}` }, "Start");
    return h("a", { class: "btn btn-quiet btn-small", href: `#/course/${c.id}` }, "See the plan");
  };

  const stops = () => h("ol", { class: "path-line", style: { "--line": color } }, p.steps.map((s, i) => {
    const c = s.course;
    const title = c ? h("a", { href: `#/course/${c.id}` }, s.title) : h("span", null, s.title);
    const meta = [STATE[s.state]];
    if (c && hoursText(c)) meta.push(hoursText(c));
    if (c) meta.push(LEVEL[c.level] || c.level);
    else if (s.division) meta.push(s.division.name);
    return h("li", { class: `pl-stop state-${s.state} ${s.optional ? "is-optional" : ""} ${s.position === p.next_step ? "is-next" : ""}` },
      h("span", { class: "pl-dot", "aria-hidden": "true" }),
      h("div", { class: "pl-body" },
        h("p", { class: "pl-kicker" }, s.optional ? "Optional" : `Step ${p.steps.slice(0, i + 1).filter((x) => !x.optional).length}`,
          s.position === p.next_step ? h("span", { class: "pill pill-info" }, "Next") : null),
        h("h3", { class: "pl-title" }, title),
        c && c.summary ? h("p", { class: "pl-summary" }, c.summary) : null,
        s.note && s.note !== "Coming soon." ? h("p", { class: "pl-note" }, s.note) : null,
        h("p", { class: "pl-meta" }, meta.join(", ")),
        s.progress && s.state === "in_progress" ? h("div", { class: "pl-progress" },
          h("span", { class: "pl-bar" }, h("span", { style: { width: `${s.progress.percent}%` } })),
          h("span", { class: "muted small" }, `${s.progress.done} of ${s.progress.total} lessons`)) : null),
      h("div", { class: "pl-action" }, stepAction(s)));
  }));

  // Compact list: earned first, then in progress, then the rest; names only, the full list on demand.
  let showAll = false;
  const skills = () => {
    if (!p.skills.length) return null;
    const rank = (s) => (s.progress && s.progress.earned ? 0 : s.progress && s.progress.done ? 1 : 2);
    const sorted = [...p.skills].sort((a, b) => rank(a) - rank(b) || a.name.localeCompare(b.name));
    const LIMIT = 10;
    const list = h("ul", { class: "skill-chips" });
    const fill = () => mount(list, ...(showAll ? sorted : sorted.slice(0, LIMIT)).map((s) => skillItem(s, { compact: true })));
    fill();
    const more = sorted.length > LIMIT ? h("button", { type: "button", class: "link-btn", onclick: (e) => {
      showAll = !showAll; fill(); e.currentTarget.textContent = showAll ? "Show fewer" : `Show all ${sorted.length} skills`;
    } }, `Show all ${sorted.length} skills`) : null;
    const earned = p.skills.filter((s) => s.progress && s.progress.earned).length;
    return h("section", { class: "side-block" },
      h("h2", null, "Skills on this path"),
      h("p", { class: "muted small" }, app.me ? `${earned} of ${p.skills.length} earned` : `${p.skills.length} skills across the courses`),
      list, more);
  };

  const draw = () => mount(root,
    h("section", { class: "course-hero path-hero", style: { "--line": color } },
      h("div", { class: "page" },
        h("a", { class: "back", href: "#/paths" }, icon("left", 16), "All paths"),
        h("p", { class: "course-subject" }, p.area || p.roles.join(", ")),
        h("h1", null, p.title),
        h("p", { class: "lead" }, p.summary),
        h("ul", { class: "fact-list" },
          h("li", null, h("span", null, "Courses"), h("strong", null, String(p.steps_total))),
          h("li", null, h("span", null, "Open now"), h("strong", null, String(p.steps_open))),
          hoursRange(p.hours_known) ? h("li", null, h("span", null, p.steps_open === p.steps_total ? "Estimated time" : "Time for open courses"),
            h("strong", null, hoursRange(p.hours_known))) : null,
          h("li", null, h("span", null, "Starts at"), h("strong", null, LEVEL[p.level] || p.level))),
        app.me && (p.following || p.percent) ? h("div", { class: "course-progress" },
          h("span", { class: "pl-bar pl-bar-lg" }, h("span", { style: { width: `${p.percent}%` } })),
          h("span", null, `${p.percent}% done, ${p.steps_done} of ${plural(p.steps_total, "course")} finished`)) : null,
        h("div", { class: "course-actions" },
          h("button", { type: "button", class: `btn ${p.following ? "btn-quiet" : "btn-primary"} btn-lg`, onclick: follow },
            p.following ? "Stop following" : app.me ? "Follow this path" : "Sign up to follow"),
          p.next ? h("a", { class: "btn btn-quiet btn-lg", href: `#/course/${p.next.course_id}` },
            p.next.state === "in_progress" ? "Continue: " : "Start with: ", p.next.title) : null))),
    h("div", { class: "page course-body" },
      h("div", null,
        p.outcomes.length ? h("section", { class: "course-about" }, h("h2", null, "Where this path takes you"),
          h("ul", { class: "outcomes" }, p.outcomes.map((o) => h("li", null, icon("check", 16), h("span", null, o))))) : null,
        p.description ? h("section", { class: "course-about" }, h("h2", null, "About this path"), h("p", null, p.description)) : null,
        h("section", null, h("h2", null, "The route"),
          h("p", { class: "muted outline-note" }, "Take the courses in this order. Each one builds on the ones before it."),
          stops())),
      h("aside", { class: "course-side" },
        p.entry ? h("section", { class: "side-block" }, h("h2", null, "Before you start"), h("p", null, p.entry)) : null,
        p.audience ? h("section", { class: "side-block" }, h("h2", null, "Who it's for"), h("p", null, p.audience)) : null,
        skills(),
        p.related && p.related.length ? h("section", { class: "side-block" }, h("h2", null, "Related paths"),
          h("ul", { class: "plain-list" }, p.related.map((r) => h("li", null, h("a", { href: `#/path/${r.slug}` }, r.title))))) : null,
        h("p", { class: "muted small path-honest" }, "Finishing a path shows you have practised these skills. It doesn't guarantee a job: employers also look at your projects and experience."))));
  draw();
}

export function skillItem(s, { compact = false } = {}) {
  const prog = s.progress;
  const earned = prog && prog.earned;
  const started = prog && prog.done > 0 && !earned;
  const note = earned ? "Earned" : started ? `${prog.done} of ${prog.total} lessons` : compact ? "" : s.description;
  return h("li", { class: `skill ${earned ? "is-earned" : ""}`, title: compact ? s.description : s.evidence ? `How you show it: ${s.evidence}` : null },
    h("span", { class: "skill-mark", "aria-hidden": "true" }, earned ? icon("check", 14) : null),
    h("span", { class: "skill-text" },
      h("strong", null, s.name),
      note ? h("small", { class: "muted" }, note) : null));
}

export const shorten = (text, max = 34) => (text.length > max ? text.slice(0, max - 1).trimEnd() + "…" : text);
