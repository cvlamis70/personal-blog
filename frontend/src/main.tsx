import "./styles/tokens.css";
import "./styles/global.css";
import { islands } from "./islands";

/**
 * Mount a React component on every element with `data-component="Name"`.
 * FlashMessages goes last so forms can claim their own error messages first
 * (see lib/messages.ts).
 */
function mountAll() {
  const elements = Array.from(document.querySelectorAll<HTMLElement>("[data-component]:not([data-mounted])"));
  const isFlash = (el: HTMLElement) => el.dataset.component === "FlashMessages";
  const ordered = [...elements.filter((el) => !isFlash(el)), ...elements.filter(isFlash)];

  ordered.forEach((el) => {
    const name = el.dataset.component ?? "";
    const definition = islands[name];
    if (!definition) {
      console.warn(`No React component registered as "${name}".`);
      el.dataset.mounted = "skipped";
      return;
    }
    try {
      definition.mount(el);
    } catch (error) {
      console.error(`Failed to mount "${name}".`, error);
      el.dataset.mounted = "failed";
    }
  });
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", mountAll, { once: true });
} else {
  mountAll();
}
