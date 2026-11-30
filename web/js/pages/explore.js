// Explore the Academy: course search with filters, the list of schools, and one school's page.
import { api } from "../api.js";
import { debounce, emptyState, h, icon, mount, plural } from "../ui.js";
import { courseCard, LEVEL } from "./catalog.js";

const AVAIL = [["", "All"], ["open", "Open now"], ["coming", "Coming soon"]];

// ---- course search -------------------------------------------------------------------
export async function catalog(root, _p, app, query) {
  const { divisions } = await api.get("/api/divisions");
  const state = {
    q: query.get("q") || "", division: query.get("division") || "", level: query.get("level") || "",
    availability: query.get("availability") || "", page: 1,
  };
  const results = h("div", { class: "card-grid", "aria-live": "polite" });
  const count = h("p", { class: "muted results-count", role: "status" });
  const more = h("button", { type: "button", class: "btn btn-quiet", hidden: true, onclick: () => { state.page += 1; load(true); } }, "Show more courses");

  const syncUrl = () => {
    const p = new URLSearchParams();
    for (const k of ["q", "division", "level", "availability"]) if (state[k]) p.set(k, state[k]);
    const hash = `#/catalog${p.toString() ? `?${p}` : ""}`;
    if (location.hash !== hash) history.replaceState(null, "", hash);
  };

  let seq = 0;
  async function load(append = false) {
    const my = ++seq;
    if (!append) state.page = 1;
    syncUrl();
    const p = new URLSearchParams({ page: state.page, per_page: 24 });
    for (const k of ["q", "division", "level", "availability"]) if (state[k]) p.set(k, state[k]);
    const data = await api.get(`/api/catalog?${p}`);
    if (my !== seq) return;
    const cards = data.items.map((c) => courseCard(c));
    if (append) results.append(...cards);
    else mount(results, cards.length ? cards : emptyState("No courses match",
      state.q ? `Nothing found for "${state.q}". Try a shorter word, or browse the schools.` : "Try removing a filter.",
      h("a", { class: "btn btn-quiet", href: "#/divisions" }, "Browse the 50 schools")));
    count.textContent = data.total ? `${plural(data.total, "course")}, ${data.facets.availability.open} open now` : "";
    more.hidden = data.page * data.per_page >= data.total;
    for (const [v] of AVAIL) {
      const n = v === "open" ? data.facets.availability.open : v === "coming" ? data.facets.availability.coming : null;
      const el = availBox.querySelector(`[data-v="${v}"] .seg-count`);
      if (el) el.textContent = n === null ? "" : ` ${n}`;
    }
  }
  const reload = debounce(() => load(false), 300);

  const search = h("input", { type: "search", class: "search-input", value: state.q, placeholder: "Search courses, topics or tools: Python, subnetting, Docker…",
    "aria-label": "Search courses", oninput: (e) => { state.q = e.target.value.trim(); reload(); } });
  const schoolSel = h("select", { "aria-label": "School", value: state.division, onchange: (e) => { state.division = e.target.value; load(); } },
    h("option", { value: "" }, "All schools"),
    ...divisions.map((d) => h("option", { value: d.slug }, `${String(d.number).padStart(2, "0")}  ${d.name}${d.courses ? ` (${d.courses})` : ""}`)));
  const levelSel = h("select", { "aria-label": "Level", value: state.level, onchange: (e) => { state.level = e.target.value; load(); } },
    h("option", { value: "" }, "Any level"), ...Object.entries(LEVEL).map(([k, v]) => h("option", { value: k }, v)));
  const availBox = h("div", { class: "seg", role: "radiogroup", "aria-label": "Availability" },
    ...AVAIL.map(([v, label]) => h("label", { class: "seg-opt", dataset: { v } },
      h("input", { type: "radio", name: "avail", value: v, checked: state.availability === v, onchange: () => { state.availability = v; load(); } }),
      h("span", null, label, h("span", { class: "seg-count" })))));

  mount(root, h("div", { class: "page" },
    h("div", { class: "explore-head" },
      h("div", null,
        h("h1", null, "Explore the Academy"),
        h("p", { class: "lead" }, "Fifty schools, from computer basics to research. Open courses you can start today, and the plan for what comes next.")),
      h("a", { class: "btn btn-quiet", href: "#/divisions" }, icon("book", 16), "Browse by school")),
    h("form", { class: "search-bar", role: "search", onsubmit: (e) => { e.preventDefault(); reload.flush(); } }, icon("eye", 18), search),
    h("div", { class: "filters" }, schoolSel, levelSel, availBox),
    count, results, h("div", { class: "more-row" }, more)));
  await load();
  if (state.q) search.focus();
}

