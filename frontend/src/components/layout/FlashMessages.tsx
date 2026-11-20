import { useCallback, useEffect, useRef, useState } from "react";
import { AlertTriangle, CheckCircle2, Info, X, XCircle } from "lucide-react";
import { cx } from "../../lib/cx";
import styles from "./FlashMessages.module.css";

export interface FlashMessage {
  /** Django message tags, e.g. "info", "success", "error". */
  level: string;
  text: string;
}

const AUTO_DISMISS_MS = 8000;

function iconFor(level: string) {
  if (level.includes("error")) return <XCircle aria-hidden="true" />;
  if (level.includes("warning")) return <AlertTriangle aria-hidden="true" />;
  if (level.includes("success")) return <CheckCircle2 aria-hidden="true" />;
  return <Info aria-hidden="true" />;
}

interface ToastProps {
  id: number;
  message: FlashMessage;
  onDismiss: (id: number) => void;
}

function Toast({ id, message, onDismiss }: ToastProps) {
  const [paused, setPaused] = useState(false);
  const remaining = useRef(AUTO_DISMISS_MS);
  const close = useCallback(() => onDismiss(id), [id, onDismiss]);

  // Auto-dismiss, pausing while the pointer or focus is on the toast.
  useEffect(() => {
    if (paused) return;
    const startedAt = Date.now();
    const timer = window.setTimeout(close, remaining.current);
    return () => {
      window.clearTimeout(timer);
      remaining.current -= Date.now() - startedAt;
    };
  }, [paused, close]);

  return (
    <li
      className={cx(styles.toast, styles[message.level.split(" ")[0] ?? "info"])}
      onMouseEnter={() => setPaused(true)}
      onMouseLeave={() => setPaused(false)}
      onFocus={() => setPaused(true)}
      onBlur={() => setPaused(false)}
    >
      <span className={styles.icon}>{iconFor(message.level)}</span>
      <p className={styles.text}>{message.text}</p>
      <button type="button" className={styles.close} onClick={close} aria-label="Dismiss message">
        <X aria-hidden="true" />
      </button>
      <span className={cx(styles.progress, paused && styles.paused)} style={{ animationDuration: `${AUTO_DISMISS_MS}ms` }} />
    </li>
  );
}

/** Shows Django `messages` (rendered once in base.html) as dismissible toasts. */
export function FlashMessages({ messages }: { messages: FlashMessage[] }) {
  const [items, setItems] = useState(() => messages.map((message, id) => ({ id, message })));
  const dismiss = useCallback((id: number) => setItems((current) => current.filter((item) => item.id !== id)), []);

  return (
    <section className={styles.region} aria-label="Notifications">
      <ol className={styles.list} role="status" aria-live="polite">
        {items.map(({ id, message }) => (
          <Toast key={id} id={id} message={message} onDismiss={dismiss} />
        ))}
      </ol>
    </section>
  );
}
