import type { CSSProperties } from "react";
import { cx } from "../../lib/cx";
import styles from "./Avatar.module.css";

/** Deterministic hue from the name so each author keeps the same colour. */
function hueFor(name: string): number {
  let hash = 0;
  for (const char of name) hash = (hash * 31 + char.charCodeAt(0)) % 360;
  return hash;
}

export function Avatar({ name, size = "md" }: { name: string; size?: "sm" | "md" | "lg" }) {
  const initial = name.trim().charAt(0).toUpperCase() || "?";
  const style = { "--hue": hueFor(name) } as CSSProperties;
  return (
    <span className={cx(styles.avatar, styles[size])} style={style} aria-hidden="true">
      {initial}
    </span>
  );
}
