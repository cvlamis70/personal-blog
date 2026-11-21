import { useState } from "react";
import { Heart } from "lucide-react";
import { cx } from "../../lib/cx";
import { plural } from "../../lib/format";
import { CsrfInput } from "../ui/CsrfInput";
import styles from "./LikeButton.module.css";

interface LikeButtonProps {
  /** POST target: blog.views.toggle_like_post. */
  action: string;
  csrf: string;
  initialLiked: boolean;
  initialCount: number;
}

/**
 * A real POST form, so it works without JavaScript. With JavaScript, the form
 * is sent with fetch and the heart updates straight away (no reload, no jump
 * to the top). The view redirects back to the post, which fetch follows; if
 * we end up anywhere else (e.g. the login page after the session expired),
 * the form is submitted normally so Django can take over.
 */
export function LikeButton({ action, csrf, initialLiked, initialCount }: LikeButtonProps) {
  const [liked, setLiked] = useState(initialLiked);
  const [count, setCount] = useState(initialCount);
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState(false);
  // only animate the heart when the user likes it, not on page load
  const [justLiked, setJustLiked] = useState(false);

  async function toggle(form: HTMLFormElement) {
    const next = !liked;
    setBusy(true);
    setFailed(false);
    setLiked(next);
    setJustLiked(next);
    setCount((c) => Math.max(0, c + (next ? 1 : -1)));
    try {
      const response = await fetch(action, { method: "POST", body: new FormData(form), credentials: "same-origin" });
      if (!response.ok || new URL(response.url).pathname !== window.location.pathname) {
        form.submit(); // let the server handle it (login, 403, …)
        return;
      }
    } catch {
      // offline or the server is down: undo the optimistic update
      setLiked(!next);
      setCount((c) => Math.max(0, c + (next ? -1 : 1)));
      setFailed(true);
    }
    setBusy(false);
  }

  return (
    <form
      method="POST"
      action={action}
      className={styles.form}
      onSubmit={(event) => {
        event.preventDefault();
        if (!busy) void toggle(event.currentTarget);
      }}
    >
      <CsrfInput token={csrf} />
      <button
        type="submit"
        className={cx(styles.button, liked && styles.liked, justLiked && styles.pop)}
        aria-pressed={liked}
        aria-label={`${liked ? "Unlike" : "Like"} this post (${plural(count, "like")})`}
        aria-busy={busy || undefined}
      >
        <Heart aria-hidden="true" className={styles.heart} />
        <span className={styles.label}>{liked ? "Liked" : "Like"}</span>
        <span className={styles.count} aria-hidden="true">
          {count}
        </span>
      </button>
      {failed && (
        <span className={styles.error} role="alert">
          Couldn't save your like. Try again.
        </span>
      )}
    </form>
  );
}
