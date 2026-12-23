---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Plan a complete React application
  - Show the course outcomes in a final quiz
skills: [react-components-state, react-data-effects, react-app-quality]
sources:
  - title: "React documentation"
    url: https://react.dev/
  - title: "Vite documentation"
    url: https://vite.dev/guide/
---

## You've reached the end

You can now build React applications from components to production: write JSX components with props and pure rendering; manage state with `useState`, lifting, context and reducers; handle events and accessible forms; synchronise with effects only when needed; fetch data without race conditions and with caching libraries; route between pages; extract custom hooks; type everything with TypeScript; test behaviour with React Testing Library and MSW; keep apps fast and accessible; and choose rendering strategies and deploy. The final quiz checks the ideas; the capstone asks you to ship a complete app.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Explain declarative rendering; write components, JSX, lists with keys; compose with props and children |
| 2. Interactivity | Use state immutably with updaters; build controlled, validated forms; lift and structure state |
| 3. Effects and data | Synchronise with effects and cleanups; fetch safely or with TanStack Query; use context and reducers |
| 4. Real apps | Route with nested layouts and params; write custom hooks; model state with TypeScript unions |
| 5. Quality | Test user behaviour; profile and optimise; build accessible components and choose styling |
| 6. Shipping | Choose CSR, SSR, SSG and Server Components; build, configure and deploy |

## Plan a complete application

Before the quiz, plan a "course catalogue and learning" front end for the mati-tech Academy API:

- **Stack**: Vite + React + TypeScript + React Router (or Next.js if public pages need SEO), TanStack Query for server data, React Hook Form + Zod for forms, CSS Modules or Tailwind.
- **Routes**: `/courses` (filters in search params), `/courses/:slug` (overview), `/courses/:slug/lessons/:lessonId` (lesson with a progress checkbox and quiz), `/me`, `/login`, `*`.
- **State**: server data in the query cache (courses, lessons, progress), current user in context, quiz answers local to the quiz component, filters in the URL.
- **Components**: `CourseCard`, `CourseFilters`, `LessonContent`, `QuizQuestion`, `ProgressBar`, layout with header and course sidebar; accessible `Dialog` and `Toast` from a headless library.
- **Quality**: reducer and validation unit tests, RTL + MSW component tests for catalogue, lesson and quiz, one Playwright end-to-end test for sign-in and completing a lesson; Lighthouse checks; axe in CI.
- **Delivery**: CI with type check, lint, tests and build; preview deployments; static hosting with SPA fallback (or a Node server for SSR); Sentry for errors.

## Where to go next

- **Courses here:** Web APIs with Python and FastAPI (the back end), JavaScript in Depth, Software Testing Fundamentals, Secure Coding and Application Security, CI/CD Pipelines.
- **Next skills:** Next.js App Router and Server Components, React Native with Expo, state machines (XState), design systems with Storybook.
- **Practice:** rebuild a site you use daily, contribute to open-source React projects, and read the react.dev "Learn" section end to end.

## Key terms

- **Component:** A function returning UI.
- **State:** Component memory across renders.
- **Effect:** Synchronisation with external systems.
- **Hydration:** Making server HTML interactive.
- **Custom hook:** Reusable stateful logic.
