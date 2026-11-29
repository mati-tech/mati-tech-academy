// Block registry (front end). Each block type has:
//   render(block, ctx)  -> what students see
//   edit(block, ctx)    -> the teacher's inline editor; call ctx.save({...changes}) to save
// To add a block type: register it in app/blocks.py, then add an entry here.
import { api, fileUrl } from "../api.js";
import { renderMarkdown } from "../markdown.js";
import { field, fmtSize, h, icon, toast, mount } from "../ui.js";
import { homeworkBlock, homeworkEditor } from "./homework.js";
import { quizBlock, quizEditorSummary } from "./quiz-runner.js";

// ---- shared helpers --------------------------------------------------------------

export function mdEditor(value, onInput, { rows = 8, placeholder = "Write here. Use the buttons or Markdown." } = {}) {
  const ta = h("textarea", { class: "md-input", rows, placeholder, value: value || "" });
  const preview = h("div", { class: "prose md-preview", hidden: true });
  const wrap = (before, after = before, sample = "text") => () => {
    const { selectionStart: a, selectionEnd: b, value: v } = ta;
    const sel = v.slice(a, b) || sample;
    ta.setRangeText(before + sel + after, a, b, "end");
    ta.focus();
    ta.dispatchEvent(new Event("input"));
  };
  const linePrefix = (prefix) => () => {
    const { selectionStart: a, value: v } = ta;
    const start = v.lastIndexOf("\n", a - 1) + 1;
    ta.setRangeText(prefix, start, start, "end");
    ta.focus();
    ta.dispatchEvent(new Event("input"));
  };
  const tb = (label, title, fn) => h("button", { type: "button", class: "tb-btn", title, "aria-label": title, onclick: fn }, label);
  const previewBtn = h("button", { type: "button", class: "tb-btn tb-preview", "aria-pressed": "false",
    onclick: () => {
      const on = preview.hidden;
      preview.hidden = !on;
      ta.hidden = on;
      previewBtn.setAttribute("aria-pressed", String(on));
      previewBtn.textContent = on ? "Edit" : "Preview";
      if (on) preview.innerHTML = renderMarkdown(ta.value) || "<p class='muted'>Nothing written yet.</p>";
    } }, "Preview");
  const grow = () => { ta.style.height = "auto"; ta.style.height = `${Math.min(ta.scrollHeight + 4, 640)}px`; };
  ta.addEventListener("input", () => { grow(); onInput(ta.value); });
  setTimeout(grow, 0);
  ta.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "b") { e.preventDefault(); wrap("**")(); }
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "i") { e.preventDefault(); wrap("*")(); }
  });
  return h("div", { class: "md-editor" },
    h("div", { class: "md-toolbar", role: "toolbar", "aria-label": "Formatting" },
      tb("H", "Heading", linePrefix("## ")),
      tb(h("b", null, "B"), "Bold (Ctrl+B)", wrap("**")),
      tb(h("i", null, "I"), "Italic (Ctrl+I)", wrap("*")),
      tb("•", "Bulleted list", linePrefix("- ")),
      tb("1.", "Numbered list", linePrefix("1. ")),
      tb(icon("link", 15), "Link", wrap("[", "](https://)", "link text")),
      tb("</>", "Inline code", wrap("`")),
      h("span", { class: "tb-spacer" }),
      previewBtn),
    ta, preview);
}

function input(value, onInput, attrs = {}) {
  return h("input", { type: "text", value: value || "", oninput: (e) => onInput(e.target.value), ...attrs });
}

