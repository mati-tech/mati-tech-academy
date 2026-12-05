// Quiz block: students take the quiz right inside the lesson.
import { api } from "../api.js";
import { renderMarkdown } from "../markdown.js";
import { dialog, h, icon, plural, toast, mount } from "../ui.js";

function summaryLine(q) {
  const parts = [plural(q.questions || q.question_count || 0, "question"), `pass mark ${q.pass_percent}%`];
  if (q.time_limit_min) parts.push(`${q.time_limit_min} min`);
  if (q.max_attempts) parts.push(plural(q.max_attempts, "attempt"));
  return parts.join(", ");
}

export function quizBlock(block, ctx) {
  const q = block.quiz;
  const box = h("section", { class: "quiz-card", "aria-label": "Quiz" });
  if (!q) return box;

  const intro = () => {
    const best = q.my_best;
    const total = q.points || 0;
    const status = q.my_passed
      ? h("p", { class: "pill pill-ok" }, icon("check", 14), `Passed, best score ${best}/${total}`)
      : q.my_attempts
        ? h("p", { class: "pill pill-warn" }, `Best score ${best}/${total}. Try again to pass.`)
        : null;
    const canStart = ctx.app.me && ctx.lesson.my_role;
    mount(box, 
      h("div", { class: "quiz-head" },
        h("span", { class: "quiz-badge", "aria-hidden": "true" }, icon("check", 18)),
        h("div", null, h("h3", null, q.title), h("p", { class: "muted" }, summaryLine(q)))),
      q.description ? h("div", { class: "prose", html: renderMarkdown(q.description) }) : null,
      status,
      canStart
        ? (q.questions
          ? h("button", { type: "button", class: "btn btn-primary", onclick: start },
              q.my_attempts ? "Try again" : "Start the quiz")
          : h("p", { class: "muted" }, "The teacher hasn't added questions yet."))
        : h("p", { class: "muted" }, "Enroll in the course to take this quiz."));
  };

  let timer = null;
  async function start() {
    try {
      const att = await api.post(`/api/quizzes/${q.id}/attempts`);
      take(att);
    } catch (e) { toast(e.message, "error"); }
  }

  function take(att) {
    const answers = {};
    const form = h("form", { class: "quiz-form", onsubmit: (e) => { e.preventDefault(); submit(att, answers); } });
    att.questions.forEach((qq, idx) => {
      const name = `q-${att.id}-${qq.id}`;
      let control;
      if (qq.type === "single" || qq.type === "multiple") {
        control = h("div", { class: "choices" }, ...qq.options.map((opt, oi) => h("label", { class: "choice" },
          h("input", { type: qq.type === "single" ? "radio" : "checkbox", name, value: oi,
            onchange: (e) => {
              if (qq.type === "single") answers[qq.id] = oi;
              else {
                const set = new Set(answers[qq.id] || []);
                e.target.checked ? set.add(oi) : set.delete(oi);
                answers[qq.id] = [...set].sort((a, b) => a - b);
              }
            } }),
          h("span", null, opt))));
      } else if (qq.type === "truefalse") {
        control = h("div", { class: "choices choices-row" }, ...[[true, "True"], [false, "False"]].map(([v, label]) => h("label", { class: "choice" },
          h("input", { type: "radio", name, onchange: () => { answers[qq.id] = v; } }), h("span", null, label))));
      } else {
        control = h("input", { type: "text", class: "short-answer", "aria-label": "Your answer", placeholder: "Type your answer",
          oninput: (e) => { answers[qq.id] = e.target.value; } });
      }
      form.appendChild(h("fieldset", { class: "question" },
        h("legend", null, h("span", { class: "q-num" }, `${idx + 1}`),
          h("span", { class: "prose q-prompt", html: renderMarkdown(qq.prompt) }),
          h("span", { class: "q-points" }, plural(qq.points, "point"))),
        qq.type === "multiple" ? h("p", { class: "hint" }, "Choose all that apply.") : null,
        control));
    });
    const clock = h("span", { class: "quiz-clock", "aria-live": "off" });
    form.appendChild(h("div", { class: "quiz-actions" },
      h("button", { type: "submit", class: "btn btn-primary" }, "Submit answers"), clock));
    mount(box, h("div", { class: "quiz-head" },
      h("span", { class: "quiz-badge", "aria-hidden": "true" }, icon("check", 18)),
      h("div", null, h("h3", null, q.title), h("p", { class: "muted" }, summaryLine(q)))), form);

    if (att.time_limit_min) {
      // Count down from the server's figure: the computer's own clock may be wrong.
      const end = Date.now() + (att.seconds_left ?? att.time_limit_min * 60) * 1000;
      const tick = () => {
        const left = Math.max(0, Math.round((end - Date.now()) / 1000));
        clock.textContent = `${Math.floor(left / 60)}:${String(left % 60).padStart(2, "0")} left`;
        clock.classList.toggle("is-low", left < 60);
        if (left <= 0) { clearInterval(timer); toast("Time is up. Your answers were submitted."); submit(att, answers, true); }
      };
      tick();
      timer = setInterval(tick, 1000);
    }
  }

  async function submit(att, answers, forced = false) {
    const unanswered = att.questions.filter((qq) => answers[qq.id] === undefined || answers[qq.id] === "" ||
      (Array.isArray(answers[qq.id]) && !answers[qq.id].length)).length;
    if (!forced && unanswered) {
      const go = await dialog({ title: "Submit with empty answers?", body: `${plural(unanswered, "question")} still empty. Empty answers score zero.`,
        confirm: "Submit anyway", cancel: "Keep answering" });
      if (!go) return;
    }
    clearInterval(timer);
    try {
      const res = await api.post(`/api/attempts/${att.id}/submit`, { answers });
      q.my_attempts = (q.my_attempts || 0) + 1;
      q.my_best = Math.max(q.my_best || 0, res.score);
      q.my_passed = q.my_passed || res.passed;
      results(res);
    } catch (e) { toast(e.message, "error"); }
  }

  function results(res) {
    const review = res.questions.map((qq, idx) => {
      const fmt = (v) => {
        if (v === undefined || v === null || v === "") return "No answer";
        if (qq.type === "truefalse") return v ? "True" : "False";
        if (qq.type === "single") return qq.options[v] ?? "No answer";
        if (qq.type === "multiple") return (v || []).map((i) => qq.options[i]).join(", ") || "No answer";
        return Array.isArray(v) ? v.join(" or ") : String(v);
      };
      return h("li", { class: `review ${qq.correct ? "is-right" : "is-wrong"}` },
        h("div", { class: "review-head" },
          h("span", { class: "review-mark", "aria-label": qq.correct ? "Correct" : "Wrong" }, icon(qq.correct ? "check" : "x", 16)),
          h("span", { class: "prose", html: renderMarkdown(`${idx + 1}. ${qq.prompt}`) })),
        h("p", null, h("span", { class: "muted" }, "Your answer: "), fmt(qq.given)),
        !qq.correct && "answer" in qq ? h("p", null, h("span", { class: "muted" }, "Correct answer: "), fmt(qq.answer)) : null,
        qq.explanation ? h("div", { class: "prose review-why", html: renderMarkdown(qq.explanation) }) : null);
    });
    mount(box, 
      h("div", { class: `quiz-result ${res.passed ? "is-pass" : "is-fail"}` },
        h("p", { class: "quiz-score" }, `${res.percent}%`),
        h("div", null,
          h("h3", null, res.timed_out ? "Time ran out" : res.passed ? "You passed" : "Not passed yet"),
          h("p", { class: "muted" }, res.timed_out
            ? `Your answers arrived after the ${res.time_limit_min}-minute limit, so this attempt scored 0.`
            : `${res.score} of ${res.max_score} points. The pass mark is ${res.pass_percent}%.`))),
      h("ol", { class: "review-list" }, review),
      h("div", { class: "quiz-actions" },
        h("button", { type: "button", class: "btn btn-quiet", onclick: intro }, "Back to the quiz")));
    box.scrollIntoView({ behavior: "smooth", block: "start" });
    if (res.passed && ctx.onPassed) ctx.onPassed();
  }

  intro();
  return box;
}

export function quizEditorSummary(block, ctx) {
  const q = block.quiz || {};
  return h("div", { class: "embed-summary" },
    h("div", null,
      h("strong", null, q.title || "Quiz"),
      h("p", { class: "muted" }, summaryLine({ ...q, questions: q.questions || 0 }))),
    h("a", { class: "btn btn-primary btn-small", href: `#/teach/quiz/${block.data.quiz_id}?lesson=${ctx.lessonId}` },
      icon("edit", 16), q.questions ? "Edit questions" : "Add questions"));
}
