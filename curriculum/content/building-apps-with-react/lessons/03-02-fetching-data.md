---
title: Fetching data
module: 3
position: 2
minutes: 35
objectives:
  - Fetch data with loading and error states
  - Avoid race conditions
  - Use a data library such as TanStack Query
skills: [react-data-effects]
sources:
  - title: "React docs: Fetching data with Effects"
    url: https://react.dev/learn/synchronizing-with-effects#fetching-data
  - title: "TanStack Query documentation"
    url: https://tanstack.com/query/latest/docs/framework/react/overview
  - title: "MDN: AbortController"
    url: https://developer.mozilla.org/en-US/docs/Web/API/AbortController
---

## Why this matters

Almost every app loads data from an API. Doing it right means handling loading and error states, not showing stale results when the user types quickly, caching so pages don't reload data constantly, and updating the screen after changes. Hand-written fetching gets complicated fast, which is why most teams use a data library or their framework's loaders.

## Fetching in an effect

```text
function CourseDetails({ courseId }) {
  const [state, setState] = useState({ status: "loading" });
  useEffect(() => {
    const controller = new AbortController();
    setState({ status: "loading" });
    fetch(`/api/courses/${courseId}`, { signal: controller.signal })
      .then(r => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.json(); })
      .then(course => setState({ status: "success", course }))
      .catch(err => { if (err.name !== "AbortError") setState({ status: "error", error: err.message }); });
    return () => controller.abort();          // cancel when courseId changes or on unmount
  }, [courseId]);

  if (state.status === "loading") return <p aria-busy="true">Loading…</p>;
  if (state.status === "error") return <p role="alert">Couldn't load the course: {state.error}</p>;
  return <h2>{state.course.title}</h2>;
}
```

Three essentials: an explicit **status** (loading, error, success), checking **`response.ok`** (fetch only rejects on network errors, not HTTP 404/500), and **cancelling** outdated requests.

## Race conditions

If the user switches from course 1 to course 2 quickly and course 1's response arrives **last**, a naive effect shows course 1 for course 2's page. A real demonstration with a local HTTP server that answers slowly for course 1:

```javascript
import http from "node:http";

const server = http.createServer((req, res) => {
  const id = req.url.split("/").pop();
  const delay = id === "1" ? 300 : 50;                       // course 1 is slow
  setTimeout(() => { res.setHeader("content-type", "application/json"); res.end(JSON.stringify({ id, title: `Course ${id}` })); }, delay);
});
await new Promise(r => server.listen(0, r));
const base = `http://127.0.0.1:${server.address().port}/api/courses/`;

async function naive() {
  let shown = null;
  const load = id => fetch(base + id).then(r => r.json()).then(c => { shown = c.title; });
  const a = load(1); const b = load(2);                      // user clicks course 1, then course 2
  await Promise.all([a, b]);
  return shown;
}

async function withAbort() {
  let shown = null, controller = null;
  const load = id => {
    controller?.abort();                                     // what an effect cleanup does
    controller = new AbortController();
    return fetch(base + id, { signal: controller.signal }).then(r => r.json()).then(c => { shown = c.title; })
      .catch(e => { if (e.name !== "AbortError") throw e; });
  };
  await Promise.all([load(1), load(2)]);
  return shown;
}

console.log("selected course 2; naive fetch shows:     ", await naive());
console.log("selected course 2; with AbortController: ", await withAbort());
server.close();
```

```text
selected course 2; naive fetch shows:      Course 1
selected course 2; with AbortController:  Course 2
```

An `ignore` flag set in the cleanup (`let ignore = false; ... return () => { ignore = true }`) also works when the request can't be aborted.

## Data libraries

Hand-written effects don't give you **caching**, **deduplication** (two components requesting the same data), **background refetching**, **retries**, **pagination** or **invalidation after mutations**. **TanStack Query** (React Query) handles these:

```text
const { data, isPending, error } = useQuery({
  queryKey: ["course", courseId],
  queryFn: ({ signal }) => fetch(`/api/courses/${courseId}`, { signal }).then(r => { if (!r.ok) throw new Error(r.statusText); return r.json(); }),
  staleTime: 60_000,
});

const queryClient = useQueryClient();
const enrol = useMutation({
  mutationFn: () => fetch(`/api/courses/${courseId}/enrol`, { method: "POST" }),
  onSuccess: () => queryClient.invalidateQueries({ queryKey: ["course", courseId] }),
});
```

Alternatives: SWR, RTK Query, Apollo/Relay for GraphQL, and framework loaders (React Router, Next.js) that fetch before rendering the route (lesson 4.1).

## User experience

- Show skeletons or spinners for loading; keep old data visible while refetching where it makes sense.
- Show helpful errors with a retry button.
- Use **optimistic updates** for quick actions (the like count changes immediately and rolls back on failure).
- React's `<Suspense>` and error boundaries let you declare loading and error UI around parts of the tree when used with libraries or frameworks that support them.

## Common mistakes

- **Not checking `response.ok`.**
- **Race conditions** from missing cancellation.
- **Loading flags as several booleans** that contradict each other.
- **Refetching everything everywhere** without caching.
- **Waterfalls**: a child starts fetching only after its parent's fetch finished, when both could start together.

## Try it

A search box queries `/api/search?q=` as the user types. Name three problems and fixes.

Possible answer: too many requests (debounce input by about 300 ms, or rely on TanStack Query with a query key including `q` and `staleTime`); out-of-order responses (abort previous requests or use a library that ignores stale ones); unencoded input (`encodeURIComponent(q)` or `URLSearchParams`); plus show a loading indicator and handle empty results and errors.

## Summary

- Fetch with explicit status, `response.ok` checks and cancellation in effect cleanups.
- Race conditions show stale data; AbortController or ignore flags prevent them.
- Data libraries such as TanStack Query (or framework loaders) add caching, deduplication, retries and invalidation.

## Key terms

- **Race condition:** Results depending on the unpredictable order of asynchronous events.
- **AbortController:** An API to cancel fetch requests.
- **Caching:** Reusing previously fetched data.
- **Invalidation:** Marking cached data stale so it's refetched.
- **Optimistic update:** Updating the UI before the server confirms.
- **Waterfall:** Sequential requests that could have run in parallel.