export function videoEmbed(url) {
  if (!url) return null;
  let m;
  let src = null;
  if ((m = url.match(/(?:youtube\.com\/(?:watch\?v=|shorts\/|embed\/)|youtu\.be\/)([\w-]{6,15})/))) src = `https://www.youtube-nocookie.com/embed/${m[1]}`;
  else if ((m = url.match(/vimeo\.com\/(?:video\/)?(\d+)/))) src = `https://player.vimeo.com/video/${m[1]}`;
  else if ((m = url.match(/rutube\.ru\/(?:video|play\/embed)\/([\w]+)/))) src = `https://rutube.ru/play/embed/${m[1]}`;
  if (src) {
    return h("div", { class: "video-frame" }, h("iframe", { src, title: "Video", loading: "lazy",
      allow: "accelerometer; encrypted-media; gyroscope; picture-in-picture; fullscreen", allowfullscreen: true }));
  }
  if (/^https?:\/\/.+\.(mp4|webm|ogg)(\?.*)?$/i.test(url) || url.startsWith("/api/files/")) {
    return h("video", { src: url, controls: true, preload: "metadata", class: "video-file" });
  }
  return h("a", { href: url, target: "_blank", rel: "noopener" }, "Open the video");
}

function uploader(courseId, accept, onDone, label = "Upload a file") {
  const inp = h("input", { type: "file", accept: accept || null, class: "sr-only" });
  const btn = h("label", { class: "btn btn-quiet btn-small upload-btn" }, icon("upload", 16), h("span", null, label), inp);
  inp.addEventListener("change", async () => {
    const f = inp.files[0];
    if (!f) return;
    btn.classList.add("is-busy");
    btn.querySelector("span").textContent = "Uploading…";
    try {
      const res = await api.upload(f, "course", courseId);
      onDone(res);
      toast("File uploaded.");
    } catch (e) {
      toast(e.message, "error");
    } finally {
      btn.classList.remove("is-busy");
      btn.querySelector("span").textContent = label;
      inp.value = "";
    }
  });
  return btn;
}

// ---- flashcards (student side) ------------------------------------------------
function flashcards(cards) {
  let i = 0;
  let flipped = false;
  const face = h("div", { class: "fc-face" });
  const counter = h("span", { class: "fc-count" });
  const card = h("button", { type: "button", class: "fc-card", "aria-live": "polite", onclick: () => { flipped = !flipped; draw(); } }, face);
  const draw = () => {
    const c = cards[i] || { front: "", back: "" };
    card.classList.toggle("is-back", flipped);
    mount(face, 
      h("span", { class: "fc-side" }, flipped ? "Answer" : "Card"),
      h("span", { class: "fc-text" }, flipped ? c.back : c.front),
      h("span", { class: "fc-hint" }, flipped ? "Click to see the card" : "Click to flip"));
    counter.textContent = `${i + 1} / ${cards.length}`;
  };
  const move = (d) => { i = (i + d + cards.length) % cards.length; flipped = false; draw(); };
  draw();
  return h("div", { class: "flashcards" }, card,
    h("div", { class: "fc-nav" },
      h("button", { type: "button", class: "icon-btn", "aria-label": "Previous card", onclick: () => move(-1) }, icon("left")),
      counter,
      h("button", { type: "button", class: "icon-btn", "aria-label": "Next card", onclick: () => move(1) }, icon("right"))));
}

