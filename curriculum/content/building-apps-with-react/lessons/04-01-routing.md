---
title: Routing
module: 4
position: 1
minutes: 35
objectives:
  - Add client-side routing
  - Use route parameters and nested layouts
  - Load data per route
skills: [react-data-effects]
sources:
  - title: "React Router documentation"
    url: https://reactrouter.com/home
  - title: "MDN: History API"
    url: https://developer.mozilla.org/en-US/docs/Web/API/History_API
  - title: "TanStack Router documentation"
    url: https://tanstack.com/router/latest
---

## Why this matters

Real apps have many screens: a catalogue, a course page, a lesson, a profile, settings. Users expect each to have its own **URL** they can bookmark, share, reload and navigate with the back button. A **router** maps URLs to components in a single-page app without full page reloads.

## How client-side routing works

1. The router reads the current URL (`location.pathname`, search params).
2. It **matches** the path against route patterns and renders the matching components.
3. Links call `history.pushState` instead of loading a new page; the router re-renders.
4. The back button fires `popstate`, and the router renders the previous URL.

The matching step is the heart of it:

```javascript
// A minimal route matcher, similar in spirit to React Router's patterns
function compile(pattern) {
  const keys = [];
  const re = pattern.replace(/\/:(\w+)(\?)?/g, (_, k, opt) => { keys.push(k); return opt ? "(?:/([^/]+))?" : "/([^/]+)"; })
                    .replace(/\/\*$/, "(?:/(.*))?");
  return { pattern, keys, re: new RegExp(`^${re}/?$`) };
}
const routes = ["/", "/courses", "/courses/:courseId", "/courses/:courseId/lessons/:lessonId", "/docs/*"].map(compile);

function match(pathname) {
  for (const r of routes) {
    const m = pathname.match(r.re);
    if (m) return { route: r.pattern, params: Object.fromEntries(r.keys.map((k, i) => [k, m[i + 1]])) };
  }
  return { route: "404", params: {} };
}

for (const p of ["/", "/courses", "/courses/react", "/courses/react/lessons/02-01", "/courses/react/", "/docs/api/auth", "/admin"])
  console.log(p.padEnd(32), JSON.stringify(match(p)));
```

```text
/                                {"route":"/","params":{}}
/courses                         {"route":"/courses","params":{}}
/courses/react                   {"route":"/courses/:courseId","params":{"courseId":"react"}}
/courses/react/lessons/02-01     {"route":"/courses/:courseId/lessons/:lessonId","params":{"courseId":"react","lessonId":"02-01"}}
/courses/react/                  {"route":"/courses/:courseId","params":{"courseId":"react"}}
/docs/api/auth                   {"route":"/docs/*","params":{}}
/admin                           {"route":"404","params":{}}
```

## React Router

React Router (v7) is the most widely used router; its declarative mode looks like this:

```text
import { BrowserRouter, Routes, Route, Link, NavLink, Outlet, useParams, useNavigate } from "react-router";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>                          {/* shared header and footer */}
          <Route index element={<Home />} />
          <Route path="courses" element={<CourseList />} />
          <Route path="courses/:courseId" element={<CourseLayout />}>
            <Route index element={<CourseOverview />} />
            <Route path="lessons/:lessonId" element={<Lesson />} />
          </Route>
          <Route path="*" element={<NotFound />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

function Layout() {
  return (<><header><NavLink to="/courses">Courses</NavLink></header><main><Outlet /></main></>);
}
function Lesson() {
  const { courseId, lessonId } = useParams();
  const navigate = useNavigate();
  return <button onClick={() => navigate(`/courses/${courseId}`)}>Back to course {courseId}</button>;
}
```

- **Nested routes** render inside the parent's `<Outlet />`, so layouts (header, course sidebar) persist while the inner page changes.
- `<Link>`/`<NavLink>` navigate without reloads (`NavLink` adds an active class for the current page).
- `useParams`, `useSearchParams` and `useNavigate` read and change the URL.
- In **framework mode**, React Router (and TanStack Router or Next.js) add **loaders**: functions that fetch a route's data **before** it renders, in parallel for nested routes, avoiding fetch waterfalls and blank screens.

## URL state and deployment

Keep shareable state in the URL: filters and search (`?q=react&level=beginner`), pagination, selected tabs. On the server, a single-page app needs a **fallback**: every unknown path must return `index.html` so that reloading `/courses/react` doesn't give a 404 (lesson 6.2).

## Common mistakes

- **`<a href>` for internal links**, causing full reloads.
- **Losing state on reload** because it wasn't in the URL.
- **No 404 route.**
- **Fetch waterfalls** in nested routes instead of loaders.
- **Server not configured** for SPA fallback.

## Try it

Design routes for a learning platform: catalogue with filters, course page, lesson page, profile, and admin pages only for admins.

Possible answer: `/` (home), `/courses?level=&tag=&q=` (catalogue, filters in search params), `/courses/:courseId` with nested `lessons/:lessonId` sharing a course layout, `/me` (profile), `/admin/*` wrapped in a layout that checks the user's role and redirects to `/login` or shows 403 (with the server enforcing permissions too), and `*` for a not-found page.

## Summary

- Client-side routers match URLs to components and use the History API for navigation without reloads.
- React Router provides routes, nested layouts with outlets, links and hooks for params and navigation; framework modes add data loaders.
- Keep shareable state in the URL and configure SPA fallback on the server.

## Key terms

- **Client-side routing:** Changing views based on the URL without reloading the page.
- **Route parameter:** A variable part of a path such as `:courseId`.
- **Nested route / Outlet:** A child route rendered inside a parent layout.
- **Loader:** A function that loads data for a route before rendering.
- **SPA fallback:** Serving `index.html` for unknown paths.