// ---- all schools ---------------------------------------------------------------------------
export async function divisions(root, _p, app, query) {
  const { divisions: list } = await api.get("/api/divisions");
  const listEl = h("ol", { class: "school-list" });
  const status = h("p", { class: "muted", role: "status" });

  const draw = (term) => {
    const t = term.trim().toLowerCase();
    const rows = list.map((d) => {
      if (!t) return { d, hits: [] };
      const inName = d.name.toLowerCase().includes(t) || d.summary.toLowerCase().includes(t);
      const hits = d.topics.filter((x) => x.toLowerCase().includes(t));
      return inName || hits.length ? { d, hits } : null;
    }).filter(Boolean);
    status.textContent = t ? `${plural(rows.length, "school")} match "${term.trim()}"` : `${list.length} schools, ${list.reduce((s, d) => s + d.topics.length, 0)} topics`;
    mount(listEl, rows.length ? rows.map(({ d, hits }) => h("li", null,
      h("a", { class: "school-row", href: `#/division/${d.slug}` },
        h("span", { class: "school-num", "aria-hidden": "true" }, String(d.number).padStart(2, "0")),
        h("span", { class: "school-main" },
          h("strong", null, d.name),
          h("span", { class: "school-sum" }, d.summary),
          hits.length ? h("span", { class: "school-hits" }, hits.slice(0, 5).map((x) => h("span", { class: "topic-chip is-hit" }, x)),
            hits.length > 5 ? h("span", { class: "muted small" }, ` +${hits.length - 5} more`) : null) : null),
        h("span", { class: "school-count" }, d.courses ? plural(d.courses, "course") : h("span", { class: "muted" }, "Topics only"))))) :
      [h("li", null, emptyState("No school matches", "Try another word, like \"cloud\" or \"Kotlin\"."))]);
  };

  const filter = h("input", { type: "search", class: "search-input", value: query.get("q") || "", placeholder: "Find a school or topic: Kubernetes, SQL, robotics…",
    "aria-label": "Filter schools and topics", oninput: (e) => draw(e.target.value) });
  mount(root, h("div", { class: "page narrow-wide" },
    h("a", { class: "back", href: "#/catalog" }, icon("left", 16), "Explore"),
    h("h1", null, "Schools"),
    h("p", { class: "lead" }, "The Academy is organised into fifty schools. Each lists the topics it covers; courses are added school by school."),
    h("div", { class: "search-bar" }, icon("eye", 18), filter),
    status, listEl));
  draw(filter.value);
}

// ---- one school -----------------------------------------------------------------------------
export async function division(root, [slug]) {
  const d = await api.get(`/api/divisions/${encodeURIComponent(slug)}`);
  const open = d.courses.filter((c) => c.status === "published");
  const coming = d.courses.filter((c) => c.status !== "published");
  const nav = h("nav", { class: "school-pager", "aria-label": "Other schools" },
    d.previous ? h("a", { href: `#/division/${d.previous.slug}` }, icon("left", 16), `${String(d.previous.number).padStart(2, "0")} ${d.previous.name}`) : h("span"),
    d.next ? h("a", { href: `#/division/${d.next.slug}` }, `${String(d.next.number).padStart(2, "0")} ${d.next.name}`, icon("right", 16)) : h("span"));

  mount(root, h("div", { class: "page" },
    h("a", { class: "back", href: "#/divisions" }, icon("left", 16), "All schools"),
    h("p", { class: "school-kicker" }, `School ${String(d.number).padStart(2, "0")}`),
    h("h1", null, d.name),
    d.summary ? h("p", { class: "lead" }, d.summary) : null,
    d.safety_note ? h("aside", { class: "callout callout-warning school-note" }, h("strong", { class: "callout-label" }, "Safety rule"), h("p", null, d.safety_note)) : null,
    h("section", { class: "school-section" },
      h("div", { class: "section-a-head" }, h("h2", null, "Courses"),
        h("a", { href: `#/catalog?division=${d.slug}` }, "Search in this school")),
      d.courses.length
        ? h("div", { class: "stack" },
            open.length ? h("div", { class: "card-grid" }, open.map((c) => courseCard(c))) : null,
            coming.length ? h("div", null, h("h3", { class: "subhead" }, "In preparation"), h("div", { class: "card-grid" }, coming.map((c) => courseCard(c)))) : null)
        : emptyState("No courses yet", "This school's courses haven't been written yet. The topics below show what it will cover.")),
    h("section", { class: "school-section" },
      h("h2", null, "What this school covers"),
      h("div", { class: "topic-groups" }, d.topic_groups.map((g) => h("div", { class: "topic-group" },
        g.label ? h("h3", null, g.label) : null,
        h("ul", { class: "topic-chips", "aria-label": g.label || "Topics" }, g.topics.map((t) => h("li", { class: "topic-chip" }, t))))))),
    nav));
}