// ---- the registry ------------------------------------------------------------------
export const BLOCKS = {
  text: {
    icon: "book",
    render: (b) => h("div", { class: "prose", html: renderMarkdown(b.data.md) }),
    edit: (b, ctx) => mdEditor(b.data.md, (md) => ctx.save({ md }), { rows: 9 }),
  },

  callout: {
    icon: "chat",
    render: (b) => h("aside", { class: `callout callout-${b.data.style}` },
      h("strong", { class: "callout-label" }, { tip: "Tip", info: "Note", warning: "Watch out" }[b.data.style] || "Note"),
      h("div", { class: "prose", html: renderMarkdown(b.data.md) })),
    edit: (b, ctx) => h("div", { class: "stack" },
      h("div", { class: "seg", role: "radiogroup", "aria-label": "Callout style" },
        ...["tip", "info", "warning"].map((s) => h("label", { class: "seg-opt" },
          h("input", { type: "radio", name: `cs-${b.id}`, value: s, checked: b.data.style === s, onchange: () => ctx.save({ style: s }) }),
          h("span", null, { tip: "Tip", info: "Note", warning: "Warning" }[s])))),
      mdEditor(b.data.md, (md) => ctx.save({ md }), { rows: 3 })),
  },

  code: {
    icon: "copy",
    render: (b) => {
      const copy = h("button", { type: "button", class: "code-copy", onclick: async () => {
        try { await navigator.clipboard.writeText(b.data.code); copy.textContent = "Copied"; setTimeout(() => (copy.textContent = "Copy"), 1500); }
        catch (e) { toast("Select the code and copy it with Ctrl+C.", "error"); }
      } }, "Copy");
      return h("figure", { class: "code-block" },
        h("div", { class: "code-head" }, h("span", null, b.data.language || "code"), copy),
        h("pre", null, h("code", null, b.data.code)),
        b.data.caption ? h("figcaption", null, b.data.caption) : null);
    },
    edit: (b, ctx) => {
      const ta = h("textarea", { class: "code-input", rows: 8, spellcheck: false, value: b.data.code,
        oninput: (e) => ctx.save({ code: e.target.value }) });
      ta.addEventListener("keydown", (e) => {
        if (e.key === "Tab") { e.preventDefault(); ta.setRangeText("    ", ta.selectionStart, ta.selectionEnd, "end"); ta.dispatchEvent(new Event("input")); }
      });
      const langs = ["python", "javascript", "html", "css", "sql", "kotlin", "java", "dart", "cpp", "bash", "json", "text"];
      return h("div", { class: "stack" },
        h("div", { class: "row" },
          field("Language", h("select", { onchange: (e) => ctx.save({ language: e.target.value }), value: b.data.language },
            ...langs.map((l) => h("option", { value: l }, l)))),
          field("Caption (optional)", input(b.data.caption, (v) => ctx.save({ caption: v }), { placeholder: "What should students try?" }))),
        ta);
    },
  },

  video: {
    icon: "eye",
    render: (b) => b.data.url
      ? h("figure", { class: "media" }, videoEmbed(b.data.url), b.data.caption ? h("figcaption", null, b.data.caption) : null)
      : null,
    edit: (b, ctx) => {
      const prev = h("div", { class: "edit-preview" }, videoEmbed(b.data.url));
      return h("div", { class: "stack" },
        field("Video link", input(b.data.url, (v) => { ctx.save({ url: v }); mount(prev, videoEmbed(v.trim()) || ""); },
          { placeholder: "https://www.youtube.com/watch?v=…", inputmode: "url" }), "YouTube, Vimeo, RuTube, or a link to an .mp4 file."),
        field("Caption (optional)", input(b.data.caption, (v) => ctx.save({ caption: v }))),
        prev);
    },
  },

  image: {
    icon: "eye",
    render: (b) => {
      const src = b.data.file_id ? fileUrl(b.data.file_id) : b.data.url;
      if (!src) return null;
      return h("figure", { class: "media" }, h("img", { src, alt: b.data.alt || "", loading: "lazy" }),
        b.data.caption ? h("figcaption", null, b.data.caption) : null);
    },
    edit: (b, ctx) => {
      const prev = h("div", { class: "edit-preview" });
      const show = (src) => mount(prev, src ? h("img", { src, alt: "" }) : h("p", { class: "muted" }, "No image yet."));
      show(b.data.file_id ? fileUrl(b.data.file_id) : b.data.url);
      return h("div", { class: "stack" },
        h("div", { class: "row row-center" },
          uploader(ctx.courseId, "image/*", (f) => { ctx.save({ file_id: f.id, url: "" }, true); show(fileUrl(f.id)); }, "Upload an image"),
          h("span", { class: "muted" }, "or paste a link"),
          input(b.data.url, (v) => { ctx.save({ url: v, file_id: null }); show(v); }, { placeholder: "https://…", "aria-label": "Image link" })),
        field("Describe the image for screen readers", input(b.data.alt, (v) => ctx.save({ alt: v }))),
        field("Caption (optional)", input(b.data.caption, (v) => ctx.save({ caption: v }))),
        prev);
    },
  },

  file: {
    icon: "file",
    render: (b) => b.data.file_id
      ? h("a", { class: "file-card", href: fileUrl(b.data.file_id), download: b.file ? b.file.name : true },
          icon("file", 22),
          h("span", null, h("strong", null, b.data.label || (b.file && b.file.name) || "Download"),
            b.file ? h("small", null, `${b.file.name}, ${fmtSize(b.file.size)}`) : null),
          h("span", { class: "file-card-action" }, "Download"))
      : null,
    edit: (b, ctx) => {
      const name = h("span", { class: "muted" }, b.file ? `${b.file.name} (${fmtSize(b.file.size)})` : "No file yet.");
      return h("div", { class: "stack" },
        h("div", { class: "row row-center" },
          uploader(ctx.courseId, null, (f) => { ctx.save({ file_id: f.id }, true); name.textContent = `${f.name} (${fmtSize(f.size)})`; },
            b.data.file_id ? "Replace file" : "Upload a file"), name),
        field("Button text", input(b.data.label, (v) => ctx.save({ label: v }), { placeholder: "e.g. Slides for lesson 3" })));
    },
  },

  link: {
    icon: "link",
    render: (b) => b.data.url
      ? h("a", { class: "link-card", href: b.data.url, target: "_blank", rel: "noopener" },
          icon("link", 20),
          h("span", null, h("strong", null, b.data.title || b.data.url), b.data.note ? h("small", null, b.data.note) : null))
      : null,
    edit: (b, ctx) => h("div", { class: "stack" },
      field("Link", input(b.data.url, (v) => ctx.save({ url: v.trim() }), { placeholder: "https://…", inputmode: "url" })),
      field("Title", input(b.data.title, (v) => ctx.save({ title: v }))),
      field("Why should students open it? (optional)", input(b.data.note, (v) => ctx.save({ note: v })))),
  },

  flashcards: {
    icon: "flip",
    render: (b) => (b.data.cards && b.data.cards.length ? flashcards(b.data.cards) : null),
    edit: (b, ctx) => {
      const cards = (b.data.cards || []).map((c) => ({ ...c }));
      const list = h("div", { class: "fc-edit-list" });
      const commit = () => ctx.save({ cards: cards.map((c) => ({ front: c.front, back: c.back })) });
      const draw = () => {
        mount(list, ...cards.map((c, i) => h("div", { class: "fc-edit-row" },
          h("span", { class: "fc-edit-n" }, i + 1),
          input(c.front, (v) => { c.front = v; commit(); }, { placeholder: "Card (term or question)", "aria-label": `Card ${i + 1} front` }),
          input(c.back, (v) => { c.back = v; commit(); }, { placeholder: "Answer", "aria-label": `Card ${i + 1} back` }),
          h("button", { type: "button", class: "icon-btn", "aria-label": `Remove card ${i + 1}`,
            onclick: () => { cards.splice(i, 1); commit(); draw(); } }, icon("x")))));
      };
      draw();
      return h("div", { class: "stack" }, list,
        h("button", { type: "button", class: "btn btn-quiet btn-small", onclick: () => { cards.push({ front: "", back: "" }); draw(); list.lastChild.querySelector("input").focus(); } },
          icon("plus", 16), "Add a card"));
    },
  },

  quiz: { icon: "check", render: quizBlock, edit: quizEditorSummary },
  assignment: { icon: "upload", render: homeworkBlock, edit: homeworkEditor },

  divider: {
    icon: "menu",
    render: () => h("hr", { class: "divider" }),
    edit: () => h("p", { class: "muted" }, "A line that separates parts of the lesson."),
  },
};

export function renderBlock(block, ctx) {
  const def = BLOCKS[block.type];
  if (!def) return null;
  const node = def.render(block, ctx);
  return node ? h("div", { class: `block block-${block.type}` }, node) : null;
}
