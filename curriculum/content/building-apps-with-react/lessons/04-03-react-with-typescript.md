---
title: React with TypeScript
module: 4
position: 3
minutes: 35
objectives:
  - Type props and state
  - Type events and hooks
  - Model data with types
skills: [react-data-effects]
sources:
  - title: "React docs: Using TypeScript"
    url: https://react.dev/learn/typescript
  - title: "React TypeScript Cheatsheets"
    url: https://react-typescript-cheatsheet.netlify.app/
  - title: "TypeScript Handbook: Narrowing"
    url: https://www.typescriptlang.org/docs/handbook/2/narrowing.html
---

## Why this matters

Most professional React code is written in **TypeScript**. Types catch wrong props, missing fields, typos in action names and unhandled states before the code runs, and they make editors much more helpful (autocomplete, safe refactoring). The extra syntax is small once you know a few patterns.

## Typing props

```text
type Course = { id: string; title: string; level: "beginner" | "intermediate" | "advanced"; price: number };

type CourseCardProps = {
  course: Course;
  onEnrol?: (courseId: string) => void;      // optional callback
  children?: React.ReactNode;                 // anything renderable
};

export function CourseCard({ course, onEnrol, children }: CourseCardProps) {
  return (
    <article>
      <h3>{course.title}</h3>
      {children}
      {onEnrol && <button onClick={() => onEnrol(course.id)}>Enrol</button>}
    </article>
  );
}
```

Use `type` or `interface` for props; avoid `React.FC` (it adds little). Extend native element props when wrapping HTML elements: `type ButtonProps = React.ComponentProps<"button"> & { variant?: "primary" | "ghost" }`.

## State, events and hooks

```text
const [course, setCourse] = useState<Course | null>(null);    // type when the initial value doesn't show it
const [query, setQuery] = useState("");                        // inferred as string

function handleChange(e: React.ChangeEvent<HTMLInputElement>) { setQuery(e.target.value); }
function handleSubmit(e: React.FormEvent<HTMLFormElement>) { e.preventDefault(); }

const inputRef = useRef<HTMLInputElement>(null);
const ThemeContext = createContext<"light" | "dark">("light");
```

## Model states with discriminated unions

The most valuable pattern: model each possible state explicitly, so impossible combinations can't be written and every case must be handled. The examples below are plain TypeScript (no JSX), checked by the real compiler:

```text
// file: course-state.ts
type Course = { id: string; title: string; lessons: number };

type CourseState =
  | { status: "loading" }
  | { status: "error"; message: string }
  | { status: "success"; course: Course };

type CartAction =
  | { type: "added"; id: string; price: number }
  | { type: "removed"; id: string };

export function describe(state: CourseState): string {
  switch (state.status) {
    case "loading": return "Loading…";
    case "error": return `Error: ${state.message}`;
    case "success": return `${state.course.title} (${state.course.lessons} lessons)`;  // course exists only here
  }
}

export function reducer(items: string[], action: CartAction): string[] {
  switch (action.type) {
    case "added": return [...items, action.id];
    case "removed": return items.filter(i => i !== action.id);
    default: { const unreachable: never = action; return unreachable; }   // compile error if a case is missing
  }
}

console.log(describe({ status: "success", course: { id: "react", title: "Building Apps with React", lessons: 18 } }));
```

```text
// file: mistakes.ts
type Course = { id: string; title: string; lessons: number };
type CourseState = { status: "loading" } | { status: "error"; message: string } | { status: "success"; course: Course };
type CartAction = { type: "added"; id: string; price: number } | { type: "removed"; id: string } | { type: "cleared" };

export function title(state: CourseState) {
  return state.course.title;                          // course may not exist in this state
}
export function reducer(items: string[], action: CartAction): string[] {
  switch (action.type) {
    case "added": return [...items, action.id];
    case "removed": return items.filter(i => i !== action.id);
    default: { const unreachable: never = action; return unreachable; }   // "cleared" was added but not handled
  }
}
const bad: CourseState = { status: "success" };       // missing course
console.log(title(bad), reducer([], { type: "aded", id: "x", price: 1 }));   // typo in action type
```

```text
course-state.ts: no type errors
Building Apps with React (18 lessons)
--- mistakes.ts:
mistakes.ts line 7: error TS2339: Property 'course' does not exist on type 'CourseState'.
  Property 'course' does not exist on type '{ status: "loading"; }'.
mistakes.ts line 13: error TS2322: Type '{ type: "cleared"; }' is not assignable to type 'never'.
mistakes.ts line 16: error TS2322: Type '{ status: "success"; }' is not assignable to type 'CourseState'.
  Property 'course' is missing in type '{ status: "success"; }' but required in type '{ status: "success"; course: Course; }'.
mistakes.ts line 17: error TS2820: Type '"aded"' is not assignable to type '"added" | "cleared" | "removed"'. Did you mean '"added"'?
```

TypeScript found all four bugs before running anything: reading `course` without checking the status, an unhandled action type (thanks to the `never` check), an incomplete state object and a typo in an action name.

## Typing API data

Types describe what you **expect**; network data is unchecked at runtime. Validate responses at the boundary with a schema library (**Zod**, Valibot) and derive types from the schema (`type Course = z.infer<typeof CourseSchema>`), or generate types from the API's OpenAPI specification.

## Common mistakes

- **`any` everywhere**, switching off checking.
- **Optional fields instead of unions** (`course?: Course; error?: string`), allowing impossible states.
- **Type assertions** (`as Course`) on unvalidated API data.
- **Typing events as `any`.**
- **Not enabling `strict`** in `tsconfig.json`.

## Try it

Type a `useFetch<T>` hook's return value.

Possible answer: `type FetchState<T> = { status: "loading" } | { status: "error"; error: Error } | { status: "success"; data: T };` and `function useFetch<T>(url: string, parse: (json: unknown) => T): FetchState<T>`, where `parse` validates the JSON (for example `CourseSchema.parse`), so callers get typed, checked data and must handle all three states.

## Summary

- Type props with `type`/`interface`, `React.ReactNode` for children and `ComponentProps` when wrapping elements.
- Annotate state when needed, type events and refs, and give contexts explicit types.
- Discriminated unions model states and actions so the compiler enforces correct handling; validate API data at runtime.

## Key terms

- **TypeScript:** JavaScript with static types.
- **Discriminated union:** Union of object types sharing a literal tag field.
- **Narrowing:** TypeScript refining a type after checks.
- **never:** A type with no values, used for exhaustiveness checks.
- **Schema validation:** Checking data at runtime against a declared shape.
