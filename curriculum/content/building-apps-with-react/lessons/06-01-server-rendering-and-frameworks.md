---
title: Server rendering and frameworks
module: 6
position: 1
minutes: 35
objectives:
  - Explain CSR, SSR and static generation
  - Know React Server Components
  - Choose a framework such as Next.js or React Router
skills: [react-app-quality]
sources:
  - title: "React docs: Creating a React App (frameworks)"
    url: https://react.dev/learn/creating-a-react-app
  - title: "React docs: Server Components"
    url: https://react.dev/reference/rsc/server-components
  - title: "Next.js documentation"
    url: https://nextjs.org/docs
---

## Why this matters

A plain single-page app sends an almost empty HTML page and a JavaScript bundle; the browser must download and run it before users see content. That's fine for dashboards behind a login, but slow on weak devices and weak for search engines and link previews. Rendering strategies and frameworks let you send meaningful HTML first and choose per page how much work happens on the server.

## Rendering strategies

| Strategy | When HTML is produced | Good for | Trade-offs |
|---|---|---|---|
| **CSR** (client-side rendering) | In the browser | Logged-in apps, internal tools | Blank page until JS runs; SEO weaker |
| **SSR** (server-side rendering) | On the server per request | Personalised or frequently changing public pages | Server cost; time to first byte |
| **SSG** (static generation) | At build time | Docs, blogs, marketing pages | Rebuild to update (or incremental regeneration) |
| **Streaming SSR** | Server sends HTML in chunks as data arrives | Pages with slow parts | Needs Suspense boundaries |

SSR and SSG are followed by **hydration**: React attaches event handlers to the server-generated HTML so it becomes interactive. Here is what SSR produces, using the same server API as earlier lessons:

```jsx
import { renderToString } from "react-dom/server";

function CoursePage({ course }) {
  return (
    <main>
      <h1>{course.title}</h1>
      <p>{course.lessons} lessons · {course.level}</p>
      <button onClick={() => alert("enrolled")}>Enrol</button>
    </main>
  );
}

const course = { slug: "react", title: "Building Apps with React", lessons: 18, level: "intermediate" };
const body = renderToString(<CoursePage course={course} />);
const page = `<!doctype html><html lang="en"><head><title>${course.title}</title>
<meta property="og:title" content="${course.title}"></head>
<body><div id="root">${body}</div>
<script>window.__DATA__=${JSON.stringify(course)}</script><script type="module" src="/assets/client.js"></script></body></html>`;
console.log(page);
```

```text
<!doctype html><html lang="en"><head><title>Building Apps with React</title>
<meta property="og:title" content="Building Apps with React"></head>
<body><div id="root"><main><h1>Building Apps with React</h1><p>18<!-- --> lessons · <!-- -->intermediate</p><button>Enrol</button></main></div>
<script>window.__DATA__={"slug":"react","title":"Building Apps with React","lessons":18,"level":"intermediate"}</script><script type="module" src="/assets/client.js"></script></body></html>
```

The `<!-- -->` comments separate adjacent text pieces so hydration can match them exactly. Users and crawlers see the title immediately; the button works after `client.js` runs `hydrateRoot(document.getElementById("root"), <CoursePage course={window.__DATA__} />)`. (Data embedded in pages must be escaped against XSS; frameworks do this for you.)

## React Server Components

**Server Components** (RSC) run only on the server (or at build time): they can read databases or files directly and send rendered results to the browser **without their JavaScript**. **Client Components**, marked with `"use client"`, are the interactive parts that ship JavaScript and can use state and effects:

```text
// app/courses/[slug]/page.tsx — a Server Component (Next.js App Router)
import { db } from "@/lib/db";
import { EnrolButton } from "./EnrolButton";          // "use client" inside that file

export default async function CoursePage({ params }) {
  const { slug } = await params;
  const course = await db.course.findUnique({ where: { slug } });   // runs on the server only
  return (<main><h1>{course.title}</h1><EnrolButton courseId={course.id} /></main>);
}
```

**Server Actions** (`"use server"` functions) let forms and buttons call server code directly. Benefits: less JavaScript, data fetching close to the data, secrets never reach the browser. Costs: more concepts, a server runtime, and care about what crosses the server/client boundary (props must be serialisable; authorisation is still required in server actions).

## Frameworks

The React team recommends starting full apps with a framework:

- **Next.js**: App Router with Server Components, SSR/SSG/streaming, server actions, image optimisation; widely deployed (Vercel, self-hosted Node, containers).
- **React Router** (framework mode, formerly Remix): loaders and actions per route, SSR, progressive enhancement, deploys to many platforms.
- **Expo** for React Native apps (mobile and web).
- **Vite + React Router or TanStack Router** for client-rendered SPAs when SSR isn't needed.

Choose by needs: public SEO-heavy content and per-page rendering choices point to Next.js or React Router framework mode; an internal dashboard behind login is fine as a Vite SPA.

## Common mistakes

- **CSR for public content** that must be indexed and shared.
- **Hydration mismatches**: server and client render different output (dates, random values, `window` access during render).
- **Leaking secrets** into Client Components or embedded data.
- **Skipping authorisation in server actions** because "only our UI calls them".
- **Adopting a framework's full complexity** for a small internal tool.

## Try it

Choose rendering strategies for: a course catalogue, a lesson page with progress tracking, and an admin dashboard.

Possible answer: catalogue: SSG or SSR with caching (public, SEO, changes occasionally; incremental regeneration when courses change). Lesson page: SSR or Server Components for content with Client Components for progress, quizzes and notes (personalised, interactive). Admin dashboard: client-rendered behind authentication (no SEO needs), possibly within the same framework.

## Summary

- CSR, SSR, SSG and streaming differ in where and when HTML is produced; SSR/SSG pages hydrate to become interactive.
- Server Components run only on the server and ship no JavaScript; Client Components handle interactivity; server actions call server code.
- Frameworks (Next.js, React Router, Expo) provide these capabilities; choose by content, SEO and complexity needs.

## Key terms

- **CSR / SSR / SSG:** Client-side, server-side and static rendering.
- **Hydration:** Making server-rendered HTML interactive in the browser.
- **React Server Component:** A component that runs only on the server.
- **Client Component:** A component that runs in the browser (`"use client"`).
- **Server Action:** A server function callable from the client (`"use server"`).
