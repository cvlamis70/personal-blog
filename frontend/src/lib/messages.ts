/**
 * Django `messages`, rendered once by base.html inside the FlashMessages
 * mount. A form can "claim" the messages that belong to it (e.g. "Old
 * password is incorrect") and show them inline; whatever is left over is
 * shown as toasts. main.tsx mounts FlashMessages last so forms claim first.
 *
 * Every message from the views uses messages.info, so the level can't tell
 * errors from confirmations; forms match on the message text instead.
 */
export interface ServerMessage {
  level: string;
  text: string;
}

let pending: ServerMessage[] | null = null;

function load(): ServerMessage[] {
  if (pending === null) {
    pending = Array.from(document.querySelectorAll<HTMLElement>('[data-component="FlashMessages"] [data-level]'))
      .map((node) => ({ level: node.dataset.level || "info", text: node.textContent?.trim() ?? "" }))
      .filter((message) => message.text);
  }
  return pending;
}

/** Take the messages matching `predicate`; they won't also appear as toasts. */
export function claimMessages(predicate: (message: ServerMessage) => boolean): string[] {
  const all = load();
  pending = all.filter((message) => !predicate(message));
  return all.filter(predicate).map((message) => message.text);
}

/** Messages no form claimed. */
export function unclaimedMessages(): ServerMessage[] {
  return load();
}
