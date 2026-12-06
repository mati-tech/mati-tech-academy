// Light, dark, or the same as the device. The choice is saved in this browser.
const KEY = "mt-theme";
const media = window.matchMedia("(prefers-color-scheme: dark)");

export const CHOICES = { light: "Light", dark: "Dark", system: "Same as device" };

export function getChoice() {
  try {
    const t = localStorage.getItem(KEY);
    return t === "light" || t === "dark" ? t : "system";
  } catch {
    return "system";
  }
}

export function effective(choice = getChoice()) {
  return choice === "system" ? (media.matches ? "dark" : "light") : choice;
}

export function apply(choice = getChoice()) {
  const root = document.documentElement;
  if (choice === "system") root.removeAttribute("data-theme");
  else root.setAttribute("data-theme", choice);
  const meta = document.querySelector('meta[name="theme-color"]');
  if (meta) meta.setAttribute("content", effective(choice) === "dark" ? "#0A0C11" : "#1B1E2B");
}

export function setChoice(choice) {
  try {
    if (choice === "system") localStorage.removeItem(KEY);
    else localStorage.setItem(KEY, choice);
  } catch { /* storage blocked: the choice lasts for this visit */ }
  apply(choice);
  window.dispatchEvent(new CustomEvent("themechange", { detail: choice }));
}

media.addEventListener("change", () => {
  if (getChoice() === "system") {
    apply("system");
    window.dispatchEvent(new CustomEvent("themechange", { detail: "system" }));
  }
});
