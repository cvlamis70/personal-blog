/**
 * Helpers for reading props out of the server-rendered (Django template) markup.
 *
 * Templates expose data with `data-*` attributes and plain fallback HTML.
 * Django autoescapes every `{{ value }}`, and reading through `dataset` /
 * `textContent` decodes it back, so the strings here are the raw values.
 */

/** A `data-*` attribute as a string. Keys are camelCase: `data-reset-url` → `resetUrl`. */
export function str(el: HTMLElement, key: string, fallback = ""): string {
  return el.dataset[key] ?? fallback;
}

/** A `data-*` attribute written with `|yesno:'1,0'` (also accepts true/True). */
export function flag(el: HTMLElement, key: string): boolean {
  const value = el.dataset[key];
  return value === "1" || value === "true" || value === "True";
}

/** The token from the `{% csrf_token %}` hidden input inside the mount element. */
export function csrf(el: HTMLElement): string {
  return el.querySelector<HTMLInputElement>('input[name="csrfmiddlewaretoken"]')?.value ?? "";
}

/** The current value of a fallback form field (used to prefill React forms). */
export function fieldValue(el: HTMLElement, name: string): string {
  return el.querySelector<HTMLInputElement | HTMLTextAreaElement>(`[name="${name}"]`)?.value ?? "";
}

/** Trimmed text of every element matching `selector`, empty ones dropped. */
export function texts(el: HTMLElement, selector: string): string[] {
  return Array.from(el.querySelectorAll(selector))
    .map((node) => node.textContent?.trim() ?? "")
    .filter(Boolean);
}

/** Text of the first element matching `selector` (edges trimmed, inner newlines kept). */
export function text(el: HTMLElement, selector: string): string {
  return el.querySelector(selector)?.textContent?.trim() ?? "";
}

/** Form errors rendered as `<li data-error-for="field">…</li>`. */
export function errorsFor(el: HTMLElement, name: string): string[] {
  return texts(el, `[data-error-for="${name}"]`);
}

/** The `dataset` of every element matching `selector`. */
export function records(el: HTMLElement, selector: string): DOMStringMap[] {
  return Array.from(el.querySelectorAll<HTMLElement>(selector)).map((node) => ({ ...node.dataset }));
}
