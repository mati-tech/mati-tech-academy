// Quiz editor: settings + questions. Everything saves by itself.
import { api } from "../api.js";
import { confirmDelete, debounce, field, h, icon, iconButton, mount, plural, saveIndicator, toast, toggle } from "../ui.js";

const TYPES = { single: "One correct answer", multiple: "Several correct answers", truefalse: "True or false", short: "Short text answer" };

export async function page(root, [quizId], app, query) {
  const quiz = await api.get(`/api/quizzes/${quizId}`);
  if (!["admin", "owner", "teacher"].includes(quiz.my_role)) {
    mount(root, h("div", { class: "page narrow" }, h("h1", null, "No access"), h("p", null, "Only this course's teachers can edit quizzes.")));
    return;
  }
  const lessonId = query.get("lesson");
  const status = saveIndicator();
  let questions = quiz.questions;
  const list = h("ol", { class: "q-edit-list" });

  const settings = {};
  const saveSettings = debounce(async () => {
    const body = { ...settings };
    Object.keys(settings).forEach((k) => delete settings[k]);
    status.saving();
    try { await api.patch(`/api/quizzes/${quiz.id}`, body); status.saved(); }
    catch (e) { status.failed(e.message); toast(e.message, "error"); }
  }, 600);
  const set = (k, v) => { settings[k] = v; saveSettings(); };
  const num = (k, v, min, max) => h("input", { type: "number", min, max, value: v, class: "input-small",
    oninput: (e) => e.target.value !== "" && set(k, Math.max(min, Math.min(max, +e.target.value))) });

  async function reorder() {
    status.saving();
    try { await api.put(`/api/quizzes/${quiz.id}/questions/order`, { ids: questions.map((q) => q.id) }); status.saved(); }
    catch (e) { status.failed(e.message); toast(e.message, "error"); }
  }

  function qcard(q, i) {
    const state = { prompt: q.prompt, options: [...q.options], answer: q.answer, explanation: q.explanation, points: q.points };
    const push = debounce(async () => {
      status.saving();
      try { const res = await api.patch(`/api/questions/${q.id}`, state); Object.assign(q, res); status.saved(); }
      catch (e) { status.failed(e.message); toast(e.message, "error"); }
    }, 600);
    const answersBox = h("div", { class: "q-answers" });

    const drawAnswers = () => {
      if (q.type === "single" || q.type === "multiple") {
        const multi = q.type === "multiple";
        const isRight = (oi) => (multi ? (state.answer || []).includes(oi) : state.answer === oi);
        mount(answersBox, 
          h("p", { class: "hint" }, multi ? "Tick every correct option." : "Pick the correct option."),
          ...state.options.map((opt, oi) => h("div", { class: `opt-row ${isRight(oi) ? "is-right" : ""}` },
            h("input", { type: multi ? "checkbox" : "radio", name: `ans-${q.id}`, checked: isRight(oi), "aria-label": `Option ${oi + 1} is correct`,
              onchange: (e) => {
                if (multi) {
                  const s = new Set(state.answer || []);
                  e.target.checked ? s.add(oi) : s.delete(oi);
                  state.answer = [...s].sort((a, b) => a - b);
                } else state.answer = oi;
                drawAnswers(); push();
              } }),
            h("input", { type: "text", value: opt, "aria-label": `Option ${oi + 1}`, placeholder: `Option ${oi + 1}`,
              oninput: (e) => { state.options[oi] = e.target.value; push(); } }),
            state.options.length > 2 ? iconButton("x", `Remove option ${oi + 1}`, () => {
              state.options.splice(oi, 1);
              if (multi) state.answer = (state.answer || []).filter((a) => a !== oi).map((a) => (a > oi ? a - 1 : a));
              else if (state.answer === oi) state.answer = 0; else if (state.answer > oi) state.answer -= 1;
              if (multi && !state.answer.length) state.answer = [0];
              drawAnswers(); push();
            }) : null)),
          state.options.length < 12 ? h("button", { type: "button", class: "link-btn", onclick: () => {
            state.options.push("");
            drawAnswers();
            answersBox.querySelectorAll("input[type=text]")[state.options.length - 1].focus();
            push();
          } }, "+ Add an option") : null);
      } else if (q.type === "truefalse") {
        mount(answersBox, h("p", { class: "hint" }, "The correct answer is:"),
          h("div", { class: "seg" }, ...[[true, "True"], [false, "False"]].map(([v, l]) => h("label", { class: "seg-opt" },
            h("input", { type: "radio", name: `tf-${q.id}`, checked: state.answer === v, onchange: () => { state.answer = v; push(); } }),
            h("span", null, l)))));
      } else {
        mount(answersBox, field("Accepted answers",
          h("input", { type: "text", value: (state.answer || []).join(" | "), placeholder: "WHERE | where clause",
            oninput: (e) => { state.answer = e.target.value.split("|").map((s) => s.trim()).filter(Boolean); if (state.answer.length) push(); } }),
          "Separate several accepted answers with |. Capital letters and extra spaces are ignored."));
      }
    };
    drawAnswers();

    const typeSel = h("select", { "aria-label": "Question type", value: q.type, onchange: async (e) => {
      status.saving();
      try {
        const res = await api.patch(`/api/questions/${q.id}`, { type: e.target.value });
        questions[i] = res;
        status.saved();
        draw();
      } catch (ex) { status.failed(ex.message); toast(ex.message, "error"); }
    } }, ...Object.entries(TYPES).map(([k, l]) => h("option", { value: k }, l)));

    return h("li", { class: "q-card" },
      h("div", { class: "q-card-head" },
        h("span", { class: "q-num" }, i + 1), typeSel,
        h("label", { class: "inline-field" }, h("input", { type: "number", class: "input-small", min: 0, max: 100, value: q.points,
          "aria-label": "Points", oninput: (e) => { if (e.target.value !== "") { state.points = +e.target.value; push(); } } }), " points"),
        h("div", { class: "block-tools" },
          iconButton("up", "Move up", () => { if (i > 0) { [questions[i - 1], questions[i]] = [questions[i], questions[i - 1]]; draw(); reorder(); } }),
          iconButton("down", "Move down", () => { if (i < questions.length - 1) { [questions[i + 1], questions[i]] = [questions[i], questions[i + 1]]; draw(); reorder(); } }),
          iconButton("trash", "Delete question", async () => {
            if (!(await confirmDelete("this question"))) return;
            await api.del(`/api/questions/${q.id}`);
            questions = questions.filter((x) => x.id !== q.id);
            draw();
          }, "danger"))),
      field("Question", h("textarea", { rows: 2, value: state.prompt, oninput: (e) => { state.prompt = e.target.value; push(); } }),
        "Markdown works here, including `code`."),
      answersBox,
      field("Explanation shown after answering (optional)", h("textarea", { rows: 2, value: state.explanation,
        placeholder: "Why is this the right answer?", oninput: (e) => { state.explanation = e.target.value; push(); } })));
  }

  function draw() {
    mount(list, ...questions.map(qcard));
    total.textContent = `${plural(questions.length, "question")}, ${plural(questions.reduce((s, q) => s + (q.points || 0), 0), "point")}`;
  }
  const total = h("span", { class: "muted" });

  const addBar = h("div", { class: "add-bar" }, h("span", { class: "muted" }, "Add a question:"),
    ...Object.entries(TYPES).map(([k, l]) => h("button", { type: "button", class: "btn btn-quiet btn-small", onclick: async () => {
      try {
        const res = await api.post(`/api/quizzes/${quiz.id}/questions`, { type: k });
        questions = res.questions;
        draw();
        const last = list.lastElementChild;
        last.scrollIntoView({ behavior: "smooth", block: "center" });
        const ta = last.querySelector("textarea");
        ta.focus();
        ta.select();
      } catch (e) { toast(e.message, "error"); }
    } }, icon("plus", 14), l)));

  const stats = quiz.stats || { attempts: 0, students: 0, passed: 0 };
  mount(root, h("div", { class: "page editor-page" },
    h("div", { class: "editor-bar" },
      h("a", { class: "back", href: lessonId ? `#/teach/lesson/${lessonId}` : "#/teach" }, icon("left", 16), "Back to the lesson"),
      h("div", { class: "editor-bar-right" }, status.el)),
    h("h1", { class: "sr-only" }, `Edit quiz: ${quiz.title}`),
    h("input", { type: "text", class: "title-input", value: quiz.title, maxlength: 150, "aria-label": "Quiz title",
      oninput: (e) => e.target.value.trim() && set("title", e.target.value) }),
    h("p", { class: "muted" }, total, stats.attempts ? `. Taken ${plural(stats.attempts, "time")} by ${plural(stats.students, "student")}.` : ""),
    h("details", { class: "card settings-card", open: questions.length === 0 },
      h("summary", null, "Quiz settings"),
      h("div", { class: "stack" },
        field("Instructions (optional)", h("textarea", { rows: 2, value: quiz.description, oninput: (e) => set("description", e.target.value) })),
        h("div", { class: "row row-wrap" },
          h("label", { class: "inline-field" }, "Pass mark ", num("pass_percent", quiz.pass_percent, 0, 100), " %"),
          h("label", { class: "inline-field" }, "Attempts ", num("max_attempts", quiz.max_attempts, 0, 100), h("small", { class: "muted" }, " 0 = unlimited")),
          h("label", { class: "inline-field" }, "Time limit ", num("time_limit_min", quiz.time_limit_min, 0, 600), " min", h("small", { class: "muted" }, " 0 = none"))),
        h("div", { class: "toggles" },
          toggle("Shuffle question order", quiz.shuffle, (v) => set("shuffle", v)),
          toggle("Show correct answers after submitting", quiz.show_answers, (v) => set("show_answers", v))))),
    list, addBar));
  draw();
}
